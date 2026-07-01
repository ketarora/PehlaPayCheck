from dataclasses import dataclass
from enum import Enum


class Regime(str, Enum):
    OLD = "old_regime"
    NEW = "new_regime"


@dataclass(frozen=True)
class TaxResult:
    gross_annual_income: float
    hra_exemption: float
    standard_deduction: float
    section_80c_applied: float
    section_80d_applied: float
    taxable_income: float
    tax_before_cess: float
    section_87a_rebate: float
    marginal_relief: float
    cess: float
    tax_payable: float

    @property
    def take_home_annual(self) -> float:
        return round(self.gross_annual_income - self.tax_payable, 2)


@dataclass(frozen=True)
class SalaryBreakdown:
    monthly_basic: float
    monthly_hra: float
    monthly_special_allowance: float
    city_type: str
    rent_paid_monthly: float
    existing_80c_investment: float
    existing_80d_investment: float

    @property
    def annual_basic(self) -> float:
        return self.monthly_basic * 12

    @property
    def annual_hra(self) -> float:
        return self.monthly_hra * 12

    @property
    def annual_gross(self) -> float:
        return (
            self.monthly_basic + self.monthly_hra + self.monthly_special_allowance
        ) * 12

    @property
    def annual_rent(self) -> float:
        return self.rent_paid_monthly * 12

    @property
    def is_metro(self) -> bool:
        return self.city_type.lower() == "metro"


@dataclass(frozen=True)
class RegimeComparison:
    salary: SalaryBreakdown
    hra_exemption_applied: float
    old_regime: TaxResult
    new_regime: TaxResult
    recommended_regime: Regime
    savings_amount: float
