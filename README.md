# Python Project Template

This repository is a reusable Python 3.12+ template for data, ML, analytics, or backend workloads.

It uses:
- UV for dependency management
- Hydra for runtime configuration
- Pydantic Settings for environment variables
- Docker for reproducible execution

Repository-wide engineering instructions live in [AGENTS.md](AGENTS.md).

## Project Layout

```bash
project_root/
├── src/
│   ├── config/            # Hydra YAML configuration
│   │   └── default.yaml
│   ├── data/              # Lightweight sample/reference data
│   ├── models/            # Domain and data models
│   ├── settings.py        # Environment settings (Pydantic)
│   └── main.py            # Application entrypoint
├── .env.example           # Environment variable template
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── pyproject.toml
├── uv.lock
├── AGENTS.md
└── README.md
```

## Prerequisites

- Python 3.12+
- [UV](https://github.com/astral-sh/uv)
- Docker (or compatible engine)

## Setup

1. Install dependencies:
   ```bash
   UV_CACHE_DIR=.uv_cache uv sync --python 3.12
   ```

2. Create local env file:
   ```bash
   cp .env.example .env
   ```

3. Edit `.env` values for your local environment.

## Environment Variables

Current template variables:
- `ENV`: runtime environment label (`local`, `dev`, `prod`, etc.)
- `APP_NAME`: app/service name for logs and runtime context
- `PUBLIC_ENV_VARIABLE`: non-sensitive config example
- `SECRET_ENV_VARIABLE`: sensitive config example

## Run

```bash
make run
```

Useful commands:
- `make build`
- `make lint`
- `make typecheck`
- `make test`

## Development Notes

- Keep external integrations out of `main.py`; wire them through dedicated modules when needed.
- Keep Hydra YAML focused on internal project structure.
- Keep secrets in `.env` or runtime-managed env vars; never commit secrets.
- Update both [AGENTS.md](AGENTS.md) and this README when project conventions change.

## Troubleshooting

- If dependencies drift, run `uv sync --python 3.12` again.
- If type checks fail, run `make typecheck` and fix strict typing errors before merging.
- If lint fails, run `make lint` and address violations directly.
