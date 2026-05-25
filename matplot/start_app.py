"""
Clean startup script for Secure Bank.
Clears cache and starts the application.
"""

import os
import sys
import shutil

# Clear Python cache
if os.path.exists('__pycache__'):
    shutil.rmtree('__pycache__')
    print("✓ Cleared __pycache__")

# Clear any .pyc files
for root, dirs, files in os.walk('.'):
    for file in files:
        if file.endswith('.pyc'):
            os.remove(os.path.join(root, file))

print("✓ Cache cleared")
print("\nStarting Secure Bank...")
print("=" * 60)

# Import and run
from app import app, init_db

# Initialize database
init_db()
print("✓ Database initialized")

# List all routes
print("\nRegistered Routes:")
print("-" * 60)
for rule in sorted(app.url_map.iter_rules(), key=lambda r: str(r)):
    if rule.endpoint != 'static':
        methods = ','.join(sorted(rule.methods - {'HEAD', 'OPTIONS'}))
        print(f"{rule.endpoint:30} {methods:15} {rule.rule}")

print("=" * 60)
print("\n✓ Server starting at http://127.0.0.1:5000")
print("Press Ctrl+C to stop\n")

# Run the app
if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=True)
