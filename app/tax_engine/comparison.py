from app.tax_engine.exemptions import calculate_hra_exemption
from app.tax_engine.models import Regime, RegimeComparison, SalaryBreakdown
from app.tax_engine.new_regime import calculate_new_regime_tax
from app.tax_engine.old_regime import calculate_old_regime_tax


def compare_regimes(salary: SalaryBreakdown) -> RegimeComparison:
    hra_exemption = calculate_hra_exemption(
        basic=salary.annual_basic,
        hra_received=salary.annual_hra,
        rent_paid=salary.annual_rent,
        is_metro=salary.is_metro,
    )

    old = calculate_old_regime_tax(
        gross_annual_income=salary.annual_gross,
        deductions={
            "hra_exemption": hra_exemption,
            "section_80c": salary.existing_80c_investment,
            "section_80d": salary.existing_80d_investment,
        },
    )
    new = calculate_new_regime_tax(gross_annual_income=salary.annual_gross)

    if old.tax_payable <= new.tax_payable:
        recommended = Regime.OLD
        savings = round(new.tax_payable - old.tax_payable, 2)
    else:
        recommended = Regime.NEW
        savings = round(old.tax_payable - new.tax_payable, 2)

    return RegimeComparison(
        salary=salary,
        hra_exemption_applied=hra_exemption,
        old_regime=old,
        new_regime=new,
        recommended_regime=recommended,
        savings_amount=savings,
    )
