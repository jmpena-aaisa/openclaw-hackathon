from __future__ import annotations

import numpy as np

from financial_skillset.models import ProjectionResult


def monte_carlo_projection(
    initial_savings_clp: float,
    annual_contribution_clp: float,
    mean_annual_return: float,
    annual_volatility: float,
    years: int,
    simulations: int,
    seed: int,
) -> ProjectionResult:
    rng = np.random.default_rng(seed)
    paths = np.zeros((simulations, years + 1), dtype=np.float64)
    paths[:, 0] = initial_savings_clp

    for year in range(1, years + 1):
        random_returns = rng.normal(mean_annual_return, annual_volatility, simulations)
        paths[:, year] = paths[:, year - 1] * (1.0 + random_returns) + annual_contribution_clp

    p10 = np.percentile(paths, 10, axis=0)
    p25 = np.percentile(paths, 25, axis=0)
    p50 = np.percentile(paths, 50, axis=0)
    p75 = np.percentile(paths, 75, axis=0)
    p90 = np.percentile(paths, 90, axis=0)

    return ProjectionResult(
        years=years,
        simulations=simulations,
        percentile_10=[float(x) for x in p10.tolist()],
        percentile_25=[float(x) for x in p25.tolist()],
        percentile_50=[float(x) for x in p50.tolist()],
        percentile_75=[float(x) for x in p75.tolist()],
        percentile_90=[float(x) for x in p90.tolist()],
        median_terminal_wealth_clp=float(p50[-1]),
    )
