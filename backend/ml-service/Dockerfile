FROM python:3.9-slim

RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Upgrade pip first for better dependency resolution
RUN pip install --upgrade pip

# Copy requirements separately for layer caching
COPY requirements.txt .

# Install with timeout/retry flags to handle slow networks and large packages
RUN pip install \
    --default-timeout=1000 \
    --retries=10 \
    --no-cache-dir \
    -r requirements.txt

# Copy application code after dependencies are cached
COPY . .

EXPOSE 8000

# Healthcheck so Docker Compose knows when the service is truly ready
HEALTHCHECK CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
