# syntax=docker/dockerfile:1
FROM python:3.14-slim AS base
COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /uvx /bin/
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH=/opt/venv/bin:$PATH
WORKDIR /app
COPY pyproject.toml uv.lock ./

# Development: includes ruff and ty; source code is mounted by docker compose.
FROM base AS dev
RUN uv sync --locked
COPY . .

# Production: runtime dependencies only, non-root, static files collected.
FROM base AS prod
RUN uv sync --locked --no-dev
COPY . .
RUN SECRET_KEY=collectstatic-only python manage.py collectstatic --noinput \
    && useradd --system --create-home app && chown -R app media-root
USER app
EXPOSE 8000
CMD ["gunicorn", "ecom.wsgi", "--bind", "0.0.0.0:8000", "--workers", "3", "--log-file", "-"]
