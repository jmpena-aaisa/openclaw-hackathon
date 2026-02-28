# GCP Connected Project Template

This repository provides a reusable Python 3.12 template for data, ML, or analytics workloads that integrate with Google Cloud Platform. It follows the guidelines laid out in `AGENTS.md`, delivering a container-first workflow with UV-managed dependencies, Hydra configuration, and structured settings.

## Project Layout

```
project_root/
├── credentials/           # Local GCP service-account keys (gitignored)
├── src/                   # Python package
│   ├── config/            # Hydra configuration files
│   ├── connections/       # External integrations (GCP, APIs, DBs)
│   ├── data/              # Lightweight sample data (never large datasets)
│   ├── models/            # Domain/data models
│   └── main.py            # Application entrypoint
├── docker-compose.yml     # Local runtime with credentials volume
├── Dockerfile             # Production-ready container definition
├── Makefile               # Common developer tasks
├── pyproject.toml         # UV + project metadata
├── uv.lock                # Locked dependency graph
├── .env.example           # Local environment template
└── README.md              # This document
```

## Prerequisites

- Python 3.12+ (for UV and local tooling)
- [UV](https://github.com/astral-sh/uv) (dependency & environment manager)
- Docker Desktop (or a compatible engine)
- (Optional) `pipx` if you manage `uv` via `pipx install uv`

## First-Time Setup

1. **Install dependencies**  
   ```bash
   UV_CACHE_DIR=.uv_cache uv sync --python 3.12
   ```

2. **Prepare environment variables**  
   Copy `.env.example` to `.env` and adjust values to match your project.
   ```bash
   cp .env.example .env
   ```
   Required keys:
   - `ENV`: runtime environment label (`local`, `dev`, etc.).
   - `GCP_PROJECT`: Google Cloud project ID.
   - `BUCKET_NAME`: Default Cloud Storage bucket to interact with.
   - `GOOGLE_APPLICATION_CREDENTIALS`: Path to the service-account key inside the container (default `/app/credentials/service-account.json`).

3. **Add credentials securely**  
   Place your service-account JSON under `credentials/` (e.g. `credentials/service-account.json`). This directory is gitignored and mounted read-only into the container.

## Running the Application

For local runs the Makefile proxies to Docker Compose, ensuring the credentials volume is mounted:

```bash
make run
```

This builds the image (if needed), runs `python -m src.main`, and lists objects in the configured Cloud Storage bucket beneath the prefix defined in `src/config/default.yaml`.

Useful additional commands:

- `make build` – build the Docker image manually.
- `make lint` – run `ruff` against `src/`.
- `make typecheck` – run `mypy` with strict settings.
- `make test` – execute the pytest suite (when present).

## Development Workflow

- **Dependency management:** Use UV via the provided `pyproject.toml`/`uv.lock`. Add packages with `uv add <pkg>` and remember to commit the updated lock file.
- **Code style:** Follow PEP 8, leverage `black` for formatting, `ruff` for linting, and `mypy` for static typing (strict mode). The `loguru` logger is the default logging utility.
- **Configuration:** Use environment variables (loaded via `src/settings.py`) for external context like project IDs and bucket names. Hydra YAMLs in `src/config/` capture internal structure—dataset prefixes, folder layout, feature flags—so behaviour stays deterministic across environments.
- **Secrets:** Never commit credentials. Store service-account keys under `credentials/` and reference them with `GOOGLE_APPLICATION_CREDENTIALS`.
- **Data files:** Only commit lightweight reference data. Larger datasets should live in cloud storage or mounted volumes.

## Local Iteration Tips

- Modify code and rerun `make run` to test changes via Docker with the same environment the service expects in production.
- For quicker inner-loop testing you can run modules directly with `uv run python -m src.main`, provided your local environment exports `GOOGLE_APPLICATION_CREDENTIALS` pointing to the credentials file.
- Keep `uv sync` up to date after editing dependencies to ensure the lock file represents the current environment.

## Conventions & Standards

- Type everything; no untyped functions.
- Keep modules small and purposeful: configuration in `config/`, connectors in `connections/`, domain logic in `models/` or new packages as required.
- Prefer dependency injection or configuration-driven wiring over hardcoding.
- Update `AGENTS.md` when repository-wide practices evolve so future projects inherit consistent guidance.

## Troubleshooting

- **Missing credentials:** Ensure the JSON file exists under `credentials/` and the `.env` path points to `/app/credentials/<file>.json`.
- **Authentication errors:** Verify the service account has `storage.objects.list` permission on the target bucket.
- **UV errors:** If encountering macOS SystemConfiguration issues, downgrade to `uv 0.4.x` via `pipx install 'uv==0.4.*'` or use the latest stable release outside restricted environments.

Happy building!
