"""
Complete Routes for All 12 Features
Add these to your app.py
"""

from flask import render_template, request, redirect, url_for, session, flash, jsonify
from datetime import datetime, timedelta
import random
import string
import hashlib

# ============ CARDS MANAGEMENT ============

@app.route('/cards')
@login_required
def cards():
    """View all user cards."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM cards WHERE user_id = ? ORDER BY created_at DESC", (session['user_id'],))
    cards = cursor.fetchall()
    
    # Calculate statistics
    total_limit = sum([card['monthly_limit'] for card in cards])
    month_spent = sum([card['current_month_spent'] for card in cards])
    
    conn.close()
    return render_template('cards_dashboard.html', cards=cards, total_limit=total_limit, month_spent=month_spent)

@app.route('/cards/create', methods=['GET', 'POST'])
@login_required
def create_card():
    """Create a new virtual card."""
    if request.method == 'POST':
        card_type = request.form.get('card_type', 'debit')
        card_name = request.form.get('card_name', 'My Card')
        daily_limit = float(request.form.get('daily_limit', 5000))
        monthly_limit = float(request.form.get('monthly_limit', 50000))
        
        # Generate card details
        card_number = '4' + ''.join([str(random.randint(0, 9)) for _ in range(15)])
        cvv = ''.join([str(random.randint(0, 9)) for _ in range(3)])
        expiry = (datetime.now() + timedelta(days=1825)).strftime('%m/%y')
        pin_hash = hashlib.sha256('1234'.encode()).hexdigest()
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO cards (user_id, card_number, card_type, card_name, cvv, 
                             expiry_date, daily_limit, monthly_limit, pin_hash, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (session['user_id'], card_number, card_type, card_name, cvv, 
              expiry, daily_limit, monthly_limit, pin_hash, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        
        flash(f'{card_type.title()} card created successfully!', 'success')
        return redirect(url_for('cards'))
    
    return render_template('create_card.html')

@app.route('/cards/<int:card_id>')
@login_required
def card_detail(card_id):
    """View card details."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM cards WHERE id = ? AND user_id = ?", (card_id, session['user_id']))
    card = cursor.fetchone()
    
    if not card:
        flash('Card not found', 'error')
        return redirect(url_for('cards'))
    
    conn.close()
    return render_template('card_detail.html', card=card)

@app.route('/cards/<int:card_id>/block', methods=['POST'])
@login_required
def block_card(card_id):
    """Block/unblock a card."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT status FROM cards WHERE id = ? AND user_id = ?", (card_id, session['user_id']))
    card = cursor.fetchone()
    
    if card:
        new_status = 'blocked' if card['status'] == 'active' else 'active'
        cursor.execute("UPDATE cards SET status = ? WHERE id = ?", (new_status, card_id))
        conn.commit()
        flash(f'Card {new_status}!', 'success')
    
    conn.close()
    return redirect(url_for('card_detail', card_id=card_id))

# ============ BUDGET PLANNER ============

@app.route('/budgets')
@login_required
def budgets():
    """View all budgets."""
    conn = get_db()
    cursor = conn.cursor()
    
    current_month = datetime.now().strftime('%Y-%m')
    
    cursor.execute("""
        SELECT * FROM budgets 
        WHERE user_id = ? AND month = ?
        ORDER BY category
    """, (session['user_id'], current_month))
    budgets = cursor.fetchall()
    
    # Calculate totals
    total_budget = sum([b['monthly_limit'] for b in budgets])
    total_spent = sum([b['current_spent'] for b in budgets])
    
    conn.close()
    return render_template('budgets.html', budgets=budgets, 
                         total_budget=total_budget, total_spent=total_spent)

@app.route('/budgets/create', methods=['GET', 'POST'])
@login_required
def create_budget():
    """Create a new budget."""
    if request.method == 'POST':
        category = request.form.get('category')
        monthly_limit = float(request.form.get('monthly_limit', 0))
        alert_threshold = float(request.form.get('alert_threshold', 80))
        
        current_month = datetime.now().strftime('%Y-%m')
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO budgets (user_id, category, monthly_limit, month, alert_threshold, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (session['user_id'], category, monthly_limit, current_month, 
              alert_threshold, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        
        flash(f'Budget for {category} created!', 'success')
        return redirect(url_for('budgets'))
    
    return render_template('create_budget.html')

# ============ QR CODE PAYMENTS ============

@app.route('/qr')
@login_required
def qr_hub():
    """QR code payment hub."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM qr_codes 
        WHERE user_id = ? AND is_active = 1
        ORDER BY created_at DESC
        LIMIT 10
    """, (session['user_id'],))
    qr_codes = cursor.fetchall()
    
    conn.close()
    return render_template('qr_hub.html', qr_codes=qr_codes)

@app.route('/qr/generate', methods=['GET', 'POST'])
@login_required
def generate_qr():
    """Generate QR code for receiving payment."""
    if request.method == 'POST':
        amount = request.form.get('amount')
        description = request.form.get('description', '')
        expires_in_hours = int(request.form.get('expires_in_hours', 24))
        
        # Generate unique QR code
        qr_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=16))
        expires_at = (datetime.now() + timedelta(hours=expires_in_hours)).isoformat()
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO qr_codes (user_id, qr_code, amount, description, expires_at, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (session['user_id'], qr_code, amount, description, expires_at, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        
        flash('QR code generated successfully!', 'success')
        return redirect(url_for('qr_hub'))
    
    return render_template('generate_qr.html')

# ============ REWARDS & CASHBACK ============

@app.route('/rewards')
@login_required
def rewards():
    """View rewards dashboard."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get or create rewards account
    cursor.execute("SELECT * FROM rewards WHERE user_id = ?", (session['user_id'],))
    rewards = cursor.fetchone()
    
    if not rewards:
        cursor.execute("""
            INSERT INTO rewards (user_id, points, cashback_balance, tier)
            VALUES (?, 0, 0.0, 'bronze')
        """, (session['user_id'],))
        conn.commit()
        cursor.execute("SELECT * FROM rewards WHERE user_id = ?", (session['user_id'],))
        rewards = cursor.fetchone()
    
    # Get recent transactions
    cursor.execute("""
        SELECT * FROM reward_transactions 
        WHERE user_id = ? 
        ORDER BY transaction_date DESC 
        LIMIT 20
    """, (session['user_id'],))
    transactions = cursor.fetchall()
    
    conn.close()
    return render_template('rewards.html', rewards=rewards, transactions=transactions)

@app.route('/rewards/redeem', methods=['POST'])
@login_required
def redeem_rewards():
    """Redeem reward points."""
    points_to_redeem = int(request.form.get('points', 0))
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT points FROM rewards WHERE user_id = ?", (session['user_id'],))
    current_points = cursor.fetchone()['points']
    
    if current_points >= points_to_redeem:
        # Convert points to cash (100 points = $1)
        cash_value = points_to_redeem / 100
        
        # Update rewards
        cursor.execute("""
            UPDATE rewards 
            SET points = points - ?, 
                total_redeemed_points = total_redeemed_points + ?
            WHERE user_id = ?
        """, (points_to_redeem, points_to_redeem, session['user_id']))
        
        # Add to user balance
        cursor.execute("UPDATE users SET balance = balance + ? WHERE id = ?", 
                      (cash_value, session['user_id']))
        
        # Log transaction
        cursor.execute("""
            INSERT INTO reward_transactions (user_id, transaction_type, points, description, transaction_date)
            VALUES (?, 'redeemed', ?, ?, ?)
        """, (session['user_id'], points_to_redeem, f'Redeemed for ${cash_value:.2f}', 
              datetime.now().isoformat()))
        
        conn.commit()
        flash(f'Successfully redeemed {points_to_redeem} points for ${cash_value:.2f}!', 'success')
    else:
        flash('Insufficient points', 'error')
    
    conn.close()
    return redirect(url_for('rewards'))

# ============ SUPPORT TICKETS ============

@app.route('/support')
@login_required
def support():
    """Support ticket page."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM support_tickets 
        WHERE user_id = ? 
        ORDER BY created_at DESC
    """, (session['user_id'],))
    tickets = cursor.fetchall()
    
    conn.close()
    return render_template('support.html', tickets=tickets)

@app.route('/support/create', methods=['POST'])
@login_required
def create_support_ticket():
    """Create a new support ticket."""
    category = request.form.get('category')
    priority = request.form.get('priority', 'medium')
    subject = request.form.get('subject')
    description = request.form.get('description')
    
    # Generate ticket number
    ticket_number = 'TKT-' + ''.join(random.choices(string.digits, k=8))
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO support_tickets (user_id, ticket_number, subject, category, 
                                    priority, description, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (session['user_id'], ticket_number, subject, category, priority, 
          description, datetime.now().isoformat()))
    
    conn.commit()
    conn.close()
    
    flash(f'Support ticket {ticket_number} created successfully!', 'success')
    return redirect(url_for('support'))

@app.route('/support/ticket/<int:ticket_id>')
@login_required
def view_ticket(ticket_id):
    """View ticket details."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM support_tickets 
        WHERE id = ? AND user_id = ?
    """, (ticket_id, session['user_id']))
    ticket = cursor.fetchone()
    
    if not ticket:
        flash('Ticket not found', 'error')
        return redirect(url_for('support'))
    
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
    return render_template('ticket_detail.html', ticket=ticket, messages=messages)

# Add these routes to your app.py file
# Make sure to import necessary modules at the top of app.py
