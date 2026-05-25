# Login Credentials

## Sample User Accounts

After running `create_sample_data.py`, you can log in with these email addresses:

| Email | Password | Initial Balance |
|-------|----------|----------------|
| john.doe@email.com | password123 | $5,000.00 |
| jane.smith@email.com | password123 | $3,500.00 |
| bob.wilson@email.com | password123 | $7,200.00 |
| alice.brown@email.com | password123 | $4,100.00 |
| charlie.davis@email.com | password123 | $6,800.00 |

## How to Use

1. Run the sample data script (if not already done):
   ```cmd
   python create_sample_data.py
   ```

2. Start the Flask application:
   ```cmd
   python app.py
   ```

3. Open your browser and go to: `http://127.0.0.1:5000`

4. Click "Sign In" and use any of the email addresses above with password: `password123`

## Creating New Accounts

You can also create a new account by:
1. Clicking "Create Account" on the login page
2. Entering your email address
3. Creating a password
4. Selecting and answering a security question

The system will automatically generate a username from your email address (the part before @).
