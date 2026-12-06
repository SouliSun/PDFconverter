FROM node:22-bookworm-slim AS frontend-build

WORKDIR /app/frontend
COPY src/pdfconverter/frontend/package.json src/pdfconverter/frontend/package-lock.json ./
RUN npm ci
COPY src/pdfconverter/frontend/ ./
RUN npm run build

FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

RUN apt-get update \
    && apt-get install --no-install-recommends -y \
        libstdc++6 \
        libexpat1 \
        fontconfig \
        fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:0.12.19 /uv /uvx /bin/
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project

COPY src/ ./src/
COPY --from=frontend-build /app/frontend/dist ./src/pdfconverter/frontend/dist/
RUN uv sync --frozen --no-dev \
    && useradd --create-home --uid 10001 app \
    && chown -R app:app /app

ENV PATH="/app/.venv/bin:$PATH"
USER app

EXPOSE 8000
CMD ["uvicorn", "pdfconverter.backend.main:app", "--host", "0.0.0.0", "--port", "8000"]