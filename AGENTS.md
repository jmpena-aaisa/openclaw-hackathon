# AGENTS.md — Universal Project Development Guide

This document defines how coding agents and developers should build, test, and extend Python projects in this repository. It follows the [AGENTS.md specification](https://github.com/openai/agents.md).

## 1. Project Overview

- Language: Python 3.12+
- Core stack: Docker, UV, Hydra, Pydantic Settings
- Purpose: reproducible and secure development workflow for data, web, ML, or analytics projects
- Deployment targets: any Docker-compatible runtime

## 2. Repository Structure

```bash
project_root/
├── src/
│   ├── config/            # Hydra YAML configuration
│   │   └── default.yaml
│   ├── models/            # data and domain models
│   ├── data/              # lightweight sample data
│   ├── settings.py        # pydantic settings
│   └── main.py            # main entry point
├── .env.example           # environment template
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── pyproject.toml
├── README.md
└── AGENTS.md
```

Notes:
- Never version large datasets in git.
- Keep external connectors in dedicated modules when needed, not in `main.py`.

## 3. Environment Setup

### Dependency Management (UV)

```bash
uv init
uv add pydantic pydantic-settings hydra-core loguru
uv add --dev pytest ruff mypy black
```

`pyproject.toml` baseline:

```toml
[tool.uv]
python = "3.12"

[tool.ruff]
line-length = 100

[tool.mypy]
strict = true

[project]
dependencies = [
  "pydantic>=2.6",
  "pydantic-settings>=2.0",
  "hydra-core>=1.3",
  "loguru>=0.7"
]

optional-dependencies.dev = [
  "pytest",
  "ruff",
  "mypy",
  "black"
]
```

### Environment Variables

- Define local variables in `.env` (never commit it).
- Keep `.env*` ignored in `.gitignore`.
- Use environment variables for runtime context and secrets.
- Keep Hydra focused on internal project structure.

Example `.env.example`:

```bash
ENV=local
APP_NAME=kyc
PUBLIC_ENV_VARIABLE=your-public-variable
SECRET_ENV_VARIABLE=your-secret-variable
```

### Pydantic Settings Example

```python
from pydantic import SecretStr
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    env: str = "local"
    app_name: str = "kyc"
    public_env_variable: str | None = None
    secret_env_variable: SecretStr | None = None

    class Config:
        env_file = ".env"

settings = Settings()
```

### Hydra Configuration Example

```yaml
defaults:
  - _self_

app:
  name: kyc

storage:
  datasets:
    sample_input: data/samples/input
    sample_output: data/samples/output
```

## 4. Docker Configuration

Dockerfile baseline:

```dockerfile
FROM python:3.12-slim AS base

WORKDIR /app
ENV PYTHONUNBUFFERED=1

COPY pyproject.toml uv.lock ./
RUN pip install 'uv==0.4.30' && uv sync --frozen --python 3.12

COPY src/ ./src/

ENV VIRTUAL_ENV=/app/.venv
ENV PATH="/app/.venv/bin:${PATH}"

ENTRYPOINT ["python", "-m", "src.main"]
```

Optional `docker-compose.yml` local pattern:

```yaml
services:
  app:
    build: .
    env_file: .env
    volumes:
      - ./src:/app/src
```

## 5. Makefile Commands

```makefile
.PHONY: build run test lint typecheck

build:
	docker build -t project_app .

run:
	docker compose run --rm app

test:
	uv run pytest -v

lint:
	uv run ruff check src

typecheck:
	uv run mypy src
```

## 6. Testing & Quality Standards

- Unit tests: `pytest` (optional unless user requests tests)
- Linting: `ruff`
- Type checking: `mypy`
- Formatting: `black`

Run:

```bash
make lint
make test
make typecheck
```

## 7. Git & CI/CD Workflow

- Branch naming: `feature/<name>` or `fix/<name>`
- PR checks should include:
  - `ruff`
  - `mypy`
  - `pytest`
- CI/CD should build/test Docker images before publishing.

## 8. .gitignore Baseline

```gitignore
__pycache__/
*.pyc
*.pyo
*.pyd
.env
.env.*
venv/
.DS_Store
.ipynb_checkpoints/
__cache__/
*.log
/data/
/tests/__pycache__/
.idea/
.vscode/
*.egg-info/
```

## 9. Coding Conventions

- Follow [PEP 8](https://peps.python.org/pep-0008/)
- Require type annotations for methods/functions
- Use `loguru` or `structlog` for logging
- Keep runtime config in Hydra and environment variables, not hardcoded values
- Keep `README.md` and `AGENTS.md` aligned whenever standards change

## References

- [AGENTS.md Specification](https://github.com/openai/agents.md)
- [Hydra Documentation](https://hydra.cc/docs/intro/)
- [Pydantic Settings](https://docs.pydantic.dev/latest/)
- [UV Package Manager](https://github.com/astral-sh/uv)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)
