from financial_skillset.core.afp import recommend_afp_fund
from financial_skillset.core.apv import compare_apv_regimes
from financial_skillset.core.goals import goal_feasibility
from financial_skillset.core.portfolio import optimize_portfolio
from financial_skillset.core.projection import monte_carlo_projection
from financial_skillset.core.risk import assess_risk_profile
from financial_skillset.core.tax import calculate_tax_impact

__all__ = [
    "assess_risk_profile",
    "optimize_portfolio",
    "monte_carlo_projection",
    "compare_apv_regimes",
    "recommend_afp_fund",
    "calculate_tax_impact",
    "goal_feasibility",
]
