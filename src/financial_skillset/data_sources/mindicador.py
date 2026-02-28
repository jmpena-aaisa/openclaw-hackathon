from __future__ import annotations

from typing import Any

import requests

from financial_skillset.data_sources.cache import TTLCache
from financial_skillset.data_sources.errors import ExternalDataError

_MINDICADOR_URL = "https://mindicador.cl/api"
_cache: TTLCache[dict[str, Any]] = TTLCache(ttl_seconds=300)


def get_indicators(use_live_data: bool = True) -> tuple[dict[str, float], str]:
    if not use_live_data:
        raise ExternalDataError(
            upstream="mindicador",
            message="Live-only mode enabled: set use_live_data=true.",
            retryable=False,
        )

    cached = _cache.get("mindicador")
    if cached is not None:
        return _extract_values(cached), str(cached.get("fecha", "cached"))

    try:
        response = requests.get(_MINDICADOR_URL, timeout=8)
        response.raise_for_status()
        payload: dict[str, Any] = response.json()
        _cache.set("mindicador", payload)
    except requests.RequestException as exc:
        raise ExternalDataError(
            upstream="mindicador",
            message=f"Failed to fetch indicators: {exc}",
            retryable=True,
        ) from exc

    return _extract_values(payload), str(payload.get("fecha", "unknown"))


def _extract_values(payload: dict[str, Any]) -> dict[str, float]:
    keys = ["uf", "dolar", "ipc", "utm", "tpm"]
    values: dict[str, float] = {}
    for key in keys:
        node = payload.get(key, {})
        if isinstance(node, dict) and "valor" in node:
            values[key] = float(node["valor"])
    return values
