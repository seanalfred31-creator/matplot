"""
Admin Routes for Secure Bank
Complete admin panel functionality
"""

from flask import render_template, request, redirect, url_for, session, flash, jsonify
from datetime import datetime, timedelta
from functools import wraps
import sqlite3

# Admin authentication decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'error')
            return redirect(url_for('login'))
        
        # Check if user is admin
        conn = sqlite3.connect('bank.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT is_admin FROM users WHERE id = ?", (session['user_id'],))
        user = cursor.fetchone()
        conn.close()
        
        if not user or not user['is_admin']:
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('dashboard'))
        
        return f(*args, **kwargs)
    return decorated_function

# Add these routes to your app.py

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    """Admin dashboard with overview."""
    conn = sqlite3.connect('bank.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get statistics
    cursor.execute("SELECT COUNT(*) as total FROM users WHERE is_admin = 0")
    total_users = cursor.fetchone()['total']
    
    cursor.execute("SELECT SUM(balance) as total FROM users WHERE is_admin = 0")
    total_balance = cursor.fetchone()['total'] or 0
    
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("SELECT COUNT(*) as total FROM transactions WHERE DATE(timestamp) = ?", (today,))
    today_transactions = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as total FROM support_tickets WHERE status IN ('open', 'in_progress')")
    open_tickets = cursor.fetchone()['total']
    
    stats = {
        'total_users': total_users,
        'total_balance': total_balance,
        'today_transactions': today_transactions,
        'open_tickets': open_tickets
    }
    
    # Get recent transactions with usernames
    cursor.execute("""
        SELECT t.*, u.username 
        FROM transactions t
        JOIN users u ON t.user_id = u.id
        ORDER BY t.timestamp DESC
        LIMIT 20
    """)
    recent_transactions = cursor.fetchall()
    
    # Get suspicious activities
    cursor.execute("""
        SELECT sa.*, u.username
        FROM suspicious_activities sa
        JOIN users u ON sa.user_id = u.id
        WHERE sa.is_reviewed = 0
        ORDER BY sa.created_at DESC
        LIMIT 10
    """)
    suspicious_activities = cursor.fetchall()
    
    # Get support tickets
    cursor.execute("""
        SELECT st.*, u.username
        FROM support_tickets st
        JOIN users u ON st.user_id = u.id
        WHERE st.status IN ('open', 'in_progress')
        ORDER BY 
            CASE st.priority
                WHEN 'urgent' THEN 1
                WHEN 'high' THEN 2
                WHEN 'medium' THEN 3
                ELSE 4
            END,
            st.created_at DESC
        LIMIT 10
    """)
    support_tickets = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin_dashboard.html',
                         stats=stats,
                         recent_transactions=recent_transactions,
                         suspicious_activities=suspicious_activities,
                         support_tickets=support_tickets)

