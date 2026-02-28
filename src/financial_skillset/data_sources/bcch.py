from __future__ import annotations

from datetime import date
from os import getenv
from typing import Any


def get_bcch_series(series: str, start_date: date, end_date: date) -> tuple[list[dict[str, Any]], bool]:
    """Fetch Banco Central data when credentials are configured; otherwise no-op fallback."""
    email = getenv("BCCH_EMAIL")
    password = getenv("BCCH_PASSWORD")
    if not email or not password:
        return [], True

    try:
        import bcchapi
    except Exception:
        return [], True

    try:
        siete = bcchapi.Siete(email, password)
        frame = siete.cuadro(series=[series], nombres=["value"], desde=start_date.isoformat())
        records = frame.to_dict(orient="records")
        return records, False
    except Exception:
        return [], True
