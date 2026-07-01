import logging
from typing import AsyncGenerator

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas import (
    CalculateRequest,
    CalculateResponse,
    ExplainRequest,
    ExplainResponse,
    RegimeSummary,
)
from app.core.config import settings
from app.core.database import get_session
from app.services.calculator import CalculatorService, ExplainService
from app.tax_engine.models import SalaryBreakdown

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1", tags=["tax"])


# ── Dependency injection factories ────────────────────────────────────

async def optional_session() -> AsyncGenerator[AsyncSession | None, None]:
    try:
        async for session in get_session():
            yield session
            return
    except Exception as exc:
        logger.warning("Database unavailable, using in-memory store: %s", exc)
        yield None


def get_calculator() -> CalculatorService:
    return CalculatorService()


def get_explainer() -> ExplainService:
    return ExplainService()


# ── Endpoints ─────────────────────────────────────────────────────────

@router.post("/calculate", response_model=CalculateResponse)
async def calculate_tax(
    body: CalculateRequest,
    session: AsyncSession | None = Depends(optional_session),
    calculator: CalculatorService = Depends(get_calculator),
) -> CalculateResponse:
    salary = SalaryBreakdown(
        monthly_basic=body.monthly_basic,
        monthly_hra=body.monthly_hra,
        monthly_special_allowance=body.monthly_special_allowance,
        city_type=body.city_type,
        rent_paid_monthly=body.rent_paid_monthly,
        existing_80c_investment=body.existing_80c_investment,
        existing_80d_investment=body.existing_80d_investment,
    )

    result = calculator.run(salary)
    calc_id = await calculator.persist(session, salary, result)

    return CalculateResponse(
        old_regime=RegimeSummary(
            taxable_income=result.old_regime.taxable_income,
            tax_payable=result.old_regime.tax_payable,
            take_home_annual=result.old_regime.take_home_annual,
            standard_deduction=result.old_regime.standard_deduction,
        ),
        new_regime=RegimeSummary(
            taxable_income=result.new_regime.taxable_income,
            tax_payable=result.new_regime.tax_payable,
            take_home_annual=result.new_regime.take_home_annual,
            standard_deduction=result.new_regime.standard_deduction,
        ),
        recommendation=result.recommended_regime.value,
        savings_amount=result.savings_amount,
        hra_exemption_applied=result.hra_exemption_applied,
        calculation_id=calc_id,
        financial_year=settings.financial_year,
    )


@router.post("/explain", response_model=ExplainResponse)
async def explain_tax(
    body: ExplainRequest,
    session: AsyncSession | None = Depends(optional_session),
    explainer: ExplainService = Depends(get_explainer),
) -> ExplainResponse:
    try:
        answer, citations = await explainer.answer(
            session, body.calculation_id, body.question
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return ExplainResponse(answer=answer, cited_sections=citations)
