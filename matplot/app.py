from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import hashlib
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

DATABASE = 'bank.db'


# Custom Jinja2 filter for formatting currency with commas
@app.template_filter('currency')
def currency_filter(value):
    """Format number as currency with commas and 2 decimal places."""
    try:
        return "{:,.2f}".format(float(value))
    except (ValueError, TypeError):
        return "0.00"


def get_db():
    """Get database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database with comprehensive schema."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Users table with enhanced fields
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            balance REAL DEFAULT 0.0 CHECK(balance >= 0),
            email TEXT UNIQUE,
            phone TEXT,
            address TEXT,
            date_of_birth TEXT,
            security_question TEXT,
            security_answer_hash TEXT,
            is_verified INTEGER DEFAULT 0,
            is_locked INTEGER DEFAULT 0,
            is_admin INTEGER DEFAULT 0,
            daily_limit REAL DEFAULT 10000.0,
            monthly_limit REAL DEFAULT 50000.0,
            theme TEXT DEFAULT 'light',
            notification_email INTEGER DEFAULT 1,
            notification_sms INTEGER DEFAULT 0,
            two_factor_enabled INTEGER DEFAULT 0,
            two_factor_secret TEXT,
            profile_picture TEXT,
            last_login TEXT,
            failed_login_attempts INTEGER DEFAULT 0,
            account_status TEXT DEFAULT 'active',
            created_at TEXT NOT NULL,
            updated_at TEXT
        )
    ''')
    
    # Transactions table with enhanced tracking
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('DEPOSIT', 'WITHDRAW', 'TRANSFER_IN', 'TRANSFER_OUT', 'BILL_PAYMENT', 'SAVINGS', 'LOAN_PAYMENT', 'INTEREST')),
            amount REAL NOT NULL CHECK(amount > 0),
            balance_before REAL,
            balance_after REAL,
            timestamp TEXT NOT NULL,
            recipient_id INTEGER,
            recipient_name TEXT,
            payment_method TEXT,
            reference_number TEXT UNIQUE,
            merchant_name TEXT,
            item_name TEXT,
            category TEXT,
            notes TEXT,
            status TEXT DEFAULT 'completed',
            ip_address TEXT,
            device_info TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (recipient_id) REFERENCES users (id) ON DELETE SET NULL
        )
    ''')
    
    # Create index for faster transaction queries
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_user_id ON transactions(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_timestamp ON transactions(timestamp DESC)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_type ON transactions(type)')
    
    # Savings goals table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS savings_goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            goal_name TEXT NOT NULL,
            description TEXT,
            target_amount REAL NOT NULL CHECK(target_amount > 0),
            current_amount REAL DEFAULT 0.0 CHECK(current_amount >= 0),
            deadline TEXT,
            priority TEXT DEFAULT 'medium',
            created_at TEXT NOT NULL,
            completed INTEGER DEFAULT 0,
            completed_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # Login history for security tracking
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS login_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            login_time TEXT NOT NULL,
            logout_time TEXT,
            ip_address TEXT,
            user_agent TEXT,
            device_type TEXT,
            location TEXT,
            status TEXT CHECK(status IN ('success', 'failed', 'blocked')),
            failure_reason TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_login_history_user_id ON login_history(user_id)')
    
    # Payment requests
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payment_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_user_id INTEGER NOT NULL,
            to_user_id INTEGER NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            message TEXT,
            status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'approved', 'rejected', 'cancelled')),
            created_at TEXT NOT NULL,
            responded_at TEXT,
            FOREIGN KEY (from_user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (to_user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # Recurring transfers/scheduled payments
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recurring_transfers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            recipient_id INTEGER NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            frequency TEXT NOT NULL CHECK(frequency IN ('daily', 'weekly', 'monthly', 'yearly')),
            next_transfer TEXT NOT NULL,
            last_transfer TEXT,
            active INTEGER DEFAULT 1,
            description TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (recipient_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # Loans system
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            loan_type TEXT DEFAULT 'personal',
            amount REAL NOT NULL CHECK(amount > 0),
            interest_rate REAL NOT NULL CHECK(interest_rate >= 0),
            term_months INTEGER NOT NULL CHECK(term_months > 0),
            monthly_payment REAL NOT NULL,
            remaining_balance REAL NOT NULL,
            next_payment_date TEXT,
            status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'approved', 'rejected', 'active', 'paid', 'defaulted')),
            purpose TEXT,
            created_at TEXT NOT NULL,
            approved_at TEXT,
            approved_by INTEGER,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (approved_by) REFERENCES users (id) ON DELETE SET NULL
        )
    ''')
    
    # Budget tracking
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
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            UNIQUE(user_id, category, month)
        )
    ''')
    
    # Notifications system
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            type TEXT CHECK(type IN ('info', 'warning', 'success', 'error')),
            is_read INTEGER DEFAULT 0,
            action_url TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON notifications(is_read)')
    
    # Cards/Virtual cards
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            card_number TEXT UNIQUE NOT NULL,
            card_type TEXT DEFAULT 'debit' CHECK(card_type IN ('debit', 'credit', 'virtual')),
            card_name TEXT,
            expiry_date TEXT NOT NULL,
            cvv TEXT NOT NULL,
            status TEXT DEFAULT 'active' CHECK(status IN ('active', 'blocked', 'expired')),
            daily_limit REAL DEFAULT 5000.0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # Beneficiaries/Saved recipients
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS beneficiaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            beneficiary_user_id INTEGER,
            beneficiary_name TEXT NOT NULL,
            beneficiary_account TEXT,
            bank_name TEXT,
            nickname TEXT,
            is_favorite INTEGER DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (beneficiary_user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # Transaction disputes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS disputes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            reason TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'open' CHECK(status IN ('open', 'investigating', 'resolved', 'rejected')),
            resolution TEXT,
            created_at TEXT NOT NULL,
            resolved_at TEXT,
            resolved_by INTEGER,
            FOREIGN KEY (transaction_id) REFERENCES transactions (id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (resolved_by) REFERENCES users (id) ON DELETE SET NULL
        )
    ''')
    
    # Account statements archive
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS statement_archives (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            month TEXT NOT NULL,
            year INTEGER NOT NULL,
            file_path TEXT,
            generated_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
            UNIQUE(user_id, month, year)
        )
    ''')
    
    # System settings/configuration
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS system_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_key TEXT UNIQUE NOT NULL,
            setting_value TEXT NOT NULL,
            description TEXT,
            updated_at TEXT NOT NULL
        )
    ''')
    
    # Insert default system settings
    cursor.execute('''
        INSERT OR IGNORE INTO system_settings (setting_key, setting_value, description, updated_at)
        VALUES 
            ('min_transfer_amount', '1.0', 'Minimum transfer amount', ?),
            ('max_transfer_amount', '100000.0', 'Maximum transfer amount', ?),
            ('interest_rate_savings', '2.5', 'Annual interest rate for savings', ?),
            ('loan_interest_rate', '8.5', 'Annual interest rate for loans', ?),
            ('maintenance_mode', '0', 'System maintenance mode', ?)
    ''', (datetime.now().isoformat(),) * 5)
    
    # Audit log for admin actions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            target_user_id INTEGER,
            details TEXT,
            ip_address TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (admin_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (target_user_id) REFERENCES users (id) ON DELETE SET NULL
        )
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_audit_log_admin_id ON audit_log(admin_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_audit_log_timestamp ON audit_log(timestamp DESC)')
    
    # Messaging system
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user1_id INTEGER NOT NULL,
            user2_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            last_message_at TEXT,
            FOREIGN KEY (user1_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (user2_id) REFERENCES users (id) ON DELETE CASCADE,
            UNIQUE(user1_id, user2_id)
        )
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_conversations_user1 ON conversations(user1_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_conversations_user2 ON conversations(user2_id)')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            sent_at TEXT NOT NULL,
            FOREIGN KEY (conversation_id) REFERENCES conversations (id) ON DELETE CASCADE,
            FOREIGN KEY (sender_id) REFERENCES users (id) ON DELETE CASCADE,
            FOREIGN KEY (receiver_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_messages_sent_at ON messages(sent_at DESC)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_messages_is_read ON messages(is_read)')
    
    conn.commit()
    conn.close()


def hash_password(password):
    """Hash password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def login_required(f):
    """Decorator to require login for routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function



@app.route('/')
def index():
    """Home page."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration."""
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        security_question = request.form.get('security_question', '').strip()
        security_answer = request.form.get('security_answer', '').strip()
        
        if not email or not password:
            flash('Email and password are required', 'error')
            return render_template('register_new.html')
        
        if not security_question or not security_answer:
            flash('Security question and answer are required for account recovery', 'error')
            return render_template('register_new.html')
        
        # Generate username from email
        username = email.split('@')[0]
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            password_hash = hash_password(password)
            security_answer_hash = hash_password(security_answer.lower())
            timestamp = datetime.now().isoformat()
            
            cursor.execute(
                "INSERT INTO users (username, email, password_hash, security_question, security_answer_hash, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (username, email, password_hash, security_question, security_answer_hash, timestamp)
            )
            conn.commit()
            flash('Account created successfully! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already exists', 'error')
        finally:
            conn.close()
    
    return render_template('register_new.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login."""
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        conn = get_db()
        cursor = conn.cursor()
        
        password_hash = hash_password(password)
        cursor.execute(
            "SELECT id, username, email FROM users WHERE email = ? AND password_hash = ?",
            (email, password_hash)
        )
        
        user = cursor.fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username'] if user['username'] else email.split('@')[0]
            flash(f'Welcome back!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login_new.html')


@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT balance FROM users WHERE id = ?", (session['user_id'],))
    balance = cursor.fetchone()['balance']
    
    cursor.execute(
        "SELECT type, amount, timestamp, recipient_name, payment_method, reference_number, merchant_name, item_name, category FROM transactions WHERE user_id = ? ORDER BY timestamp DESC LIMIT 10",
        (session['user_id'],)
    )
    transactions = cursor.fetchall()
    
    # Calculate statistics
    cursor.execute(
        "SELECT SUM(amount) as total FROM transactions WHERE user_id = ? AND type = 'DEPOSIT'",
        (session['user_id'],)
    )
    total_deposits = cursor.fetchone()['total'] or 0
    
    cursor.execute(
        "SELECT SUM(amount) as total FROM transactions WHERE user_id = ? AND type = 'WITHDRAW'",
        (session['user_id'],)
    )
    total_withdrawals = cursor.fetchone()['total'] or 0
    
    cursor.execute(
        "SELECT SUM(amount) as total FROM transactions WHERE user_id = ? AND type = 'TRANSFER_OUT'",
        (session['user_id'],)
    )
    total_transfers = cursor.fetchone()['total'] or 0
    
    cursor.execute(
        "SELECT SUM(amount) as total FROM transactions WHERE user_id = ? AND type = 'BILL_PAYMENT'",
        (session['user_id'],)
    )
    total_bills = cursor.fetchone()['total'] or 0
    
    # Calculate average transaction
    cursor.execute(
        "SELECT AVG(amount) as avg FROM transactions WHERE user_id = ?",
        (session['user_id'],)
    )
    avg_transaction = cursor.fetchone()['avg'] or 0
    
    conn.close()
    
    stats = {
        'total_deposits': total_deposits,
        'total_withdrawals': total_withdrawals,
        'total_transfers': total_transfers,
        'total_bills': total_bills,
        'avg_transaction': avg_transaction
    }
    
    return render_template('dashboard_new.html', balance=balance, transactions=transactions, stats=stats, now=datetime.now)


@app.route('/deposit', methods=['POST'])
@login_required
def deposit():
    """Deposit money."""
    try:
        amount = float(request.form.get('amount', 0))
        
        if amount <= 0:
            flash('Invalid amount', 'error')
            return redirect(url_for('dashboard'))
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("SELECT balance FROM users WHERE id = ?", (session['user_id'],))
        current_balance = cursor.fetchone()['balance']
        new_balance = current_balance + amount
        
        cursor.execute("UPDATE users SET balance = ? WHERE id = ?", (new_balance, session['user_id']))
        cursor.execute(
            "INSERT INTO transactions (user_id, type, amount, timestamp) VALUES (?, ?, ?, ?)",
            (session['user_id'], 'DEPOSIT', amount, datetime.now().isoformat())
        )
        
        conn.commit()
        conn.close()
        
        flash(f'Successfully deposited ${amount:.2f}', 'success')
    except ValueError:
        flash('Invalid amount', 'error')
    
    return redirect(url_for('dashboard'))


@app.route('/withdraw', methods=['POST'])
@login_required
def withdraw():
    """Withdraw money."""
    try:
        amount = float(request.form.get('amount', 0))
        
        if amount <= 0:
            flash('Invalid amount', 'error')
            return redirect(url_for('dashboard'))
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("SELECT balance FROM users WHERE id = ?", (session['user_id'],))
        current_balance = cursor.fetchone()['balance']
        
        if current_balance < amount:
            flash('Insufficient funds', 'error')
            conn.close()
            return redirect(url_for('dashboard'))
        
        new_balance = current_balance - amount
        
        cursor.execute("UPDATE users SET balance = ? WHERE id = ?", (new_balance, session['user_id']))
        cursor.execute(
            "INSERT INTO transactions (user_id, type, amount, timestamp) VALUES (?, ?, ?, ?)",
            (session['user_id'], 'WITHDRAW', amount, datetime.now().isoformat())
        )
        
        conn.commit()
        conn.close()
        
        flash(f'Successfully withdrew ${amount:.2f}', 'success')
    except ValueError:
        flash('Invalid amount', 'error')
    
    return redirect(url_for('dashboard'))


@app.route('/logout')
def logout():
    """User logout."""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('login'))


@app.route('/profile')
@login_required
def profile():
    """View user profile."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT username, email, phone, address, created_at FROM users WHERE id = ?",
        (session['user_id'],)
    )
    user = cursor.fetchone()
    conn.close()
    
    return render_template('profile.html', user=user)


@app.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit user profile."""
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE users SET email = ?, phone = ?, address = ? WHERE id = ?",
            (email, phone, address, session['user_id'])
        )
        
        conn.commit()
        conn.close()
        
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT username, email, phone, address FROM users WHERE id = ?",
        (session['user_id'],)
    )
    user = cursor.fetchone()
    conn.close()
    
    return render_template('edit_profile.html', user=user)


@app.route('/transfer', methods=['GET', 'POST'])
@login_required
def transfer():
    """Transfer money to another user."""
    if request.method == 'POST':
        recipient_username = request.form.get('recipient', '').strip()
        amount = float(request.form.get('amount', 0))
        payment_method = request.form.get('payment_method', 'INTERNAL')
        
        if amount <= 0:
            flash('Invalid amount', 'error')
            return redirect(url_for('transfer'))
        
        conn = get_db()
        cursor = conn.cursor()
        
        # Get sender balance
        cursor.execute("SELECT balance FROM users WHERE id = ?", (session['user_id'],))
        sender_balance = cursor.fetchone()['balance']
        
        if sender_balance < amount:
            flash('Insufficient funds', 'error')
            conn.close()
            return redirect(url_for('transfer'))
        
        # Get recipient
        cursor.execute("SELECT id, username FROM users WHERE username = ?", (recipient_username,))
        recipient = cursor.fetchone()
        
        if not recipient:
            flash('Recipient not found', 'error')
            conn.close()
            return redirect(url_for('transfer'))
        
        if recipient['id'] == session['user_id']:
            flash('Cannot transfer to yourself', 'error')
            conn.close()
            return redirect(url_for('transfer'))
        
        # Generate reference number
        import random
        import string
        reference = ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
        
        # Deduct from sender
        new_sender_balance = sender_balance - amount
        cursor.execute("UPDATE users SET balance = ? WHERE id = ?", (new_sender_balance, session['user_id']))
        
        # Add to recipient
        cursor.execute("SELECT balance FROM users WHERE id = ?", (recipient['id'],))
        recipient_balance = cursor.fetchone()['balance']
        new_recipient_balance = recipient_balance + amount
        cursor.execute("UPDATE users SET balance = ? WHERE id = ?", (new_recipient_balance, recipient['id']))
        
        # Record sender transaction
        cursor.execute(
            "INSERT INTO transactions (user_id, type, amount, timestamp, recipient_id, recipient_name, payment_method, reference_number) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (session['user_id'], 'TRANSFER_OUT', amount, datetime.now().isoformat(), recipient['id'], recipient['username'], payment_method, reference)
        )
        
        # Record recipient transaction
        cursor.execute(
            "INSERT INTO transactions (user_id, type, amount, timestamp, recipient_id, recipient_name, payment_method, reference_number) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (recipient['id'], 'TRANSFER_IN', amount, datetime.now().isoformat(), session['user_id'], session['username'], payment_method, reference)
        )
        
        # Create notification for recipient
        cursor.execute(
            "INSERT INTO notifications (user_id, title, message, type, created_at) VALUES (?, ?, ?, ?, ?)",
            (recipient['id'], 
             'Money Received', 
             f'You received ${amount:.2f} from {session["username"]} via {payment_method}. Ref: {reference}',
             'success',
             datetime.now().isoformat())
        )
        
        # Create notification for sender
        cursor.execute(
            "INSERT INTO notifications (user_id, title, message, type, created_at) VALUES (?, ?, ?, ?, ?)",
            (session['user_id'], 
             'Transfer Successful', 
             f'You sent ${amount:.2f} to {recipient["username"]} via {payment_method}. Ref: {reference}',
             'success',
             datetime.now().isoformat())
        )
        
        conn.commit()
        conn.close()
        
        flash(f'Successfully transferred ${amount:.2f} to {recipient_username} via {payment_method}', 'success')
        return redirect(url_for('dashboard'))
    
    # GET request - show transfer form
    conn = get_db()
    cursor = conn.cursor()
    
    # Get current user balance
    cursor.execute("SELECT balance FROM users WHERE id = ?", (session['user_id'],))
    balance = cursor.fetchone()['balance']
    
    # Get list of other users for autocomplete
    cursor.execute("SELECT username FROM users WHERE id != ? ORDER BY username", (session['user_id'],))
    users = cursor.fetchall()
    
    conn.close()
    
    return render_template('transfer_new.html', balance=balance, users=users)


