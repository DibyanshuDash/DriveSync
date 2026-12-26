from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.database import Database
from app.services.booking_service import BookingService
from app.services.pricing_service import PricingService
from app.services.auth_service import login_required

customer_bp = Blueprint('customer', __name__)

@customer_bp.route('/')
def home():
    categories = Database.query_all("SELECT * FROM vehicle_categories ORDER BY daily_rate ASC")
    branches = Database.query_all("SELECT * FROM branches WHERE is_active = 1")
    featured_vehicles = Database.query_all("""
        SELECT v.*, vc.category_name, vc.daily_rate, b.branch_name, b.city
        FROM vehicles v
        JOIN vehicle_categories vc ON v.category_id = vc.id
        JOIN branches b ON v.branch_id = b.id
        WHERE v.status = 'available'
        LIMIT 6
    """)
    now_dt = datetime.now()
    default_pickup = (now_dt + timedelta(days=1)).strftime('%Y-%m-%dT10:00')
    default_return = (now_dt + timedelta(days=4)).strftime('%Y-%m-%dT18:00')
    return render_template('index.html', categories=categories, branches=branches, featured=featured_vehicles, default_pickup=default_pickup, default_return=default_return)

@customer_bp.route('/fleet')
def catalog():
    cat_id = request.args.get('category_id')
    branch_id = request.args.get('branch_id')
    pickup_dt = request.args.get('pickup_date')
    return_dt = request.args.get('return_date')
    max_rate = request.args.get('max_rate')
    transmission = request.args.get('transmission')
    fuel_type = request.args.get('fuel_type')

    categories = Database.query_all("SELECT * FROM vehicle_categories ORDER BY daily_rate ASC")
    branches = Database.query_all("SELECT * FROM branches WHERE is_active = 1")

    vehicles = BookingService.search_available_vehicles(
        category_id=cat_id,
        branch_id=branch_id,
        pickup_dt=pickup_dt,
        return_dt=return_dt,
        max_daily_rate=max_rate,
        transmission=transmission,
        fuel_type=fuel_type
    )

    return render_template(
        'customer/catalog.html',
        vehicles=vehicles,
        categories=categories,
        branches=branches,
        selected_cat=cat_id,
        selected_branch=branch_id,
        pickup_dt=pickup_dt,
        return_dt=return_dt,
        max_rate=max_rate,
        transmission=transmission,
        fuel_type=fuel_type
    )

@customer_bp.route('/vehicle/<int:vehicle_id>')
def vehicle_detail(vehicle_id):
    vehicle = Database.query_one("""
        SELECT v.*, vc.category_name, vc.description AS category_desc, vc.daily_rate, vc.deposit_amount,
               vc.mileage_limit_per_day, vc.excess_mileage_fee, b.branch_name, b.city, b.address AS branch_address, b.operating_hours
        FROM vehicles v
        JOIN vehicle_categories vc ON v.category_id = vc.id
        JOIN branches b ON v.branch_id = b.id
        WHERE v.id = ?
    """, (vehicle_id,))
    if not vehicle:
        flash("Vehicle not found.", "warning")
        return redirect(url_for('customer.catalog'))

    now_dt = datetime.now()
    default_pickup = (now_dt + timedelta(days=1)).strftime('%Y-%m-%dT10:00')
    default_return = (now_dt + timedelta(days=4)).strftime('%Y-%m-%dT18:00')
    branches = Database.query_all("SELECT * FROM branches WHERE is_active = 1")

    return render_template('customer/vehicle_detail.html', vehicle=vehicle, branches=branches, default_pickup=default_pickup, default_return=default_return)

