from functools import wraps
from flask import session, redirect, url_for, flash
from werkzeug.security import check_password_hash, generate_password_hash
from app.database import Database

class AuthService:
    @staticmethod
    def authenticate(username_or_email, password):
        """Validates credentials and returns user dict if valid."""
        user = Database.query_one("""
            SELECT u.*, c.id AS customer_id, c.driver_license_number, c.phone as customer_phone
            FROM users u
            LEFT JOIN customers c ON u.id = c.user_id
            WHERE (u.username = ? OR u.email = ?) AND u.is_active = 1
        """, (username_or_email, username_or_email))

        if not user:
            return None

        if check_password_hash(user['password_hash'], password):
            return user
        return None

    @staticmethod
    def register_customer(username, email, password, full_name, phone, driver_license_number, address="", city="Chennai"):
        """Registers a new customer user and creates corresponding customer record."""
        # Check uniqueness
        existing_user = Database.query_one("SELECT id FROM users WHERE username = ? OR email = ?", (username, email))
        if existing_user:
            raise ValueError("Username or email already exists.")

        existing_license = Database.query_one("SELECT id FROM customers WHERE driver_license_number = ?", (driver_license_number,))
        if existing_license:
            raise ValueError("Driver's license number already registered.")

        pwd_hash = generate_password_hash(password)

        with Database.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (username, password_hash, role, email, full_name, phone, is_active, created_at)
                VALUES (?, ?, 'customer', ?, ?, ?, 1, datetime('now'))
            """, (username, pwd_hash, email, full_name, phone))
            user_id = cursor.lastrowid

            cursor.execute("""
                INSERT INTO customers (user_id, full_name, email, phone, driver_license_number, address, city, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (user_id, full_name, email, phone, driver_license_number, address, city))
            customer_id = cursor.lastrowid

            cursor.execute("""
                INSERT INTO audit_logs (table_name, record_id, action, changed_by, new_values, created_at)
                VALUES ('users', ?, 'REGISTER', 'self', ?, datetime('now'))
            """, (user_id, f'{{"username": "{username}", "customer_id": {customer_id}}}'))

            return user_id, customer_id

    @staticmethod
    def login_persona(username):
        """1-click persona switch for testing/demonstration."""
        user = Database.query_one("""
            SELECT u.*, c.id AS customer_id, c.driver_license_number
            FROM users u
            LEFT JOIN customers c ON u.id = c.user_id
            WHERE u.username = ?
        """, (username,))
        return user

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please sign in to access this page.", "warning")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash("Please sign in to access this page.", "warning")
                return redirect(url_for('auth.login'))
            user_role = session.get('role', 'customer')
            if user_role not in allowed_roles:
                flash(f"Unauthorized access. Requires {', '.join(allowed_roles)} privileges.", "danger")
                return redirect(url_for('customer.catalog'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator
