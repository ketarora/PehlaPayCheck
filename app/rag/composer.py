from app.core.config import settings
from app.rag.retrieval import KnowledgeRetriever, RetrievedChunk
from app.tax_engine.models import RegimeComparison


SYSTEM_PROMPT = """You are PehlaPaycheck, a tax clarity assistant for first-time salaried employees in India.

STRICT RULES:
1. NEVER compute or invent tax numbers. All figures come from the calculation context provided.
2. Answer ONLY using the retrieved legal context. If context is insufficient, say so explicitly.
3. Every factual claim must cite the section reference from the context.
4. Use plain language. Explain the "why", not just the rule.
5. Do not recommend investment products or predict future law changes."""


class ExplanationComposer:
    def __init__(self, retriever: KnowledgeRetriever | None = None):
        self._retriever = retriever or KnowledgeRetriever()

    async def explain(
        self,
        question: str,
        comparison: RegimeComparison | None = None,
    ) -> tuple[str, list[str]]:
        chunks = self._retriever.search(
            question, top_k=settings.rag_top_k, min_score=settings.rag_min_score
        )

        if not chunks:
            return (
                "I couldn't find a relevant rule in the knowledge base for that question. "
                "Try rephrasing, or ask about HRA, Section 80C, 80D, standard deduction, "
                "or old vs new regime slabs.",
                [],
            )

        if settings.openai_api_key:
            return await self._compose_with_llm(question, chunks, comparison)
        return self._compose_deterministic(question, chunks, comparison)

    async def _compose_with_llm(
        self,
        question: str,
        chunks: list[RetrievedChunk],
        comparison: RegimeComparison | None,
    ) -> tuple[str, list[str]]:
        from openai import AsyncOpenAI

        context = "\n\n".join(
            f"[{c.chunk.section_reference}] ({c.chunk.source_document})\n{c.chunk.content}"
            for c in chunks
        )
        calc_context = self._format_calculation_context(comparison)

        client = AsyncOpenAI(api_key=settings.openai_api_key)
        response = await client.chat.completions.create(
            model=settings.openai_model,
            temperature=0.2,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Retrieved context:\n{context}\n\n"
                        f"Calculation context (use these numbers only, do not recalculate):\n"
                        f"{calc_context}\n\n"
                        f"User question: {question}"
                    ),
                },
            ],
        )
        answer = response.choices[0].message.content or ""
        citations = list(dict.fromkeys(c.chunk.section_reference for c in chunks))
        return answer.strip(), citations

    def _compose_deterministic(
        self,
        question: str,
        chunks: list[RetrievedChunk],
        comparison: RegimeComparison | None,
    ) -> tuple[str, list[str]]:
        citations = [c.chunk.section_reference for c in chunks]
        primary = chunks[0].chunk

        parts = [primary.content]

        if comparison and self._question_needs_numbers(question):
            parts.append(self._format_calculation_context(comparison))

        parts.append(
            f"Sources: {', '.join(dict.fromkeys(citations))}."
        )
        return " ".join(parts), list(dict.fromkeys(citations))

    @staticmethod
    def _question_needs_numbers(question: str) -> bool:
        triggers = ("my", "why is", "how much", "exemption", "tax", "save", "₹", "amount")
        lowered = question.lower()
        return any(t in lowered for t in triggers)

    @staticmethod
    def _format_calculation_context(comparison: RegimeComparison | None) -> str:
        if not comparison:
            return "No calculation on file."

        old = comparison.old_regime
        new = comparison.new_regime
        return (
            f"Gross annual salary: ₹{comparison.salary.annual_gross:,.0f}. "
            f"HRA exemption applied (old regime): ₹{comparison.hra_exemption_applied:,.0f}. "
            f"Old regime — taxable: ₹{old.taxable_income:,.0f}, tax: ₹{old.tax_payable:,.0f}, "
            f"take-home: ₹{old.take_home_annual:,.0f}. "
            f"New regime — taxable: ₹{new.taxable_income:,.0f}, tax: ₹{new.tax_payable:,.0f}, "
            f"take-home: ₹{new.take_home_annual:,.0f}. "
            f"Recommended: {comparison.recommended_regime.value}, "
            f"savings: ₹{comparison.savings_amount:,.0f}."
        )
