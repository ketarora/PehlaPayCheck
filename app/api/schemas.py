from pydantic import BaseModel, Field


class CalculateRequest(BaseModel):
    monthly_basic: float = Field(..., gt=0, le=10_000_000, examples=[45000])
    monthly_hra: float = Field(..., ge=0, le=10_000_000, examples=[18000])
    monthly_special_allowance: float = Field(..., ge=0, le=10_000_000, examples=[22000])
    city_type: str = Field(..., pattern="^(metro|non_metro)$")
    existing_80c_investment: float = Field(0, ge=0, le=1_500_000)
    existing_80d_investment: float = Field(0, ge=0, le=200_000)
    rent_paid_monthly: float = Field(0, ge=0, le=10_000_000)


class RegimeSummary(BaseModel):
    taxable_income: float
    tax_payable: float
    take_home_annual: float
    standard_deduction: float


class CalculateResponse(BaseModel):
    old_regime: RegimeSummary
    new_regime: RegimeSummary
    recommendation: str
    savings_amount: float
    hra_exemption_applied: float
    calculation_id: int
    financial_year: str


class ExplainRequest(BaseModel):
    calculation_id: int
    question: str = Field(..., min_length=3, max_length=500)


class ExplainResponse(BaseModel):
    answer: str
    cited_sections: list[str]


class HealthResponse(BaseModel):
    status: str
    financial_year: str
