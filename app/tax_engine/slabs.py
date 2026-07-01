"""FY 2025-26 tax constants and slab tables (Assessment Year 2026-27)."""

from dataclasses import dataclass

FINANCIAL_YEAR = "2025-26"

# Old regime — Section 16(ia), unchanged at ₹50,000 for FY 2025-26
STANDARD_DEDUCTION_OLD = 50_000.0
# New regime — Budget 2025
STANDARD_DEDUCTION_NEW = 75_000.0

SECTION_80C_CAP = 150_000.0
SECTION_80D_CAP_SELF_FAMILY = 25_000.0

# Section 87A — old regime
OLD_87A_REBATE_CAP = 12_500.0
OLD_87A_INCOME_LIMIT = 500_000.0

# Section 87A + marginal relief threshold — new regime, Budget 2025
NEW_87A_REBATE_CAP = 60_000.0
NEW_87A_INCOME_LIMIT = 1_200_000.0

HEALTH_EDUCATION_CESS_RATE = 0.04

# Backward-compatible aliases used by existing tests
STANDARD_DEDUCTION_SALARIED = STANDARD_DEDUCTION_OLD
SECTION_87A_REBATE_CAP = OLD_87A_REBATE_CAP
SECTION_87A_INCOME_LIMIT = OLD_87A_INCOME_LIMIT


@dataclass(frozen=True)
class TaxSlab:
    lower: float
    upper: float | None
    rate: float


OLD_REGIME_SLABS: tuple[TaxSlab, ...] = (
    TaxSlab(0, 250_000, 0.0),
    TaxSlab(250_000, 500_000, 0.05),
    TaxSlab(500_000, 1_000_000, 0.20),
    TaxSlab(1_000_000, None, 0.30),
)

NEW_REGIME_SLABS: tuple[TaxSlab, ...] = (
    TaxSlab(0, 400_000, 0.0),
    TaxSlab(400_000, 800_000, 0.05),
    TaxSlab(800_000, 1_200_000, 0.10),
    TaxSlab(1_200_000, 1_600_000, 0.15),
    TaxSlab(1_600_000, 2_000_000, 0.20),
    TaxSlab(2_000_000, 2_400_000, 0.25),
    TaxSlab(2_400_000, None, 0.30),
)


def compute_slab_tax(taxable_income: float, slabs: tuple[TaxSlab, ...]) -> float:
    if taxable_income <= 0:
        return 0.0

    tax = 0.0
    for slab in slabs:
        if taxable_income <= slab.lower:
            break
        ceiling = slab.upper if slab.upper is not None else taxable_income
        band = min(taxable_income, ceiling) - slab.lower
        if band > 0:
            tax += band * slab.rate
    return round(tax, 2)
