from __future__ import annotations

from datetime import date

import pytest
import requests

from financial_skillset.models import FundPerformanceInput
from financial_skillset.models import IndicatorsInput
from financial_skillset.tools import FinancialSkillsetEngine


class _DummyResponse:
    def raise_for_status(self) -> None:
        raise requests.RequestException("simulated outage")


def _raise_request_exception(*_args: object, **_kwargs: object) -> _DummyResponse:
    return _DummyResponse()


def test_external_api_outage_returns_structured_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(requests, "get", _raise_request_exception)

    engine = FinancialSkillsetEngine(default_live_data=True)
    indicators = engine.get_chilean_indicators(IndicatorsInput(use_live_data=True))
    fund = engine.get_fund_performance(
        FundPerformanceInput(
            fund_id=186,
            start_date=date(2026, 2, 24),
            end_date=date(2026, 2, 28),
            use_live_data=True,
        )
    )

    assert indicators.status == "error"
    assert fund.status == "error"
    assert indicators.data_fallback_used is False
    assert fund.data_fallback_used is False
    assert indicators.error is not None
    assert indicators.error.error_code == "UPSTREAM_UNAVAILABLE"
    assert fund.error is not None
    assert fund.error.error_code == "UPSTREAM_UNAVAILABLE"
