"""
Comprehensive diagnostic script for Secure Bank
Checks all features and reports any issues
"""

import sys
import os

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def print_check(text, status):
    symbol = "✓" if status else "✗"
    print(f"  {symbol} {text}")

print_header("🔍 SECURE BANK - COMPREHENSIVE DIAGNOSTIC")

# Check 1: Python version
print("\n[1/10] Checking Python version...")
version = sys.version_info
if version.major >= 3 and version.minor >= 7:
    print_check(f"Python {version.major}.{version.minor}.{version.micro}", True)
else:
    print_check(f"Python {version.major}.{version.minor}.{version.micro} (Need 3.7+)", False)

# Check 2: Required files
print("\n[2/10] Checking required files...")
required_files = [
    'app.py',
    'bank.db',
    'templates/dashboard_new.html',
    'templates/login_new.html',
    'templates/transfer_new.html',
    'templates/chat.html',
    'static/animations.css'
]

all_files_exist = True
for file in required_files:
    exists = os.path.exists(file)
    print_check(file, exists)
    if not exists:
        all_files_exist = False

# Check 3: Import app
print("\n[3/10] Importing Flask app...")
try:
    from app import app, init_db
    print_check("Flask app imported successfully", True)
except Exception as e:
    print_check(f"Failed to import: {e}", False)
    sys.exit(1)

# Check 4: Database
print("\n[4/10] Checking database...")
try:
    init_db()
    print_check("Database initialized", True)
except Exception as e:
    print_check(f"Database error: {e}", False)

# Check 5: Routes
print("\n[5/10] Checking critical routes...")
critical_routes = [
    '/',
    '/login',
    '/register',
    '/dashboard',
    '/transfer',
    '/transactions',
    '/bills',
    '/messages',
    '/notifications',
    '/deposit',
    '/withdraw'
]

routes_dict = {rule.rule: rule for rule in app.url_map.iter_rules()}
all_routes_exist = True
for route in critical_routes:
    exists = route in routes_dict
    print_check(f"{route:25}", exists)
    if not exists:
        all_routes_exist = False

# Check 6: Templates
print("\n[6/10] Checking templates...")
templates = [
    'login_new.html',
    'register_new.html',
    'dashboard_new.html',
    'transfer_new.html',
    'bills_new.html',
    'chat.html',
    'transactions.html'
]

all_templates_exist = True
for template in templates:
    path = f'templates/{template}'
    exists = os.path.exists(path)
    print_check(template, exists)
    if not exists:
        all_templates_exist = False

# Check 7: Currency filter
print("\n[7/10] Checking currency filter...")
try:
    has_filter = 'currency' in app.jinja_env.filters
    print_check("Currency filter registered", has_filter)
except Exception as e:
    print_check(f"Filter check failed: {e}", False)

# Check 8: API endpoints
print("\n[8/10] Checking API endpoints...")
api_routes = [
    '/api/unread-notifications',
    '/api/unread-messages',
    '/api/search_users',
    '/api/messages/<int:user_id>'
]

for route in api_routes:
    # Check if route pattern exists
    exists = any(route.replace('<int:user_id>', '<user_id>') in str(r.rule) for r in app.url_map.iter_rules())
    print_check(route, exists)

# Check 9: Database tables
print("\n[9/10] Checking database tables...")
try:
    import sqlite3
    conn = sqlite3.connect('bank.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    required_tables = [
        'users',
        'transactions',
        'savings_goals',
        'messages',
        'conversations',
        'notifications'
    ]
    
    for table in required_tables:
        exists = table in tables
        print_check(table, exists)
    
    conn.close()
except Exception as e:
    print_check(f"Database check failed: {e}", False)

# Check 10: Sample data
print("\n[10/10] Checking sample data...")
try:
    import sqlite3
    conn = sqlite3.connect('bank.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM users WHERE is_admin = 0")
    user_count = cursor.fetchone()[0]
    print_check(f"{user_count} users in database", user_count > 0)
    
    cursor.execute("SELECT COUNT(*) FROM transactions")
    trans_count = cursor.fetchone()[0]
    print_check(f"{trans_count} transactions in database", trans_count > 0)
    
    conn.close()
except Exception as e:
    print_check(f"Sample data check failed: {e}", False)

# Final summary
print_header("📊 DIAGNOSTIC SUMMARY")

total_routes = len([r for r in app.url_map.iter_rules() if r.endpoint != 'static'])
print(f"\n  Total Routes: {total_routes}")
print(f"  Critical Routes: {len([r for r in critical_routes if r in routes_dict])}/{len(critical_routes)}")
print(f"  Templates: {'All present' if all_templates_exist else 'Some missing'}")
print(f"  Database: {'Initialized' if os.path.exists('bank.db') else 'Missing'}")

print_header("✅ DIAGNOSTIC COMPLETE")

print("\n🚀 To start the server:")
print("   START_HERE.bat")
print("\n🌐 Then visit:")
print("   http://127.0.0.1:5000")
print("\n🔐 Login with:")
print("   Email: john@example.com")
print("   Password: password123")
print()
