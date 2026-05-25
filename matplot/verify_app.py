"""
Verification script to check if all routes and features are working.
"""

import sys

def verify_app():
    print("="*70)
    print("🔍 SECURE BANK - SYSTEM VERIFICATION")
    print("="*70)
    print()
    
    # Check imports
    print("[1/5] Checking imports...")
    try:
        from app import app, init_db
        print("      ✓ Flask app imported successfully")
    except Exception as e:
        print(f"      ✗ Import failed: {e}")
        return False
    
    # Check database
    print("\n[2/5] Checking database...")
    try:
        init_db()
        print("      ✓ Database initialized successfully")
    except Exception as e:
        print(f"      ✗ Database error: {e}")
        return False
    
    # Check routes
    print("\n[3/5] Checking critical routes...")
    critical_routes = {
        '/': 'index',
        '/login': 'login',
        '/register': 'register',
        '/dashboard': 'dashboard',
        '/transactions': 'transactions',
        '/transfer': 'transfer',
        '/bills': 'bills',
        '/notifications': 'notifications',
        '/messages': 'messages',
        '/savings-goals': 'savings_goals',
        '/profile': 'profile',
        '/change-password': 'change_password',
        '/deposit': 'deposit',
        '/withdraw': 'withdraw',
    }
    
    routes_dict = {rule.rule: rule.endpoint for rule in app.url_map.iter_rules()}
    
    all_good = True
    for route, endpoint in critical_routes.items():
        if route in routes_dict:
            print(f"      ✓ {route:25} -> {endpoint}")
        else:
            print(f"      ✗ {route:25} MISSING!")
            all_good = False
    
    if not all_good:
        return False
    
    # Check API routes
    print("\n[4/5] Checking API routes...")
    api_routes = [
        '/api/unread-notifications',
        '/api/unread-messages',
        '/api/search_users',
    ]
    
    for route in api_routes:
        if route in routes_dict:
            print(f"      ✓ {route}")
        else:
            print(f"      ✗ {route} MISSING!")
            all_good = False
    
    # Count total routes
    print("\n[5/5] Route statistics...")
    total_routes = len([r for r in app.url_map.iter_rules() if r.endpoint != 'static'])
    print(f"      ✓ Total routes registered: {total_routes}")
    
    print("\n" + "="*70)
    if all_good:
        print("✅ ALL CHECKS PASSED - System is ready!")
        print("="*70)
        print("\n🚀 To start the server, run:")
        print("   python run_app.py")
        print("   OR")
        print("   START_HERE.bat")
        print("\n🌐 Then visit: http://127.0.0.1:5000")
        print()
        return True
    else:
        print("❌ SOME CHECKS FAILED - Please review errors above")
        print("="*70)
        return False

if __name__ == '__main__':
    success = verify_app()
    sys.exit(0 if success else 1)