@app.route('/admin/users')
@admin_required
def admin_users():
    """View and manage all users."""
    conn = sqlite3.connect('bank.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    search = request.args.get('search', '')
    if search:
        cursor.execute("""
            SELECT * FROM users 
            WHERE is_admin = 0 AND (username LIKE ? OR email LIKE ?)
            ORDER BY created_at DESC
        """, (f'%{search}%', f'%{search}%'))
    else:
        cursor.execute("SELECT * FROM users WHERE is_admin = 0 ORDER BY created_at DESC")
    
    users = cursor.fetchall()
    conn.close()
    
    return render_template('admin_users.html', users=users, search=search)

@app.route('/admin/user/<int:user_id>')
@admin_required
def admin_user_detail(user_id):
    """View detailed user information."""
    conn = sqlite3.connect('bank.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get user info
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    
    if not user:
        flash('User not found', 'error')
        return redirect(url_for('admin_users'))
    
    # Get user transactions
    cursor.execute("""
        SELECT * FROM transactions 
        WHERE user_id = ? 
        ORDER BY timestamp DESC 
        LIMIT 50
    """, (user_id,))
    transactions = cursor.fetchall()
    
    # Get login history
    cursor.execute("""
        SELECT * FROM login_history 
        WHERE user_id = ? 
        ORDER BY login_time DESC 
        LIMIT 20
    """, (user_id,))
    login_history = cursor.fetchall()
    
    # Get admin notes
    cursor.execute("""
        SELECT an.*, u.username as admin_name
        FROM admin_notes an
        JOIN users u ON an.admin_id = u.id
        WHERE an.user_id = ?
        ORDER BY an.created_at DESC
    """, (user_id,))
    admin_notes = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin_user_detail.html',
                         user=user,
                         transactions=transactions,
                         login_history=login_history,
                         admin_notes=admin_notes)

@app.route('/admin/user/<int:user_id>/suspend', methods=['POST'])
@admin_required
def admin_suspend_user(user_id):
    """Suspend a user account."""
    reason = request.form.get('reason', 'No reason provided')
    
    conn = sqlite3.connect('bank.db')
    cursor = conn.cursor()
    
    # Update user status
    cursor.execute("UPDATE users SET account_status = 'suspended' WHERE id = ?", (user_id,))
    
    # Log action
    cursor.execute("""
        INSERT INTO account_actions (user_id, admin_id, action_type, reason, created_at)
        VALUES (?, ?, 'suspend', ?, ?)
    """, (user_id, session['user_id'], reason, datetime.now().isoformat()))
    
    # Log admin activity
    cursor.execute("""
        INSERT INTO admin_activity_log (admin_id, action_type, target_user_id, description, created_at)
        VALUES (?, 'suspend_user', ?, ?, ?)
    """, (session['user_id'], user_id, f'Suspended user. Reason: {reason}', datetime.now().isoformat()))
    
    conn.commit()
    conn.close()
    
    flash('User account suspended successfully', 'success')
    return redirect(url_for('admin_user_detail', user_id=user_id))

@app.route('/admin/transactions')
@admin_required
def admin_transactions():
    """View all transactions."""
    conn = sqlite3.connect('bank.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get filter parameters
    transaction_type = request.args.get('type', 'all')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    query = """
        SELECT t.*, u.username
        FROM transactions t
        JOIN users u ON t.user_id = u.id
        WHERE 1=1
    """
    params = []
    
    if transaction_type != 'all':
        query += " AND t.type = ?"
        params.append(transaction_type)
    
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
                         transaction_type=transaction_type,
                         date_from=date_from,
                         date_to=date_to)

@app.route('/admin/support')
@admin_required
def admin_support():
    """View all support tickets."""
    conn = sqlite3.connect('bank.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    status_filter = request.args.get('status', 'all')
    
    if status_filter == 'all':
        cursor.execute("""
            SELECT st.*, u.username
            FROM support_tickets st
            JOIN users u ON st.user_id = u.id
            ORDER BY st.created_at DESC
        """)
    else:
        cursor.execute("""
            SELECT st.*, u.username
            FROM support_tickets st
            JOIN users u ON st.user_id = u.id
            WHERE st.status = ?
            ORDER BY st.created_at DESC
        """, (status_filter,))
    
    tickets = cursor.fetchall()
    conn.close()
    
    return render_template('admin_support.html', tickets=tickets, status_filter=status_filter)

@app.route('/admin/ticket/<int:ticket_id>')
@admin_required
def admin_ticket_detail(ticket_id):
    """View and respond to support ticket."""
    conn = sqlite3.connect('bank.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get ticket
    cursor.execute("""
        SELECT st.*, u.username, u.email
        FROM support_tickets st
        JOIN users u ON st.user_id = u.id
        WHERE st.id = ?
    """, (ticket_id,))
    ticket = cursor.fetchone()
    
    if not ticket:
        flash('Ticket not found', 'error')
        return redirect(url_for('admin_support'))
    
    # Get messages
    cursor.execute("""
        SELECT tm.*, u.username
        FROM ticket_messages tm
        JOIN users u ON tm.sender_id = u.id
        WHERE tm.ticket_id = ?
        ORDER BY tm.created_at ASC
    """, (ticket_id,))
    messages = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin_ticket_detail.html', ticket=ticket, messages=messages)

@app.route('/admin/ticket/<int:ticket_id>/reply', methods=['POST'])
@admin_required
def admin_ticket_reply(ticket_id):
    """Reply to a support ticket."""
    message = request.form.get('message', '').strip()
    
    if not message:
        flash('Message cannot be empty', 'error')
        return redirect(url_for('admin_ticket_detail', ticket_id=ticket_id))
    
    conn = sqlite3.connect('bank.db')
    cursor = conn.cursor()
    
    # Add message
    cursor.execute("""
        INSERT INTO ticket_messages (ticket_id, sender_id, message, is_admin, created_at)
        VALUES (?, ?, ?, 1, ?)
    """, (ticket_id, session['user_id'], message, datetime.now().isoformat()))
    
    # Update ticket status
    cursor.execute("""
        UPDATE support_tickets 
        SET status = 'in_progress', updated_at = ?
        WHERE id = ?
    """, (datetime.now().isoformat(), ticket_id))
    
    conn.commit()
    conn.close()
    
    flash('Reply sent successfully', 'success')
    return redirect(url_for('admin_ticket_detail', ticket_id=ticket_id))

# API endpoint for admin statistics
@app.route('/api/admin/stats')
@admin_required
def admin_stats_api():
    """Get admin statistics for dashboard."""
    conn = sqlite3.connect('bank.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Get various statistics
    cursor.execute("SELECT COUNT(*) as count FROM users WHERE is_admin = 0")
    total_users = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM transactions WHERE DATE(timestamp) = DATE('now')")
    today_transactions = cursor.fetchone()['count']
    
    cursor.execute("SELECT COUNT(*) as count FROM support_tickets WHERE status = 'open'")
    open_tickets = cursor.fetchone()['count']
    
    conn.close()
    
    return jsonify({
        'total_users': total_users,
        'today_transactions': today_transactions,
        'open_tickets': open_tickets
    })
