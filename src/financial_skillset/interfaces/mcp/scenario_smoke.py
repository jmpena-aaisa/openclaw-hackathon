from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any
from typing import cast

import requests


def _fixture_path(name: str) -> Path:
    return Path("fixtures") / "scenarios" / f"{name}.json"


def _extract_payload(raw_text: str) -> dict[str, Any]:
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


def _decode_tool_result(payload: dict[str, Any]) -> dict[str, Any]:
    result = payload.get("result", payload)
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

    if isinstance(result, dict) and "financial_skillset_version" in result:
        return result

    raise ValueError(f"Unable to decode tool response: {result}")


def _call_tool(mcp_url: str, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    rpc_body = {
        "jsonrpc": "2.0",
        "id": f"{name}-smoke",
        "method": "tools/call",
        "params": {"name": name, "arguments": arguments},
    }
    response = requests.post(
        mcp_url,
        json=rpc_body,
        headers={"content-type": "application/json", "accept": "application/json, text/event-stream"},
        timeout=30,
    )
    response.raise_for_status()
    payload = _extract_payload(response.text)
    return _decode_tool_result(payload)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", default="chile_young_professional")
    parser.add_argument("--mcp-url", default="http://127.0.0.1:3108/mcp")
    args = parser.parse_args()

    fixture = _fixture_path(args.scenario)
    scenario = json.loads(fixture.read_text(encoding="utf-8"))
    profile = scenario["profile"]
    goals = scenario.get("goals", [])

    risk = _call_tool(
        args.mcp_url,
        "risk_profiler",
        {
            "age": profile["age"],
            "monthly_income_clp": profile["monthly_income_clp"],
            "monthly_expenses_clp": profile["monthly_expenses_clp"],
            "current_savings_clp": profile["current_savings_clp"],
            "monthly_debt_payments_clp": profile["monthly_debt_payments_clp"],
            "dependents": profile["dependents"],
            "willingness_score": 65,
            "knowledge_score": 55,
        },
    )
    risk_profile = risk.get("result", {}).get("risk_profile", "moderate")

    action = _call_tool(
        args.mcp_url,
        "action_plan_generator",
        {
            "age": profile["age"],
            "monthly_income_clp": profile["monthly_income_clp"],
            "monthly_expenses_clp": profile["monthly_expenses_clp"],
            "current_savings_clp": profile["current_savings_clp"],
            "risk_profile": risk_profile,
            "goals_json": json.dumps(goals),
            "user_id": f"smoke-{scenario['name']}",
        },
    )

    print(
        json.dumps(
            {
                "scenario": scenario["name"],
                "risk_status": risk.get("status"),
                "risk_profile": risk.get("result", {}).get("risk_profile"),
                "action_status": action.get("status"),
                "financial_skillset_version": action.get("financial_skillset_version"),
            },
            ensure_ascii=True,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
