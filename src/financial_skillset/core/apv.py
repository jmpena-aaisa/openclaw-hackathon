from __future__ import annotations

from typing import Literal

from financial_skillset.models import APVComparison
from financial_skillset.policy.chile import APV_CROSSOVER_MONTHLY_INCOME_CLP
from financial_skillset.policy.chile import APV_REGIME_A_ANNUAL_BONUS_CAP_CLP
from financial_skillset.policy.chile import APV_REGIME_A_BONUS_RATE


def compare_apv_regimes(monthly_income_clp: float, monthly_apv_contribution_clp: float) -> APVComparison:
    annual_contribution = monthly_apv_contribution_clp * 12
    regime_a_bonus = min(annual_contribution * APV_REGIME_A_BONUS_RATE, APV_REGIME_A_ANNUAL_BONUS_CAP_CLP)

    marginal_rate = 0.15 if monthly_income_clp < APV_CROSSOVER_MONTHLY_INCOME_CLP else 0.23
    regime_b_savings = annual_contribution * marginal_rate

    recommended: Literal["A", "B", "MIXED"]
    if abs(regime_b_savings - regime_a_bonus) <= (annual_contribution * 0.03):
        recommended = "MIXED"
    elif regime_b_savings > regime_a_bonus:
        recommended = "B"
    else:
        recommended = "A"

    return APVComparison(
        annual_contribution_clp=annual_contribution,
        regime_a_bonus_clp=regime_a_bonus,
        regime_b_tax_savings_clp=regime_b_savings,
        crossover_monthly_income_clp=APV_CROSSOVER_MONTHLY_INCOME_CLP,
        recommended_regime=recommended,
    )
