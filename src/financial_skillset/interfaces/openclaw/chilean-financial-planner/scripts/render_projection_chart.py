from __future__ import annotations

import argparse
import json
from pathlib import Path

from pydantic import BaseModel
from pydantic import Field


class ProjectionResult(BaseModel):
    years: int = Field(gt=0)
    percentile_10: list[float]
    percentile_25: list[float]
    percentile_50: list[float]
    percentile_75: list[float]
    percentile_90: list[float]


class ProjectionToolPayload(BaseModel):
    tool_name: str
    status: str
    result: ProjectionResult


def _build_chart_spec(payload: ProjectionToolPayload) -> dict[str, object]:
    years = list(range(payload.result.years + 1))
    return {
        "chart_type": "line-band",
        "title": "Monte Carlo Projection (P10-P90)",
        "x": years,
        "series": {
            "p10": payload.result.percentile_10,
            "p25": payload.result.percentile_25,
            "p50": payload.result.percentile_50,
            "p75": payload.result.percentile_75,
            "p90": payload.result.percentile_90,
        },
        "source_tool": payload.tool_name,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    payload = ProjectionToolPayload.model_validate_json(args.input.read_text(encoding="utf-8"))
    if payload.status != "ok":
        raise ValueError("Projection artifact script requires a successful MCP tool payload.")

    chart_spec = _build_chart_spec(payload)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(chart_spec, indent=2, ensure_ascii=True), encoding="utf-8")


if __name__ == "__main__":
    main()
