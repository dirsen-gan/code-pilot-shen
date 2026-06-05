# Code Pilot Backend — production image
# Built with Python 3.11-slim for a small, secure base.
FROM python:3.11-slim

# Set timezone to Asia/Shanghai for log readability.
ENV TZ=Asia/Shanghai \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Build deps for chromadb / sqlite native bits.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        gcc g++ libsqlite3-0 ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps first so they get layered/cached separately.
COPY requirements.txt .
RUN pip install -i https://pypi.tuna.tsinghua.edu.cn/simple \
    -r requirements.txt

# Copy application code (vector DB and SQLite mounted via volumes).
COPY app/ ./app/
COPY static/ ./static/
COPY data/ ./data/
COPY scripts/ ./scripts/

EXPOSE 8000

# Healthcheck: backend reports its provider once ready.
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
