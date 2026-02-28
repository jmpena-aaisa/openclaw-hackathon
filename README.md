# Chilean Financial Skillset Bundle

This repository is reduced to two deliverables:

1. A production-ready FastMCP server (`financial_skillset.interfaces.mcp.server`).
2. An OpenClaw-ready skill package that consumes the MCP server through local bridge scripts.

No UI/demo app is included. Voice scope is out.

## Repository Focus

- MCP runtime: `src/financial_skillset/interfaces/mcp/`
- Skill package: `src/financial_skillset/interfaces/openclaw/chilean-financial-planner/`
- Financial engines: `src/financial_skillset/core/`
- Data connectors: `src/financial_skillset/data_sources/`
- Scenarios: `fixtures/scenarios/`
- Tests: `tests/`

Retained by request:
- `AI_Asesor_Financiero_Chile.pptx`
- `output/imagegen/*.png`

## Tool Contract (v0.2.0)

All MCP tools return the compliance envelope:
- `financial_skillset_version`
- `status` (`ok` or `error`)
- `error` (nullable)
- `result`
- `disclosures`
- `assumptions`
- `data_freshness`
- `confidence`
- `data_fallback_used` (always `false` in live-only mode)

## Local Setup

```bash
cd /Users/josemanuelpenamendez/Documents/GitHub/openclaw-hackathon
cp .env.example .env
uv sync --python 3.12 --extra mcp
```

## Run MCP Server

```bash
make run-mcp
```

Default endpoint:
- `http://127.0.0.1:3108/mcp`

## MCP Smoke Check

In a second terminal:

```bash
make mcp-smoke SCENARIO=chile_young_professional
```

## OpenClaw Skill Usage (Bridge Workflow)

Skill folder:
- `src/financial_skillset/interfaces/openclaw/chilean-financial-planner`

Single tool call via bridge:

```bash
python src/financial_skillset/interfaces/openclaw/chilean-financial-planner/scripts/mcp_bridge.py \
  --mcp-url http://127.0.0.1:3108/mcp \
  --tool risk_profiler \
  --args-json '{"age":28,"monthly_income_clp":2000000,"monthly_expenses_clp":1200000,"current_savings_clp":3000000,"monthly_debt_payments_clp":200000,"dependents":0,"willingness_score":65,"knowledge_score":55}'
```

Run full planner flow from scenario fixture:

```bash
python src/financial_skillset/interfaces/openclaw/chilean-financial-planner/scripts/run_financial_planner_flow.py \
  --mcp-url http://127.0.0.1:3108/mcp \
  --scenario chile_young_professional \
  --output /tmp/chile_young_professional_plan.json
```

## FastMCP Cloud Readiness

Generate inspect artifact used for deployment discovery:

```bash
make mcp-inspect
```

Output:
- `.fastmcp/start.json`

Cloud deploy process:
1. Connect this GitHub repository in FastMCP Cloud.
2. Configure deployment in FastMCP Cloud UI using this repo.
3. Use FastMCP Cloud GitHub integration to trigger deploys on push.

## Skill Preflight and Publish

```bash
make skill-check
make skill-build
make skill-publish VERSION=0.2.0
```

Notes:
- ClawHub CLI v0.7.x has no `build` command.
- `make skill-build` runs local preflight + inspect + smoke checks.
- `make skill-publish` uses `npx clawhub@latest publish`.

## Quality Gates

```bash
make lint
make typecheck
make test
```
