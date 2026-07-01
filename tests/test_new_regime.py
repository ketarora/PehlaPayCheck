import pytest

from app.tax_engine.comparison import compare_regimes
from app.tax_engine.models import Regime, SalaryBreakdown
from app.tax_engine.new_regime import calculate_new_regime_tax
from app.tax_engine.slabs import compute_slab_tax, NEW_REGIME_SLABS


class TestNewRegimeSlabs:
    def test_twelve_lakh_taxable_full_rebate(self):
        # ₹12,00,000 taxable → slab tax ₹60,000, fully rebated
        assert compute_slab_tax(1_200_000, NEW_REGIME_SLABS) == 60_000

    def test_twelve_lakh_seventy_five_taxable_zero_tax(self):
        result = calculate_new_regime_tax(1_275_000)
        assert result.taxable_income == 1_200_000
        assert result.tax_payable == 0

    def test_marginal_relief_above_twelve_lakh(self):
        # ₹12,05,000 taxable → slab ₹60,750, capped to ₹5,000 excess
        result = calculate_new_regime_tax(1_280_000)  # gross − 75k std = 12,05,000
        assert result.taxable_income == 1_205_000
        assert result.tax_before_cess == 5_000
        assert result.tax_payable == 5_200


class TestRegimeComparison:
    def test_prd_style_salary_new_regime_wins(self):
        salary = SalaryBreakdown(
            monthly_basic=45_000,
            monthly_hra=18_000,
            monthly_special_allowance=22_000,
            city_type="metro",
            rent_paid_monthly=15_000,
            existing_80c_investment=50_000,
            existing_80d_investment=0,
        )
        result = compare_regimes(salary)

        assert result.hra_exemption_applied == 126_000
        assert result.new_regime.tax_payable < result.old_regime.tax_payable
        assert result.recommended_regime == Regime.NEW
        assert result.savings_amount == round(
            result.old_regime.tax_payable - result.new_regime.tax_payable, 2
        )

    def test_edge_case_old_regime_wins(self):
        salary = SalaryBreakdown(
            monthly_basic=80_000,
            monthly_hra=40_000,
            monthly_special_allowance=0,
            city_type="metro",
            rent_paid_monthly=40_000,
            existing_80c_investment=150_000,
            existing_80d_investment=25_000,
        )
        result = compare_regimes(salary)
        assert result.recommended_regime == Regime.OLD
        assert result.savings_amount > 0
