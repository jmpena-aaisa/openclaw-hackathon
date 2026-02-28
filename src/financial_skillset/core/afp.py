from __future__ import annotations

from financial_skillset.models import RiskProfileLabel
from financial_skillset.policy.chile import AFP_BASELINE_RETURNS


def recommend_afp_fund(age: int, risk_profile: RiskProfileLabel) -> dict[str, object]:
    if age < 30:
        base_fund = "B"
    elif age < 45:
        base_fund = "C"
    elif age < 55:
        base_fund = "D"
    else:
        base_fund = "E"

    if risk_profile == "aggressive" and base_fund in {"C", "D", "E"}:
        suggested = "B"
    elif risk_profile == "conservative" and base_fund in {"A", "B"}:
        suggested = "C"
    else:
        suggested = base_fund

    return {
        "recommended_fund": suggested,
        "historical_annual_return": AFP_BASELINE_RETURNS[suggested],
        "note": "Multifondos migraran gradualmente a fondos generacionales desde 2027.",
    }
