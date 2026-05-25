"""
Test script to demonstrate the currency formatting.
"""

def currency_filter(value):
    """Format number as currency with commas and 2 decimal places."""
    try:
        return "{:,.2f}".format(float(value))
    except (ValueError, TypeError):
        return "0.00"

# Test cases
test_values = [
    30000,
    19800,
    1234567.89,
    100,
    0.50,
    999999.99
]

print("="*60)
print("CURRENCY FORMATTING TEST")
print("="*60)
print()
print("Before (old format)  →  After (with commas)")
print("-"*60)

for value in test_values:
    old_format = f"${value:.2f}"
    new_format = f"${currency_filter(value)}"
    print(f"{old_format:25} → {new_format}")

print()
print("="*60)
print("✅ All amounts now display with thousand separators!")
print("="*60)
