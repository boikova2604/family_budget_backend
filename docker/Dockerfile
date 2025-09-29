# syntax=docker/dockerfile:1.7-labs

# Builder stage: use official uv image bundled with Python 3.13
FROM ghcr.io/astral-sh/uv:python3.13-bookworm AS builder

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1

WORKDIR /app

# Optional: build tooling only in builder to handle rare cases without wheels
RUN --mount=type=cache,target=/var/cache/apt \
    --mount=type=cache,target=/var/lib/apt \
    apt-get update && \
    apt-get install -y --no-install-recommends \
      build-essential \
      gcc \
      libffi-dev \
      libssl-dev && \
    rm -rf /var/lib/apt/lists/*

# First, install dependencies to leverage Docker layer caching
COPY --link pyproject.toml ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --no-dev

# Now add application source
COPY --link src ./src

# Optionally precompile project bytecode for faster cold starts
RUN python -m compileall -q /app/src


# Runtime stage: minimal image with uv + Python 3.13, only app and deps
FROM ghcr.io/astral-sh/uv:python3.13-bookworm AS runtime

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app/src

# Create non-root user
RUN groupadd -g 10001 app && \
    useradd -u 10001 -g app -m -s /usr/sbin/nologin app

# Copy virtualenv and application code from builder, owned by non-root user
COPY --from=builder --link --chown=app:app /app/.venv /app/.venv
COPY --from=builder --link --chown=app:app /app/src /app/src

USER app:app

EXPOSE 8001

CMD ["uvicorn", "main:app", \
     "--host", "0.0.0.0", \
     "--port", "8001", \
     "--workers", "12", \
     "--loop", "uvloop", \
     "--http", "httptools", \
     "--timeout-keep-alive", "65", \
     "--limit-concurrency", "10", \
     "--access-log", \
     "--proxy-headers", \
     "--forwarded-allow-ips", "*"]

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8001/health || exit 1
