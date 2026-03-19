# Python 3.10 slim version (Debian based)
FROM python:3.10-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/src

# Install system dependencies for Azure AI Speech SDK and networking
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    libssl-dev \
    libasound2 \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /app

# Install dependencies
# Note: Grep -v is used to exclude windows-specific pywin32 which would fail on Linux
COPY requirements.txt .
RUN grep -v "pywin32" requirements.txt > requirements-docker.txt && \
    pip install --no-cache-dir -r requirements-docker.txt

# Copy source code and default directories
COPY src/ ./src/
COPY docs/ ./docs/

# Create output directory
RUN mkdir -p output/audio

# Default entrypoint
ENTRYPOINT ["python", "src/main.py"]
