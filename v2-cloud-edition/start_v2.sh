#!/usr/bin/env bash
# ==============================================================================
# AirKitchen Sales Dashboard V2 — Cloud Edition Launcher
# ==============================================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "======================================================="
echo "  Starting AirKitchen Sales Dashboard V2 (Cloud)"
echo "======================================================="

# Load environment variables if .env exists
if [ -f ".env" ]; then
    echo "[INFO] Loading configuration from .env..."
    export $(grep -v '^#' .env | xargs)
fi

# Activate Python virtual environment if it exists
if [ -d "venv" ]; then
    echo "[INFO] Activating virtual environment..."
    source venv/bin/activate
fi

# Set default cloud values if not already defined
export HOST="${HOST:-0.0.0.0}"
export PORT="${PORT:-5000}"
export HEADLESS="${HEADLESS:-true}"
export NO_BROWSER="${NO_BROWSER:-true}"

echo "[INFO] Host: $HOST:$PORT | Headless: $HEADLESS | Dry-Run: ${DRY_RUN:-true}"

# Check if headed execution with Xvfb is requested
if [ "$HEADLESS" = "false" ] && command -v xvfb-run &> /dev/null; then
    echo "[INFO] Running with Xvfb Virtual Framebuffer (headed simulation)..."
    exec xvfb-run -a --server-args="-screen 0 1920x1080x24" python web_app.py
else
    exec python web_app.py
fi
