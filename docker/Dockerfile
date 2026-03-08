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

# Test stage: same as builder but with dev deps and tests (for make test-docker)
FROM builder AS test
ENV PYTHONPATH=/app/src
COPY --link tests ./tests
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --dev
WORKDIR /app
CMD ["uv", "run", "pytest", "tests/", "-v", "--no-cov"]


# Runtime stage: minimal image with uv + Python 3.13, only app and deps
FROM ghcr.io/astral-sh/uv:python3.13-bookworm AS runtime

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH" \
    PYTHONPATH="/app/src"

WORKDIR /app

# Create non-root user
RUN groupadd -g 10001 app && \
    useradd -u 10001 -g app -m -s /usr/sbin/nologin app

# Copy virtualenv and application code from builder, owned by non-root user
COPY --from=builder --link --chown=10001:10001 /app/.venv /app/.venv
COPY --from=builder --link --chown=10001:10001 /app/src /app/src

# Create entrypoint script inline to avoid Windows CRLF issues
RUN printf '#!/bin/sh\nset -e\necho "Running database migrations..."\npython src/scripts/migrate.py upgrade head\necho "Starting application..."\nexec "$@"\n' > /app/entrypoint.sh && \
    chmod +x /app/entrypoint.sh && \
    chown 10001:10001 /app/entrypoint.sh

USER app:app

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]

CMD ["uvicorn", "src.main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--workers", "1", \
     "--loop", "uvloop", \
     "--http", "httptools", \
     "--timeout-keep-alive", "65", \
     "--limit-concurrency", "2000", \
     "--access-log", \
     "--proxy-headers", \
     "--forwarded-allow-ips", "*"]

