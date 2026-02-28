# Contract

## MCP Response Envelope (v0.2.0)

Every tool response includes:
- `financial_skillset_version`
- `tool_name`
- `status` (`ok` | `error`)
- `error` (`null` when `status=ok`)
- `result`
- `disclosures`
- `assumptions`
- `data_freshness`
- `confidence`
- `data_fallback_used` (`false` in live-only mode)

## Error Object

When `status=error`, `error` includes:
- `error_code`
- `message`
- `retryable`
- `upstream`
- `observed_at`

## Bridge Script Contract

Script:
- `scripts/mcp_bridge.py`

Inputs:
- `--mcp-url` (string, default `http://127.0.0.1:3108/mcp`)
- `--tool` (string, required)
- `--args-json` (JSON string or `@/path/to/file.json`)
- `--timeout-seconds` (float)

Output:
- Prints decoded MCP tool envelope JSON to stdout.

Behavior:
- HTTP and JSON-RPC failures raise non-zero exit.
- Successful decode always returns a JSON object compatible with v0.2.0 envelope.

## Advisory Boundary

- Advisory decisions must come from MCP tools only.
- Local scripts must not generate independent recommendations.
