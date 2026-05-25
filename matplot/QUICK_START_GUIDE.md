# 🚀 Quick Start Guide - Secure Bank

## Getting Started

### 1. Start the Application

```bash
python app.py
```

Then open your browser to: **http://127.0.0.1:5000**

### 2. Sample User Accounts

The database has been populated with 5 sample users with transaction history:

| Username | Password | Balance | Transactions |
|----------|----------|---------|--------------|
| john_doe | password123 | $5,000.00 | 16+ transactions |
| jane_smith | password123 | $3,500.00 | 16+ transactions |
| bob_wilson | password123 | $7,200.00 | 18+ transactions |
| alice_brown | password123 | $4,100.00 | 15+ transactions |
| charlie_davis | password123 | $6,800.00 | 17+ transactions |

**Security Questions & Answers:**
- john_doe: "What is your favorite color?" → blue
- jane_smith: "What is your pet name?" → fluffy
- bob_wilson: "What city were you born in?" → boston
- alice_brown: "What is your favorite food?" → pizza
- charlie_davis: "What is your mother maiden name?" → johnson

## 🎯 Features to Try

### 1. Dashboard
- View your balance and quick stats
- See total deposits, withdrawals, transfers, and bill payments
- Check recent transactions
- View unread notifications (🔔) and messages (💬)

### 2. Transactions
- Click "📊 History" to view all transactions
- Use the filter buttons (All, Deposits, Withdrawals, etc.)
- Try the search box to find specific transactions
- Search works on all fields: amount, recipient, date, type, etc.

### 3. Money Transfers
- Click "🔄 Transfer Money" on dashboard
- Select a recipient from the dropdown
- Choose payment method (Internal, GCash, PayMaya, BDO)
- Enter amount and confirm
- Recipient gets a notification!

### 4. Bill Payments
- Click "💳 Bills" in navbar
- Select bill type (Electricity, Water, Internet, etc.)
- Enter account number and amount
- Get a reference number for tracking

### 5. Savings Goals
- Click "🎯 Goals" in navbar
- View existing goals with progress bars
- Create new goals with target amount and deadline
- Contribute to goals from your balance
- Get notified when goals are completed

### 6. Messaging System
- Click "💬 Messages" in navbar
- View all conversations with unread counts
- Click "✉️ New Message" to start chatting
- Messages auto-refresh every 3 seconds
- Unread badge updates automatically

### 7. Notifications
- Click "🔔" bell icon in navbar
- View all notifications (transfers, system alerts)
- Mark as read or delete
- Unread count updates every 10 seconds

### 8. Profile Management
- Click your username in navbar
- View profile information
- Edit email, phone, address
- Change password securely

### 9. Account Recovery
- Click "Forgot Password?" on login page
- Enter username
- Answer security question
- Reset password

### 10. Account Statement
- Click "📊 History" → View full statement
- See detailed statistics
- Total deposits, withdrawals, transfers, bills
- Complete transaction history

## 💡 Tips

1. **Try Multiple Users**: Login with different accounts to see transfers and messages between users
2. **Test Notifications**: Transfer money between accounts to see real-time notifications
3. **Search Transactions**: Use the search box to find transactions by amount, recipient, or date
4. **Set Goals**: Create savings goals and track your progress
5. **Chat Feature**: Send messages between users to test the messaging system

## 🔄 Reset Sample Data

If you want to regenerate sample data:

```bash
del bank.db
python -c "from app import init_db; init_db()"
python create_sample_data.py
```

## 📊 Database Statistics

After running the sample data script:
- **5 Users** with realistic balances
- **80+ Transactions** (deposits, withdrawals, transfers, bills)
- **6 Transfers** between users with notifications
- **9 Savings Goals** across 3 users
- **6 Notifications** for received transfers

## 🎨 UI Features

- **Modern Gradient Design**: Beautiful purple gradient navbar
- **Real-time Clock**: Live date and time on dashboard
- **Badge Notifications**: Unread counts for messages and notifications
- **Responsive Cards**: Hover effects and smooth animations
- **Color-coded Transactions**: Different colors for each transaction type
- **Progress Bars**: Visual progress for savings goals
- **Search Functionality**: Real-time filtering of transactions

## 🔐 Security Features

- Password hashing (SHA-256)
- Security questions for account recovery
- Session-based authentication
- SQL injection prevention
- Input validation
- Unique reference numbers for all transactions

## 📱 Next Steps

1. Explore all features with the sample accounts
2. Try transferring money between users
3. Send messages and check notifications
4. Create and contribute to savings goals
5. Search through transaction history
6. Test the password recovery system

Enjoy your Secure Bank experience! 🏦✨
