@echo off
title AirKitchen — Install Python Dependencies on Cloud VM
echo ================================================================
echo  AirKitchen Sales Dashboard — Dependency Installer
echo  Run this once on a fresh Windows Server VM after installing Python
echo ================================================================
echo.

:: Verify Python is installed
python --version
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.x (64-bit) from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

echo.
echo [Step 1] Installing Flask (web framework)...
pip install flask

echo.
echo [Step 2] Installing Playwright (browser automation)...
pip install playwright

echo.
echo [Step 3] Downloading Playwright Chromium browser...
playwright install chromium

echo.
echo [Step 4] Installing requests (HTTP client for Google Sheets)...
pip install requests

echo.
echo [Step 5] Installing PyQt5 (optional — for gui_app.py)...
pip install PyQt5

echo.
echo [Step 6] Verifying Playwright Chromium works...
python -c "from playwright.sync_api import sync_playwright; p=sync_playwright().start(); b=p.chromium.launch(); print('[OK] Playwright Chromium launches successfully.'); b.close(); p.stop()"

echo.
echo ================================================================
echo  All dependencies installed successfully!
echo  You can now run: python web_app.py
echo ================================================================
pause
