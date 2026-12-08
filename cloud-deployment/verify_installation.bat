@echo off
title AirKitchen — Installation Verification Check
echo ================================================================
echo  AirKitchen Sales Dashboard — Installation Verifier
echo  Runs safe, non-destructive checks on the cloud VM setup
echo ================================================================
echo.

set PASS=0
set FAIL=0

:: Check Python
echo [CHECK 1] Python installation...
python --version >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   PASS: Python found.
    set /a PASS+=1
) else (
    echo   FAIL: Python not found. Install from python.org
    set /a FAIL+=1
)

:: Check Flask
echo [CHECK 2] Flask installation...
python -c "import flask; print('Flask', flask.__version__)" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   PASS: Flask is installed.
    set /a PASS+=1
) else (
    echo   FAIL: Flask not installed. Run: pip install flask
    set /a FAIL+=1
)

:: Check Playwright
echo [CHECK 3] Playwright installation...
python -c "import playwright" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   PASS: Playwright is installed.
    set /a PASS+=1
) else (
    echo   FAIL: Playwright not installed. Run: pip install playwright
    set /a FAIL+=1
)

:: Check requests
echo [CHECK 4] Requests library...
python -c "import requests; print('requests', requests.__version__)" >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   PASS: requests is installed.
    set /a PASS+=1
) else (
    echo   FAIL: requests not installed. Run: pip install requests
    set /a FAIL+=1
)

:: Check config.json
echo [CHECK 5] config.json exists...
if exist "..\config.json" (
    echo   PASS: config.json found.
    set /a PASS+=1
) else (
    echo   FAIL: config.json not found. Transfer it from your local PC.
    set /a FAIL+=1
)

:: Check web_app.py
echo [CHECK 6] web_app.py exists...
if exist "..\web_app.py" (
    echo   PASS: web_app.py found.
    set /a PASS+=1
) else (
    echo   FAIL: web_app.py not found. Transfer application files.
    set /a FAIL+=1
)

:: Check scraper_engine.py
echo [CHECK 7] scraper_engine.py exists...
if exist "..\scraper_engine.py" (
    echo   PASS: scraper_engine.py found.
    set /a PASS+=1
) else (
    echo   FAIL: scraper_engine.py not found. Transfer application files.
    set /a FAIL+=1
)

:: Check browser_profiles
echo [CHECK 8] browser_profiles folder exists...
if exist "..\browser_profiles\" (
    echo   PASS: browser_profiles folder found.
    set /a PASS+=1
) else (
    echo   FAIL: browser_profiles not found. Transfer profiles from local PC (see MIGRATION_CHECKLIST.md Step 7).
    set /a FAIL+=1
)

:: Check cloudflared.exe
echo [CHECK 9] cloudflared.exe exists...
if exist "..\cloudflared.exe" (
    echo   PASS: cloudflared.exe found.
    set /a PASS+=1
) else (
    echo   WARN: cloudflared.exe not found. Needed for public dashboard access.
    echo         It will be auto-downloaded by start_public_live_tunnel.bat.
)

:: Check web folder
echo [CHECK 10] web folder exists...
if exist "..\web\index.html" (
    echo   PASS: web/index.html found.
    set /a PASS+=1
) else (
    echo   FAIL: web/index.html not found. Transfer the web/ folder.
    set /a FAIL+=1
)

echo.
echo ================================================================
echo  Results: %PASS% checks PASSED, %FAIL% checks FAILED
echo ================================================================
if %FAIL% EQU 0 (
    echo  All checks passed! You can now run: python ..\web_app.py
) else (
    echo  Please fix the FAILED items above before launching the application.
)
echo.
pause
