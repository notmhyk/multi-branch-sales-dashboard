@echo off
title AirKitchen — Health Check
echo ================================================================
echo  AirKitchen Sales Dashboard — Health Check
echo  Verifies the application is running and responding
echo ================================================================
echo.

:: Check if Flask is responding
echo [CHECK] Flask web server at localhost:5000...
curl -s -o nul -w "HTTP Status: %%{http_code}" http://localhost:5000/api/status
echo.

:: Check sales data
echo.
echo [CHECK] Current sales status:
curl -s http://localhost:5000/api/status | python -c "import sys,json; d=json.load(sys.stdin); print(f'  Total Sales: {d.get(\"total_sales\", 0):,.2f}'); print(f'  Last Updated: {d.get(\"last_updated\", \"Never\")}'); print(f'  Auto Running: {d.get(\"auto_running\", False)}')" 2>nul

:: Check disk space
echo.
echo [CHECK] Disk space on C: drive:
powershell -Command "Get-PSDrive C | ForEach-Object { Write-Host ('  Used: ' + [math]::Round($_.Used/1GB,2) + ' GB    Free: ' + [math]::Round($_.Free/1GB,2) + ' GB') }"

:: Check if cloudflared is running
echo.
echo [CHECK] Cloudflare tunnel process:
tasklist /fi "imagename eq cloudflared.exe" 2>nul | find "cloudflared.exe" >nul
if %ERRORLEVEL% EQU 0 (
    echo   RUNNING — Cloudflare tunnel is active.
) else (
    echo   NOT RUNNING — Tunnel is not active. Run start_public_live_tunnel.bat to start it.
)

echo.
echo ================================================================
echo  Health check complete.
echo ================================================================
pause
