from __future__ import annotations

from datetime import UTC
from datetime import datetime
from typing import Any

from financial_skillset.core import assess_risk_profile
from financial_skillset.core import calculate_tax_impact
from financial_skillset.core import compare_apv_regimes
from financial_skillset.core import goal_feasibility
from financial_skillset.core import monte_carlo_projection
from financial_skillset.core import optimize_portfolio
from financial_skillset.core import recommend_afp_fund
from financial_skillset.data_sources import ExternalDataError
from financial_skillset.data_sources import get_fund_days
from financial_skillset.data_sources import get_indicators
from financial_skillset.models import APVRegimeInput
from financial_skillset.models import ActionPlanInput
from financial_skillset.models import AfpFundInput
from financial_skillset.models import FundPerformanceInput
from financial_skillset.models import GoalFeasibilityInput
from financial_skillset.models import IndicatorsInput
from financial_skillset.models import MonteCarloInput
from financial_skillset.models import OptimizePortfolioInput
from financial_skillset.models import RecommendationPacket
from financial_skillset.models import RiskProfilerInput
from financial_skillset.models import TaxImpactInput
from financial_skillset.models import ToolError
from financial_skillset.models import ToolResponse
from financial_skillset.policy.chile import as_scenario_statement
from financial_skillset.policy.chile import default_disclosure_block
from financial_skillset.version import FINANCIAL_SKILLSET_VERSION


