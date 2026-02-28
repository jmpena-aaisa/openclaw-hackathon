from __future__ import annotations

from financial_skillset.models import TaxImpact
from financial_skillset.policy.chile import CHILE_MONTHLY_TAX_BRACKETS


def _marginal_rate(monthly_income_clp: float) -> float:
    for ceiling, rate in CHILE_MONTHLY_TAX_BRACKETS:
        if monthly_income_clp <= ceiling:
            return rate
    return CHILE_MONTHLY_TAX_BRACKETS[-1][1]


def calculate_tax_impact(monthly_income_clp: float, annual_apv_contribution_clp: float) -> TaxImpact:
    monthly_apv = annual_apv_contribution_clp / 12
    rate_before = _marginal_rate(monthly_income_clp)
    rate_after = _marginal_rate(max(monthly_income_clp - monthly_apv, 0.0))

    tax_before = monthly_income_clp * rate_before
    tax_after = max(monthly_income_clp - monthly_apv, 0.0) * rate_after
    monthly_savings = max(tax_before - tax_after, 0.0)

    return TaxImpact(
        marginal_tax_rate=rate_before,
        monthly_tax_before_clp=tax_before,
        monthly_tax_after_apv_clp=tax_after,
        monthly_tax_savings_clp=monthly_savings,
    )
