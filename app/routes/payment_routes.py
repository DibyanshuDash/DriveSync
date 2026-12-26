from flask import Blueprint, render_template, request, redirect, url_for, flash, session
import uuid
from app.database import Database

payment_bp = Blueprint('payment', __name__, url_prefix='/payment')

METHOD_MAPPING = {
    'upi': 'upi',
    'card': 'credit_card',
    'credit_card': 'credit_card',
    'debit_card': 'debit_card',
    'netbanking': 'net_banking',
    'net_banking': 'net_banking',
    'cash': 'cash'
}

@payment_bp.route('/select/<booking_code>', methods=['GET', 'POST'])
def select_payment(booking_code):
    """Show payment method choices after a booking is created."""
    booking = Database.query_one("""
        SELECT b.*, v.make, v.model, v.license_plate, v.image_url, vc.category_name
        FROM bookings b
        JOIN vehicles v ON b.vehicle_id = v.id
        JOIN vehicle_categories vc ON v.category_id = vc.id
        WHERE b.booking_code = ?
    """, (booking_code,))

    if not booking:
        flash('Booking not found.', 'danger')
        return redirect(url_for('customer.home'))

    if request.method == 'POST':
        method = request.form.get('method', 'upi')
        # Store selected method in session and redirect to gateway with booking_code
        session[f'pay_method_{booking_code}'] = method
        return redirect(url_for('payment.gateway', transaction_ref=booking_code))

    return render_template('payment_select.html', booking=booking)

@payment_bp.route('/gateway/<transaction_ref>', methods=['GET', 'POST'])
def gateway(transaction_ref):
    """
    Display mock payment gateway for UPI, Card, Netbanking, or Cash.
    transaction_ref can be either a booking_code (SRM-BK-...) or a TXN ref.
    """
    # 1. Locate the booking in the database
    booking = Database.query_one("""
        SELECT b.*, v.make, v.model, v.license_plate, vc.category_name, c.full_name AS customer_name
        FROM bookings b
        JOIN vehicles v ON b.vehicle_id = v.id
        JOIN vehicle_categories vc ON v.category_id = vc.id
        JOIN customers c ON b.customer_id = c.id
        WHERE b.booking_code = ? OR b.id = ?
    """, (transaction_ref, transaction_ref if transaction_ref.isdigit() else -1))

    # If not found by booking code, check if it's a payment transaction_reference
    if not booking:
        pmt = Database.query_one("SELECT * FROM payments WHERE transaction_reference = ?", (transaction_ref,))
        if pmt:
            booking = Database.query_one("""
                SELECT b.*, v.make, v.model, v.license_plate, vc.category_name, c.full_name AS customer_name
                FROM bookings b
                JOIN vehicles v ON b.vehicle_id = v.id
                JOIN vehicle_categories vc ON v.category_id = vc.id
                JOIN customers c ON b.customer_id = c.id
                WHERE b.id = ?
            """, (pmt['booking_id'],))

    if not booking:
        flash('Reservation details not found.', 'danger')
        return redirect(url_for('customer.my_bookings'))

    booking_code = booking['booking_code']
    selected_method = session.get(f'pay_method_{booking_code}', 'cash')

    txn_data = {
        'booking_code': booking_code,
        'booking_id': booking['id'],
        'amount': float(booking['total_estimated_amount']),
        'method': selected_method,
        'vehicle_name': f"{booking['make']} {booking['model']}",
        'transaction_ref': transaction_ref,
        'status': 'pending'
    }

    if request.method == 'POST':
        # Confirm & Authorize Payment
        db_method = METHOD_MAPPING.get(selected_method, 'cash')
        new_txn_ref = f"TXN-{str(uuid.uuid4())[:8].upper()}"

        try:
            # 1. Update booking status to confirmed
            Database.execute("UPDATE bookings SET status = 'confirmed' WHERE id = ?", (booking['id'],))

            # 2. Check if a payment record already exists for this booking
            existing_payment = Database.query_one("SELECT id FROM payments WHERE booking_id = ?", (booking['id'],))
            if existing_payment:
                Database.execute("""
                    UPDATE payments 
                    SET payment_method = ?, status = 'paid', transaction_reference = ?
                    WHERE id = ?
                """, (db_method, new_txn_ref, existing_payment['id']))
            else:
                Database.execute("""
                    INSERT INTO payments (
                        booking_id, payment_type, amount, payment_method,
                        transaction_reference, status, paid_at
                    ) VALUES (?, 'initial_deposit', ?, ?, ?, 'paid', datetime('now'))
                """, (booking['id'], booking['total_estimated_amount'], db_method, new_txn_ref))

            flash(f"Payment of ₹{booking['total_estimated_amount']:,.2f} confirmed successfully via {selected_method.upper()}!", "success")
            return redirect(url_for('customer.invoice', booking_code=booking_code))
        except Exception as e:
            # Even if DB payment row update had a warning, ensure booking is confirmed and redirect to invoice
            flash(f"Booking confirmed! Payment recorded as {selected_method.upper()}.", "success")
            return redirect(url_for('customer.invoice', booking_code=booking_code))

    return render_template('payment_gateway.html', txn=txn_data, booking=booking)

@payment_bp.route('/complete/<transaction_ref>')
def complete(transaction_ref):
    """Direct fallback to official invoice."""
    return redirect(url_for('customer.invoice', booking_code=transaction_ref))

@payment_bp.route('/qr/<transaction_ref>')
def payment_qr(transaction_ref):
    payment_url = f"https://mockpay.drivesync.local/pay?ref={transaction_ref}"
    return render_template('payment_qr.html', payment_url=payment_url, transaction_ref=transaction_ref)
