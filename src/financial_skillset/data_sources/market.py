from __future__ import annotations

from datetime import date


def get_market_snapshot(
    tickers: list[str],
    start_date: date,
    end_date: date,
) -> dict[str, list[dict[str, float | str]]]:
    """Fetch OHLC summary from yfinance if available; otherwise return empty points."""
    try:
        import yfinance as yf
    except Exception:
        return {ticker: [] for ticker in tickers}

    output: dict[str, list[dict[str, float | str]]] = {}
    for ticker in tickers:
        data = yf.download(ticker, start=start_date.isoformat(), end=end_date.isoformat(), progress=False)
        rows: list[dict[str, float | str]] = []
        if data.empty:
            output[ticker] = rows
            continue
        for index, row in data.iterrows():
            rows.append(
                {
                    "date": index.strftime("%Y-%m-%d"),
                    "close": float(row["Close"]),
                }
            )
        output[ticker] = rows
    return output
