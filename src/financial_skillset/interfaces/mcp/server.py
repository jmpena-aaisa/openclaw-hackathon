from __future__ import annotations

import json
import os
from datetime import UTC
from datetime import datetime
from datetime import date
from typing import Callable
from typing import Any
from typing import cast

from financial_skillset.models import APVRegimeInput
from financial_skillset.models import ActionPlanInput
from financial_skillset.models import AfpFundInput
from financial_skillset.models import FinancialProfile
from financial_skillset.models import FundPerformanceInput
from financial_skillset.models import Goal
from financial_skillset.models import GoalFeasibilityInput
from financial_skillset.models import IndicatorsInput
from financial_skillset.models import MonteCarloInput
from financial_skillset.models import OptimizePortfolioInput
from financial_skillset.models import RiskProfileLabel
from financial_skillset.models import RiskProfilerInput
from financial_skillset.models import TaxImpactInput
from financial_skillset.models import ToolError
from financial_skillset.models import ToolResponse
from financial_skillset.tools import FinancialSkillsetEngine
from financial_skillset.policy.chile import default_disclosure_block
from financial_skillset.version import FINANCIAL_SKILLSET_VERSION


def _build_server() -> Any:
    try:
        from fastmcp import FastMCP
    except ImportError as exc:
        raise RuntimeError(
            "fastmcp is required to run the MCP server. Install with `uv sync --extra mcp`."
        ) from exc

    engine = FinancialSkillsetEngine(default_live_data=True)
    mcp = FastMCP(name="Chilean Financial Skillset Bundle")

    def parse_risk_profile(value: str) -> RiskProfileLabel:
        allowed = {"conservative", "moderate", "aggressive"}
        if value not in allowed:
            raise ValueError(f"risk_profile must be one of {sorted(allowed)}")
        return cast(RiskProfileLabel, value)

    def _error_response(
        tool_name: str,
        error_code: str,
        message: str,
        retryable: bool,
        upstream: str,
    ) -> dict[str, Any]:
        response = ToolResponse(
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
            assumptions=["Error de validacion o ejecucion en capa MCP."],
            data_freshness={"data_mode": "live-only", "mcp": "error"},
            confidence=0.0,
            data_fallback_used=False,
        )
        return response.model_dump()

    def _guard(tool_name: str, operation: Callable[[], dict[str, Any]]) -> dict[str, Any]:
        try:
            return operation()
        except (ValueError, json.JSONDecodeError) as exc:
            return _error_response(
                tool_name=tool_name,
                error_code="INVALID_INPUT",
                message=str(exc),
                retryable=False,
                upstream="mcp-server",
            )
        except Exception as exc:
            return _error_response(
                tool_name=tool_name,
                error_code="MCP_INTERNAL_ERROR",
                message=str(exc),
                retryable=True,
                upstream="mcp-server",
            )

    @mcp.tool
    def risk_profiler(
        age: int,
        monthly_income_clp: float,
        monthly_expenses_clp: float,
        current_savings_clp: float,
        willingness_score: float,
        knowledge_score: float,
        monthly_debt_payments_clp: float = 0,
        dependents: int = 0,
    ) -> dict[str, Any]:
        def _op() -> dict[str, Any]:
            payload = RiskProfilerInput(
                profile=FinancialProfile(
                    age=age,
                    monthly_income_clp=monthly_income_clp,
                    monthly_expenses_clp=monthly_expenses_clp,
                    current_savings_clp=current_savings_clp,
                    monthly_debt_payments_clp=monthly_debt_payments_clp,
                    dependents=dependents,
                ),
                willingness_score=willingness_score,
                knowledge_score=knowledge_score,
            )
            return engine.risk_profiler(payload).model_dump()

        return _guard("risk_profiler", _op)

    @mcp.tool
    def optimize_portfolio(
        risk_profile: str,
        investment_amount_clp: float,
        time_horizon_years: int,
        include_apv: bool = True,
    ) -> dict[str, Any]:
        def _op() -> dict[str, Any]:
            payload = OptimizePortfolioInput(
                risk_profile=parse_risk_profile(risk_profile),
                investment_amount_clp=investment_amount_clp,
                time_horizon_years=time_horizon_years,
                include_apv=include_apv,
            )
            return engine.optimize_portfolio(payload).model_dump()

        return _guard("optimize_portfolio", _op)

    @mcp.tool
    def monte_carlo_projection(
        initial_savings_clp: float,
        annual_contribution_clp: float,
        mean_annual_return: float,
        annual_volatility: float,
        years: int,
        simulations: int = 2000,
        seed: int = 42,
    ) -> dict[str, Any]:
        def _op() -> dict[str, Any]:
            payload = MonteCarloInput(
                initial_savings_clp=initial_savings_clp,
                annual_contribution_clp=annual_contribution_clp,
                mean_annual_return=mean_annual_return,
                annual_volatility=annual_volatility,
                years=years,
                simulations=simulations,
                seed=seed,
            )
            return engine.monte_carlo_projection(payload).model_dump()

        return _guard("monte_carlo_projection", _op)

    @mcp.tool
    def apv_regime_optimizer(monthly_income_clp: float, monthly_apv_contribution_clp: float) -> dict[str, Any]:
        def _op() -> dict[str, Any]:
            payload = APVRegimeInput(
                monthly_income_clp=monthly_income_clp,
                monthly_apv_contribution_clp=monthly_apv_contribution_clp,
            )
            return engine.apv_regime_optimizer(payload).model_dump()

        return _guard("apv_regime_optimizer", _op)

    @mcp.tool
    def afp_fund_recommender(age: int, risk_profile: str) -> dict[str, Any]:
        def _op() -> dict[str, Any]:
            payload = AfpFundInput(age=age, risk_profile=parse_risk_profile(risk_profile))
            return engine.afp_fund_recommender(payload).model_dump()

        return _guard("afp_fund_recommender", _op)

    @mcp.tool
    def tax_impact_calculator(monthly_income_clp: float, annual_apv_contribution_clp: float) -> dict[str, Any]:
        def _op() -> dict[str, Any]:
            payload = TaxImpactInput(
                monthly_income_clp=monthly_income_clp,
                annual_apv_contribution_clp=annual_apv_contribution_clp,
            )
            return engine.tax_impact_calculator(payload).model_dump()

        return _guard("tax_impact_calculator", _op)

    @mcp.tool
    def get_chilean_indicators(use_live_data: bool = True) -> dict[str, Any]:
        def _op() -> dict[str, Any]:
            return engine.get_chilean_indicators(IndicatorsInput(use_live_data=use_live_data)).model_dump()

        return _guard("get_chilean_indicators", _op)

    @mcp.tool
    def get_fund_performance(
        fund_id: int,
        start_date_iso: str,
        end_date_iso: str,
        use_live_data: bool = True,
    ) -> dict[str, Any]:
        def _op() -> dict[str, Any]:
            payload = FundPerformanceInput(
                fund_id=fund_id,
                start_date=date.fromisoformat(start_date_iso),
                end_date=date.fromisoformat(end_date_iso),
                use_live_data=use_live_data,
            )
            return engine.get_fund_performance(payload).model_dump()

        return _guard("get_fund_performance", _op)

    @mcp.tool
    def goal_feasibility_check(
        current_savings_clp: float,
        monthly_contribution_clp: float,
        target_amount_clp: float,
        years: int,
        expected_annual_return: float,
    ) -> dict[str, Any]:
        def _op() -> dict[str, Any]:
            payload = GoalFeasibilityInput(
                current_savings_clp=current_savings_clp,
                monthly_contribution_clp=monthly_contribution_clp,
                target_amount_clp=target_amount_clp,
                years=years,
                expected_annual_return=expected_annual_return,
            )
            return engine.goal_feasibility_check(payload).model_dump()

        return _guard("goal_feasibility_check", _op)

    @mcp.tool
    def action_plan_generator(
        age: int,
        monthly_income_clp: float,
        monthly_expenses_clp: float,
        current_savings_clp: float,
        risk_profile: str,
        goals_json: str,
        user_id: str = "local-user",
    ) -> dict[str, Any]:
        def _op() -> dict[str, Any]:
            goals = [Goal.model_validate(item) for item in json.loads(goals_json)]
            payload = ActionPlanInput(
                profile=FinancialProfile(
                    age=age,
                    monthly_income_clp=monthly_income_clp,
                    monthly_expenses_clp=monthly_expenses_clp,
                    current_savings_clp=current_savings_clp,
                    monthly_debt_payments_clp=0,
                    dependents=0,
                ),
                goals=goals,
                risk_profile=parse_risk_profile(risk_profile),
            )
            return engine.action_plan_generator(payload, user_id=user_id).model_dump()

        return _guard("action_plan_generator", _op)

    return mcp


mcp_app = _build_server()


def run() -> None:
    server = mcp_app
    transport = os.getenv("FINANCIAL_SKILLSET_MCP_TRANSPORT", "stdio")

    if transport in {"http", "sse", "streamable-http"}:
        host = os.getenv("FINANCIAL_SKILLSET_MCP_HOST", "0.0.0.0")
        port = int(os.getenv("FINANCIAL_SKILLSET_MCP_PORT", "3108"))
        path = os.getenv("FINANCIAL_SKILLSET_MCP_PATH", "/mcp")
        stateless = os.getenv("FINANCIAL_SKILLSET_MCP_STATELESS_HTTP", "true").lower() in {
            "1",
            "true",
            "yes",
            "on",
        }
        server.run(
            transport=transport,
            host=host,
            port=port,
            path=path,
            stateless_http=stateless,
        )
        return

    server.run(transport=transport)


if __name__ == "__main__":
    run()
