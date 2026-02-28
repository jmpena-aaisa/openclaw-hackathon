from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from pydantic import BaseModel
from pydantic import Field


class ScenarioGoal(BaseModel):
    name: str
    target_amount_clp: float = Field(gt=0)
    target_years: int = Field(gt=0)
    priority: int


class ScenarioProfile(BaseModel):
    age: int
    monthly_income_clp: float
    monthly_expenses_clp: float
    current_savings_clp: float


class ScenarioInput(BaseModel):
    name: str
    profile: ScenarioProfile
    goals: list[ScenarioGoal]


class DashboardInput(BaseModel):
    scenario: ScenarioInput
    outputs: dict[str, dict[str, Any]]


def _render_markdown(payload: DashboardInput) -> str:
    lines = [
        f"# Dashboard: {payload.scenario.name}",
        "",
        "## Profile",
        f"- Age: {payload.scenario.profile.age}",
        f"- Monthly income (CLP): {payload.scenario.profile.monthly_income_clp:,.0f}",
        f"- Monthly expenses (CLP): {payload.scenario.profile.monthly_expenses_clp:,.0f}",
        f"- Current savings (CLP): {payload.scenario.profile.current_savings_clp:,.0f}",
        "",
        "## Goals",
    ]
    for goal in payload.scenario.goals:
        lines.append(
            f"- {goal.name}: {goal.target_amount_clp:,.0f} CLP in {goal.target_years} years (priority {goal.priority})"
        )

    lines.extend(["", "## Tool Status"])
    for tool_name, output in payload.outputs.items():
        lines.append(f"- {tool_name}: {output.get('status', 'unknown')}")

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    payload = DashboardInput.model_validate_json(args.input.read_text(encoding="utf-8"))
    markdown = _render_markdown(payload)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(markdown, encoding="utf-8")


if __name__ == "__main__":
    main()
