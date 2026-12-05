FROM ghcr.io/astral-sh/uv:0.12.19 AS uv
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH"

COPY --from=uv /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY alembic.ini ./
COPY app/ app/
COPY migrations/ migrations/
COPY seed/ seed/

CMD ["sh", "-c", "alembic upgrade head && python -m seed.seed_locations && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
