# AGENTS.md — MCP + OpenClaw Skill Development Guide

This repository is intentionally scoped to two deliverables:

1. FastMCP server for Chilean financial planning tools.
2. OpenClaw-ready skill package that operationally uses the MCP server through a local bridge script.

## Scope

In scope:
- `src/financial_skillset/core/`
- `src/financial_skillset/models/`
- `src/financial_skillset/data_sources/`
- `src/financial_skillset/policy/`
- `src/financial_skillset/tools/`
- `src/financial_skillset/interfaces/mcp/`
- `src/financial_skillset/interfaces/openclaw/chilean-financial-planner/`
- `fixtures/scenarios/`
- `tests/`

Out of scope:
- UI/demo applications
- Voice integrations
- Function-calling schema exports

## Mandatory Contract Rules

Every MCP tool response must include:
- `financial_skillset_version`
- `status`
- `error`
- `result`
- `disclosures`
- `assumptions`
- `data_freshness`
- `confidence`
- `data_fallback_used`

`data_mode` is live-only and `data_fallback_used` must remain `false`.

## Architecture Boundary

- Advisory logic and policy decisions are MCP-only.
- Local scripts in skill package are artifact-only (charts, CSV, dashboards).
- Do not implement alternate advisory logic in skill scripts.
- Do not allow arbitrary script execution from skill instructions.

## Developer Commands

```bash
make run-mcp
make mcp-smoke
make mcp-inspect
make lint
make typecheck
make test
make skill-check
make skill-build
make skill-publish VERSION=0.2.0
```

## FastMCP Cloud

- Source config: `fastmcp.json`
- Inspect artifact: `.fastmcp/start.json`
- CI must generate and upload inspect artifact.
- Deployment trigger is handled by FastMCP Cloud GitHub integration.

## OpenClaw Skill Packaging

Skill folder:
- `src/financial_skillset/interfaces/openclaw/chilean-financial-planner`

Required artifacts:
- `SKILL.md`
- `README.md`
- `EXAMPLES.md`
- `CONTRACT.md`
- `CHANGELOG.md`
- `scripts/mcp_bridge.py`
- `scripts/run_financial_planner_flow.py`
- artifact scripts (`render_projection_chart.py`, `export_action_plan_csv.py`, `build_goal_dashboard.py`)

## Quality Standards

- Python 3.12+
- Strict typing (`mypy`)
- Lint with `ruff`
- Pytest coverage across unit, contract, and integration suites
- Deterministic core calculations (fixed seeds)

## Secrets and Environment

- Keep secrets in `.env` only.
- Never commit real API keys.
- MCP server should run with explicit transport env vars in `make run-mcp`.
