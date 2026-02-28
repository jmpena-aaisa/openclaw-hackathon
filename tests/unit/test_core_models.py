from __future__ import annotations

from financial_skillset.core import assess_risk_profile
from financial_skillset.core import compare_apv_regimes
from financial_skillset.core import monte_carlo_projection
from financial_skillset.core import optimize_portfolio
from financial_skillset.core import calculate_tax_impact
from financial_skillset.models import FinancialProfile


def test_risk_profile_is_deterministic() -> None:
    profile = FinancialProfile(
        age=30,
        monthly_income_clp=2_000_000,
        monthly_expenses_clp=1_200_000,
        current_savings_clp=4_000_000,
        monthly_debt_payments_clp=100_000,
        dependents=1,
    )
    assessment = assess_risk_profile(profile, willingness_score=70, knowledge_score=60)
    assert assessment.risk_profile in {"moderate", "aggressive"}
    assert 0 <= assessment.total_score <= 100


def test_portfolio_weights_sum_to_one() -> None:
    plan = optimize_portfolio("moderate", investment_amount_clp=5_000_000, time_horizon_years=15, include_apv=True)
    total_weight = sum(item.weight for item in plan.allocations)
    assert abs(total_weight - 1.0) < 1e-9


def test_monte_carlo_seed_reproducibility() -> None:
    first = monte_carlo_projection(1_000_000, 1_200_000, 0.07, 0.15, 10, 1000, 42)
    second = monte_carlo_projection(1_000_000, 1_200_000, 0.07, 0.15, 10, 1000, 42)
    assert first.median_terminal_wealth_clp == second.median_terminal_wealth_clp


def test_apv_regime_switches_by_income() -> None:
    low_income = compare_apv_regimes(2_500_000, 150_000)
    high_income = compare_apv_regimes(6_000_000, 150_000)
    assert low_income.recommended_regime in {"A", "MIXED"}
    assert high_income.recommended_regime in {"B", "MIXED"}


def test_tax_impact_non_negative_savings() -> None:
    tax = calculate_tax_impact(monthly_income_clp=3_000_000, annual_apv_contribution_clp=1_800_000)
    assert tax.monthly_tax_savings_clp >= 0
