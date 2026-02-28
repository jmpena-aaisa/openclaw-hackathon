from __future__ import annotations

from dataclasses import dataclass

from financial_skillset.models import AllocationItem
from financial_skillset.models import AllocationPlan
from financial_skillset.models import RiskProfileLabel


@dataclass(frozen=True)
class _ProfileTemplate:
    expected_return: float
    expected_volatility: float
    allocations: tuple[AllocationItem, ...]


_PROFILE_CONFIG: dict[RiskProfileLabel, _ProfileTemplate] = {
    "conservative": _ProfileTemplate(
        expected_return=0.055,
        expected_volatility=0.09,
        allocations=(
            AllocationItem(asset_class="Renta fija CLP/UF", weight=0.65, vehicle_hint="Fondos conservadores"),
            AllocationItem(asset_class="ETF global diversificado", weight=0.2, vehicle_hint="MSCI World ETF"),
            AllocationItem(asset_class="Renta variable chilena", weight=0.1, vehicle_hint="IPSA ETF"),
            AllocationItem(asset_class="Liquidez", weight=0.05, vehicle_hint="Money market"),
        ),
    ),
    "moderate": _ProfileTemplate(
        expected_return=0.075,
        expected_volatility=0.14,
        allocations=(
            AllocationItem(asset_class="Renta fija CLP/UF", weight=0.4, vehicle_hint="Fondos balanceados"),
            AllocationItem(asset_class="ETF global diversificado", weight=0.35, vehicle_hint="MSCI World ETF"),
            AllocationItem(asset_class="Renta variable chilena", weight=0.2, vehicle_hint="IPSA ETF"),
            AllocationItem(asset_class="Liquidez", weight=0.05, vehicle_hint="Money market"),
        ),
    ),
    "aggressive": _ProfileTemplate(
        expected_return=0.095,
        expected_volatility=0.2,
        allocations=(
            AllocationItem(asset_class="Renta fija CLP/UF", weight=0.2, vehicle_hint="Bonos corto plazo"),
            AllocationItem(asset_class="ETF global diversificado", weight=0.45, vehicle_hint="MSCI World ETF"),
            AllocationItem(asset_class="Renta variable chilena", weight=0.25, vehicle_hint="IPSA ETF"),
            AllocationItem(asset_class="Tematicos/alternativos", weight=0.1, vehicle_hint="ETF sectoriales"),
        ),
    ),
}


def optimize_portfolio(
    risk_profile: RiskProfileLabel,
    investment_amount_clp: float,
    time_horizon_years: int,
    include_apv: bool,
) -> AllocationPlan:
    config = _PROFILE_CONFIG[risk_profile]
    allocations = list(config.allocations)
    notes = [
        "Asignacion orientativa para uso educacional.",
        f"Horizonte utilizado: {time_horizon_years} anos.",
        f"Monto de referencia: {investment_amount_clp:,.0f} CLP.",
    ]
    if include_apv:
        notes.append("Considerar APV para eficiencia tributaria segun regimen A/B.")

    return AllocationPlan(
        risk_profile=risk_profile,
        expected_annual_return=config.expected_return,
        expected_annual_volatility=config.expected_volatility,
        allocations=allocations,
        notes=notes,
    )
