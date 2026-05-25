@echo off
color 0A
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                                                            ║
echo ║              🏦 SECURE BANK - QUICK START 🏦              ║
echo ║                                                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo [1/3] Clearing cache...
if exist __pycache__ rmdir /s /q __pycache__ 2>nul
echo       ✓ Cache cleared
echo.
echo [2/3] Initializing database...
python -c "from app import init_db; init_db(); print('      ✓ Database ready')"
echo.
echo [3/3] Starting server...
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo     🌐 Open your browser and visit:
echo.
echo        http://127.0.0.1:5000
echo.
echo     📧 Test Login:
echo        Email: john@example.com
echo        Password: password123
echo.
echo     🔐 Admin Login:
echo        Email: admin@securebank.com
echo        Password: admin123
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo Press Ctrl+C to stop the server
echo.
python run_app.py
