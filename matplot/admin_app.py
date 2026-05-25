"""
Separate Admin Application for Secure Bank
Runs independently on port 5001
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import hashlib
from datetime import datetime
from functools import wraps

admin_app = Flask(__name__)
admin_app.secret_key = 'admin-secret-key-change-in-production'

DATABASE = 'bank.db'


def get_db():
    """Get database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password):
    """Hash password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def admin_required(f):
    """Decorator to require admin login."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Please login as admin first', 'error')
            return redirect(url_for('admin_login'))
        
        # Verify admin status
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT is_admin FROM users WHERE id = ?", (session['admin_id'],))
        user = cursor.fetchone()
        conn.close()
        
        if not user or not user['is_admin']:
            session.clear()
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('admin_login'))
        
        return f(*args, **kwargs)
    return decorated_function


@admin_app.route('/')
def admin_index():
    """Redirect to admin login or dashboard."""
    if 'admin_id' in session:
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('admin_login'))


@admin_app.route('/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page."""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, username, password_hash, is_admin 
            FROM users 
            WHERE email = ?
        """, (email,))
        
        user = cursor.fetchone()
        conn.close()
        
        if user and user['password_hash'] == hash_password(password):
            if user['is_admin']:
                session['admin_id'] = user['id']
                session['admin_username'] = user['username']
                flash('Welcome to Admin Panel!', 'success')
                return redirect(url_for('admin_dashboard'))
            else:
                flash('Access denied. Admin privileges required.', 'error')
        else:
            flash('Invalid credentials', 'error')
    
    return render_template('admin_login.html')


@admin_app.route('/logout')
def admin_logout():
    """Admin logout."""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('admin_login'))


@admin_app.route('/dashboard')
@admin_required
def admin_dashboard():
    """Admin dashboard with statistics."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get statistics
    cursor.execute("SELECT COUNT(*) as total FROM users WHERE is_admin = 0")
    total_users = cursor.fetchone()['total']
    
    cursor.execute("SELECT SUM(balance) as total FROM users WHERE is_admin = 0")
    total_balance = cursor.fetchone()['total'] or 0
    
    cursor.execute("SELECT COUNT(*) as total FROM transactions")
    total_transactions = cursor.fetchone()['total']
    
    cursor.execute("""
        SELECT COUNT(*) as total FROM support_tickets 
        WHERE status IN ('open', 'in_progress')
    """)
    open_tickets = cursor.fetchone()['total']
    
    stats = {
        'total_users': total_users,
        'total_balance': total_balance,
        'total_transactions': total_transactions,
        'open_tickets': open_tickets
    }
    
    # Get recent transactions
    cursor.execute("""
        SELECT t.*, u.username, u.email
        FROM transactions t
        JOIN users u ON t.user_id = u.id
        ORDER BY t.timestamp DESC
        LIMIT 20
    """)
    recent_transactions = cursor.fetchall()
    
    # Get suspicious activities if table exists
    try:
        cursor.execute("""
            SELECT sa.*, u.username
            FROM suspicious_activities sa
            JOIN users u ON sa.user_id = u.id
            WHERE sa.is_reviewed = 0
            ORDER BY sa.created_at DESC
            LIMIT 10
        """)
        suspicious_activities = cursor.fetchall()
    except:
        suspicious_activities = []
    
    conn.close()
    
    return render_template('admin_dashboard_enhanced.html',
                         stats=stats,
                         recent_transactions=recent_transactions,
                         suspicious_activities=suspicious_activities)


@admin_app.route('/users')
@admin_required
def admin_users():
    """View all users."""
    conn = get_db()
    cursor = conn.cursor()
    
    search = request.args.get('search', '')
    
    if search:
        cursor.execute("""
            SELECT id, username, email, balance, created_at, is_locked, is_verified
            FROM users
            WHERE is_admin = 0 AND (username LIKE ? OR email LIKE ?)
            ORDER BY created_at DESC
        """, (f'%{search}%', f'%{search}%'))
    else:
        cursor.execute("""
            SELECT id, username, email, balance, created_at, is_locked, is_verified
            FROM users
            WHERE is_admin = 0
            ORDER BY created_at DESC
        """)
    
    users = cursor.fetchall()
    conn.close()
    
    return render_template('admin_users.html', users=users, search=search)


@admin_app.route('/user/<int:user_id>')
@admin_required
def admin_user_detail(user_id):
    """View user details."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get user info
    cursor.execute("""
        SELECT * FROM users WHERE id = ?
    """, (user_id,))
    user = cursor.fetchone()
    
    if not user:
        flash('User not found', 'error')
        conn.close()
        return redirect(url_for('admin_users'))
    
    # Get user transactions
    cursor.execute("""
        SELECT * FROM transactions
        WHERE user_id = ?
        ORDER BY timestamp DESC
        LIMIT 50
    """, (user_id,))
    transactions = cursor.fetchall()
    
    # Get login history if table exists
    try:
        cursor.execute("""
            SELECT * FROM login_history
            WHERE user_id = ?
            ORDER BY login_time DESC
            LIMIT 20
        """, (user_id,))
        login_history = cursor.fetchall()
    except:
        login_history = []
    
    conn.close()
    
    return render_template('admin_user_detail.html',
                         user=user,
                         transactions=transactions,
                         login_history=login_history)


@admin_app.route('/user/<int:user_id>/suspend', methods=['POST'])
@admin_required
def admin_suspend_user(user_id):
    """Suspend or unsuspend a user."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get current status
    cursor.execute("SELECT is_locked, username FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    
    if not user:
        flash('User not found', 'error')
        conn.close()
        return redirect(url_for('admin_users'))
    
    # Toggle lock status
    new_status = 0 if user['is_locked'] else 1
    cursor.execute("UPDATE users SET is_locked = ? WHERE id = ?", (new_status, user_id))
    
    # Log the action
    action = 'suspended' if new_status else 'unsuspended'
    try:
        cursor.execute("""
            INSERT INTO account_actions (user_id, admin_id, action, reason, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, session['admin_id'], action, 
              request.form.get('reason', 'Admin action'), 
              datetime.now().isoformat()))
    except:
        pass  # Table might not exist
    
    conn.commit()
    conn.close()
    
    flash(f'User {user["username"]} has been {action}', 'success')
    return redirect(url_for('admin_user_detail', user_id=user_id))


@admin_app.route('/transactions')
@admin_required
def admin_transactions():
    """View all transactions."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get filters
    trans_type = request.args.get('type', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    query = """
        SELECT t.*, u.username, u.email
        FROM transactions t
        JOIN users u ON t.user_id = u.id
        WHERE 1=1
    """
    params = []
    
    if trans_type:
        query += " AND t.type = ?"
        params.append(trans_type)
    
    if date_from:
        query += " AND DATE(t.timestamp) >= ?"
        params.append(date_from)
    
    if date_to:
        query += " AND DATE(t.timestamp) <= ?"
        params.append(date_to)
    
    query += " ORDER BY t.timestamp DESC LIMIT 100"
    
    cursor.execute(query, params)
    transactions = cursor.fetchall()
    conn.close()
    
    return render_template('admin_transactions.html',
                         transactions=transactions,
                         trans_type=trans_type,
                         date_from=date_from,
                         date_to=date_to)


@admin_app.route('/support')
@admin_required
def admin_support():
    """View support tickets."""
    conn = get_db()
    cursor = conn.cursor()
    
    status_filter = request.args.get('status', 'all')
    
    try:
        if status_filter == 'all':
            cursor.execute("""
                SELECT st.*, u.username, u.email
                FROM support_tickets st
                JOIN users u ON st.user_id = u.id
                ORDER BY 
                    CASE st.priority
                        WHEN 'urgent' THEN 1
                        WHEN 'high' THEN 2
                        WHEN 'medium' THEN 3
                        ELSE 4
                    END,
                    st.created_at DESC
            """)
        else:
            cursor.execute("""
                SELECT st.*, u.username, u.email
                FROM support_tickets st
                JOIN users u ON st.user_id = u.id
                WHERE st.status = ?
                ORDER BY 
                    CASE st.priority
                        WHEN 'urgent' THEN 1
                        WHEN 'high' THEN 2
                        WHEN 'medium' THEN 3
                        ELSE 4
                    END,
                    st.created_at DESC
            """, (status_filter,))
        
        tickets = cursor.fetchall()
    except:
        tickets = []
        flash('Support tickets table not initialized', 'warning')
    
    conn.close()
    
    return render_template('admin_support.html', 
                         tickets=tickets, 
                         status_filter=status_filter)


# Custom Jinja2 filter for currency formatting
@admin_app.template_filter('currency')
def currency_filter(value):
    """Format number as currency with commas and 2 decimal places."""
    try:
        return "{:,.2f}".format(float(value))
    except (ValueError, TypeError):
        return "0.00"


if __name__ == '__main__':
    print("="*70)
    print("🔐 ADMIN PANEL - SECURE BANK")
    print("="*70)
    print()
    print("Admin URL: http://127.0.0.1:5001")
    print()
    print("Admin Login:")
    print("  Email:    admin@securebank.com")
    print("  Password: admin123")
    print()
    print("="*70)
    print()
    
    admin_app.run(debug=True, host='127.0.0.1', port=5001)
