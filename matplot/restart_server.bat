@echo off
echo ========================================
echo Restarting Secure Bank Server
echo ========================================
echo.
echo Stopping any running Flask processes...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *Flask*" 2>nul
timeout /t 2 /nobreak >nul
echo.
echo Clearing cache...
if exist __pycache__ rmdir /s /q __pycache__
echo.
echo Starting server...
echo.
python run_app.py
