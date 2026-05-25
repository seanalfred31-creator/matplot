from app import app

print("Registered Routes:")
print("=" * 60)

for rule in app.url_map.iter_rules():
    if rule.endpoint != 'static':
        print(f"{rule.endpoint:30} -> {rule.rule}")

print("=" * 60)
print("\nLooking for 'forgot_password' route...")

found = False
for rule in app.url_map.iter_rules():
    if 'forgot' in rule.endpoint.lower() or 'forgot' in rule.rule.lower():
        print(f"✓ Found: {rule.endpoint} -> {rule.rule}")
        found = True

if not found:
    print("✗ 'forgot_password' route NOT found!")
    print("\nThis means the route is not being registered.")
