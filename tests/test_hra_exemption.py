"""
HRA exemption tests — Section 10(13A) / Rule 2A.

Expected values are hand-computed from the three-way minimum rule, not derived
from the implementation under test.
"""

import pytest

from app.tax_engine.exemptions import calculate_hra_exemption


class TestHraExemption:
    def test_metro_rent_minus_ten_percent_is_limiting(self):
        # Basic ₹45,000/mo → ₹5,40,000/yr; HRA ₹18,000/mo → ₹2,16,000/yr
        # Rent ₹15,000/mo → ₹1,80,000/yr
        # (1) Actual HRA     = 2,16,000
        # (2) Rent − 10% basic = 1,80,000 − 54,000 = 1,26,000  ← minimum
        # (3) 50% of basic   = 2,70,000
        assert calculate_hra_exemption(
            basic=540_000,
            hra_received=216_000,
            rent_paid=180_000,
            is_metro=True,
        ) == 126_000

    def test_non_metro_actual_hra_and_rent_minus_ten_percent_tie(self):
        # Basic ₹40,000/mo → ₹4,80,000/yr; HRA ₹6,000/mo → ₹72,000/yr
        # Rent ₹10,000/mo → ₹1,20,000/yr
        # (1) Actual HRA     = 72,000
        # (2) Rent − 10% basic = 1,20,000 − 48,000 = 72,000  ← minimum
        # (3) 40% of basic   = 1,92,000
        assert calculate_hra_exemption(
            basic=480_000,
            hra_received=72_000,
            rent_paid=120_000,
            is_metro=False,
        ) == 72_000

    def test_metro_fifty_percent_of_basic_is_limiting(self):
        # Basic ₹50,000/mo → ₹5,00,000/yr; HRA ₹25,000/mo → ₹3,00,000/yr
        # Rent ₹40,000/mo → ₹4,80,000/yr
        # (1) Actual HRA     = 3,00,000
        # (2) Rent − 10% basic = 4,80,000 − 50,000 = 4,30,000
        # (3) 50% of basic   = 2,50,000  ← minimum
        assert calculate_hra_exemption(
            basic=500_000,
            hra_received=300_000,
            rent_paid=480_000,
            is_metro=True,
        ) == 250_000

    def test_zero_rent_yields_zero_exemption(self):
        assert calculate_hra_exemption(
            basic=600_000,
            hra_received=240_000,
            rent_paid=0,
            is_metro=True,
        ) == 0

    def test_zero_hra_yields_zero_exemption(self):
        assert calculate_hra_exemption(
            basic=600_000,
            hra_received=0,
            rent_paid=120_000,
            is_metro=False,
        ) == 0

    def test_rent_below_ten_percent_basic_clamps_to_zero_before_min(self):
        # Rent ₹30,000/yr; 10% of basic ₹5,00,000 = ₹50,000 → (2) = 0
        # (1) HRA = 1,20,000; (3) 40% basic = 2,00,000 → min = 0
        assert calculate_hra_exemption(
            basic=500_000,
            hra_received=120_000,
            rent_paid=30_000,
            is_metro=False,
        ) == 0
