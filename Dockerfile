FROM python:3.12-slim AS base

WORKDIR /app

ENV PYTHONUNBUFFERED=1

COPY pyproject.toml uv.lock ./

RUN pip install 'uv==0.4.30' && uv sync --frozen --python 3.12

COPY src/ ./src/

ENV VIRTUAL_ENV=/app/.venv
ENV PATH="/app/.venv/bin:${PATH}"

ENTRYPOINT ["python", "-m", "src.main"]
