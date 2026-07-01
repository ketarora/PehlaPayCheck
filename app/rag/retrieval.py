"""RAG retrieval — dual-mode semantic search.

Primary (when OPENAI_API_KEY is set): OpenAI embeddings via text-embedding-3-small.
Fallback: TF-IDF weighted cosine similarity (pure Python, no external ML deps).

Both modes are a major upgrade from raw word-count matching:
- OpenAI embeddings: true semantic understanding via transformer model
- TF-IDF: proper information-retrieval weighting (IDF penalises common words,
  so "Section 80C investment deduction" correctly outweighs a generic hit on "the")
"""

import logging
import math
import re
from dataclasses import dataclass

from app.rag.knowledge import KNOWLEDGE_BASE, KnowledgeChunk

logger = logging.getLogger(__name__)


# ── OpenAI embedding helpers ──────────────────────────────────────────

_OPENAI_AVAILABLE = False
try:
    from openai import OpenAI as _SyncOpenAI
    _OPENAI_AVAILABLE = True
except ImportError:
    pass


def _get_openai_embeddings(texts: list[str], api_key: str, model: str) -> list[list[float]]:
    """Call the OpenAI embeddings API (synchronous — used only at init)."""
    client = _SyncOpenAI(api_key=api_key)
    resp = client.embeddings.create(input=texts, model=model)
    return [item.embedding for item in resp.data]


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    """Cosine similarity between two dense vectors."""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


# ── TF-IDF fallback (pure Python, no external deps) ──────────────────

_STOP_WORDS = frozenset({
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "in", "on", "at", "to", "for", "of", "with", "by", "from", "as",
    "and", "or", "not", "it", "this", "that", "but", "if", "so", "do",
    "no", "can", "will", "has", "have", "had", "may", "would", "could",
    "should", "shall", "its", "my", "your", "his", "her", "their", "our",
    "which", "who", "whom", "what", "when", "where", "how", "than",
    "only", "also", "than", "each", "every", "all", "both",
})


def _tokenize(text: str) -> list[str]:
    """Tokenise and remove stop words."""
    tokens = re.findall(r"[a-z0-9₹]+", text.lower())
    return [t for t in tokens if t not in _STOP_WORDS and len(t) > 1]


def _compute_tf(tokens: list[str]) -> dict[str, float]:
    """Term frequency (normalised by doc length)."""
    counts: dict[str, int] = {}
    for t in tokens:
        counts[t] = counts.get(t, 0) + 1
    length = len(tokens) or 1
    return {t: c / length for t, c in counts.items()}


def _compute_idf(corpus_tokens: list[list[str]]) -> dict[str, float]:
    """Inverse document frequency across the whole corpus."""
    n = len(corpus_tokens)
    df: dict[str, int] = {}
    for doc_tokens in corpus_tokens:
        unique = set(doc_tokens)
        for t in unique:
            df[t] = df.get(t, 0) + 1
    return {t: math.log((n + 1) / (freq + 1)) + 1 for t, freq in df.items()}


def _tfidf_vector(tf: dict[str, float], idf: dict[str, float]) -> dict[str, float]:
    """TF-IDF weighted sparse vector."""
    return {t: tf_val * idf.get(t, 1.0) for t, tf_val in tf.items()}


def _sparse_cosine(a: dict[str, float], b: dict[str, float]) -> float:
    """Cosine similarity between two sparse TF-IDF vectors."""
    if not a or not b:
        return 0.0
    shared = set(a) & set(b)
    dot = sum(a[t] * b[t] for t in shared)
    norm_a = math.sqrt(sum(v * v for v in a.values()))
    norm_b = math.sqrt(sum(v * v for v in b.values()))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


# ── Public API ────────────────────────────────────────────────────────

@dataclass(frozen=True)
class RetrievedChunk:
    chunk: KnowledgeChunk
    score: float


class KnowledgeRetriever:
    """Semantic retrieval over the in-memory knowledge base.

    Uses OpenAI embeddings when an API key is configured; falls back to
    TF-IDF weighted cosine similarity otherwise.
    """

    def __init__(self, chunks: tuple[KnowledgeChunk, ...] = KNOWLEDGE_BASE):
        self._chunks = chunks
        self._use_openai = False
        self._openai_embeddings: list[list[float]] = []
        self._api_key: str = ""
        self._embedding_model: str = ""

        # Build document texts for both modes
        self._texts = [
            f"{chunk.section_reference} — {chunk.content}"
            for chunk in chunks
        ]

        # Try OpenAI embeddings first
        from app.core.config import settings
        if settings.openai_api_key and _OPENAI_AVAILABLE:
            try:
                self._api_key = settings.openai_api_key
                self._embedding_model = "text-embedding-3-small"
                self._openai_embeddings = _get_openai_embeddings(
                    self._texts, self._api_key, self._embedding_model
                )
                self._use_openai = True
                logger.info(
                    "RAG using OpenAI embeddings (%s, %d-dim)",
                    self._embedding_model,
                    len(self._openai_embeddings[0]) if self._openai_embeddings else 0,
                )
            except Exception as exc:
                logger.warning("OpenAI embeddings failed, falling back to TF-IDF: %s", exc)

        # TF-IDF fallback index (always built, serves as fallback)
        corpus_tokens = [_tokenize(text) for text in self._texts]
        self._idf = _compute_idf(corpus_tokens)
        self._tfidf_index = [
            (chunk, _tfidf_vector(_compute_tf(tokens), self._idf))
            for chunk, tokens in zip(chunks, corpus_tokens)
        ]

        if not self._use_openai:
            logger.info("RAG using TF-IDF retrieval (no OpenAI key configured)")

    def search(
        self, query: str, top_k: int = 4, min_score: float = 0.05
    ) -> list[RetrievedChunk]:
        if self._use_openai:
            return self._openai_search(query, top_k, min_score)
        return self._tfidf_search(query, top_k, min_score)

    # ── OpenAI embedding path ─────────────────────────────────────────

    def _openai_search(
        self, query: str, top_k: int, min_score: float
    ) -> list[RetrievedChunk]:
        try:
            query_embedding = _get_openai_embeddings(
                [query], self._api_key, self._embedding_model
            )[0]
        except Exception as exc:
            logger.warning("OpenAI query embedding failed, falling back to TF-IDF: %s", exc)
            return self._tfidf_search(query, top_k, min_score)

        scored = [
            RetrievedChunk(
                chunk=self._chunks[i],
                score=_cosine_similarity(query_embedding, emb),
            )
            for i, emb in enumerate(self._openai_embeddings)
        ]
        scored.sort(key=lambda item: item.score, reverse=True)
        return [item for item in scored[:top_k] if item.score >= min_score]

    # ── TF-IDF fallback ───────────────────────────────────────────────

    def _tfidf_search(
        self, query: str, top_k: int, min_score: float
    ) -> list[RetrievedChunk]:
        query_tokens = _tokenize(query)
        query_tf = _compute_tf(query_tokens)
        query_vec = _tfidf_vector(query_tf, self._idf)

        ranked = [
            RetrievedChunk(chunk=chunk, score=_sparse_cosine(query_vec, vec))
            for chunk, vec in self._tfidf_index
        ]
        ranked.sort(key=lambda item: item.score, reverse=True)
        return [item for item in ranked[:top_k] if item.score >= min_score]
