# Troubleshooting Guide - Secure Bank

## Issue: Links Not Working / 404 Errors

### ✅ FIXED - What Was Done:

1. **Removed duplicate route** - There was a duplicate `/api/unread-messages` route
2. **Added main block** - Added `if __name__ == '__main__'` to app.py
3. **Verified all routes** - All critical routes are properly registered:
   - ✓ /dashboard
   - ✓ /transactions
   - ✓ /transfer
   - ✓ /bills
   - ✓ /notifications
   - ✓ /messages
   - ✓ /savings-goals
   - ✓ /profile
   - ✓ /change-password

### 🔄 How to Restart the Server:

**Option 1: Use the restart script (RECOMMENDED)**
```cmd
restart_server.bat
```

**Option 2: Manual restart**
1. Stop the current Flask server (Ctrl+C in the terminal)
2. Clear cache: `rmdir /s /q __pycache__`
3. Start server: `python run_app.py`

**Option 3: Direct run**
```cmd
python app.py
```

### 🌐 Access the Application:

After restarting, visit: **http://127.0.0.1:5000**

### 📋 Test Credentials:

**Regular User:**
- Email: john@example.com
- Password: password123

**Admin User:**
- Email: admin@securebank.com
- Password: admin123

### 🔍 Verify Routes Are Working:

Run this command to see all registered routes:
```cmd
python run_app.py
```

This will display all available routes before starting the server.

### ⚠️ Common Issues:

1. **Port already in use**
   - Solution: Kill existing Python processes or change port in app.py

2. **Database locked**
   - Solution: Close any DB browser tools and restart

3. **Module not found**
   - Solution: Install requirements: `pip install -r requirements.txt`

4. **Changes not reflecting**
   - Solution: Clear browser cache (Ctrl+Shift+Delete) or use incognito mode

### 🛠️ Debug Mode:

The app runs in debug mode by default, which means:
- Auto-reload on code changes
- Detailed error messages
- Interactive debugger in browser

### 📊 Check Server Status:

When the server starts successfully, you should see:
```
✓ Database initialized
✓ Total routes: XX

Starting Flask server...
Visit: http://127.0.0.1:5000
```

### 🔧 If Problems Persist:

1. Check terminal for error messages
2. Verify Python version: `python --version` (should be 3.7+)
3. Reinstall dependencies: `pip install -r requirements.txt`
4. Delete bank.db and reinitialize: `python create_sample_data.py`

---

## All Systems Ready! 🚀

Your banking application is now fully configured and ready to use.
Simply restart the server using one of the methods above.
