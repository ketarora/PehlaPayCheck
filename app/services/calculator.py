import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Calculation, ExplanationQuery
from app.rag.composer import ExplanationComposer
from app.services.store import StoredCalculation, calculation_store
from app.tax_engine.comparison import compare_regimes
from app.tax_engine.models import RegimeComparison, SalaryBreakdown

logger = logging.getLogger(__name__)


class CalculatorService:
    @staticmethod
    def run(salary: SalaryBreakdown) -> RegimeComparison:
        return compare_regimes(salary)

    @staticmethod
    async def persist(
        session: AsyncSession | None,
        salary: SalaryBreakdown,
        result: RegimeComparison,
    ) -> int:
        if session is not None:
            try:
                record = Calculation(
                    input_ctc={
                        "monthly_basic": salary.monthly_basic,
                        "monthly_hra": salary.monthly_hra,
                        "monthly_special_allowance": salary.monthly_special_allowance,
                        "city_type": salary.city_type,
                        "rent_paid_monthly": salary.rent_paid_monthly,
                        "existing_80c_investment": salary.existing_80c_investment,
                        "existing_80d_investment": salary.existing_80d_investment,
                    },
                    old_regime_tax=result.old_regime.tax_payable,
                    new_regime_tax=result.new_regime.tax_payable,
                    recommended_regime=result.recommended_regime.value,
                )
                session.add(record)
                await session.commit()
                await session.refresh(record)
                return record.id
            except Exception as exc:
                logger.warning("DB persist failed, falling back to in-memory store: %s", exc)
                await session.rollback()

        return calculation_store.save(salary, result)


class ExplainService:
    def __init__(self, composer: ExplanationComposer | None = None):
        self._composer = composer or ExplanationComposer()

    async def answer(
        self,
        session: AsyncSession | None,
        calculation_id: int,
        question: str,
    ) -> tuple[str, list[str]]:
        comparison = await self._load_comparison(session, calculation_id)
        if comparison is None:
            raise LookupError(f"Calculation {calculation_id} not found")

        answer, citations = await self._composer.explain(question, comparison)

        if session is not None:
            try:
                query = ExplanationQuery(
                    calculation_id=calculation_id,
                    question=question,
                    answer=answer,
                    cited_sections=citations,
                )
                session.add(query)
                await session.commit()
            except Exception as exc:
                logger.warning("Failed to persist explanation query: %s", exc)
                await session.rollback()

        return answer, citations

    async def _load_comparison(
        self,
        session: AsyncSession | None,
        calculation_id: int,
    ) -> RegimeComparison | None:
        if session is not None:
            try:
                record = await session.get(Calculation, calculation_id)
                if record:
                    return self._from_db(record)
            except Exception as exc:
                logger.warning("DB lookup failed for calculation %d: %s", calculation_id, exc)

        stored = calculation_store.get(calculation_id)
        return stored.result if stored else None

    @staticmethod
    def _from_db(record: Calculation) -> RegimeComparison:
        payload = record.input_ctc
        salary = SalaryBreakdown(
            monthly_basic=payload["monthly_basic"],
            monthly_hra=payload["monthly_hra"],
            monthly_special_allowance=payload["monthly_special_allowance"],
            city_type=payload["city_type"],
            rent_paid_monthly=payload["rent_paid_monthly"],
            existing_80c_investment=payload.get("existing_80c_investment", 0),
            existing_80d_investment=payload.get("existing_80d_investment", 0),
        )
        return compare_regimes(salary)
