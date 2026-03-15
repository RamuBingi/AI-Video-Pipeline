FROM python:3.11-slim

WORKDIR /app

# System dependencies for FFmpeg, Playwright, and Chromium
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    gcc \
    libpq-dev \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

# Set Playwright to use system Chromium
ENV PLAYWRIGHT_BROWSERS_PATH=/usr/bin
ENV CHROMIUM_PATH=/usr/bin/chromium

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers
RUN playwright install chromium

COPY . .

# Default command: start Celery worker
CMD ["celery", "-A", "worker", "worker", "--loglevel=info", "--concurrency=2"]
