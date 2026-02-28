from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any
from typing import cast


def _default_scenario_path(name: str) -> Path:
    repo_root = Path(__file__).resolve().parents[6]
    return repo_root / "fixtures" / "scenarios" / f"{name}.json"


def _run_bridge(
    bridge_script: Path,
    mcp_url: str,
    tool_name: str,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    cmd = [
        sys.executable,
        str(bridge_script),
        "--mcp-url",
        mcp_url,
        "--tool",
        tool_name,
        "--args-json",
        json.dumps(arguments, ensure_ascii=True),
    ]
    completed = subprocess.run(
        cmd,
        check=True,
        capture_output=True,
        text=True,
    )
    return cast(dict[str, Any], json.loads(completed.stdout))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mcp-url", default="http://127.0.0.1:3108/mcp")
    parser.add_argument("--scenario", default="chile_young_professional")
    parser.add_argument("--scenario-file")
    parser.add_argument("--output")
    args = parser.parse_args()

    scenario_file = Path(args.scenario_file) if args.scenario_file else _default_scenario_path(args.scenario)
    scenario = json.loads(scenario_file.read_text(encoding="utf-8"))
    profile = scenario["profile"]
    goals = scenario.get("goals", [])
    bridge_script = Path(__file__).resolve().parent / "mcp_bridge.py"

    outputs: dict[str, Any] = {}
    outputs["risk_profiler"] = _run_bridge(
        bridge_script,
        args.mcp_url,
        "risk_profiler",
        {
            "age": profile["age"],
            "monthly_income_clp": profile["monthly_income_clp"],
            "monthly_expenses_clp": profile["monthly_expenses_clp"],
            "current_savings_clp": profile["current_savings_clp"],
            "monthly_debt_payments_clp": profile.get("monthly_debt_payments_clp", 0),
            "dependents": profile.get("dependents", 0),
            "willingness_score": 65,
            "knowledge_score": 55,
        },
    )
    risk_profile = outputs["risk_profiler"].get("result", {}).get("risk_profile", "moderate")
    monthly_savings = max(0, profile["monthly_income_clp"] - profile["monthly_expenses_clp"])
    first_goal = goals[0] if goals else None
    horizon_years = max(first_goal.get("target_years", 10), 3) if first_goal else 10

    outputs["optimize_portfolio"] = _run_bridge(
        bridge_script,
        args.mcp_url,
        "optimize_portfolio",
        {
            "risk_profile": risk_profile,
            "investment_amount_clp": max(profile["current_savings_clp"], monthly_savings * 6),
            "time_horizon_years": horizon_years,
            "include_apv": True,
        },
    )
    expected_return = outputs["optimize_portfolio"].get("result", {}).get("expected_annual_return", 0.06)
    expected_volatility = outputs["optimize_portfolio"].get("result", {}).get("expected_annual_volatility", 0.12)

    outputs["monte_carlo_projection"] = _run_bridge(
        bridge_script,
        args.mcp_url,
        "monte_carlo_projection",
        {
            "initial_savings_clp": profile["current_savings_clp"],
            "annual_contribution_clp": monthly_savings * 12,
            "mean_annual_return": expected_return,
            "annual_volatility": expected_volatility,
            "years": horizon_years,
            "simulations": 1000,
            "seed": 42,
        },
    )
    outputs["apv_regime_optimizer"] = _run_bridge(
        bridge_script,
        args.mcp_url,
        "apv_regime_optimizer",
        {
            "monthly_income_clp": profile["monthly_income_clp"],
            "monthly_apv_contribution_clp": max(monthly_savings * 0.2, 100000),
        },
    )
    outputs["tax_impact_calculator"] = _run_bridge(
        bridge_script,
        args.mcp_url,
        "tax_impact_calculator",
        {
            "monthly_income_clp": profile["monthly_income_clp"],
            "annual_apv_contribution_clp": max(monthly_savings * 12 * 0.2, 1200000),
        },
    )
    outputs["action_plan_generator"] = _run_bridge(
        bridge_script,
        args.mcp_url,
        "action_plan_generator",
        {
            "age": profile["age"],
            "monthly_income_clp": profile["monthly_income_clp"],
            "monthly_expenses_clp": profile["monthly_expenses_clp"],
            "current_savings_clp": profile["current_savings_clp"],
            "risk_profile": risk_profile,
            "goals_json": json.dumps(goals, ensure_ascii=True),
            "user_id": f"openclaw-{scenario['name']}",
        },
    )

    summary = {
        "scenario": scenario["name"],
        "tool_statuses": {name: body.get("status") for name, body in outputs.items()},
        "financial_skillset_version": outputs["action_plan_generator"].get("financial_skillset_version"),
        "outputs": outputs,
    }

    output_text = json.dumps(summary, ensure_ascii=True, indent=2)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(output_text, encoding="utf-8")
    print(output_text)


if __name__ == "__main__":
    main()
