# Dockerfile
FROM node:22-slim AS frontend-builder
WORKDIR /build/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AXIOMFORGE_FRONTEND_DIST=/app/frontend/dist \
    AXIOMFORGE_DB_PATH=/app/data/axiomforge.db \
    AXIOMFORGE_TRUST_PROXY=true \
    PORT=8000

WORKDIR /app
COPY backend/pyproject.toml /app/backend/pyproject.toml
COPY backend/axiomforge /app/backend/axiomforge
RUN pip install --no-cache-dir /app/backend
COPY --from=frontend-builder /build/frontend/dist /app/frontend/dist
RUN mkdir -p /app/data

EXPOSE 8000
CMD sh -c "uvicorn axiomforge.api.app:create_app --factory --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"
