"""
Enhanced Routes for Secure Bank
All new feature routes
"""

from flask import render_template, request, redirect, url_for, session, flash, jsonify
from datetime import datetime, timedelta
import random
import string
import hashlib

# This file contains route definitions to be added to app.py

# ============ CARDS MANAGEMENT ============

def cards_route():
    """View all user cards."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM cards 
        WHERE user_id = ? 
        ORDER BY created_at DESC
    """, (session['user_id'],))
    cards = cursor.fetchall()
    
    conn.close()
    return render_template('cards.html', cards=cards)

def create_card_route():
    """Create a new virtual card."""
    if request.method == 'POST':
        card_type = request.form.get('card_type', 'debit')
        card_name = request.form.get('card_name', 'My Card')
        
        # Generate card number
        card_number = ''.join([str(random.randint(0, 9)) for _ in range(16)])
        cvv = ''.join([str(random.randint(0, 9)) for _ in range(3)])
        
        # Expiry date (5 years from now)
        expiry = (datetime.now() + timedelta(days=1825)).strftime('%m/%y')
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO cards (user_id, card_number, card_type, card_name, cvv, expiry_date, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (session['user_id'], card_number, card_type, card_name, cvv, expiry, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        
        flash(f'{card_type.title()} card created successfully!', 'success')
        return redirect(url_for('cards'))
    
    return render_template('create_card.html')

# ============ LOANS SYSTEM ============

def loans_route():
    """View all user loans."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM loans 
        WHERE user_id = ? 
        ORDER BY applied_at DESC
    """, (session['user_id'],))
    loans = cursor.fetchall()
    
    conn.close()
    return render_template('loans.html', loans=loans)

def apply_loan_route():
    """Apply for a new loan."""
    if request.method == 'POST':
        loan_type = request.form.get('loan_type')
        amount = float(request.form.get('amount', 0))
        term_months = int(request.form.get('term_months', 12))
        purpose = request.form.get('purpose', '')
        
        # Calculate interest rate based on loan type
        interest_rates = {
            'personal': 8.5,
            'home': 4.5,
            'auto': 6.0,
            'education': 5.5,
            'business': 7.0
        }
        interest_rate = interest_rates.get(loan_type, 8.0)
        
        # Calculate monthly payment
        monthly_rate = interest_rate / 100 / 12
        monthly_payment = amount * (monthly_rate * (1 + monthly_rate)**term_months) / ((1 + monthly_rate)**term_months - 1)
        
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO loans (user_id, loan_type, amount, interest_rate, term_months, 
                             monthly_payment, remaining_balance, purpose, applied_at, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending')
        """, (session['user_id'], loan_type, amount, interest_rate, term_months, 
              monthly_payment, amount, purpose, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        
        flash('Loan application submitted successfully! We will review it shortly.', 'success')
        return redirect(url_for('loans'))
    
    return render_template('apply_loan.html')

# ============ BUDGET PLANNER ============

def budgets_route():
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
    
    # Calculate total budget and spent
    total_budget = sum([b['monthly_limit'] for b in budgets])
    total_spent = sum([b['current_spent'] for b in budgets])
    
    conn.close()
    return render_template('budgets.html', budgets=budgets, 
                         total_budget=total_budget, total_spent=total_spent)

def create_budget_route():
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
        
        flash(f'Budget for {category} created successfully!', 'success')
        return redirect(url_for('budgets'))
    
    return render_template('create_budget.html')

# ============ QR CODE PAYMENTS ============

def qr_hub_route():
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

def generate_qr_route():
    """Generate a new QR code for receiving payment."""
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

# ============ INVESTMENTS ============

def investments_route():
    """View investment portfolio."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM investments 
        WHERE user_id = ?
    """, (session['user_id'],))
    investments = cursor.fetchall()
    
    # Calculate total portfolio value
    total_value = sum([inv['quantity'] * inv['current_price'] for inv in investments])
    total_cost = sum([inv['quantity'] * inv['purchase_price'] for inv in investments])
    profit_loss = total_value - total_cost
    
    conn.close()
    return render_template('investments.html', investments=investments,
                         total_value=total_value, profit_loss=profit_loss)

# ============ REWARDS ============

def rewards_route():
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
    
    # Get recent reward transactions
    cursor.execute("""
        SELECT * FROM reward_transactions 
        WHERE user_id = ? 
        ORDER BY transaction_date DESC 
        LIMIT 20
    """, (session['user_id'],))
    transactions = cursor.fetchall()
    
    conn.close()
    return render_template('rewards.html', rewards=rewards, transactions=transactions)

# ============ SPLIT BILLS ============

def split_bills_route():
    """View all split bills."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Bills created by user
    cursor.execute("""
        SELECT * FROM split_bills 
        WHERE creator_id = ? 
        ORDER BY created_at DESC
    """, (session['user_id'],))
    created_bills = cursor.fetchall()
    
    # Bills user is part of
    cursor.execute("""
        SELECT sb.*, sbp.amount_owed, sbp.amount_paid, sbp.status as participant_status
        FROM split_bills sb
        JOIN split_bill_participants sbp ON sb.id = sbp.split_bill_id
        WHERE sbp.user_id = ?
        ORDER BY sb.created_at DESC
    """, (session['user_id'],))
    participating_bills = cursor.fetchall()
    
    conn.close()
    return render_template('split_bills.html', 
                         created_bills=created_bills, 
                         participating_bills=participating_bills)

# ============ MERCHANTS ============

def merchants_route():
    """Browse merchant directory."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM merchants 
        ORDER BY is_featured DESC, rating DESC
    """, ())
    merchants = cursor.fetchall()
    
    conn.close()
    return render_template('merchants.html', merchants=merchants)

# ============ SECURITY ============

def security_dashboard_route():
    """Security dashboard."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get login history
    cursor.execute("""
        SELECT * FROM login_history 
        WHERE user_id = ? 
        ORDER BY login_time DESC 
        LIMIT 10
    """, (session['user_id'],))
    login_history = cursor.fetchall()
    
    # Get security alerts
    cursor.execute("""
        SELECT * FROM security_alerts 
        WHERE user_id = ? AND is_read = 0
        ORDER BY created_at DESC
    """, (session['user_id'],))
    alerts = cursor.fetchall()
    
    conn.close()
    return render_template('security_dashboard.html', 
                         login_history=login_history, 
                         alerts=alerts)

# ============ FINANCIAL REPORTS ============

def reports_route():
    """Financial reports dashboard."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get monthly summary
    current_month = datetime.now().strftime('%Y-%m')
    cursor.execute("""
        SELECT 
            SUM(CASE WHEN type = 'DEPOSIT' THEN amount ELSE 0 END) as total_income,
            SUM(CASE WHEN type IN ('WITHDRAW', 'TRANSFER_OUT', 'BILL_PAYMENT') THEN amount ELSE 0 END) as total_expenses,
            COUNT(*) as total_transactions
        FROM transactions
        WHERE user_id = ? AND strftime('%Y-%m', timestamp) = ?
    """, (session['user_id'], current_month))
    monthly_summary = cursor.fetchone()
    
    conn.close()
    return render_template('reports.html', monthly_summary=monthly_summary)
