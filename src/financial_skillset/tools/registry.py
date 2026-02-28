from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from typing import Callable

from pydantic import BaseModel

from financial_skillset.models import APVRegimeInput
from financial_skillset.models import ActionPlanInput
from financial_skillset.models import AfpFundInput
from financial_skillset.models import FundPerformanceInput
from financial_skillset.models import GoalFeasibilityInput
from financial_skillset.models import IndicatorsInput
from financial_skillset.models import MonteCarloInput
from financial_skillset.models import OptimizePortfolioInput
from financial_skillset.models import RiskProfilerInput
from financial_skillset.models import TaxImpactInput


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    input_model: type[BaseModel]
    requires_auth: bool


TOOL_SPECS: list[ToolSpec] = [
    ToolSpec(
        name="risk_profiler",
        description="Evalua perfil de riesgo financiero chileno con enfoque capacidad/disposicion/conocimiento.",
        input_model=RiskProfilerInput,
        requires_auth=False,
    ),
    ToolSpec(
        name="optimize_portfolio",
        description="Genera una asignacion de cartera orientativa segun perfil de riesgo.",
        input_model=OptimizePortfolioInput,
        requires_auth=False,
    ),
    ToolSpec(
        name="monte_carlo_projection",
        description="Simula trayectorias de riqueza para metas de largo plazo.",
        input_model=MonteCarloInput,
        requires_auth=False,
    ),
    ToolSpec(
        name="apv_regime_optimizer",
        description="Compara regimen APV A vs B para ahorro tributario en Chile.",
        input_model=APVRegimeInput,
        requires_auth=False,
    ),
    ToolSpec(
        name="afp_fund_recommender",
        description="Sugiere multifondo AFP segun edad y perfil de riesgo.",
        input_model=AfpFundInput,
        requires_auth=False,
    ),
    ToolSpec(
        name="tax_impact_calculator",
        description="Calcula impacto tributario mensual estimado de aportes APV.",
        input_model=TaxImpactInput,
        requires_auth=False,
    ),
    ToolSpec(
        name="get_chilean_indicators",
        description="Obtiene indicadores economicos chilenos (UF, dolar, IPC, UTM, TPM).",
        input_model=IndicatorsInput,
        requires_auth=False,
    ),
    ToolSpec(
        name="get_fund_performance",
        description="Obtiene series de precios de fondos via API publica de Fintual.",
        input_model=FundPerformanceInput,
        requires_auth=False,
    ),
    ToolSpec(
        name="goal_feasibility_check",
        description="Evalua factibilidad de una meta financiera con contribuciones periodicas.",
        input_model=GoalFeasibilityInput,
        requires_auth=False,
    ),
    ToolSpec(
        name="action_plan_generator",
        description="Construye un plan de accion educacional y no directivo.",
        input_model=ActionPlanInput,
        requires_auth=True,
    ),
]

ToolHandler = Callable[[dict[str, Any]], dict[str, Any]]
