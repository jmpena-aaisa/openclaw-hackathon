from __future__ import annotations

from datetime import date
from typing import Any

import requests

from financial_skillset.data_sources.cache import TTLCache
from financial_skillset.data_sources.errors import ExternalDataError

_BASE_URL = "https://fintual.cl/api"
_cache: TTLCache[dict[str, Any]] = TTLCache(ttl_seconds=600)


def get_fund_days(
    fund_id: int,
    start_date: date,
    end_date: date,
    use_live_data: bool = True,
) -> tuple[list[dict[str, float | str]], str]:
    if not use_live_data:
        raise ExternalDataError(
            upstream="fintual",
            message="Live-only mode enabled: set use_live_data=true.",
            retryable=False,
        )

    key = f"fintual-{fund_id}-{start_date.isoformat()}-{end_date.isoformat()}"
    cached = _cache.get(key)
    if cached is not None:
        return _normalize_days(cached), "cached"

    try:
        response = requests.get(
            f"{_BASE_URL}/real_assets/{fund_id}/days",
            params={"from_date": start_date.isoformat(), "to_date": end_date.isoformat()},
            timeout=10,
        )
        response.raise_for_status()
        payload: dict[str, Any] = response.json()
        _cache.set(key, payload)
    except requests.RequestException as exc:
        raise ExternalDataError(
            upstream="fintual",
            message=f"Failed to fetch fund performance: {exc}",
            retryable=True,
        ) from exc

    return _normalize_days(payload), "live"


def _normalize_days(payload: dict[str, Any]) -> list[dict[str, float | str]]:
    days: list[dict[str, float | str]] = []
    for item in payload.get("data", []):
        attributes = item.get("attributes", {})
        date_value = attributes.get("date")
        price_value = attributes.get("price")
        if date_value is None or price_value is None:
            continue
        days.append({"date": str(date_value), "price": float(price_value)})
    return days
