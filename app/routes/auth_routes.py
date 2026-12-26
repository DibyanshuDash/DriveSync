from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.services.auth_service import AuthService

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        identifier = request.form.get('identifier', '').strip()
        password = request.form.get('password', '').strip()

        user = AuthService.authenticate(identifier, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            session['role'] = user['role']
            session['customer_id'] = user.get('customer_id')
            session['email'] = user['email']

            flash(f"Welcome back, {user['full_name']}! Signed in as {user['role'].capitalize()}.", "success")
            
            # Redirect according to role
            if user['role'] == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif user['role'] == 'staff':
                return redirect(url_for('staff.dashboard'))
            else:
                return redirect(url_for('customer.my_bookings'))
        else:
            flash("Invalid username/email or password.", "danger")

    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            username = request.form.get('username', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            full_name = request.form.get('full_name', '').strip()
            phone = request.form.get('phone', '').strip()
            license_no = request.form.get('license_number', '').strip()
            address = request.form.get('address', '').strip()
            city = request.form.get('city', 'Chennai').strip()

            if not (username and email and password and full_name and license_no and phone):
                flash("Please fill in all mandatory fields.", "warning")
                return render_template('register.html')

            user_id, cust_id = AuthService.register_customer(
                username=username,
                email=email,
                password=password,
                full_name=full_name,
                phone=phone,
                driver_license_number=license_no,
                address=address,
                city=city
            )

            # Auto log in
            session['user_id'] = user_id
            session['username'] = username
            session['full_name'] = full_name
            session['role'] = 'customer'
            session['customer_id'] = cust_id
            session['email'] = email

            flash(f"Registration successful! Welcome to SRM Rentals, {full_name}.", "success")
            return redirect(url_for('customer.catalog'))

        except Exception as e:
            flash(f"Registration error: {str(e)}", "danger")

    return render_template('register.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for('customer.home'))

@auth_bp.route('/switch-persona/<persona>')
def switch_persona(persona):
    """Convenient 1-click persona switch for evaluation and testing."""
    persona_map = {
        'admin': 'admin',
        'staff': 'staff1',
        'staff2': 'staff2',
        'dibyanshu': 'dibyanshu',
        'ayush': 'ayush',
        'customer': 'dibyanshu'
    }
    username = persona_map.get(persona.lower(), 'admin')
    user = AuthService.login_persona(username)
    if user:
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['full_name'] = user['full_name']
        session['role'] = user['role']
        session['customer_id'] = user.get('customer_id')
        session['email'] = user['email']
        flash(f"Switched persona to: {user['full_name']} ({user['role'].upper()})", "success")
        
        if user['role'] == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif user['role'] == 'staff':
            return redirect(url_for('staff.dashboard'))
        else:
            return redirect(url_for('customer.my_bookings'))
            
    flash("Persona not found.", "warning")
    return redirect(url_for('customer.home'))
