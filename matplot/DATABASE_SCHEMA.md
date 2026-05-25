# Secure Bank - Database Schema Documentation

## Overview
Comprehensive SQLite database schema for a full-featured banking system with security, tracking, and advanced features.

## Tables

### 1. **users** - Core user accounts
Primary table storing user information and settings.

**Fields:**
- `id` - Primary key
- `username` - Unique username (indexed)
- `password_hash` - SHA-256 hashed password
- `balance` - Current account balance (CHECK >= 0)
- `email` - Unique email address
- `phone` - Contact number
- `address` - Physical address
- `date_of_birth` - DOB for verification
- `security_question` - For password recovery
- `security_answer_hash` - Hashed security answer
- `is_verified` - KYC verification status
- `is_locked` - Account lock status
- `is_admin` - Admin privileges flag
- `daily_limit` - Daily transaction limit
- `monthly_limit` - Monthly transaction limit
- `theme` - UI theme preference (light/dark)
- `notification_email` - Email notifications enabled
- `notification_sms` - SMS notifications enabled
- `two_factor_enabled` - 2FA status
- `two_factor_secret` - 2FA secret key
- `profile_picture` - Avatar URL/path
- `last_login` - Last login timestamp
- `failed_login_attempts` - Failed login counter
- `account_status` - active/suspended/closed
- `created_at` - Account creation date
- `updated_at` - Last update timestamp

**Constraints:**
- UNIQUE: username, email
- CHECK: balance >= 0

---

### 2. **transactions** - All financial transactions
Complete transaction history with enhanced tracking.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to users
- `type` - Transaction type (DEPOSIT, WITHDRAW, TRANSFER_IN, TRANSFER_OUT, BILL_PAYMENT, SAVINGS, LOAN_PAYMENT, INTEREST)
- `amount` - Transaction amount (CHECK > 0)
- `balance_before` - Balance before transaction
- `balance_after` - Balance after transaction
- `timestamp` - Transaction datetime
- `recipient_id` - Recipient user ID (for transfers)
- `recipient_name` - Recipient name
- `payment_method` - Payment method used
- `reference_number` - Unique transaction reference
- `merchant_name` - Merchant/biller name
- `item_name` - Item/service description
- `category` - Transaction category
- `notes` - User notes
- `status` - completed/pending/failed
- `ip_address` - Transaction IP
- `device_info` - Device information

**Indexes:**
- idx_transactions_user_id
- idx_transactions_timestamp (DESC)
- idx_transactions_type

**Constraints:**
- CHECK: type IN (valid types)
- CHECK: amount > 0
- UNIQUE: reference_number

---

### 3. **savings_goals** - Savings targets
User-defined savings goals with progress tracking.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to users
- `goal_name` - Goal title
- `description` - Goal description
- `target_amount` - Target amount (CHECK > 0)
- `current_amount` - Current saved amount (CHECK >= 0)
- `deadline` - Target completion date
- `priority` - low/medium/high
- `created_at` - Creation date
- `completed` - Completion status
- `completed_at` - Completion date

---

### 4. **login_history** - Security audit trail
Track all login attempts for security monitoring.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to users
- `login_time` - Login timestamp
- `logout_time` - Logout timestamp
- `ip_address` - Login IP
- `user_agent` - Browser/device info
- `device_type` - mobile/desktop/tablet
- `location` - Geographic location
- `status` - success/failed/blocked
- `failure_reason` - Reason for failed login

**Indexes:**
- idx_login_history_user_id

---

### 5. **payment_requests** - Money requests
Request payments from other users.

**Fields:**
- `id` - Primary key
- `from_user_id` - Requester user ID
- `to_user_id` - Recipient user ID
- `amount` - Requested amount (CHECK > 0)
- `message` - Request message
- `status` - pending/approved/rejected/cancelled
- `created_at` - Request date
- `responded_at` - Response date

---

### 6. **recurring_transfers** - Scheduled payments
Automated recurring transfers.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to users
- `recipient_id` - Recipient user ID
- `amount` - Transfer amount (CHECK > 0)
- `frequency` - daily/weekly/monthly/yearly
- `next_transfer` - Next scheduled date
- `last_transfer` - Last execution date
- `active` - Active status
- `description` - Transfer description
- `created_at` - Creation date

---

### 7. **loans** - Loan management
Loan applications and tracking.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to users
- `loan_type` - personal/business/mortgage
- `amount` - Loan amount (CHECK > 0)
- `interest_rate` - Annual interest rate
- `term_months` - Loan term (CHECK > 0)
- `monthly_payment` - Monthly payment amount
- `remaining_balance` - Outstanding balance
- `next_payment_date` - Next payment due
- `status` - pending/approved/rejected/active/paid/defaulted
- `purpose` - Loan purpose
- `created_at` - Application date
- `approved_at` - Approval date
- `approved_by` - Admin who approved

---

### 8. **budgets** - Budget tracking
Monthly budget limits by category.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to users
- `category` - Budget category
- `monthly_limit` - Monthly limit (CHECK > 0)
- `current_spent` - Current month spending
- `month` - Budget month
- `alert_threshold` - Alert percentage (default 80%)
- `created_at` - Creation date

**Constraints:**
- UNIQUE: (user_id, category, month)

---

### 9. **notifications** - User notifications
In-app notification system.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to users
- `title` - Notification title
- `message` - Notification message
- `type` - info/warning/success/error
- `is_read` - Read status
- `action_url` - Action link
- `created_at` - Creation date

**Indexes:**
- idx_notifications_user_id
- idx_notifications_is_read

---

### 10. **cards** - Virtual/Physical cards
Card management system.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to users
- `card_number` - Unique card number
- `card_type` - debit/credit/virtual
- `card_name` - Card nickname
- `expiry_date` - Expiration date
- `cvv` - Security code
- `status` - active/blocked/expired
- `daily_limit` - Daily spending limit
- `created_at` - Creation date

---

### 11. **beneficiaries** - Saved recipients
Frequently used transfer recipients.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to users
- `beneficiary_user_id` - Internal user ID
- `beneficiary_name` - Recipient name
- `beneficiary_account` - External account number
- `bank_name` - Bank name
- `nickname` - Custom nickname
- `is_favorite` - Favorite status
- `created_at` - Creation date

---

### 12. **disputes** - Transaction disputes
Dispute resolution system.

**Fields:**
- `id` - Primary key
- `transaction_id` - Disputed transaction
- `user_id` - User filing dispute
- `reason` - Dispute reason
- `description` - Detailed description
- `status` - open/investigating/resolved/rejected
- `resolution` - Resolution details
- `created_at` - Filing date
- `resolved_at` - Resolution date
- `resolved_by` - Admin who resolved

---

### 13. **statement_archives** - Statement history
Generated statement archives.

**Fields:**
- `id` - Primary key
- `user_id` - Foreign key to users
- `month` - Statement month
- `year` - Statement year
- `file_path` - PDF file path
- `generated_at` - Generation date

**Constraints:**
- UNIQUE: (user_id, month, year)

---

### 14. **system_settings** - System configuration
Global system settings.

**Fields:**
- `id` - Primary key
- `setting_key` - Unique setting key
- `setting_value` - Setting value
- `description` - Setting description
- `updated_at` - Last update

**Default Settings:**
- min_transfer_amount: 1.0
- max_transfer_amount: 100000.0
- interest_rate_savings: 2.5%
- loan_interest_rate: 8.5%
- maintenance_mode: 0

---

### 15. **audit_log** - Admin action log
Track all administrative actions.

**Fields:**
- `id` - Primary key
- `admin_id` - Admin user ID
- `action` - Action performed
- `target_user_id` - Affected user
- `details` - Action details
- `ip_address` - Admin IP
- `timestamp` - Action timestamp

**Indexes:**
- idx_audit_log_admin_id
- idx_audit_log_timestamp (DESC)

---

## Relationships

### One-to-Many
- users → transactions
- users → savings_goals
- users → login_history
- users → notifications
- users → cards
- users → beneficiaries
- users → loans
- users → budgets

### Many-to-Many (through junction)
- users ↔ users (payment_requests)
- users ↔ users (recurring_transfers)

### Foreign Key Constraints
- ON DELETE CASCADE: Most relationships
- ON DELETE SET NULL: Optional references (approved_by, resolved_by)

---

## Performance Optimizations

### Indexes Created
1. transactions(user_id) - Fast user transaction lookup
2. transactions(timestamp DESC) - Recent transactions
3. transactions(type) - Filter by type
4. login_history(user_id) - User login history
5. notifications(user_id) - User notifications
6. notifications(is_read) - Unread notifications
7. audit_log(admin_id) - Admin actions
8. audit_log(timestamp DESC) - Recent actions

### Query Optimization Tips
- Use indexes for WHERE clauses
- Limit result sets with LIMIT
- Use prepared statements
- Batch inserts when possible

---

## Security Features

1. **Password Hashing** - SHA-256 (consider upgrading to bcrypt)
2. **Unique Constraints** - Prevent duplicates
3. **CHECK Constraints** - Data validation
4. **Foreign Keys** - Referential integrity
5. **Audit Trail** - Complete action logging
6. **Failed Login Tracking** - Brute force protection
7. **Account Locking** - Security measure
8. **2FA Support** - Two-factor authentication

---

## Backup Recommendations

1. **Daily Backups** - Automated daily backups
2. **Transaction Logs** - Keep transaction history
3. **Point-in-Time Recovery** - Enable WAL mode
4. **Offsite Storage** - Store backups remotely
5. **Test Restores** - Regular restore testing

---

## Future Enhancements

1. Add full-text search indexes
2. Implement database sharding
3. Add read replicas
4. Implement caching layer
5. Add data encryption at rest
6. Implement soft deletes
7. Add versioning for critical tables
