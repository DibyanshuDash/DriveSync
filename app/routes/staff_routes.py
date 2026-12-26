from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.database import Database
from app.services.fleet_service import FleetService
from app.services.reporting_service import ReportingService
from app.services.auth_service import role_required

staff_bp = Blueprint('staff', __name__, url_prefix='/staff')

@staff_bp.route('/')
@role_required(['staff', 'admin'])
def dashboard():
    """Staff hub: pick-ups, returns, and overdue alerts."""
    # 1. Pending handovers (confirmed bookings)
    pickups = Database.query_all("""
        SELECT bk.*, c.full_name AS customer_name, c.phone AS customer_phone, c.driver_license_number,
               v.make, v.model, v.license_plate, v.current_mileage, v.fuel_level,
               pb.branch_name AS pickup_branch
        FROM bookings bk
        JOIN customers c ON bk.customer_id = c.id
        JOIN vehicles v ON bk.vehicle_id = v.id
        JOIN branches pb ON bk.pickup_branch_id = pb.id
        WHERE bk.status = 'confirmed'
        ORDER BY bk.pickup_date ASC
    """)

    # 2. Active rentals awaiting return
    active_rentals = Database.query_all("""
        SELECT bk.*, c.full_name AS customer_name, c.phone AS customer_phone,
               v.make, v.model, v.license_plate, v.current_mileage, v.fuel_level,
               rb.branch_name AS return_branch
        FROM bookings bk
        JOIN customers c ON bk.customer_id = c.id
        JOIN vehicles v ON bk.vehicle_id = v.id
        JOIN branches rb ON bk.return_branch_id = rb.id
        WHERE bk.status = 'active'
        ORDER BY bk.return_date ASC
    """)

    # 3. Live overdue rentals from view
    overdue_rentals = ReportingService.get_overdue_rentals()

    return render_template(
        'staff/dashboard.html',
        pickups=pickups,
        active_rentals=active_rentals,
        overdue_rentals=overdue_rentals
    )

@staff_bp.route('/handover/<int:booking_id>', methods=['GET', 'POST'])
@role_required(['staff', 'admin'])
def handover(booking_id):
    """Staff Journey: Step 2 Verify identity, Step 3 Hand over vehicle."""
    booking = Database.query_one("""
        SELECT bk.*, c.full_name AS customer_name, c.email AS customer_email, c.phone AS customer_phone,
               c.driver_license_number, c.address AS customer_address,
               v.make, v.model, v.year, v.license_plate, v.current_mileage, v.fuel_level,
               pb.branch_name AS pickup_branch
        FROM bookings bk
        JOIN customers c ON bk.customer_id = c.id
        JOIN vehicles v ON bk.vehicle_id = v.id
        JOIN branches pb ON bk.pickup_branch_id = pb.id
        WHERE bk.id = ?
    """, (booking_id,))

    if not booking:
        flash("Booking record not found.", "danger")
        return redirect(url_for('staff.dashboard'))

    if request.method == 'POST':
        start_mileage = request.form.get('start_mileage')
        start_fuel = request.form.get('start_fuel_level')
        handover_notes = request.form.get('handover_notes', '')

        try:
            FleetService.process_handover(
                booking_id=booking_id,
                start_mileage=start_mileage,
                start_fuel_level=start_fuel,
                handover_notes=handover_notes,
                staff_user_id=session.get('user_id')
            )
            flash(f"Handover completed! Booking {booking['booking_code']} is now ACTIVE. Vehicle status set to RENTED.", "success")
            return redirect(url_for('staff.dashboard'))
        except Exception as e:
            flash(f"Handover failed: {str(e)}", "danger")

    return render_template('staff/handover.html', booking=booking)

@staff_bp.route('/return/<int:booking_id>', methods=['GET', 'POST'])
@role_required(['staff', 'admin'])
def process_return(booking_id):
    """Staff Journey: Step 4 Process return, Step 5 Close booking with inspection & settlement."""
    booking = Database.query_one("""
        SELECT bk.*, c.full_name AS customer_name, c.phone AS customer_phone,
               v.make, v.model, v.year, v.license_plate, v.current_mileage, v.fuel_level,
               vc.excess_mileage_fee, vc.mileage_limit_per_day,
               rb.branch_name AS return_branch
        FROM bookings bk
        JOIN customers c ON bk.customer_id = c.id
        JOIN vehicles v ON bk.vehicle_id = v.id
        JOIN vehicle_categories vc ON v.category_id = vc.id
        JOIN branches rb ON bk.return_branch_id = rb.id
        WHERE bk.id = ?
    """, (booking_id,))

    if not booking:
        flash("Booking record not found.", "danger")
        return redirect(url_for('staff.dashboard'))

    if request.method == 'POST':
        return_mileage = request.form.get('return_mileage')
        return_fuel = request.form.get('return_fuel_level')
        condition = request.form.get('vehicle_condition', 'good')
        damage_notes = request.form.get('damage_notes', '')
        damage_fee = float(request.form.get('damage_fee', 0) or 0)

        try:
            settlement = FleetService.process_return(
                booking_id=booking_id,
                return_mileage=return_mileage,
                return_fuel_level=return_fuel,
                vehicle_condition=condition,
                damage_notes=damage_notes,
                damage_fee=damage_fee,
                staff_user_id=session.get('user_id')
            )
            flash(
                f"Return processed successfully! Booking closed. Deposit refunded: ₹{settlement['deposit_refunded']:.2f}. "
                f"Penalties collected: ₹{settlement['total_penalties']:.2f}. Vehicle restored to fleet.",
                "success"
            )
            return redirect(url_for('customer.invoice', booking_code=booking['booking_code']))
        except Exception as e:
            flash(f"Return processing failed: {str(e)}", "danger")

    return render_template('staff/return_process.html', booking=booking)