class FinancialSkillsetEngine:
    def __init__(self, default_live_data: bool = True) -> None:
        self.default_live_data = default_live_data

    def risk_profiler(self, payload: RiskProfilerInput) -> ToolResponse:
        result = assess_risk_profile(
            profile=payload.profile,
            willingness_score=payload.willingness_score,
            knowledge_score=payload.knowledge_score,
        ).model_dump()
        return self._response(
            tool_name="risk_profiler",
            result=result,
            assumptions=["Se utiliza scoring estandarizado 40/40/20."],
            data_freshness={"risk_model": "static-v1"},
            confidence=0.8,
        )

    def optimize_portfolio(self, payload: OptimizePortfolioInput) -> ToolResponse:
        result = optimize_portfolio(
            risk_profile=payload.risk_profile,
            investment_amount_clp=payload.investment_amount_clp,
            time_horizon_years=payload.time_horizon_years,
            include_apv=payload.include_apv,
        ).model_dump()
        return self._response(
            tool_name="optimize_portfolio",
            result=result,
            assumptions=["Asignacion heuristica educacional; no optimizacion con market microstructure."],
            data_freshness={"portfolio_templates": "static-v1"},
            confidence=0.72,
        )

    def monte_carlo_projection(self, payload: MonteCarloInput) -> ToolResponse:
        projection = monte_carlo_projection(
            initial_savings_clp=payload.initial_savings_clp,
            annual_contribution_clp=payload.annual_contribution_clp,
            mean_annual_return=payload.mean_annual_return,
            annual_volatility=payload.annual_volatility,
            years=payload.years,
            simulations=payload.simulations,
            seed=payload.seed,
        )
        return self._response(
            tool_name="monte_carlo_projection",
            result=projection.model_dump(),
            assumptions=["Distribucion normal anual para retornos.", "Contribuciones aplicadas al cierre de cada ano."],
            data_freshness={"simulation": f"seed-{payload.seed}"},
            confidence=0.7,
        )

    def apv_regime_optimizer(self, payload: APVRegimeInput) -> ToolResponse:
        result = compare_apv_regimes(
            monthly_income_clp=payload.monthly_income_clp,
            monthly_apv_contribution_clp=payload.monthly_apv_contribution_clp,
        ).model_dump()
        return self._response(
            tool_name="apv_regime_optimizer",
            result=result,
            assumptions=["Valores tributarios simplificados para prototipo hackathon."],
            data_freshness={"chile_tax_policy": "2025-2026-baseline"},
            confidence=0.78,
        )

    def afp_fund_recommender(self, payload: AfpFundInput) -> ToolResponse:
        result = recommend_afp_fund(age=payload.age, risk_profile=payload.risk_profile)
        return self._response(
            tool_name="afp_fund_recommender",
            result=result,
            assumptions=["Se consideran multifondos historicos con nota de transicion a fondos generacionales."],
            data_freshness={"afp_returns": "historical-snapshot"},
            confidence=0.68,
        )

    def tax_impact_calculator(self, payload: TaxImpactInput) -> ToolResponse:
        result = calculate_tax_impact(
            monthly_income_clp=payload.monthly_income_clp,
            annual_apv_contribution_clp=payload.annual_apv_contribution_clp,
        ).model_dump()
        return self._response(
            tool_name="tax_impact_calculator",
            result=result,
            assumptions=["Modelo marginal simplificado por tramo mensual."],
            data_freshness={"tax_brackets": "2025-2026"},
            confidence=0.77,
        )

    def get_chilean_indicators(self, payload: IndicatorsInput) -> ToolResponse:
        if not self.default_live_data:
            return self._error_response(
                tool_name="get_chilean_indicators",
                error_code="LIVE_DATA_DISABLED",
                message="Live-only mode requires default_live_data=True in FinancialSkillsetEngine.",
                retryable=False,
                upstream="engine",
                assumptions=["Modo live-only habilitado para fuentes externas."],
                data_freshness={"mindicador": "unavailable"},
            )

        try:
            values, timestamp = get_indicators(use_live_data=payload.use_live_data)
        except ExternalDataError as exc:
            return self._error_response(
                tool_name="get_chilean_indicators",
                error_code="UPSTREAM_UNAVAILABLE",
                message=str(exc),
                retryable=exc.retryable,
                upstream=exc.upstream,
                assumptions=["API mindicador como fuente primaria de indicadores publicos."],
                data_freshness={"mindicador": "unavailable"},
            )

        return self._response(
            tool_name="get_chilean_indicators",
            result=values,
            assumptions=["API mindicador como fuente primaria de indicadores publicos."],
            data_freshness={"mindicador": timestamp},
            confidence=0.74,
        )

    def get_fund_performance(self, payload: FundPerformanceInput) -> ToolResponse:
        if not self.default_live_data:
            return self._error_response(
                tool_name="get_fund_performance",
                error_code="LIVE_DATA_DISABLED",
                message="Live-only mode requires default_live_data=True in FinancialSkillsetEngine.",
                retryable=False,
                upstream="engine",
                assumptions=["Modo live-only habilitado para fuentes externas."],
                data_freshness={"fintual": "unavailable"},
            )

        try:
            points, source = get_fund_days(
                fund_id=payload.fund_id,
                start_date=payload.start_date,
                end_date=payload.end_date,
                use_live_data=payload.use_live_data,
            )
        except ExternalDataError as exc:
            return self._error_response(
                tool_name="get_fund_performance",
                error_code="UPSTREAM_UNAVAILABLE",
                message=str(exc),
                retryable=exc.retryable,
                upstream=exc.upstream,
                assumptions=["API publica de Fintual para series de precio historicas."],
                data_freshness={"fintual": "unavailable"},
            )

        return self._response(
            tool_name="get_fund_performance",
            result={"fund_id": payload.fund_id, "points": points, "source": source},
            assumptions=["API publica de Fintual para series de precio historicas."],
            data_freshness={"fintual": source},
            confidence=0.73,
        )

    def goal_feasibility_check(self, payload: GoalFeasibilityInput) -> ToolResponse:
        result = goal_feasibility(
            current_savings_clp=payload.current_savings_clp,
            monthly_contribution_clp=payload.monthly_contribution_clp,
            target_amount_clp=payload.target_amount_clp,
            years=payload.years,
            expected_annual_return=payload.expected_annual_return,
        )
        return self._response(
            tool_name="goal_feasibility_check",
            result=result,
            assumptions=["Capitalizacion mensual con retorno esperado constante."],
            data_freshness={"goal_engine": "static-v1"},
            confidence=0.75,
        )

    def action_plan_generator(self, payload: ActionPlanInput, user_id: str = "local-user") -> ToolResponse:
        generated_summary = (
            "Plan educacional basado en metas declaradas, perfil de riesgo y practicas de inversion diversificada."
        )
        scenario_recommendations = [
            as_scenario_statement("En perfiles similares, se suele priorizar un fondo de emergencia de 3 a 6 meses."),
            as_scenario_statement("Una combinacion gradual entre ahorro APV y cartera diversificada puede mejorar disciplina."),
            as_scenario_statement("Revisar avance trimestralmente ayuda a ajustar aportes sin decisiones impulsivas."),
        ]
        packet = RecommendationPacket(
            summary=generated_summary,
            recommendations=scenario_recommendations,
            next_actions=[
                "Definir aporte automatico mensual.",
                "Comparar regimen APV A/B con ingreso actual.",
                "Revisar avance de metas cada trimestre.",
            ],
        )
        return self._response(
            tool_name="action_plan_generator",
            result={
                "packet": packet.model_dump(),
                "user_id": user_id,
                "goal_count": len(payload.goals),
                "risk_profile": payload.risk_profile,
            },
            assumptions=["Lenguaje no directivo para cumplimiento regulatorio.", "Salida orientada a educacion financiera."],
            data_freshness={"generated_at": datetime.now(tz=UTC).isoformat()},
            confidence=0.7,
        )

    def _response(
        self,
        tool_name: str,
        result: dict[str, Any],
        assumptions: list[str],
        data_freshness: dict[str, str],
        confidence: float,
    ) -> ToolResponse:
        metadata = {"data_mode": "live-only", **data_freshness}
        return ToolResponse(
            financial_skillset_version=FINANCIAL_SKILLSET_VERSION,
            tool_name=tool_name,
            status="ok",
            error=None,
            result=result,
            disclosures=default_disclosure_block(),
            assumptions=assumptions,
            data_freshness=metadata,
            confidence=confidence,
            data_fallback_used=False,
        )

    def _error_response(
        self,
        tool_name: str,
        error_code: str,
        message: str,
        retryable: bool,
        upstream: str,
        assumptions: list[str],
        data_freshness: dict[str, str],
    ) -> ToolResponse:
        metadata = {"data_mode": "live-only", **data_freshness}
        return ToolResponse(
            financial_skillset_version=FINANCIAL_SKILLSET_VERSION,
            tool_name=tool_name,
            status="error",
            error=ToolError(
                error_code=error_code,
                message=message,
                retryable=retryable,
                upstream=upstream,
                observed_at=datetime.now(tz=UTC).isoformat(),
            ),
            result={},
            disclosures=default_disclosure_block(),
            assumptions=assumptions,
            data_freshness=metadata,
            confidence=0.0,
            data_fallback_used=False,
        )
