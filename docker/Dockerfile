FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy dependency files
COPY pyproject.toml .

# Install Python dependencies
RUN uv sync --no-dev

# Copy application code
COPY . .

# Create data directories
RUN mkdir -p data/raw data/processed data/parquet

# Expose ports
EXPOSE 8501

# Default command (can be overridden)
CMD ["uv", "run", "python", "run.py", "--mode", "both"]
