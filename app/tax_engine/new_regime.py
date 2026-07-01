from app.tax_engine.models import TaxResult
from app.tax_engine.slabs import (
    HEALTH_EDUCATION_CESS_RATE,
    NEW_87A_INCOME_LIMIT,
    NEW_87A_REBATE_CAP,
    NEW_REGIME_SLABS,
    STANDARD_DEDUCTION_NEW,
    compute_slab_tax,
)


def calculate_new_regime_tax(
    gross_annual_income: float,
    deductions: dict | None = None,
) -> TaxResult:
    """New regime: no HRA, 80C, or 80D. Standard deduction only."""
    _ = deductions  # reserved for future 80CCD(2) employer NPS

    after_standard = max(gross_annual_income - STANDARD_DEDUCTION_NEW, 0.0)
    taxable_income = round(after_standard, 2)

    slab_tax = compute_slab_tax(taxable_income, NEW_REGIME_SLABS)
    rebate = 0.0
    marginal_relief = 0.0

    if taxable_income <= NEW_87A_INCOME_LIMIT:
        rebate = round(min(slab_tax, NEW_87A_REBATE_CAP), 2)
        tax_before_cess = round(slab_tax - rebate, 2)
    else:
        excess = taxable_income - NEW_87A_INCOME_LIMIT
        if slab_tax > excess:
            marginal_relief = round(slab_tax - excess, 2)
            tax_before_cess = round(excess, 2)
        else:
            tax_before_cess = slab_tax

    cess = round(tax_before_cess * HEALTH_EDUCATION_CESS_RATE, 2)

    return TaxResult(
        gross_annual_income=round(gross_annual_income, 2),
        hra_exemption=0.0,
        standard_deduction=STANDARD_DEDUCTION_NEW,
        section_80c_applied=0.0,
        section_80d_applied=0.0,
        taxable_income=taxable_income,
        tax_before_cess=tax_before_cess,
        section_87a_rebate=rebate,
        marginal_relief=marginal_relief,
        cess=cess,
        tax_payable=round(tax_before_cess + cess, 2),
    )
