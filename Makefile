.PHONY: run-mcp mcp-inspect mcp-smoke lint typecheck test skill-check skill-build skill-publish

CLAWHUB_CMD = npx --yes clawhub@latest
SKILL_DIR = src/financial_skillset/interfaces/openclaw/chilean-financial-planner
MCP_URL ?= http://127.0.0.1:3108/mcp
SCENARIO ?= chile_young_professional

run-mcp:
	uv sync --python 3.12 --extra mcp
	FINANCIAL_SKILLSET_MCP_TRANSPORT=streamable-http \
	FINANCIAL_SKILLSET_MCP_HOST=0.0.0.0 \
	FINANCIAL_SKILLSET_MCP_PORT=3108 \
	FINANCIAL_SKILLSET_MCP_PATH=/mcp \
	FINANCIAL_SKILLSET_MCP_STATELESS_HTTP=true \
	PYTHONPATH=src uv run python -m financial_skillset.interfaces.mcp.server

mcp-inspect:
	@mkdir -p .fastmcp
	@test -x .venv/bin/fastmcp || { echo "Missing .venv/bin/fastmcp. Run: uv sync --python 3.12 --extra mcp"; exit 1; }
	PYTHONPATH=src .venv/bin/fastmcp inspect src/financial_skillset/interfaces/mcp/server.py:mcp_app --format fastmcp --output .fastmcp/start.json

mcp-smoke:
	@test -x .venv/bin/python || { echo "Missing .venv/bin/python. Run: uv sync --python 3.12 --extra mcp"; exit 1; }
	PYTHONPATH=src .venv/bin/python -m financial_skillset.interfaces.mcp.scenario_smoke --scenario $(SCENARIO) --mcp-url $(MCP_URL)

lint:
	uv run ruff check src tests

typecheck:
	uv run mypy

test:
	PYTHONPATH=src uv run pytest -v tests

skill-check:
	@test -x .venv/bin/pytest || { echo "Missing .venv/bin/pytest. Run: uv sync --python 3.12 --extra mcp"; exit 1; }
	PYTHONPATH=src .venv/bin/pytest -v tests/contracts/test_mcp_config_artifact.py tests/contracts/test_openclaw_skill_package.py tests/unit/test_error_contracts.py tests/unit/test_mcp_bridge.py

skill-build:
	@echo "Running MCP+Skill preflight checks."
	$(MAKE) skill-check
	$(MAKE) mcp-inspect
	@curl -sS -o /dev/null $(MCP_URL) || { echo "MCP server is not reachable at $(MCP_URL). Start it with 'make run-mcp' in another terminal."; exit 1; }
	$(MAKE) mcp-smoke

skill-publish:
	@$(CLAWHUB_CMD) whoami >/dev/null 2>&1 || { echo "Not logged into ClawHub. Run: npx --yes clawhub@latest login"; exit 1; }
	cd $(SKILL_DIR) && $(CLAWHUB_CMD) --no-input publish .
