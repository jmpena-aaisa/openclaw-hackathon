from __future__ import annotations

from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, Field


RiskProfileLabel = Literal["conservative", "moderate", "aggressive"]


class FinancialProfile(BaseModel):
    age: int = Field(ge=18, le=100)
    monthly_income_clp: float = Field(gt=0)
    monthly_expenses_clp: float = Field(ge=0)
    current_savings_clp: float = Field(ge=0)
    monthly_debt_payments_clp: float = Field(ge=0, default=0)
    dependents: int = Field(ge=0, default=0)


class Goal(BaseModel):
    name: str
    target_amount_clp: float = Field(gt=0)
    target_years: int = Field(gt=0)
    priority: int = Field(ge=1, le=5, default=3)


class RiskAssessment(BaseModel):
    risk_profile: RiskProfileLabel
    total_score: float = Field(ge=0, le=100)
    capacity_score: float = Field(ge=0, le=100)
    willingness_score: float = Field(ge=0, le=100)
    knowledge_score: float = Field(ge=0, le=100)
    rationale: str


class AllocationItem(BaseModel):
    asset_class: str
    weight: float = Field(ge=0, le=1)
    vehicle_hint: str


class AllocationPlan(BaseModel):
    risk_profile: RiskProfileLabel
    expected_annual_return: float
    expected_annual_volatility: float
    allocations: list[AllocationItem]
    notes: list[str] = Field(default_factory=list)


class ProjectionResult(BaseModel):
    years: int
    simulations: int
    percentile_10: list[float]
    percentile_25: list[float]
    percentile_50: list[float]
    percentile_75: list[float]
    percentile_90: list[float]
    median_terminal_wealth_clp: float


class APVComparison(BaseModel):
    annual_contribution_clp: float
    regime_a_bonus_clp: float
    regime_b_tax_savings_clp: float
    crossover_monthly_income_clp: float
    recommended_regime: Literal["A", "B", "MIXED"]


class TaxImpact(BaseModel):
    marginal_tax_rate: float = Field(ge=0, le=1)
    monthly_tax_before_clp: float = Field(ge=0)
    monthly_tax_after_apv_clp: float = Field(ge=0)
    monthly_tax_savings_clp: float = Field(ge=0)


class DisclosureBlock(BaseModel):
    educational_only: bool = True
    legal_context: str
    disclaimers: list[str]


class RecommendationPacket(BaseModel):
    summary: str
    recommendations: list[str]
    next_actions: list[str]


class ToolError(BaseModel):
    error_code: str
    message: str
    retryable: bool
    upstream: str
    observed_at: str


class ToolResponse(BaseModel):
    financial_skillset_version: str
    tool_name: str
    status: Literal["ok", "error"] = "ok"
    error: ToolError | None = None
    result: dict[str, Any]
    disclosures: DisclosureBlock
    assumptions: list[str]
    data_freshness: dict[str, str]
    confidence: float = Field(ge=0, le=1)
    data_fallback_used: bool = False


class RiskProfilerInput(BaseModel):
    profile: FinancialProfile
    willingness_score: float = Field(ge=0, le=100)
    knowledge_score: float = Field(ge=0, le=100)


class OptimizePortfolioInput(BaseModel):
    risk_profile: RiskProfileLabel
    investment_amount_clp: float = Field(gt=0)
    time_horizon_years: int = Field(gt=0)
    include_apv: bool = True


class MonteCarloInput(BaseModel):
    initial_savings_clp: float = Field(ge=0)
    annual_contribution_clp: float = Field(ge=0)
    mean_annual_return: float = Field(ge=-0.99, le=1.5)
    annual_volatility: float = Field(ge=0, le=2.0)
    years: int = Field(gt=0, le=80)
    simulations: int = Field(gt=0, le=20000, default=2000)
    seed: int = 42


class APVRegimeInput(BaseModel):
    monthly_income_clp: float = Field(gt=0)
    monthly_apv_contribution_clp: float = Field(ge=0)


class AfpFundInput(BaseModel):
    age: int = Field(ge=18, le=100)
    risk_profile: RiskProfileLabel


class TaxImpactInput(BaseModel):
    monthly_income_clp: float = Field(gt=0)
    annual_apv_contribution_clp: float = Field(ge=0)


class IndicatorsInput(BaseModel):
    use_live_data: bool = True


class FundPerformanceInput(BaseModel):
    fund_id: int = 186
    start_date: date
    end_date: date
    use_live_data: bool = True


class GoalFeasibilityInput(BaseModel):
    current_savings_clp: float = Field(ge=0)
    monthly_contribution_clp: float = Field(ge=0)
    target_amount_clp: float = Field(gt=0)
    years: int = Field(gt=0)
    expected_annual_return: float = Field(ge=-0.99, le=1.5)


class ActionPlanInput(BaseModel):
    profile: FinancialProfile
    goals: list[Goal] = Field(default_factory=list)
    risk_profile: RiskProfileLabel
