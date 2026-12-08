@echo off
title AirKitchen — Safe RDP Disconnect
echo ================================================================
echo  AirKitchen Sales Dashboard — Safe RDP Disconnect
echo  Transfers current RDP session to the VM console to maintain
echo  the interactive desktop and visible browser windows.
echo ================================================================
echo.

:: Get current session ID
for /f "tokens=3" %%a in ('query session %username% ^| findstr ">"') do (
    set CURRENT_SESSION_ID=%%a
)

if defined CURRENT_SESSION_ID (
    echo [INFO] Detected active RDP Session ID: %CURRENT_SESSION_ID%
    echo [INFO] Redirecting to physical/virtual console (Session 1)...
    %windir%\System32\tscon.exe %CURRENT_SESSION_ID% /dest:console
) else (
    echo [INFO] Fallback redirect using %%sessionname%%...
    %windir%\System32\tscon.exe %sessionname% /dest:console
)

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [WARNING] tscon returned an error (%ERRORLEVEL%).
    echo Make sure you are running as Administrator or as a member of the Administrators group.
    pause
)
