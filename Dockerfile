# ============================================
# Base Stage - Common dependencies
# ============================================
FROM python:3.11-slim AS base

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt /app/

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt


# ============================================
# Development Stage
# ============================================
FROM base AS development

ENV FLASK_ENV=development
ENV PYTHONUNBUFFERED=1

# Install development dependencies
RUN pip install --no-cache-dir \
    pytest \
    pytest-cov \
    pytest-asyncio \
    black \
    ruff \
    mypy

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 5000

# Run with debug reloader
CMD ["python", "-m", "flask", "--app", "app:main", "run", "--host", "0.0.0.0", "--debug", "--reload"]


# ============================================
# Production Stage
# ============================================
FROM base AS production

# Security: Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Security: Drop capabilities
RUN setcap 'cap_net_bind_service=+ep /usr/local/bin/python3.11'

# Environment variables
ENV PYTHONUNBUFFERED=1 \
    FLASK_ENV=production \
    PYTHONDONTWRITEBYTECODE=1

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:5000/api/v1/analyze/health || exit 1

# Execute with gunicorn
CMD ["gunicorn", \
     "--bind", "0.0.0.0:5000", \
     "--workers", "4", \
     "--worker-class", "sync", \
     "--worker-connections", "1000", \
     "--max-requests", "1000", \
     "--max-requests-jitter", "50", \
     "--timeout", "120", \
     "--keep-alive", "5", \
     "--access-logfile", "-", \
     "--error-logfile", "-", \
     "--log-level", "info", \
     "app:main"]


# ============================================
# Testing Stage
# ============================================
FROM base AS testing

# Install test dependencies
RUN pip install --no-cache-dir \
    pytest \
    pytest-cov \
    pytest-asyncio \
    httpx \
    safety \
    bandit

# Copy test files
COPY pytest.ini /app/
COPY tests/ /app/tests/

# Run tests
CMD ["pytest", "tests/", "-v", "--cov=marketai", "--cov-report=term-missing"]


# ============================================
# Builder Stage - For cache optimization
# ============================================
FROM python:3.11-slim AS builder

WORKDIR /app

# Install build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Build Python extensions
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Create cache layer
FROM base
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages