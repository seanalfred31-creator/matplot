"""
Enhanced Database Schema for Secure Bank
Includes all advanced features: Cards, Loans, Budgets, Investments, etc.
"""

import sqlite3
from datetime import datetime

def init_enhanced_db():
    """Initialize database with all enhanced features."""
    conn = sqlite3.connect('bank.db')
    cursor = conn.cursor()
    
    print("Creating enhanced database schema...")
    
    # ============ CARDS MANAGEMENT ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            card_number TEXT UNIQUE NOT NULL,
            card_type TEXT NOT NULL CHECK(card_type IN ('debit', 'credit')),
            card_name TEXT,
            cvv TEXT NOT NULL,
            expiry_date TEXT NOT NULL,
            status TEXT DEFAULT 'active' CHECK(status IN ('active', 'blocked', 'expired')),
            daily_limit REAL DEFAULT 5000.0,
            monthly_limit REAL DEFAULT 50000.0,
            current_month_spent REAL DEFAULT 0.0,
            pin_hash TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # ============ LOANS SYSTEM ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            loan_type TEXT NOT NULL CHECK(loan_type IN ('personal', 'home', 'auto', 'education', 'business')),
            amount REAL NOT NULL CHECK(amount > 0),
            interest_rate REAL NOT NULL,
            term_months INTEGER NOT NULL,
            monthly_payment REAL NOT NULL,
            remaining_balance REAL NOT NULL,
            status TEXT DEFAULT 'active' CHECK(status IN ('pending', 'approved', 'active', 'paid', 'defaulted')),
            purpose TEXT,
            applied_at TEXT NOT NULL,
            approved_at TEXT,
            next_payment_date TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS loan_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            loan_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_date TEXT NOT NULL,
            principal_amount REAL NOT NULL,
            interest_amount REAL NOT NULL,
            remaining_balance REAL NOT NULL,
            FOREIGN KEY (loan_id) REFERENCES loans (id) ON DELETE CASCADE
        )
    ''')
    
    # ============ BUDGET PLANNER ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            monthly_limit REAL NOT NULL CHECK(monthly_limit > 0),
            current_spent REAL DEFAULT 0.0,
            month TEXT NOT NULL,
            alert_threshold REAL DEFAULT 80.0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # ============ RECURRING PAYMENTS ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recurring_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            payment_type TEXT NOT NULL CHECK(payment_type IN ('bill', 'transfer', 'subscription')),
            recipient_id INTEGER,
            recipient_name TEXT,
            amount REAL NOT NULL CHECK(amount > 0),
            frequency TEXT NOT NULL CHECK(frequency IN ('daily', 'weekly', 'monthly', 'yearly')),
            next_payment_date TEXT NOT NULL,
            last_payment_date TEXT,
            status TEXT DEFAULT 'active' CHECK(status IN ('active', 'paused', 'cancelled')),
            description TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (recipient_id) REFERENCES users (id) ON DELETE SET NULL
        )
    ''')
    
    # ============ QR CODE PAYMENTS ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS qr_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            qr_code TEXT UNIQUE NOT NULL,
            amount REAL,
            description TEXT,
            is_active INTEGER DEFAULT 1,
            expires_at TEXT,
            created_at TEXT NOT NULL,
            used_count INTEGER DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # ============ INVESTMENTS ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS investments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            stock_symbol TEXT NOT NULL,
            stock_name TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            purchase_price REAL NOT NULL,
            current_price REAL NOT NULL,
            purchase_date TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS investment_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            stock_symbol TEXT NOT NULL,
            transaction_type TEXT NOT NULL CHECK(transaction_type IN ('buy', 'sell')),
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            total_amount REAL NOT NULL,
            transaction_date TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # ============ MULTI-CURRENCY ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS currency_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            currency_code TEXT NOT NULL,
            balance REAL DEFAULT 0.0 CHECK(balance >= 0),
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            UNIQUE(user_id, currency_code)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS currency_exchanges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            from_currency TEXT NOT NULL,
            to_currency TEXT NOT NULL,
            from_amount REAL NOT NULL,
            to_amount REAL NOT NULL,
            exchange_rate REAL NOT NULL,
            exchange_date TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # ============ REWARDS & CASHBACK ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rewards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            points INTEGER DEFAULT 0,
            cashback_balance REAL DEFAULT 0.0,
            tier TEXT DEFAULT 'bronze' CHECK(tier IN ('bronze', 'silver', 'gold', 'platinum')),
            total_earned_points INTEGER DEFAULT 0,
            total_redeemed_points INTEGER DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            UNIQUE(user_id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reward_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            transaction_type TEXT NOT NULL CHECK(transaction_type IN ('earned', 'redeemed', 'expired')),
            points INTEGER NOT NULL,
            description TEXT,
            transaction_date TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # ============ SPLIT BILLS ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS split_bills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            creator_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            total_amount REAL NOT NULL CHECK(total_amount > 0),
            description TEXT,
            status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'completed', 'cancelled')),
            created_at TEXT NOT NULL,
            FOREIGN KEY (creator_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS split_bill_participants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            split_bill_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            amount_owed REAL NOT NULL,
            amount_paid REAL DEFAULT 0.0,
            status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'paid')),
            paid_at TEXT,
            FOREIGN KEY (split_bill_id) REFERENCES split_bills (id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # ============ MERCHANTS ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS merchants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            logo_url TEXT,
            discount_percentage REAL DEFAULT 0.0,
            cashback_percentage REAL DEFAULT 0.0,
            is_featured INTEGER DEFAULT 0,
            rating REAL DEFAULT 0.0,
            total_reviews INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS merchant_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            merchant_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            rating INTEGER NOT NULL CHECK(rating >= 1 AND rating <= 5),
            review_text TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (merchant_id) REFERENCES merchants (id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # ============ SECURITY FEATURES ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS two_factor_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            code TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            is_used INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS security_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            alert_type TEXT NOT NULL,
            severity TEXT NOT NULL CHECK(severity IN ('low', 'medium', 'high', 'critical')),
            message TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # ============ FINANCIAL REPORTS ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS financial_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            report_type TEXT NOT NULL CHECK(report_type IN ('monthly', 'yearly', 'tax', 'custom')),
            report_data TEXT NOT NULL,
            generated_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # Create indexes for better performance
    print("Creating indexes...")
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_cards_user_id ON cards(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_loans_user_id ON loans(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_budgets_user_id ON budgets(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_investments_user_id ON investments(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_rewards_user_id ON rewards(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_split_bills_creator ON split_bills(creator_id)')
    
    conn.commit()
    conn.close()
    
    print("✅ Enhanced database schema created successfully!")
    print("\nNew features added:")
    print("  • Cards Management")
    print("  • Loans System")
    print("  • Budget Planner")
    print("  • Recurring Payments")
    print("  • QR Code Payments")
    print("  • Investment Portfolio")
    print("  • Multi-Currency Support")
    print("  • Rewards & Cashback")
    print("  • Split Bills")
    print("  • Merchant Directory")
    print("  • Enhanced Security")
    print("  • Financial Reports")

if __name__ == '__main__':
    init_enhanced_db()
