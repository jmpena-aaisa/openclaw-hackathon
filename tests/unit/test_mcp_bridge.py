from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest


def _bridge_module() -> ModuleType:
    script_path = (
        Path("src")
        / "financial_skillset"
        / "interfaces"
        / "openclaw"
        / "chilean-financial-planner"
        / "scripts"
        / "mcp_bridge.py"
    )
    spec = importlib.util.spec_from_file_location("mcp_bridge", script_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Unable to load mcp_bridge module for tests.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_parse_args_json_from_inline_payload() -> None:
    module = _bridge_module()

    parsed = module.parse_args_json('{"a": 1, "b": "x"}')

    assert parsed == {"a": 1, "b": "x"}


def test_parse_args_json_from_file_payload(tmp_path: Path) -> None:
    module = _bridge_module()
    input_path = tmp_path / "payload.json"
    input_path.write_text('{"goal": "retirement", "years": 20}', encoding="utf-8")

    parsed = module.parse_args_json(f"@{input_path}")

    assert parsed == {"goal": "retirement", "years": 20}


def test_extract_rpc_payload_handles_sse_data() -> None:
    module = _bridge_module()
    sse = "event: message\ndata: {\"result\": {\"structuredContent\": {\"status\": \"ok\"}}}\n\n"

    payload = module.extract_rpc_payload(sse)

    assert payload["result"]["structuredContent"]["status"] == "ok"


def test_decode_tool_result_from_text_content_json() -> None:
    module = _bridge_module()
    payload = {
        "result": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps({"financial_skillset_version": "0.2.0", "status": "ok"}),
                }
            ]
        }
    }

    decoded = module.decode_tool_result(payload)

    assert decoded["financial_skillset_version"] == "0.2.0"
    assert decoded["status"] == "ok"


def test_call_mcp_tool_posts_jsonrpc(monkeypatch: pytest.MonkeyPatch) -> None:
    module = _bridge_module()

    class _DummyResponse:
        def __init__(self) -> None:
            self.text = '{"result": {"structuredContent": {"status": "ok", "financial_skillset_version": "0.2.0"}}}'

        def raise_for_status(self) -> None:
            return

    captured: dict[str, object] = {}

    def _mock_post(url: str, json: dict[str, object], headers: dict[str, str], timeout: float) -> _DummyResponse:
        captured["url"] = url
        captured["json"] = json
        captured["headers"] = headers
        captured["timeout"] = timeout
        return _DummyResponse()

    monkeypatch.setattr(module.requests, "post", _mock_post)

    output = module.call_mcp_tool(
        mcp_url="http://127.0.0.1:3108/mcp",
        tool_name="risk_profiler",
        arguments={"age": 28},
        timeout_seconds=15.0,
    )

    assert output["status"] == "ok"
    assert output["financial_skillset_version"] == "0.2.0"
    assert captured["url"] == "http://127.0.0.1:3108/mcp"
    assert isinstance(captured["json"], dict)
    assert captured["json"]["method"] == "tools/call"
    assert captured["timeout"] == 15.0