@app.route('/api/search_users')
@login_required
def search_users():
    """Search for users by username."""
    query = request.args.get('q', '').strip()
    
    if len(query) < 2:
        return {'users': []}
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT username FROM users WHERE username LIKE ? AND id != ? LIMIT 10",
        (f'%{query}%', session['user_id'])
    )
    
    users = [row['username'] for row in cursor.fetchall()]
    conn.close()
    
    return {'users': users}


if __name__ == '__main__':
    init_db()
    app.run(debug=True)



@app.route('/transactions')
@login_required
def transactions():
    """View all transactions with filters."""
    filter_type = request.args.get('type', 'all')
    
    conn = get_db()
    cursor = conn.cursor()
    
    if filter_type == 'all':
        cursor.execute(
            "SELECT * FROM transactions WHERE user_id = ? ORDER BY timestamp DESC",
            (session['user_id'],)
        )
    else:
        cursor.execute(
            "SELECT * FROM transactions WHERE user_id = ? AND type = ? ORDER BY timestamp DESC",
            (session['user_id'], filter_type)
        )
    
    all_transactions = cursor.fetchall()
    
    # Get balance
    cursor.execute("SELECT balance FROM users WHERE id = ?", (session['user_id'],))
    balance = cursor.fetchone()['balance']
    
    conn.close()
    
    return render_template('transactions.html', transactions=all_transactions, balance=balance, filter_type=filter_type)


@app.route('/bills')
@login_required
def bills():
    """Bill payment page."""
    return render_template('bills_new.html')


@app.route('/bills/pay', methods=['POST'])
@login_required
def pay_bill():
    """Process bill payment."""
    bill_type = request.form.get('bill_type', '').strip()
    account_number = request.form.get('account_number', '').strip()
    amount = float(request.form.get('amount', 0))
    
    if amount <= 0:
        flash('Invalid amount', 'error')
        return redirect(url_for('bills'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get user balance
    cursor.execute("SELECT balance FROM users WHERE id = ?", (session['user_id'],))
    balance = cursor.fetchone()['balance']
    
    if balance < amount:
        flash('Insufficient funds', 'error')
        conn.close()
        return redirect(url_for('bills'))
    
    # Generate reference number
    import random
    import string
    reference = ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
    
    # Deduct from balance
    new_balance = balance - amount
    cursor.execute("UPDATE users SET balance = ? WHERE id = ?", (new_balance, session['user_id']))
    
    # Record transaction
    cursor.execute(
        "INSERT INTO transactions (user_id, type, amount, timestamp, reference_number, merchant_name, category) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (session['user_id'], 'BILL_PAYMENT', amount, datetime.now().isoformat(), reference, bill_type, account_number)
    )
    
    conn.commit()
    conn.close()
    
    flash(f'Successfully paid {bill_type} bill of ${amount:.2f}! Reference: {reference}', 'success')
    return redirect(url_for('dashboard'))


@app.route('/statement')
@login_required
def statement():
    """Generate account statement."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get user info
    cursor.execute("SELECT username, email, created_at, balance FROM users WHERE id = ?", (session['user_id'],))
    user = cursor.fetchone()
    
    # Get all transactions
    cursor.execute(
        "SELECT * FROM transactions WHERE user_id = ? ORDER BY timestamp DESC",
        (session['user_id'],)
    )
    all_transactions = cursor.fetchall()
    
    # Calculate statistics
    cursor.execute(
        "SELECT SUM(amount) as total FROM transactions WHERE user_id = ? AND type = 'DEPOSIT'",
        (session['user_id'],)
    )
    total_deposits = cursor.fetchone()['total'] or 0
    
    cursor.execute(
        "SELECT SUM(amount) as total FROM transactions WHERE user_id = ? AND type = 'WITHDRAW'",
        (session['user_id'],)
    )
    total_withdrawals = cursor.fetchone()['total'] or 0
    
    cursor.execute(
        "SELECT SUM(amount) as total FROM transactions WHERE user_id = ? AND type = 'TRANSFER_OUT'",
        (session['user_id'],)
    )
    total_transfers_out = cursor.fetchone()['total'] or 0
    
    cursor.execute(
        "SELECT SUM(amount) as total FROM transactions WHERE user_id = ? AND type = 'TRANSFER_IN'",
        (session['user_id'],)
    )
    total_transfers_in = cursor.fetchone()['total'] or 0
    
    cursor.execute(
        "SELECT SUM(amount) as total FROM transactions WHERE user_id = ? AND type = 'PURCHASE'",
        (session['user_id'],)
    )
    total_purchases = cursor.fetchone()['total'] or 0
    
    cursor.execute(
        "SELECT SUM(amount) as total FROM transactions WHERE user_id = ? AND type = 'BILL_PAYMENT'",
        (session['user_id'],)
    )
    total_bills = cursor.fetchone()['total'] or 0
    
    conn.close()
    
    stats = {
        'total_deposits': total_deposits,
        'total_withdrawals': total_withdrawals,
        'total_transfers_out': total_transfers_out,
        'total_transfers_in': total_transfers_in,
        'total_purchases': total_purchases,
        'total_bills': total_bills
    }
    
    return render_template('statement.html', user=user, transactions=all_transactions, stats=stats)



@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Forgot password - step 1: verify username."""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        
        if not username:
            flash('Please enter your username', 'error')
            return render_template('forgot_password.html')
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT id, security_question FROM users WHERE username = ?",
            (username,)
        )
        user = cursor.fetchone()
        conn.close()
        
        if user and user['security_question']:
            session['recovery_user_id'] = user['id']
            session['recovery_username'] = username
            return redirect(url_for('verify_security'))
        else:
            flash('Username not found or no security question set', 'error')
    
    return render_template('forgot_password.html')


@app.route('/verify-security', methods=['GET', 'POST'])
def verify_security():
    """Verify security question answer."""
    if 'recovery_user_id' not in session:
        return redirect(url_for('forgot_password'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT security_question, security_answer_hash FROM users WHERE id = ?",
        (session['recovery_user_id'],)
    )
    user = cursor.fetchone()
    conn.close()
    
    if not user:
        session.pop('recovery_user_id', None)
        session.pop('recovery_username', None)
        return redirect(url_for('forgot_password'))
    
    if request.method == 'POST':
        security_answer = request.form.get('security_answer', '').strip()
        
        if not security_answer:
            flash('Please answer the security question', 'error')
            return render_template('verify_security.html', question=user['security_question'])
        
        answer_hash = hash_password(security_answer.lower())
        
        if answer_hash == user['security_answer_hash']:
            session['recovery_verified'] = True
            return redirect(url_for('reset_password'))
        else:
            flash('Incorrect answer. Please try again.', 'error')
    
    return render_template('verify_security.html', question=user['security_question'])


@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    """Reset password after verification."""
    if 'recovery_verified' not in session or 'recovery_user_id' not in session:
        return redirect(url_for('forgot_password'))
    
    if request.method == 'POST':
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        if not new_password or not confirm_password:
            flash('Please fill in all fields', 'error')
            return render_template('reset_password.html')
        
        if new_password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('reset_password.html')
        
        if len(new_password) < 6:
            flash('Password must be at least 6 characters', 'error')
            return render_template('reset_password.html')
        
        conn = get_db()
        cursor = conn.cursor()
        
        new_password_hash = hash_password(new_password)
        cursor.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (new_password_hash, session['recovery_user_id'])
        )
        conn.commit()
        conn.close()
        
        # Clear recovery session
        session.pop('recovery_user_id', None)
        session.pop('recovery_username', None)
        session.pop('recovery_verified', None)
        
        flash('Password reset successfully! Please login with your new password.', 'success')
        return redirect(url_for('login'))
    
    return render_template('reset_password.html', username=session.get('recovery_username'))



@app.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Change password while logged in."""
    if request.method == 'POST':
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        if not all([current_password, new_password, confirm_password]):
            flash('All fields are required', 'error')
            return render_template('change_password.html')
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("SELECT password_hash FROM users WHERE id = ?", (session['user_id'],))
        user = cursor.fetchone()
        
        if hash_password(current_password) != user['password_hash']:
            flash('Current password is incorrect', 'error')
            conn.close()
            return render_template('change_password.html')
        
        if new_password != confirm_password:
            flash('New passwords do not match', 'error')
            conn.close()
            return render_template('change_password.html')
        
        if len(new_password) < 6:
            flash('Password must be at least 6 characters', 'error')
            conn.close()
            return render_template('change_password.html')
        
        new_password_hash = hash_password(new_password)
        cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_password_hash, session['user_id']))
        conn.commit()
        conn.close()
        
        flash('Password changed successfully!', 'success')
        return redirect(url_for('profile'))
    
    return render_template('change_password.html')


@app.route('/savings-goals')
@login_required
def savings_goals():
    """View savings goals."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT * FROM savings_goals WHERE user_id = ? ORDER BY created_at DESC",
        (session['user_id'],)
    )
    goals = cursor.fetchall()
    
    cursor.execute("SELECT balance FROM users WHERE id = ?", (session['user_id'],))
    balance = cursor.fetchone()['balance']
    
    conn.close()
    
    return render_template('savings_goals.html', goals=goals, balance=balance)


