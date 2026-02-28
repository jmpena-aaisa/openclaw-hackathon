from __future__ import annotations

from datetime import date

import pytest
import requests

from financial_skillset.models import ActionPlanInput
from financial_skillset.models import APVRegimeInput
from financial_skillset.models import FinancialProfile
from financial_skillset.models import FundPerformanceInput
from financial_skillset.models import Goal
from financial_skillset.models import IndicatorsInput
from financial_skillset.models import MonteCarloInput
from financial_skillset.models import OptimizePortfolioInput
from financial_skillset.models import RiskProfilerInput
from financial_skillset.models import TaxImpactInput
from financial_skillset.tools import FinancialSkillsetEngine


class _DummyResponse:
    def __init__(self, payload: dict[str, object]) -> None:
        self._payload = payload

    def raise_for_status(self) -> None:
        return

    def json(self) -> dict[str, object]:
        return self._payload


def _mock_get(url: str, *args: object, **kwargs: object) -> _DummyResponse:
    del args, kwargs
    if "mindicador.cl" in url:
        return _DummyResponse(
            {
                "fecha": "2026-02-28T00:00:00.000Z",
                "uf": {"valor": 39000},
                "dolar": {"valor": 970},
                "ipc": {"valor": 0.4},
                "utm": {"valor": 69000},
                "tpm": {"valor": 5.0},
            }
        )
    if "fintual.cl" in url:
        return _DummyResponse(
            {
                "data": [
                    {"attributes": {"date": "2026-02-24", "price": 10000}},
                    {"attributes": {"date": "2026-02-28", "price": 10200}},
                ]
            }
        )
    raise requests.RequestException("unexpected URL")


def test_full_financial_flow_with_live_data(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(requests, "get", _mock_get)
    engine = FinancialSkillsetEngine(default_live_data=True)
    profile = FinancialProfile(
        age=28,
        monthly_income_clp=2_000_000,
        monthly_expenses_clp=1_200_000,
        current_savings_clp=3_000_000,
        monthly_debt_payments_clp=200_000,
        dependents=0,
    )

    risk = engine.risk_profiler(RiskProfilerInput(profile=profile, willingness_score=65, knowledge_score=55))
    risk_label = risk.result["risk_profile"]

    allocation = engine.optimize_portfolio(
        OptimizePortfolioInput(
            risk_profile=risk_label,
            investment_amount_clp=5_000_000,
            time_horizon_years=20,
            include_apv=True,
        )
    )
    projection = engine.monte_carlo_projection(
        MonteCarloInput(
            initial_savings_clp=profile.current_savings_clp,
            annual_contribution_clp=3_600_000,
            mean_annual_return=allocation.result["expected_annual_return"],
            annual_volatility=allocation.result["expected_annual_volatility"],
            years=20,
            simulations=1000,
            seed=11,
        )
    )
    apv = engine.apv_regime_optimizer(
        APVRegimeInput(monthly_income_clp=profile.monthly_income_clp, monthly_apv_contribution_clp=150_000)
    )
    tax = engine.tax_impact_calculator(
        TaxImpactInput(monthly_income_clp=profile.monthly_income_clp, annual_apv_contribution_clp=1_800_000)
    )
    indicators = engine.get_chilean_indicators(IndicatorsInput(use_live_data=True))
    fund = engine.get_fund_performance(
        FundPerformanceInput(
            fund_id=186,
            start_date=date(2026, 2, 24),
            end_date=date(2026, 2, 28),
            use_live_data=True,
        )
    )
    action = engine.action_plan_generator(
        ActionPlanInput(
            profile=profile,
            goals=[Goal(name="retirement", target_amount_clp=250_000_000, target_years=30, priority=5)],
            risk_profile=risk_label,
        )
    )

    assert projection.result["median_terminal_wealth_clp"] > profile.current_savings_clp
    assert apv.result["recommended_regime"] in {"A", "B", "MIXED"}
    assert tax.result["monthly_tax_savings_clp"] >= 0
    assert indicators.status == "ok"
    assert fund.status == "ok"
    assert indicators.data_fallback_used is False
    assert fund.data_fallback_used is False
    assert len(action.result["packet"]["recommendations"]) > 0
