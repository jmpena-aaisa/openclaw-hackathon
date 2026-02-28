---
name: chilean-financial-planner-bundle
description: Chile-focused educational financial planning skill using MCP-first advisory and whitelisted local artifact scripts.
version: 0.2.0
---

## Mission
Deliver Chilean financial planning guidance in educational/simulation mode.

## Execution Order (Strict)
1. Call MCP tools first for all advisory decisions, calculations, tax/APV/AFP logic, and external data retrieval.
2. Use local scripts only after MCP outputs are available, and only to create artifacts (chart, CSV, dashboard).
3. Never run arbitrary commands or scripts outside the explicit whitelist below.

## MCP Endpoint
Default MCP URL:
- `http://127.0.0.1:3108/mcp`

Call tools through:
- `scripts/mcp_bridge.py`

## Required MCP Tools
- `risk_profiler`
- `optimize_portfolio`
- `monte_carlo_projection`
- `apv_regime_optimizer`
- `afp_fund_recommender`
- `tax_impact_calculator`
- `get_chilean_indicators`
- `get_fund_performance`
- `goal_feasibility_check`
- `action_plan_generator`

## Whitelisted Local Scripts
- `scripts/mcp_bridge.py`
- `scripts/run_financial_planner_flow.py`
- `scripts/render_projection_chart.py`
- `scripts/export_action_plan_csv.py`
- `scripts/build_goal_dashboard.py`

## Forbidden Actions
- Do not provide imperative buy/sell instructions.
- Do not compute advisory recommendations outside MCP tools.
- Do not execute any script not listed in this skill package.

## Compliance Requirements
Every delivered recommendation must preserve MCP envelope fields:
- `financial_skillset_version`
- `status`
- `error`
- `disclosures`
- `assumptions`
- `data_freshness`
- `confidence`
- `data_fallback_used`

If MCP returns `status=error`, surface the error and stop advisory continuation until the user decides to retry.
