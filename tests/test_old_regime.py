"""
Old Regime tax tests — FY 2025-26.

Expected tax figures are hand-computed slab-by-slab (plus 4% cess and Section
87A rebate where applicable). Cross-check reference: Times of India worked
example for FY 2025-26 old regime (published slab walkthrough).
"""

import pytest

from app.tax_engine.old_regime import calculate_old_regime_tax
from app.tax_engine.slabs import compute_slab_tax, OLD_REGIME_SLABS


class TestSlabTax:
    def test_zero_taxable_income(self):
        assert compute_slab_tax(0, OLD_REGIME_SLABS) == 0

    def test_basic_exemption_slab_only(self):
        # Taxable ₹2,50,000 — entirely within nil slab
        assert compute_slab_tax(250_000, OLD_REGIME_SLABS) == 0

    def test_five_percent_slab_only(self):
        # Taxable ₹4,00,000 → 5% on ₹1,50,000 = ₹7,500
        assert compute_slab_tax(400_000, OLD_REGIME_SLABS) == 7_500

    def test_toi_published_taxable_income_slab_tax(self):
        # Times of India FY 2025-26 example: taxable ₹17,65,000
        # ₹12,500 (5% slab) + ₹1,00,000 (20% slab) + ₹2,29,500 (30% on ₹7,65,000)
        assert compute_slab_tax(1_765_000, OLD_REGIME_SLABS) == 342_000


class TestOldRegimeTax:
    def test_toi_published_full_example_with_cess(self):
        # Reconstruct TOI example using only Week-1 deductions (80C + 80D):
        # Gross ₹19,90,000 − std ₹50,000 − 80C ₹1,50,000 − 80D ₹25,000 = ₹17,65,000
        # Slab tax ₹3,42,000 + cess 4% ₹13,680 = ₹3,55,680
        result = calculate_old_regime_tax(
            gross_annual_income=1_990_000,
            deductions={"section_80c": 150_000, "section_80d": 25_000},
        )
        assert result.taxable_income == 1_765_000
        assert result.tax_before_cess == 342_000
        assert result.cess == 13_680
        assert result.tax_payable == 355_680

    def test_section_87a_full_rebate_at_five_lakh_taxable(self):
        # Gross ₹5,50,000 − std ₹50,000 = taxable ₹5,00,000
        # Slab tax ₹12,500; 87A rebate ₹12,500 → net tax ₹0
        result = calculate_old_regime_tax(
            gross_annual_income=550_000,
            deductions={},
        )
        assert result.taxable_income == 500_000
        assert result.section_87a_rebate == 12_500
        assert result.tax_payable == 0

    def test_section_87a_not_applied_above_five_lakh_taxable(self):
        # Gross ₹5,50,001 − std ₹50,000 = taxable ₹5,00,001
        # Slab tax ₹12,500 (5% slab) + ₹0.20 (20% on ₹1 above ₹5L) = ₹12,500.20
        # No rebate; cess ₹500.01 → ₹13,000.21
        result = calculate_old_regime_tax(
            gross_annual_income=550_001,
            deductions={},
        )
        assert result.taxable_income == 500_001
        assert result.section_87a_rebate == 0
        assert result.tax_before_cess == 12_500.20
        assert result.cess == 500.01
        assert result.tax_payable == 13_000.21

    def test_mid_income_with_partial_87a_rebate(self):
        # Gross ₹8,06,000 − std ₹50,000 = ₹7,56,000 taxable
        # Slab tax: ₹12,500 + ₹51,200 = ₹63,700
        # 87A: income > ₹5L → no rebate
        # Cess 4% = ₹2,548 → total ₹66,248
        result = calculate_old_regime_tax(
            gross_annual_income=806_000,
            deductions={},
        )
        assert result.taxable_income == 756_000
        assert result.tax_before_cess == 63_700
        assert result.section_87a_rebate == 0
        assert result.cess == 2_548
        assert result.tax_payable == 66_248

    def test_low_income_fully_rebated(self):
        # Gross ₹3,06,000 − std ₹50,000 = ₹2,56,000 taxable
        # Slab tax 5% on ₹6,000 = ₹300; 87A rebate ₹300
        result = calculate_old_regime_tax(
            gross_annual_income=306_000,
            deductions={},
        )
        assert result.taxable_income == 256_000
        assert result.tax_before_cess == 0
        assert result.section_87a_rebate == 300
        assert result.tax_payable == 0

    def test_section_80c_capped_at_one_point_five_lakh(self):
        # Gross ₹8,00,000 − std ₹50,000 − 80C (claimed ₹2,00,000, capped ₹1,50,000)
        # Taxable ₹6,00,000 → slab tax ₹32,500 + cess ₹1,300 = ₹33,800
        result = calculate_old_regime_tax(
            gross_annual_income=800_000,
            deductions={"section_80c": 200_000},
        )
        assert result.section_80c_applied == 150_000
        assert result.taxable_income == 600_000
        assert result.tax_before_cess == 32_500
        assert result.cess == 1_300
        assert result.tax_payable == 33_800

    def test_section_80d_capped_at_twenty_five_thousand(self):
        # Gross ₹6,00,000 − std ₹50,000 − 80D (claimed ₹40,000, capped ₹25,000)
        # Taxable ₹5,25,000 → slab tax ₹17,500; no 87A (income > ₹5L)
        #   ₹12,500 (5% slab) + ₹5,000 (20% on ₹25,000 above ₹5L)
        # Cess ₹700 → total ₹18,200
        result = calculate_old_regime_tax(
            gross_annual_income=600_000,
            deductions={"section_80d": 40_000},
        )
        assert result.section_80d_applied == 25_000
        assert result.taxable_income == 525_000
        assert result.tax_before_cess == 17_500
        assert result.tax_payable == 18_200

    def test_end_to_end_with_hra_exemption(self):
        # Monthly: basic ₹25,000, HRA ₹10,000, rent ₹12,000 (metro)
        # HRA exempt: min(120k, 114k, 150k) = ₹1,14,000
        # Gross ₹4,20,000 − HRA ₹1,14,000 − std ₹50,000 = ₹2,56,000 taxable
        # Slab tax ₹300; 87A rebate ₹300 → ₹0
        result = calculate_old_regime_tax(
            gross_annual_income=420_000,
            deductions={"hra_exemption": 114_000},
        )
        assert result.hra_exemption == 114_000
        assert result.taxable_income == 256_000
        assert result.tax_payable == 0

    def test_high_income_all_deductions_applied(self):
        # Gross ₹15,00,000 − std ₹50,000 − 80C ₹1,50,000 − 80D ₹25,000
        # Taxable ₹12,75,000
        # Slab: ₹12,500 + ₹1,00,000 + ₹82,500 = ₹1,95,000
        # Cess ₹7,800 → ₹2,02,800
        result = calculate_old_regime_tax(
            gross_annual_income=1_500_000,
            deductions={"section_80c": 150_000, "section_80d": 25_000},
        )
        assert result.taxable_income == 1_275_000
        assert result.tax_before_cess == 195_000
        assert result.cess == 7_800
        assert result.tax_payable == 202_800
