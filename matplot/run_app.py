"""
Clean startup script for Secure Bank application.
This ensures all routes are properly loaded.
"""

import os
import sys

# Remove cached bytecode
if os.path.exists('__pycache__'):
    import shutil
    shutil.rmtree('__pycache__')
    print("✓ Cleared Python cache")

# Import and run the app
from app import app, init_db

# Initialize database
init_db()
print("✓ Database initialized")

# Verify routes are loaded
print("\n" + "="*60)
print("REGISTERED ROUTES:")
print("="*60)
for rule in app.url_map.iter_rules():
    if rule.endpoint != 'static':
        methods = ','.join(rule.methods - {'HEAD', 'OPTIONS'})
        print(f"{rule.endpoint:30} {methods:15} {rule.rule}")

print("="*60)
print(f"\n✓ Total routes: {len(list(app.url_map.iter_rules()))}")
print("\nStarting Flask server...")
print("Visit: http://127.0.0.1:5000")
print("Press Ctrl+C to stop\n")

# Run the app
if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
