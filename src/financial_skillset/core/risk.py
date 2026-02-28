from __future__ import annotations

from typing import Literal

from financial_skillset.models import FinancialProfile
from financial_skillset.models import RiskAssessment


def assess_risk_profile(
    profile: FinancialProfile,
    willingness_score: float,
    knowledge_score: float,
) -> RiskAssessment:
    income_surplus = max(profile.monthly_income_clp - profile.monthly_expenses_clp, 0)
    savings_rate = income_surplus / profile.monthly_income_clp
    debt_ratio = (
        profile.monthly_debt_payments_clp / profile.monthly_income_clp
        if profile.monthly_income_clp > 0
        else 1.0
    )

    age_component = max(0.0, min(100.0, (65 - profile.age) * 1.4))
    savings_component = max(0.0, min(100.0, savings_rate * 140))
    debt_penalty = max(0.0, min(35.0, debt_ratio * 50))
    dependent_penalty = min(20.0, profile.dependents * 4.0)

    capacity_score = max(0.0, min(100.0, age_component + savings_component - debt_penalty - dependent_penalty))
    total_score = (capacity_score * 0.4) + (willingness_score * 0.4) + (knowledge_score * 0.2)

    label: Literal["conservative", "moderate", "aggressive"]
    if total_score < 45:
        label = "conservative"
    elif total_score < 70:
        label = "moderate"
    else:
        label = "aggressive"

    rationale = (
        "Perfil calculado con ponderacion 40% capacidad financiera, "
        "40% disposicion al riesgo y 20% conocimiento financiero."
    )
    return RiskAssessment(
        risk_profile=label,
        total_score=round(total_score, 2),
        capacity_score=round(capacity_score, 2),
        willingness_score=round(willingness_score, 2),
        knowledge_score=round(knowledge_score, 2),
        rationale=rationale,
    )
