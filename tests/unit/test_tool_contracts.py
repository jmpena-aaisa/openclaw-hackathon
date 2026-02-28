from __future__ import annotations

from datetime import date

import pytest
import requests

from financial_skillset.models import APVRegimeInput
from financial_skillset.models import FundPerformanceInput
from financial_skillset.models import IndicatorsInput
from financial_skillset.models import TaxImpactInput
from financial_skillset.tools import FinancialSkillsetEngine


_REQUIRED_FIELDS = {
    "financial_skillset_version",
    "status",
    "error",
    "disclosures",
    "assumptions",
    "data_freshness",
    "confidence",
    "data_fallback_used",
}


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


def test_tools_include_required_contract_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(requests, "get", _mock_get)

    engine = FinancialSkillsetEngine(default_live_data=True)

    outputs = [
        engine.get_chilean_indicators(IndicatorsInput(use_live_data=True)).model_dump(),
        engine.tax_impact_calculator(TaxImpactInput(monthly_income_clp=2_000_000, annual_apv_contribution_clp=1_200_000)).model_dump(),
        engine.apv_regime_optimizer(APVRegimeInput(monthly_income_clp=2_000_000, monthly_apv_contribution_clp=100_000)).model_dump(),
        engine.get_fund_performance(
            FundPerformanceInput(
                fund_id=186,
                start_date=date(2026, 2, 24),
                end_date=date(2026, 2, 28),
                use_live_data=True,
            )
        ).model_dump(),
    ]

    for output in outputs:
        missing = _REQUIRED_FIELDS - output.keys()
        assert not missing, f"Missing contract fields: {missing}"
        assert isinstance(output["disclosures"]["disclaimers"], list)
        assert output["status"] == "ok"
        assert output["error"] is None
        assert output["data_fallback_used"] is False
