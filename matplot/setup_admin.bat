@echo off
color 0C
echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                                                            ║
echo ║              🔐 ADMIN SETUP - SECURE BANK 🔐              ║
echo ║                                                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo [1/2] Initializing admin tables...
python init_admin_tables.py
echo.
echo [2/2] Admin setup complete!
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo     🔐 ADMIN LOGIN CREDENTIALS:
echo.
echo        URL:      http://127.0.0.1:5000/admin
echo        Email:    admin@securebank.com
echo        Password: admin123
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo     📋 ADMIN FEATURES:
echo.
echo        ✓ View all users and their accounts
echo        ✓ Monitor all transactions
echo        ✓ Suspend/unsuspend user accounts
echo        ✓ View security alerts
echo        ✓ Manage support tickets
echo        ✓ Track login history
echo        ✓ View system statistics
echo.
echo ════════════════════════════════════════════════════════════
echo.
echo Press any key to exit...
pause >nul
