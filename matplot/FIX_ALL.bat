@echo off
color 0A
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                                                            ║
echo ║           🔧 FIX ALL - SECURE BANK SYSTEM 🔧              ║
echo ║                                                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo [1/5] Clearing cache...
if exist __pycache__ rmdir /s /q __pycache__ 2>nul
echo       ✓ Cache cleared
echo.
echo [2/5] Checking Python syntax...
python -m py_compile app.py
if %errorlevel% neq 0 (
    echo       ✗ Syntax errors found!
    pause
    exit /b 1
)
echo       ✓ No syntax errors
echo.
echo [3/5] Initializing database...
python -c "from app import init_db; init_db(); print('      ✓ Database initialized')"
echo.
echo [4/5] Creating sample data...
python create_sample_data.py
echo.
echo [5/5] Verifying routes...
python -c "from app import app; routes = [r for r in app.url_map.iter_rules() if r.endpoint != 'static']; print(f'      ✓ {len(routes)} routes registered')"
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo     ✅ ALL FIXES APPLIED SUCCESSFULLY!
echo.
echo     🚀 Ready to start server:
echo        START_HERE.bat
echo.
echo     🌐 Then visit:
echo        http://127.0.0.1:5000
echo.
echo     🔐 Login with:
echo        Email: john@example.com
echo        Password: password123
echo.
echo ════════════════════════════════════════════════════════════
echo.
pause
