from __future__ import annotations

import argparse
import csv
import io
from pathlib import Path

from pydantic import BaseModel


class RecommendationPacket(BaseModel):
    summary: str
    recommendations: list[str]
    next_actions: list[str]


class ActionPlanResult(BaseModel):
    packet: RecommendationPacket
    user_id: str
    goal_count: int
    risk_profile: str


class ActionPlanToolPayload(BaseModel):
    tool_name: str
    status: str
    result: ActionPlanResult


def _render_csv(payload: ActionPlanToolPayload) -> str:
    rows: list[tuple[str, str]] = [
        ("summary", payload.result.packet.summary),
        ("user_id", payload.result.user_id),
        ("goal_count", str(payload.result.goal_count)),
        ("risk_profile", payload.result.risk_profile),
    ]
    for idx, text in enumerate(payload.result.packet.recommendations, start=1):
        rows.append((f"recommendation_{idx}", text))
    for idx, text in enumerate(payload.result.packet.next_actions, start=1):
        rows.append((f"next_action_{idx}", text))

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["key", "value"])
    writer.writerows(rows)
    return buffer.getvalue()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    payload = ActionPlanToolPayload.model_validate_json(args.input.read_text(encoding="utf-8"))
    if payload.status != "ok":
        raise ValueError("Action plan CSV export requires a successful MCP tool payload.")

    csv_text = _render_csv(payload)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(csv_text, encoding="utf-8")


if __name__ == "__main__":
    main()
