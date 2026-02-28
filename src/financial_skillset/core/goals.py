from __future__ import annotations


def goal_feasibility(
    current_savings_clp: float,
    monthly_contribution_clp: float,
    target_amount_clp: float,
    years: int,
    expected_annual_return: float,
) -> dict[str, float | bool]:
    monthly_rate = (1 + expected_annual_return) ** (1 / 12) - 1
    months = years * 12

    future_savings = current_savings_clp * ((1 + monthly_rate) ** months)
    contribution_fv = 0.0
    if monthly_rate == 0:
        contribution_fv = monthly_contribution_clp * months
    else:
        contribution_fv = monthly_contribution_clp * (((1 + monthly_rate) ** months - 1) / monthly_rate)

    projected = future_savings + contribution_fv
    gap = max(target_amount_clp - projected, 0.0)

    return {
        "projected_amount_clp": projected,
        "target_amount_clp": target_amount_clp,
        "is_feasible": projected >= target_amount_clp,
        "gap_clp": gap,
    }
