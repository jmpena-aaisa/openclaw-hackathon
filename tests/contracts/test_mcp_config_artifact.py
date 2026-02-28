from __future__ import annotations

import json
from pathlib import Path


def test_claude_desktop_example_config_is_valid_json() -> None:
    cfg_path = Path("src/financial_skillset/interfaces/mcp/claude_desktop_config.example.json")
    data = json.loads(cfg_path.read_text(encoding="utf-8"))

    assert "mcpServers" in data
    assert "financial-skillset" in data["mcpServers"]


def test_fastmcp_config_contains_source_entrypoint() -> None:
    cfg_path = Path("fastmcp.json")
    data = json.loads(cfg_path.read_text(encoding="utf-8"))

    assert "source" in data
    assert data["source"]["entrypoint"] == "src/financial_skillset/interfaces/mcp/server.py:mcp_app"
