from __future__ import annotations

from pathlib import Path


def test_openclaw_skill_manifest_contains_key_tools() -> None:
    skill_path = Path("src/financial_skillset/interfaces/openclaw/chilean-financial-planner/SKILL.md")
    content = skill_path.read_text(encoding="utf-8")

    assert "name: chilean-financial-planner-bundle" in content
    assert "risk_profiler" in content
    assert "action_plan_generator" in content
    assert "Execution Order (Strict)" in content
    assert "Call MCP tools first" in content
    assert "Never run arbitrary commands or scripts outside the explicit whitelist" in content


def test_openclaw_skill_package_has_release_artifacts() -> None:
    base = Path("src/financial_skillset/interfaces/openclaw/chilean-financial-planner")
    assert (base / "README.md").exists()
    assert (base / "EXAMPLES.md").exists()
    assert (base / "CONTRACT.md").exists()
    assert (base / "CHANGELOG.md").exists()
    assert (base / "scripts" / "mcp_bridge.py").exists()
    assert (base / "scripts" / "run_financial_planner_flow.py").exists()
    assert (base / "scripts" / "render_projection_chart.py").exists()
    assert (base / "scripts" / "export_action_plan_csv.py").exists()
    assert (base / "scripts" / "build_goal_dashboard.py").exists()
