"""RAG retrieval tests — verify TF-IDF search returns relevant knowledge chunks."""

import pytest

from app.rag.knowledge import KNOWLEDGE_BASE
from app.rag.retrieval import KnowledgeRetriever, RetrievedChunk


@pytest.fixture(scope="module")
def retriever():
    return KnowledgeRetriever()


class TestTFIDFRetrieval:
    def test_hra_query_retrieves_section_10_13a(self, retriever):
        """HRA question should retrieve Section 10(13A) as a top result."""
        results = retriever.search("HRA exemption 40% or 50% metro city")
        assert len(results) >= 1
        sections = [r.chunk.section_reference for r in results]
        assert any("10(13A)" in s for s in sections), f"Expected Section 10(13A) in {sections}"

    def test_80c_query_retrieves_section_80c(self, retriever):
        """80C investment question should retrieve Section 80C chunk."""
        results = retriever.search("Section 80C investment deduction EPF PPF ELSS")
        assert len(results) >= 1
        sections = [r.chunk.section_reference for r in results]
        assert any("80C" in s for s in sections), f"Expected Section 80C in {sections}"

    def test_new_regime_slab_query(self, retriever):
        """New regime slab question should retrieve the slab chunk."""
        results = retriever.search("new regime tax slabs FY 2025-26")
        assert len(results) >= 1
        sections = [r.chunk.section_reference for r in results]
        assert any("New Regime" in s or "115BAC" in s for s in sections), (
            f"Expected New Regime slab or 115BAC in {sections}"
        )

    def test_standard_deduction_query(self, retriever):
        """Standard deduction question should retrieve Section 16(ia)."""
        results = retriever.search("standard deduction salaried employees")
        assert len(results) >= 1
        sections = [r.chunk.section_reference for r in results]
        assert any("16(ia)" in s or "Standard" in s.lower() for s in sections), (
            f"Expected standard deduction section in {sections}"
        )

    def test_section_87a_rebate_query(self, retriever):
        """87A rebate question should retrieve the rebate chunks."""
        results = retriever.search("Section 87A rebate taxable income")
        assert len(results) >= 1
        sections = [r.chunk.section_reference for r in results]
        assert any("87A" in s for s in sections), f"Expected Section 87A in {sections}"

    def test_top_k_limits_results(self, retriever):
        """top_k=2 should return at most 2 results."""
        results = retriever.search("tax calculation deduction", top_k=2)
        assert len(results) <= 2

    def test_high_min_score_filters_weak_matches(self, retriever):
        """Very high min_score should filter out most/all results."""
        results = retriever.search("HRA exemption", min_score=0.99)
        assert len(results) == 0

    def test_scores_are_ordered_descending(self, retriever):
        """Results should be sorted by score in descending order."""
        results = retriever.search("Section 87A rebate", top_k=5, min_score=0.0)
        scores = [r.score for r in results]
        assert scores == sorted(scores, reverse=True)

    def test_all_results_have_valid_chunks(self, retriever):
        """Every result should reference a chunk from the knowledge base."""
        results = retriever.search("old vs new regime comparison")
        for r in results:
            assert r.chunk in KNOWLEDGE_BASE
            assert len(r.chunk.content) > 0
            assert len(r.chunk.section_reference) > 0