@app.route('/savings-goals/add', methods=['POST'])
@login_required
def add_savings_goal():
    """Add a new savings goal."""
    goal_name = request.form.get('goal_name', '').strip()
    target_amount = float(request.form.get('target_amount', 0))
    deadline = request.form.get('deadline', '')
    
    if not goal_name or target_amount <= 0:
        flash('Invalid goal details', 'error')
        return redirect(url_for('savings_goals'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO savings_goals (user_id, goal_name, target_amount, deadline, created_at) VALUES (?, ?, ?, ?, ?)",
        (session['user_id'], goal_name, target_amount, deadline, datetime.now().isoformat())
    )
    
    conn.commit()
    conn.close()
    
    flash(f'Savings goal "{goal_name}" created!', 'success')
    return redirect(url_for('savings_goals'))


@app.route('/savings-goals/<int:goal_id>/contribute', methods=['POST'])
@login_required
def contribute_to_goal(goal_id):
    """Contribute to a savings goal."""
    amount = float(request.form.get('amount', 0))
    
    if amount <= 0:
        flash('Invalid amount', 'error')
        return redirect(url_for('savings_goals'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT balance FROM users WHERE id = ?", (session['user_id'],))
    balance = cursor.fetchone()['balance']
    
    if balance < amount:
        flash('Insufficient funds', 'error')
        conn.close()
        return redirect(url_for('savings_goals'))
    
    cursor.execute(
        "SELECT current_amount, target_amount FROM savings_goals WHERE id = ? AND user_id = ?",
        (goal_id, session['user_id'])
    )
    goal = cursor.fetchone()
    
    if not goal:
        flash('Goal not found', 'error')
        conn.close()
        return redirect(url_for('savings_goals'))
    
    new_current = goal['current_amount'] + amount
    completed = 1 if new_current >= goal['target_amount'] else 0
    
    cursor.execute(
        "UPDATE savings_goals SET current_amount = ?, completed = ? WHERE id = ?",
        (new_current, completed, goal_id)
    )
    
    new_balance = balance - amount
    cursor.execute("UPDATE users SET balance = ? WHERE id = ?", (new_balance, session['user_id']))
    
    cursor.execute(
        "INSERT INTO transactions (user_id, type, amount, timestamp, category) VALUES (?, ?, ?, ?, ?)",
        (session['user_id'], 'SAVINGS', amount, datetime.now().isoformat(), f'Goal: {goal_id}')
    )
    
    conn.commit()
    conn.close()
    
    if completed:
        flash('Congratulations! Goal completed! 🎉', 'success')
    else:
        flash(f'Contributed ${amount:.2f} to your goal!', 'success')
    
    return redirect(url_for('savings_goals'))


@app.route('/toggle-theme')
@login_required
def toggle_theme():
    """Toggle between light and dark theme."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT theme FROM users WHERE id = ?", (session['user_id'],))
    current_theme = cursor.fetchone()['theme']
    
    new_theme = 'dark' if current_theme == 'light' else 'light'
    
    cursor.execute("UPDATE users SET theme = ? WHERE id = ?", (new_theme, session['user_id']))
    conn.commit()
    conn.close()
    
    session['theme'] = new_theme
    return redirect(request.referrer or url_for('dashboard'))



@app.route('/messages')
@login_required
def messages():
    """View all conversations."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get all conversations for current user
    cursor.execute('''
        SELECT c.id, c.user1_id, c.user2_id, c.last_message_at,
               CASE 
                   WHEN c.user1_id = ? THEN u2.username
                   ELSE u1.username
               END as other_username,
               CASE 
                   WHEN c.user1_id = ? THEN c.user2_id
                   ELSE c.user1_id
               END as other_user_id,
               (SELECT COUNT(*) FROM messages 
                WHERE conversation_id = c.id 
                AND receiver_id = ? 
                AND is_read = 0) as unread_count,
               (SELECT message FROM messages 
                WHERE conversation_id = c.id 
                ORDER BY sent_at DESC LIMIT 1) as last_message
        FROM conversations c
        JOIN users u1 ON c.user1_id = u1.id
        JOIN users u2 ON c.user2_id = u2.id
        WHERE c.user1_id = ? OR c.user2_id = ?
        ORDER BY c.last_message_at DESC
    ''', (session['user_id'], session['user_id'], session['user_id'], session['user_id'], session['user_id']))
    
    conversations = cursor.fetchall()
    
    # Get total unread count
    cursor.execute('''
        SELECT COUNT(*) as total_unread
        FROM messages
        WHERE receiver_id = ? AND is_read = 0
    ''', (session['user_id'],))
    
    total_unread = cursor.fetchone()['total_unread']
    
    conn.close()
    
    return render_template('messages.html', conversations=conversations, total_unread=total_unread)


@app.route('/messages/chat/<int:user_id>')
@login_required
def chat(user_id):
    """Chat with a specific user."""
    if user_id == session['user_id']:
        flash('Cannot chat with yourself', 'error')
        return redirect(url_for('messages'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get other user info
    cursor.execute("SELECT username FROM users WHERE id = ?", (user_id,))
    other_user = cursor.fetchone()
    
    if not other_user:
        flash('User not found', 'error')
        conn.close()
        return redirect(url_for('messages'))
    
    # Get or create conversation
    cursor.execute('''
        SELECT id FROM conversations 
        WHERE (user1_id = ? AND user2_id = ?) OR (user1_id = ? AND user2_id = ?)
    ''', (session['user_id'], user_id, user_id, session['user_id']))
    
    conversation = cursor.fetchone()
    
    if not conversation:
        # Create new conversation
        cursor.execute('''
            INSERT INTO conversations (user1_id, user2_id, created_at, last_message_at)
            VALUES (?, ?, ?, ?)
        ''', (min(session['user_id'], user_id), max(session['user_id'], user_id), 
              datetime.now().isoformat(), datetime.now().isoformat()))
        conversation_id = cursor.lastrowid
        conn.commit()
    else:
        conversation_id = conversation['id']
    
    # Get all messages in conversation
    cursor.execute('''
        SELECT m.*, u.username as sender_username
        FROM messages m
        JOIN users u ON m.sender_id = u.id
        WHERE m.conversation_id = ?
        ORDER BY m.sent_at ASC
    ''', (conversation_id,))
    
    chat_messages = cursor.fetchall()
    
    # Mark messages as read
    cursor.execute('''
        UPDATE messages 
        SET is_read = 1 
        WHERE conversation_id = ? AND receiver_id = ? AND is_read = 0
    ''', (conversation_id, session['user_id']))
    
    conn.commit()
    conn.close()
    
    return render_template('chat.html', 
                         other_user=other_user, 
                         other_user_id=user_id,
                         conversation_id=conversation_id,
                         messages=chat_messages)


@app.route('/messages/send', methods=['POST'])
@login_required
def send_message():
    """Send a message."""
    receiver_id = int(request.form.get('receiver_id'))
    message_text = request.form.get('message', '').strip()
    
    if not message_text:
        flash('Message cannot be empty', 'error')
        return redirect(url_for('chat', user_id=receiver_id))
    
    if receiver_id == session['user_id']:
        flash('Cannot send message to yourself', 'error')
        return redirect(url_for('messages'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get or create conversation
    cursor.execute('''
        SELECT id FROM conversations 
        WHERE (user1_id = ? AND user2_id = ?) OR (user1_id = ? AND user2_id = ?)
    ''', (session['user_id'], receiver_id, receiver_id, session['user_id']))
    
    conversation = cursor.fetchone()
    
    if not conversation:
        cursor.execute('''
            INSERT INTO conversations (user1_id, user2_id, created_at, last_message_at)
            VALUES (?, ?, ?, ?)
        ''', (min(session['user_id'], receiver_id), max(session['user_id'], receiver_id),
              datetime.now().isoformat(), datetime.now().isoformat()))
        conversation_id = cursor.lastrowid
    else:
        conversation_id = conversation['id']
        # Update last message time
        cursor.execute('''
            UPDATE conversations SET last_message_at = ? WHERE id = ?
        ''', (datetime.now().isoformat(), conversation_id))
    
    # Insert message
    cursor.execute('''
        INSERT INTO messages (conversation_id, sender_id, receiver_id, message, sent_at)
        VALUES (?, ?, ?, ?, ?)
    ''', (conversation_id, session['user_id'], receiver_id, message_text, datetime.now().isoformat()))
    
    conn.commit()
    conn.close()
    
    return redirect(url_for('chat', user_id=receiver_id))


@app.route('/api/messages/<int:user_id>')
@login_required
def get_chat_messages(user_id):
    """API endpoint to fetch chat messages without page reload."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get conversation
    cursor.execute('''
        SELECT id FROM conversations 
        WHERE (user1_id = ? AND user2_id = ?) OR (user1_id = ? AND user2_id = ?)
    ''', (session['user_id'], user_id, user_id, session['user_id']))
    
    conversation = cursor.fetchone()
    
    if not conversation:
        conn.close()
        return {'messages': []}
    
    conversation_id = conversation['id']
    
    # Get all messages
    cursor.execute('''
        SELECT m.*, u.username as sender_username
        FROM messages m
        JOIN users u ON m.sender_id = u.id
        WHERE m.conversation_id = ?
        ORDER BY m.sent_at ASC
    ''', (conversation_id,))
    
    messages = cursor.fetchall()
    
    # Mark messages as read
    cursor.execute('''
        UPDATE messages 
        SET is_read = 1 
        WHERE conversation_id = ? AND receiver_id = ? AND is_read = 0
    ''', (conversation_id, session['user_id']))
    
    conn.commit()
    conn.close()
    
    # Convert to list of dicts
    messages_list = []
    for msg in messages:
        messages_list.append({
            'id': msg['id'],
            'sender_id': msg['sender_id'],
            'message': msg['message'],
            'sent_at': msg['sent_at'],
            'sender_username': msg['sender_username']
        })
    
    return {'messages': messages_list}


@app.route('/messages/new')
@login_required
def new_message():
    """Start a new conversation."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get all users except current user
    cursor.execute('''
        SELECT id, username FROM users 
        WHERE id != ? 
        ORDER BY username
    ''', (session['user_id'],))
    
    users = cursor.fetchall()
    conn.close()
    
    return render_template('new_message.html', users=users)


@app.route('/api/unread-messages')
@login_required
def get_unread_count():
    """Get unread message count (for notifications)."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT COUNT(*) as count
        FROM messages
        WHERE receiver_id = ? AND is_read = 0
    ''', (session['user_id'],))
    
    result = cursor.fetchone()
    conn.close()
    
    return {'unread': result['count']}


@app.route('/notifications')
@login_required
def notifications():
    """View all notifications."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM notifications 
        WHERE user_id = ? 
        ORDER BY created_at DESC
    ''', (session['user_id'],))
    
    all_notifications = cursor.fetchall()
    
    conn.close()
    
    return render_template('notifications.html', notifications=all_notifications)


@app.route('/notifications/mark-read/<int:notification_id>', methods=['POST'])
@login_required
def mark_notification_read(notification_id):
    """Mark a notification as read."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE notifications 
        SET is_read = 1 
        WHERE id = ? AND user_id = ?
    ''', (notification_id, session['user_id']))
    
    conn.commit()
    conn.close()
    
    return redirect(url_for('notifications'))


@app.route('/notifications/mark-all-read', methods=['POST'])
@login_required
def mark_all_notifications_read():
    """Mark all notifications as read."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE notifications 
        SET is_read = 1 
        WHERE user_id = ? AND is_read = 0
    ''', (session['user_id'],))
    
    conn.commit()
    conn.close()
    
    flash('All notifications marked as read', 'success')
    return redirect(url_for('notifications'))


@app.route('/notifications/delete/<int:notification_id>', methods=['POST'])
@login_required
def delete_notification(notification_id):
    """Delete a notification."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        DELETE FROM notifications 
        WHERE id = ? AND user_id = ?
    ''', (notification_id, session['user_id']))
    
    conn.commit()
    conn.close()
    
    return redirect(url_for('notifications'))


@app.route('/api/unread-notifications')
@login_required
def get_unread_notifications_count():
    """Get unread notification count."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT COUNT(*) as count
        FROM notifications
        WHERE user_id = ? AND is_read = 0
    ''', (session['user_id'],))
    
    result = cursor.fetchone()
    conn.close()
    
    return {'unread': result['count']}


if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='127.0.0.1', port=5000)
