"""
Admin Panel Database Tables
Complete admin system for monitoring and support
"""

import sqlite3
from datetime import datetime
import hashlib

def init_admin_tables():
    """Initialize admin-specific database tables."""
    conn = sqlite3.connect('bank.db')
    cursor = conn.cursor()
    
    print("Creating admin tables...")
    
    # ============ SUPPORT TICKETS ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS support_tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            ticket_number TEXT UNIQUE NOT NULL,
            subject TEXT NOT NULL,
            category TEXT NOT NULL CHECK(category IN ('account', 'transaction', 'security', 'technical', 'billing', 'other')),
            priority TEXT DEFAULT 'medium' CHECK(priority IN ('low', 'medium', 'high', 'urgent')),
            status TEXT DEFAULT 'open' CHECK(status IN ('open', 'in_progress', 'waiting', 'resolved', 'closed')),
            description TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT,
            resolved_at TEXT,
            assigned_to INTEGER,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (assigned_to) REFERENCES users (id) ON DELETE SET NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ticket_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id INTEGER NOT NULL,
            sender_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (ticket_id) REFERENCES support_tickets (id) ON DELETE CASCADE,
            FOREIGN KEY (sender_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # ============ ADMIN ACTIVITY LOG ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin_activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id INTEGER NOT NULL,
            action_type TEXT NOT NULL,
            target_user_id INTEGER,
            description TEXT NOT NULL,
            ip_address TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (admin_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (target_user_id) REFERENCES users (id) ON DELETE SET NULL
        )
    ''')
    
    # ============ USER ACCOUNT ACTIONS ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS account_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            admin_id INTEGER,
            action_type TEXT NOT NULL CHECK(action_type IN ('suspend', 'unsuspend', 'verify', 'unverify', 'limit_change', 'password_reset')),
            reason TEXT,
            previous_value TEXT,
            new_value TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (admin_id) REFERENCES users (id) ON DELETE SET NULL
        )
    ''')
    
    # ============ SUSPICIOUS ACTIVITY ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS suspicious_activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            activity_type TEXT NOT NULL,
            severity TEXT NOT NULL CHECK(severity IN ('low', 'medium', 'high', 'critical')),
            description TEXT NOT NULL,
            transaction_id INTEGER,
            is_reviewed INTEGER DEFAULT 0,
            reviewed_by INTEGER,
            reviewed_at TEXT,
            action_taken TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (transaction_id) REFERENCES transactions (id) ON DELETE SET NULL,
            FOREIGN KEY (reviewed_by) REFERENCES users (id) ON DELETE SET NULL
        )
    ''')
    
    # ============ ADMIN NOTES ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            admin_id INTEGER NOT NULL,
            note_type TEXT NOT NULL CHECK(note_type IN ('general', 'warning', 'important', 'follow_up')),
            note TEXT NOT NULL,
            is_flagged INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (admin_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # ============ SYSTEM SETTINGS ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS system_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_key TEXT UNIQUE NOT NULL,
            setting_value TEXT NOT NULL,
            description TEXT,
            updated_by INTEGER,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (updated_by) REFERENCES users (id) ON DELETE SET NULL
        )
    ''')
    
    # ============ ANNOUNCEMENTS ============
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            announcement_type TEXT NOT NULL CHECK(announcement_type IN ('info', 'warning', 'maintenance', 'feature', 'security')),
            is_active INTEGER DEFAULT 1,
            target_users TEXT DEFAULT 'all',
            created_by INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            expires_at TEXT,
            FOREIGN KEY (created_by) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # Create indexes
    print("Creating admin indexes...")
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_support_tickets_user ON support_tickets(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_support_tickets_status ON support_tickets(status)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_admin_activity_admin ON admin_activity_log(admin_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_suspicious_activities_user ON suspicious_activities(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_suspicious_activities_reviewed ON suspicious_activities(is_reviewed)')
    
    # Create default admin user if not exists
    print("Creating default admin user...")
    admin_email = 'admin@securebank.com'
    admin_password = 'admin123'  # Change this in production!
    password_hash = hashlib.sha256(admin_password.encode()).hexdigest()
    
    try:
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, is_admin, balance, created_at)
            VALUES (?, ?, ?, 1, 0.0, ?)
        """, ('admin', admin_email, password_hash, datetime.now().isoformat()))
        print(f"✅ Admin user created: {admin_email} / {admin_password}")
    except sqlite3.IntegrityError:
        print("ℹ️  Admin user already exists")
    
    # Insert default system settings
    print("Creating default system settings...")
    default_settings = [
        ('max_daily_transfer', '10000', 'Maximum daily transfer limit'),
        ('max_transaction_amount', '50000', 'Maximum single transaction amount'),
        ('maintenance_mode', 'false', 'System maintenance mode'),
        ('new_user_verification', 'true', 'Require verification for new users'),
        ('suspicious_threshold', '5000', 'Amount threshold for suspicious activity alert'),
    ]
    
    for key, value, desc in default_settings:
        try:
            cursor.execute("""
                INSERT INTO system_settings (setting_key, setting_value, description, updated_at)
                VALUES (?, ?, ?, ?)
            """, (key, value, desc, datetime.now().isoformat()))
        except sqlite3.IntegrityError:
            pass  # Setting already exists
    
    conn.commit()
    conn.close()
    
    print("\n✅ Admin tables created successfully!")
    print("\n📋 Admin Features Added:")
    print("  • Support Ticket System")
    print("  • Admin Activity Logging")
    print("  • User Account Management")
    print("  • Suspicious Activity Monitoring")
    print("  • Admin Notes System")
    print("  • System Settings Management")
    print("  • Announcements System")
    print("\n🔐 Default Admin Credentials:")
    print(f"  Email: {admin_email}")
    print(f"  Password: {admin_password}")
    print("  ⚠️  CHANGE THIS PASSWORD IN PRODUCTION!")

if __name__ == '__main__':
    init_admin_tables()
