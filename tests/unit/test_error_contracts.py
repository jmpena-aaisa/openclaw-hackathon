from __future__ import annotations

import pytest
import requests

from financial_skillset.data_sources import mindicador as mindicador_source
from financial_skillset.models import IndicatorsInput
from financial_skillset.tools import FinancialSkillsetEngine


class _DummyResponse:
    def raise_for_status(self) -> None:
        raise requests.RequestException("simulated outage")


def _raise_request_exception(*_args: object, **_kwargs: object) -> _DummyResponse:
    return _DummyResponse()


def test_live_data_outage_returns_error_envelope(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(requests, "get", _raise_request_exception)
    monkeypatch.setattr(mindicador_source._cache, "get", lambda _key: None)
    engine = FinancialSkillsetEngine(default_live_data=True)

    output = engine.get_chilean_indicators(IndicatorsInput(use_live_data=True))

    assert output.status == "error"
    assert output.error is not None
    assert output.error.error_code == "UPSTREAM_UNAVAILABLE"
    assert output.error.retryable is True
    assert output.data_fallback_used is False
    assert output.data_freshness["data_mode"] == "live-only"
