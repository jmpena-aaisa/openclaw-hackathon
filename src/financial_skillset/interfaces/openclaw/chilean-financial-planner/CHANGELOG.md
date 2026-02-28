# Changelog

## 0.2.0

- Reduced repository scope to MCP server + OpenClaw skill package.
- Added bridge execution workflow (`mcp_bridge.py`) for OpenClaw operational use.
- Added canonical orchestration script (`run_financial_planner_flow.py`) for scenario flows.
- Added explicit response `status` and `error` envelope.
- Enforced live-only data mode for external sources.
- Replaced fixture fallback behavior with structured upstream errors.
- Hardened SKILL instructions for MCP-first advisory and safe local scripts.
- Added artifact scripts for chart spec, CSV export, and dashboard markdown.
