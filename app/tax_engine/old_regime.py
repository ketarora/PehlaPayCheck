from app.tax_engine.models import TaxResult
from app.tax_engine.slabs import (
    HEALTH_EDUCATION_CESS_RATE,
    OLD_87A_INCOME_LIMIT,
    OLD_87A_REBATE_CAP,
    OLD_REGIME_SLABS,
    SECTION_80C_CAP,
    SECTION_80D_CAP_SELF_FAMILY,
    STANDARD_DEDUCTION_OLD,
    compute_slab_tax,
)


def _cap(amount: float, limit: float) -> float:
    return round(min(max(amount, 0.0), limit), 2)


def calculate_old_regime_tax(
    gross_annual_income: float,
    deductions: dict | None = None,
) -> TaxResult:
    deductions = deductions or {}

    hra_exemption = round(max(deductions.get("hra_exemption", 0.0), 0.0), 2)
    section_80c = _cap(deductions.get("section_80c", 0.0), SECTION_80C_CAP)
    section_80d = _cap(deductions.get("section_80d", 0.0), SECTION_80D_CAP_SELF_FAMILY)

    after_exemptions = max(gross_annual_income - hra_exemption, 0.0)
    after_standard = max(after_exemptions - STANDARD_DEDUCTION_OLD, 0.0)
    taxable_income = round(max(after_standard - section_80c - section_80d, 0.0), 2)

    slab_tax = compute_slab_tax(taxable_income, OLD_REGIME_SLABS)
    rebate = (
        round(min(slab_tax, OLD_87A_REBATE_CAP), 2)
        if taxable_income <= OLD_87A_INCOME_LIMIT
        else 0.0
    )
    tax_before_cess = round(slab_tax - rebate, 2)
    cess = round(tax_before_cess * HEALTH_EDUCATION_CESS_RATE, 2)

    return TaxResult(
        gross_annual_income=round(gross_annual_income, 2),
        hra_exemption=hra_exemption,
        standard_deduction=STANDARD_DEDUCTION_OLD,
        section_80c_applied=section_80c,
        section_80d_applied=section_80d,
        taxable_income=taxable_income,
        tax_before_cess=tax_before_cess,
        section_87a_rebate=rebate,
        marginal_relief=0.0,
        cess=cess,
        tax_payable=round(tax_before_cess + cess, 2),
    )
