import sqlite3
import hashlib
from datetime import datetime, timedelta
import random

def hash_password(password):
    """Hash password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

def create_sample_data():
    """Create sample users and transactions for testing."""
    conn = sqlite3.connect('bank.db')
    cursor = conn.cursor()
    
    print("Creating sample data...")
    
    # Create sample users
    users = [
        ('john_doe', 'john.doe@email.com', 'password123', 'What is your favorite color?', 'blue', 5000.00),
        ('jane_smith', 'jane.smith@email.com', 'password123', 'What is your pet name?', 'fluffy', 3500.00),
        ('bob_wilson', 'bob.wilson@email.com', 'password123', 'What city were you born in?', 'boston', 7200.00),
        ('alice_brown', 'alice.brown@email.com', 'password123', 'What is your favorite food?', 'pizza', 4100.00),
        ('charlie_davis', 'charlie.davis@email.com', 'password123', 'What is your mother maiden name?', 'johnson', 6800.00),
    ]
    
    created_users = []
    for username, email, password, question, answer, balance in users:
        try:
            password_hash = hash_password(password)
            answer_hash = hash_password(answer.lower())
            timestamp = datetime.now().isoformat()
            
            cursor.execute(
                "INSERT INTO users (username, email, password_hash, security_question, security_answer_hash, balance, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (username, email, password_hash, question, answer_hash, balance, timestamp)
            )
            user_id = cursor.lastrowid
            created_users.append((user_id, username, balance))
            print(f"✓ Created user: {username} ({email}) (ID: {user_id}, Balance: ${balance:.2f})")
        except sqlite3.IntegrityError:
            # User already exists, get their ID
            cursor.execute("SELECT id, username, balance FROM users WHERE username = ?", (username,))
            user = cursor.fetchone()
            if user:
                created_users.append(user)
                print(f"✓ User already exists: {username} (ID: {user[0]})")
    
    conn.commit()
    
    # Create sample transactions for each user
    transaction_types = [
        ('DEPOSIT', 'Salary deposit', None),
        ('DEPOSIT', 'Freelance payment', None),
        ('WITHDRAW', 'ATM withdrawal', None),
        ('BILL_PAYMENT', 'Electricity bill', 'Electric Company'),
        ('BILL_PAYMENT', 'Internet bill', 'ISP Provider'),
        ('BILL_PAYMENT', 'Water bill', 'Water Utility'),
    ]
    
    print("\nCreating sample transactions...")
    
    for user_id, username, balance in created_users:
        # Create 15-20 random transactions per user
        num_transactions = random.randint(15, 20)
        
        for i in range(num_transactions):
            # Random date within last 30 days
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            minutes_ago = random.randint(0, 59)
            timestamp = (datetime.now() - timedelta(days=days_ago, hours=hours_ago, minutes=minutes_ago)).isoformat()
            
            trans_type, description, merchant = random.choice(transaction_types)
            amount = round(random.uniform(50, 500), 2)
            
            if trans_type == 'DEPOSIT':
                cursor.execute(
                    "INSERT INTO transactions (user_id, type, amount, timestamp, category) VALUES (?, ?, ?, ?, ?)",
                    (user_id, trans_type, amount, timestamp, description)
                )
            elif trans_type == 'WITHDRAW':
                cursor.execute(
                    "INSERT INTO transactions (user_id, type, amount, timestamp) VALUES (?, ?, ?, ?)",
                    (user_id, trans_type, amount, timestamp)
                )
            elif trans_type == 'BILL_PAYMENT':
                reference = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=12))
                account_num = ''.join(random.choices('0123456789', k=10))
                cursor.execute(
                    "INSERT INTO transactions (user_id, type, amount, timestamp, reference_number, merchant_name, category) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (user_id, trans_type, amount, timestamp, reference, merchant, account_num)
                )
        
        print(f"✓ Created {num_transactions} transactions for {username}")
    
    # Create some transfers between users
    print("\nCreating sample transfers...")
    for _ in range(10):
        sender_idx = random.randint(0, len(created_users) - 1)
        receiver_idx = random.randint(0, len(created_users) - 1)
        
        if sender_idx != receiver_idx:
            sender_id, sender_name, _ = created_users[sender_idx]
            receiver_id, receiver_name, _ = created_users[receiver_idx]
            
            amount = round(random.uniform(100, 1000), 2)
            days_ago = random.randint(0, 30)
            timestamp = (datetime.now() - timedelta(days=days_ago)).isoformat()
            reference = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=12))
            payment_method = random.choice(['INTERNAL', 'GCash', 'PayMaya', 'BDO'])
            
            # Sender transaction
            cursor.execute(
                "INSERT INTO transactions (user_id, type, amount, timestamp, recipient_id, recipient_name, payment_method, reference_number) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (sender_id, 'TRANSFER_OUT', amount, timestamp, receiver_id, receiver_name, payment_method, reference)
            )
            
            # Receiver transaction (different reference number)
            reference2 = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=12))
            cursor.execute(
                "INSERT INTO transactions (user_id, type, amount, timestamp, recipient_id, recipient_name, payment_method, reference_number) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (receiver_id, 'TRANSFER_IN', amount, timestamp, sender_id, sender_name, payment_method, reference2)
            )
            
            # Create notification for receiver
            cursor.execute(
                "INSERT INTO notifications (user_id, title, message, type, created_at) VALUES (?, ?, ?, ?, ?)",
                (receiver_id, 
                 'Money Received', 
                 f'You received ${amount:.2f} from {sender_name} via {payment_method}. Ref: {reference}',
                 'success',
                 timestamp)
            )
            
            print(f"✓ Transfer: {sender_name} → {receiver_name} (${amount:.2f} via {payment_method})")
    
    # Create some savings goals
    print("\nCreating sample savings goals...")
    goals = [
        ('Emergency Fund', 'Save for unexpected expenses', 5000.00),
        ('Vacation Trip', 'Summer vacation to Europe', 3000.00),
        ('New Laptop', 'Upgrade work computer', 1500.00),
        ('Car Down Payment', 'Save for new car', 10000.00),
        ('Home Renovation', 'Kitchen remodel', 8000.00),
    ]
    
    for user_id, username, _ in created_users[:3]:  # Only for first 3 users
        num_goals = random.randint(2, 3)
        selected_goals = random.sample(goals, num_goals)
        
        for goal_name, description, target in selected_goals:
            current = round(random.uniform(0, target * 0.7), 2)
            deadline = (datetime.now() + timedelta(days=random.randint(90, 365))).date().isoformat()
            created_at = (datetime.now() - timedelta(days=random.randint(1, 60))).isoformat()
            
            cursor.execute(
                "INSERT INTO savings_goals (user_id, goal_name, description, target_amount, current_amount, deadline, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (user_id, goal_name, description, target, current, deadline, created_at)
            )
            
            print(f"✓ Goal for {username}: {goal_name} (${current:.2f}/${target:.2f})")
    
    conn.commit()
    conn.close()
    
    print("\n" + "="*60)
    print("✅ Sample data created successfully!")
    print("="*60)
    print("\nSample User Credentials:")
    print("-" * 60)
    for username, email, password, question, answer, balance in users:
        print(f"Email: {email}")
        print(f"Password: {password}")
        print(f"Security Q: {question}")
        print(f"Security A: {answer}")
        print(f"Balance: ${balance:.2f}")
        print("-" * 60)
    
    print("\nYou can now login with any of these email addresses!")
    print("Visit: http://127.0.0.1:5000")

if __name__ == '__main__':
    create_sample_data()