@customer_bp.route('/book/<int:vehicle_id>', methods=['GET', 'POST'])
@login_required
def book(vehicle_id):
    vehicle = Database.query_one("""
        SELECT v.*, vc.category_name, vc.daily_rate, vc.deposit_amount, vc.mileage_limit_per_day, vc.excess_mileage_fee,
               b.branch_name, b.city
        FROM vehicles v
        JOIN vehicle_categories vc ON v.category_id = vc.id
        JOIN branches b ON v.branch_id = b.id
        WHERE v.id = ?
    """, (vehicle_id,))
    if not vehicle:
        flash("Selected vehicle not found.", "danger")
        return redirect(url_for('customer.catalog'))

    branches = Database.query_all("SELECT * FROM branches WHERE is_active = 1")
    customer = Database.query_one("SELECT * FROM customers WHERE user_id = ?", (session['user_id'],))
    
    # If logged-in user is admin or staff without customer profile, auto-create or use persona
    if not customer:
        customer = {
            'id': 1,
            'full_name': session.get('full_name', 'Customer Guest'),
            'driver_license_number': 'DL-TEMP-VALID-2026',
            'phone': '+91 98765 43210'
        }

    now_dt = datetime.now()
    default_pickup = (now_dt + timedelta(days=1)).strftime('%Y-%m-%dT10:00')
    default_return = (now_dt + timedelta(days=4)).strftime('%Y-%m-%dT18:00')

    if request.method == 'POST':
        pickup_branch_id = request.form.get('pickup_branch_id')
        return_branch_id = request.form.get('return_branch_id')
        pickup_date = request.form.get('pickup_date')
        return_date = request.form.get('return_date')
        payment_method = request.form.get('payment_method', 'upi')
        coupon_code = request.form.get('coupon_code', '').strip().upper()

        discount_percent = 0.0
        if coupon_code == 'SRMSTUDENT10':
            discount_percent = 10.0
        elif coupon_code == 'SRMEV15':
            discount_percent = 15.0
        elif coupon_code == 'WEEKEND5':
            discount_percent = 5.0

        try:
            result = BookingService.create_atomic_booking(
                customer_id=customer['id'],
                vehicle_id=vehicle_id,
                pickup_branch_id=pickup_branch_id,
                return_branch_id=return_branch_id,
                pickup_dt=pickup_date,
                return_dt=return_date,
                payment_method=payment_method,
                discount_percent=discount_percent,
                user_id=session.get('user_id')
            )
            flash(f"Booking {result['booking_code']} confirmed successfully! Payment reference {result['transaction_reference']} generated.", "success")
            return redirect(url_for('payment.select_payment', booking_code=result['booking_code']))
        except ValueError as err:
            flash(f"Booking Error: {str(err)}", "danger")
        except Exception as e:
            flash(f"An unexpected error occurred: {str(e)}", "danger")

    # Initial quote calculation preview
    initial_quote = PricingService.calculate_booking_quote(vehicle['category_id'], default_pickup, default_return)

    return render_template(
        'customer/booking_flow.html',
        vehicle=vehicle,
        branches=branches,
        customer=customer,
        default_pickup=default_pickup,
        default_return=default_return,
        quote=initial_quote
    )

@customer_bp.route('/my-bookings')
@login_required
def my_bookings():
    # If admin or staff, show all bookings; if customer, show own bookings
    if session.get('role') in ('admin', 'staff'):
        bookings = Database.query_all("""
            SELECT bk.*, c.full_name AS customer_name, c.phone AS customer_phone,
                   v.make, v.model, v.license_plate, pb.branch_name AS pickup_branch
            FROM bookings bk
            JOIN customers c ON bk.customer_id = c.id
            JOIN vehicles v ON bk.vehicle_id = v.id
            JOIN branches pb ON bk.pickup_branch_id = pb.id
            ORDER BY bk.created_at DESC
        """)
    else:
        customer = Database.query_one("SELECT id FROM customers WHERE user_id = ?", (session['user_id'],))
        cust_id = customer['id'] if customer else 0
        bookings = Database.query_all("""
            SELECT bk.*, c.full_name AS customer_name, c.phone AS customer_phone,
                   v.make, v.model, v.license_plate, pb.branch_name AS pickup_branch
            FROM bookings bk
            JOIN customers c ON bk.customer_id = c.id
            JOIN vehicles v ON bk.vehicle_id = v.id
            JOIN branches pb ON bk.pickup_branch_id = pb.id
            WHERE bk.customer_id = ?
            ORDER BY bk.created_at DESC
        """, (cust_id,))

    return render_template('customer/my_bookings.html', bookings=bookings)

@customer_bp.route('/invoice/<booking_code>')
def invoice(booking_code):
    booking = BookingService.get_booking_details(booking_code)
    if not booking:
        flash("Invoice not found.", "warning")
        return redirect(url_for('customer.home'))
    return render_template('customer/invoice.html', booking=booking)
