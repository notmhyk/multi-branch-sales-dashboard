# Multi-architecture base image supporting both x86_64 and ARM64 (aarch64)
FROM mcr.microsoft.com/playwright/python:v1.45.0-jammy

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    HEADLESS=true \
    HOST=0.0.0.0 \
    PORT=5000 \
    NO_BROWSER=true \
    TZ=Asia/Manila

# Set working directory
WORKDIR /app

# Install system dependencies (tzdata for Manila time)
RUN apt-get update && apt-get install -y --no-install-recommends \
    tzdata \
    curl \
    && ln -fs /usr/share/zoneinfo/Asia/Manila /etc/localtime \
    && dpkg-reconfigure --frontend noninteractive tzdata \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Copy dependency definition and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright Chromium browser and OS dependencies
RUN playwright install chromium

# Copy application source code
COPY . .

# Create volume mount points for persistent profiles and data logs
RUN mkdir -p browser_profiles logs
VOLUME ["/app/browser_profiles", "/app/logs"]

# Expose Flask web dashboard port
EXPOSE 5000

# Health check against the /api/health endpoint
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD curl -f http://localhost:5000/api/health || exit 1

# Start V2 Cloud Application
CMD ["python", "web_app.py"]
