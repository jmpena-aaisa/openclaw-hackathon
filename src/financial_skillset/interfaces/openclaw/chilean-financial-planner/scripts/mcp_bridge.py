from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any
from typing import cast

import requests


def parse_args_json(raw_value: str) -> dict[str, Any]:
    value = raw_value.strip()
    if not value:
        return {}
    if value.startswith("@"):
        file_path = Path(value[1:])
        return cast(dict[str, Any], json.loads(file_path.read_text(encoding="utf-8")))
    return cast(dict[str, Any], json.loads(value))


def build_rpc_request(tool_name: str, arguments: dict[str, Any], request_id: str) -> dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments,
        },
    }


def extract_rpc_payload(raw_text: str) -> dict[str, Any]:
    stripped = raw_text.strip()
    if stripped.startswith("{"):
        return cast(dict[str, Any], json.loads(stripped))

    data_lines = []
    for line in stripped.splitlines():
        if line.startswith("data:"):
            payload = line[5:].strip()
            if payload:
                data_lines.append(payload)
    if not data_lines:
        raise ValueError(f"Unsupported MCP response format: {stripped[:160]}")
    return cast(dict[str, Any], json.loads(data_lines[-1]))


def decode_tool_result(payload: dict[str, Any]) -> dict[str, Any]:
    result = payload.get("result", payload)
    if not isinstance(result, dict):
        raise ValueError(f"Unexpected MCP response body: {result}")

    structured = result.get("structuredContent")
    if isinstance(structured, dict):
        return structured

    content = result.get("content")
    if isinstance(content, list):
        for item in content:
            if not isinstance(item, dict):
                continue
            if item.get("type") == "json" and isinstance(item.get("json"), dict):
                return cast(dict[str, Any], item["json"])
            if item.get("type") == "text" and isinstance(item.get("text"), str):
                parsed = json.loads(item["text"])
                if isinstance(parsed, dict):
                    return cast(dict[str, Any], parsed)

    if "financial_skillset_version" in result:
        return result

    raise ValueError(f"Unable to decode MCP tool response: {result}")


def call_mcp_tool(
    mcp_url: str,
    tool_name: str,
    arguments: dict[str, Any],
    timeout_seconds: float = 30.0,
) -> dict[str, Any]:
    rpc_request = build_rpc_request(
        tool_name=tool_name,
        arguments=arguments,
        request_id=f"{tool_name}-bridge",
    )
    response = requests.post(
        mcp_url,
        json=rpc_request,
        headers={
            "content-type": "application/json",
            "accept": "application/json, text/event-stream",
        },
        timeout=timeout_seconds,
    )
    response.raise_for_status()
    payload = extract_rpc_payload(response.text)
    return decode_tool_result(payload)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mcp-url", default="http://127.0.0.1:3108/mcp")
    parser.add_argument("--tool", required=True)
    parser.add_argument("--args-json", default="{}")
    parser.add_argument("--timeout-seconds", type=float, default=30.0)
    args = parser.parse_args()

    tool_args = parse_args_json(args.args_json)
    output = call_mcp_tool(
        mcp_url=args.mcp_url,
        tool_name=args.tool,
        arguments=tool_args,
        timeout_seconds=args.timeout_seconds,
    )
    print(json.dumps(output, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
