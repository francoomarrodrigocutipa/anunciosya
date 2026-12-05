FROM node:22-alpine AS frontend-build

WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
ENV VITE_API_BASE_URL=/api/v1
RUN npm run build


FROM ghcr.io/astral-sh/uv:0.12.19 AS uv


FROM python:3.12-slim AS application

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    ANUNCIOSYA_STATIC_DIR=/app/static

COPY --from=uv /uv /uvx /bin/
WORKDIR /app/backend
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev

COPY backend/ ./
COPY --from=frontend-build /app/frontend/dist /app/static

EXPOSE 8000

CMD ["sh", "-c", "uv run alembic upgrade head && uv run python -m seed.seed_locations && exec uv run uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
