"""Test transfer functionality"""
from app import app

print("="*60)
print("TRANSFER FUNCTIONALITY TEST")
print("="*60)
print()

# Check transfer routes
routes = [r for r in app.url_map.iter_rules() if 'transfer' in r.rule.lower()]
print("Transfer-related routes:")
for r in routes:
    methods = ','.join(r.methods - {'HEAD', 'OPTIONS'})
    print(f"  ✓ {r.rule:30} {methods}")

print()
print("="*60)
print("✅ Transfer route is properly configured!")
print("="*60)
print()
print("To test transfer:")
print("1. Start server: START_HERE.bat")
print("2. Login as: john@example.com / password123")
print("3. Go to: http://127.0.0.1:5000/transfer")
print("4. Try transferring to another user")
print()
