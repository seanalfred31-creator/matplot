# Secure Bank Web Application

A comprehensive web-based banking system built with Flask and SQLite, featuring real-time messaging, savings goals, and advanced transaction management.

## Features

### Core Banking
- User registration and authentication with security questions
- Password recovery system
- Deposit and withdrawal operations
- Money transfers (Internal, GCash, PayMaya, BDO)
- Bill payments (6 types: Electricity, Water, Internet, Phone, Credit Card, Insurance)
- Real-time balance tracking
- Transaction history with filters
- Account statements with statistics
- User profile management

### Advanced Features
- **Real-time Messaging System** - Chat with other users, unread message notifications
- **Notifications Center** - Get notified about transfers and important events with badge indicators
- **Interactive Charts** - Visual spending analytics with Chart.js (doughnut and bar charts)
- **Quick Actions FAB** - Floating action button for fast access to common features
- **Animated Dashboard** - Smooth animations and transitions throughout
- **Savings Goals** - Set and track financial goals with progress indicators
- **Dashboard Analytics** - Quick stats showing total deposits, withdrawals, transfers, and bill payments
- **Transaction Search** - Real-time search through transaction history
- **Change Password** - Update password while logged in
- **Real-time Clock** - Live date and time display on dashboard
- **Theme Toggle** - Light/Dark mode support (database ready)
- **Enhanced Database** - 15 comprehensive tables with proper constraints

### Security Features
- Password hashing (SHA-256)
- Security questions for account recovery
- Session-based authentication
- Login required decorators
- SQL injection prevention with parameterized queries
- Input validation
- Account lock/unlock capability (database ready)

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open your browser and navigate to:
```
http://127.0.0.1:5000
```

4. (Optional) Load sample data for testing:
```bash
python create_sample_data.py
```

This will create 5 sample users with transaction history, transfers, notifications, and savings goals.

**Sample Login:**
- Username: `john_doe`
- Password: `password123`

See `QUICK_START_GUIDE.md` for complete sample user credentials and feature walkthrough.

## Usage

### Getting Started
1. Register a new account with username, password, and security question
2. Login with your credentials
3. Access the dashboard to manage your finances

### Dashboard Features
- View current balance
- Quick deposit/withdraw
- Transfer money to other users
- Access navigation: Goals, Bills, Messages, History, Profile

### Messaging System
1. Click "💬 Messages" in the navbar
2. View all conversations with unread counts
3. Click "✉️ New Message" to start a conversation
4. Select a user to chat with
5. Messages auto-refresh every 3 seconds
6. Unread badge updates every 10 seconds on dashboard

### Savings Goals
1. Click "🎯 Goals" in the navbar
2. Create a new goal with name, target amount, and deadline
3. Contribute to goals from your balance
4. Track progress with visual indicators
5. Get notified when goals are completed

### Bill Payments
1. Click "💳 Bills" in the navbar
2. Select bill type
3. Enter account number and amount
4. Confirm payment
5. Receive reference number for tracking

## Database Schema

The application uses 15 comprehensive tables:
- `users` - User accounts with enhanced fields
- `transactions` - All financial transactions
- `savings_goals` - User savings goals
- `conversations` - Messaging conversations
- `messages` - Chat messages
- `login_history` - Security tracking
- `payment_requests` - Money requests
- `recurring_transfers` - Scheduled payments
- `loans` - Loan management
- `budgets` - Budget tracking
- `notifications` - System notifications
- `cards` - Virtual/physical cards
- `beneficiaries` - Saved recipients
- `disputes` - Transaction disputes
- `statement_archives` - Statement history
- `system_settings` - Configuration
- `audit_log` - Admin actions

See `DATABASE_SCHEMA.md` for complete documentation.

## Project Structure

```
secure-bank/
├── app.py                 # Main Flask application
├── bank.db               # SQLite database
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── DATABASE_SCHEMA.md   # Database documentation
├── FEATURES_ROADMAP.md  # Feature implementation status
├── static/
│   └── style.css        # External CSS (optional)
└── templates/
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── profile.html
    ├── edit_profile.html
    ├── transfer.html
    ├── bills.html
    ├── transactions.html
    ├── statement.html
    ├── savings_goals.html
    ├── change_password.html
    ├── forgot_password.html
    ├── verify_security.html
    ├── reset_password.html
    ├── messages.html
    ├── chat.html
    └── new_message.html
```

## API Endpoints

### Authentication
- `GET/POST /register` - User registration
- `GET/POST /login` - User login
- `GET /logout` - User logout
- `GET/POST /forgot-password` - Password recovery
- `GET/POST /verify-security` - Security question verification
- `GET/POST /reset-password` - Password reset

### Banking Operations
- `GET /dashboard` - Main dashboard
- `POST /deposit` - Deposit money
- `POST /withdraw` - Withdraw money
- `GET/POST /transfer` - Transfer money
- `GET /bills` - Bill payment page
- `POST /bills/pay` - Process bill payment
- `GET /transactions` - Transaction history
- `GET /statement` - Account statement

### User Management
- `GET /profile` - View profile
- `GET/POST /profile/edit` - Edit profile
- `GET/POST /change-password` - Change password

### Savings Goals
- `GET /savings-goals` - View goals
- `POST /savings-goals/add` - Create goal
- `POST /savings-goals/<id>/contribute` - Contribute to goal

### Messaging
- `GET /messages` - View conversations
- `GET /messages/chat/<user_id>` - Chat with user
- `POST /messages/send` - Send message
- `GET /messages/new` - Start new conversation
- `GET /api/unread-messages` - Get unread count

### Utilities
- `GET /api/search_users` - Search users (for transfers)
- `GET /toggle-theme` - Toggle theme

## Note

This is a demonstration project. For production use, consider:
- Using bcrypt or Argon2 for password hashing instead of SHA-256
- Adding HTTPS/SSL encryption
- Implementing rate limiting
- Adding CSRF protection
- Using environment variables for secrets
- Adding email verification
- Implementing 2FA (SMS/Email)
- Using WebSockets for real-time messaging instead of polling
- Adding file upload for profile pictures
- Implementing proper logging
- Adding backup and recovery systems
- Using a production-grade database (PostgreSQL, MySQL)
- Adding API rate limiting
- Implementing proper error handling and logging

## License

This project is for educational purposes.
