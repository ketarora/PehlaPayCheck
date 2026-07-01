"""Evaluation scenarios — hand-verified expected outcomes for FY 2025-26."""

from dataclasses import dataclass

from app.tax_engine.comparison import compare_regimes
from app.tax_engine.exemptions import calculate_hra_exemption
from app.tax_engine.models import Regime, SalaryBreakdown
from app.tax_engine.new_regime import calculate_new_regime_tax


@dataclass(frozen=True)
class EvalScenario:
    name: str
    salary: SalaryBreakdown
    expected_hra: float | None = None
    expected_new_tax: float | None = None
    expected_winner: Regime | None = None


SCENARIOS: tuple[EvalScenario, ...] = (
    EvalScenario(
        name="entry_level_metro_renter",
        salary=SalaryBreakdown(25_000, 10_000, 8_000, "metro", 12_000, 0, 0),
        expected_hra=114_000,
        expected_winner=Regime.OLD,  # tie at ₹0 tax; old preferred when equal
    ),
    EvalScenario(
        name="prd_reference_salary",
        salary=SalaryBreakdown(45_000, 18_000, 22_000, "metro", 15_000, 50_000, 0),
        expected_hra=126_000,
        expected_winner=Regime.NEW,
    ),
    EvalScenario(
        name="non_metro_no_rent",
        salary=SalaryBreakdown(40_000, 16_000, 14_000, "non_metro", 0, 80_000, 0),
        expected_hra=0,
    ),
    EvalScenario(
        name="new_regime_87a_zero_tax",
        salary=SalaryBreakdown(35_000, 14_000, 11_000, "non_metro", 0, 0, 0),
        expected_new_tax=0,
    ),
    EvalScenario(
        name="old_regime_edge_case_max_80c",
        salary=SalaryBreakdown(80_000, 40_000, 0, "metro", 40_000, 150_000, 25_000),
        expected_winner=Regime.OLD,
    ),
)


class TestEvaluationSet:
    def test_hra_scenarios(self):
        for scenario in SCENARIOS:
            if scenario.expected_hra is None:
                continue
            actual = calculate_hra_exemption(
                basic=scenario.salary.annual_basic,
                hra_received=scenario.salary.annual_hra,
                rent_paid=scenario.salary.annual_rent,
                is_metro=scenario.salary.is_metro,
            )
            assert actual == scenario.expected_hra, scenario.name

    def test_regime_recommendations(self):
        for scenario in SCENARIOS:
            if scenario.expected_winner is None:
                continue
            result = compare_regimes(scenario.salary)
            assert result.recommended_regime == scenario.expected_winner, scenario.name

    def test_recommendation_matches_lower_tax(self):
        for scenario in SCENARIOS:
            result = compare_regimes(scenario.salary)
            if result.old_regime.tax_payable <= result.new_regime.tax_payable:
                assert result.recommended_regime == Regime.OLD
            else:
                assert result.recommended_regime == Regime.NEW
            assert result.savings_amount == round(
                abs(result.old_regime.tax_payable - result.new_regime.tax_payable), 2
            )

    def test_new_regime_zero_tax_scenario(self):
        scenario = next(s for s in SCENARIOS if s.name == "new_regime_87a_zero_tax")
        result = calculate_new_regime_tax(scenario.salary.annual_gross)
        assert result.tax_payable == 0

    def test_all_scenarios_produce_positive_take_home(self):
        for scenario in SCENARIOS:
            result = compare_regimes(scenario.salary)
            assert result.old_regime.take_home_annual > 0
            assert result.new_regime.take_home_annual > 0
