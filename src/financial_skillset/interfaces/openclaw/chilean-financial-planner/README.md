# Chilean Financial Planner Skill

This skill package is OpenClaw-ready and MCP-first.

## What It Uses

- Advisory/calc/data path: MCP server at `financial_skillset.interfaces.mcp.server`
- Local helper path: whitelisted scripts for artifacts only

## Prerequisites

From repository root:

```bash
uv sync --python 3.12 --extra mcp
```

Start MCP server:

```bash
make run-mcp
```

## Bridge-Based Tool Usage

From repository root, call a single MCP tool:

```bash
python src/financial_skillset/interfaces/openclaw/chilean-financial-planner/scripts/mcp_bridge.py \
  --mcp-url http://127.0.0.1:3108/mcp \
  --tool risk_profiler \
  --args-json '{"age":28,"monthly_income_clp":2000000,"monthly_expenses_clp":1200000,"current_savings_clp":3000000,"monthly_debt_payments_clp":200000,"dependents":0,"willingness_score":65,"knowledge_score":55}'
```

Run canonical end-to-end flow:

```bash
python src/financial_skillset/interfaces/openclaw/chilean-financial-planner/scripts/run_financial_planner_flow.py \
  --mcp-url http://127.0.0.1:3108/mcp \
  --scenario chile_young_professional \
  --output /tmp/chile_young_professional_plan.json
```

## ClawHub Publishing (v0.7.x)

From repository root:

```bash
make skill-check
make skill-build
make skill-publish VERSION=0.2.0
```

`skill-build` is local preflight (tests + inspect + smoke). ClawHub CLI v0.7.x does not provide a `build` command.
