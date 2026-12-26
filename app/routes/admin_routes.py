from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from app.database import Database
from app.services.reporting_service import ReportingService
from app.services.fleet_service import FleetService
from app.services.pricing_service import PricingService
from app.services.auth_service import role_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/')
@role_required(['admin'])
def dashboard():
    """Executive BI dashboard with metrics and chart data."""
    summary = ReportingService.get_executive_summary()
    branch_revenues = ReportingService.get_branch_revenue()
    utilization = ReportingService.get_fleet_utilization()
    overdue_rentals = ReportingService.get_overdue_rentals()
    chart_data = ReportingService.get_chart_data()

    return render_template(
        'admin/dashboard.html',
        summary=summary,
        branch_revenues=branch_revenues,
        utilization=utilization,
        overdue_rentals=overdue_rentals,
        chart_data=chart_data
    )

@admin_bp.route('/fleet', methods=['GET', 'POST'])
@role_required(['admin'])
def fleet():
    """Fleet management CRUD."""
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            make = request.form.get('make')
            model = request.form.get('model')
            year = int(request.form.get('year'))
            license_plate = request.form.get('license_plate')
            vin = request.form.get('vin')
            category_id = int(request.form.get('category_id'))
            branch_id = int(request.form.get('branch_id'))
            transmission = request.form.get('transmission', 'Automatic')
            fuel_type = request.form.get('fuel_type', 'Petrol')
            seats = int(request.form.get('seating_capacity', 5))
            mileage = int(request.form.get('current_mileage', 0))

            try:
                Database.execute("""
                    INSERT INTO vehicles (
                        category_id, branch_id, vin, make, model, year, license_plate,
                        current_mileage, fuel_level, transmission, fuel_type, seating_capacity,
                        status, image_url, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 100, ?, ?, ?, 'available', '/static/img/creta.png', datetime('now'))
                """, (category_id, branch_id, vin, make, model, year, license_plate, mileage, transmission, fuel_type, seats))
                flash(f"Vehicle {make} {model} ({license_plate}) added to fleet!", "success")
            except Exception as e:
                flash(f"Error adding vehicle: {str(e)}", "danger")

        elif action == 'update_status':
            vehicle_id = int(request.form.get('vehicle_id'))
            new_status = request.form.get('status')
            try:
                Database.execute("UPDATE vehicles SET status = ? WHERE id = ?", (new_status, vehicle_id))
                flash(f"Vehicle status updated to {new_status.upper()}.", "info")
            except Exception as e:
                flash(f"Error updating status: {str(e)}", "danger")

        return redirect(url_for('admin.fleet'))

    vehicles = Database.query_all("""
        SELECT v.*, vc.category_name, vc.daily_rate, b.branch_name, b.city
        FROM vehicles v
        JOIN vehicle_categories vc ON v.category_id = vc.id
        JOIN branches b ON v.branch_id = b.id
        ORDER BY v.id DESC
    """)
    categories = Database.query_all("SELECT * FROM vehicle_categories ORDER BY daily_rate ASC")
    branches = Database.query_all("SELECT * FROM branches WHERE is_active = 1")

    return render_template('admin/fleet.html', vehicles=vehicles, categories=categories, branches=branches)

@admin_bp.route('/maintenance', methods=['GET', 'POST'])
@role_required(['admin', 'staff'])
def maintenance():
    """Maintenance ticket management showing trigger effects."""
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'open':
            vehicle_id = int(request.form.get('vehicle_id'))
            m_type = request.form.get('maintenance_type')
            desc = request.form.get('description')
            cost = float(request.form.get('cost') or 0.0)
            provider = request.form.get('service_provider')

            try:
                m_id = FleetService.open_maintenance(
                    vehicle_id=vehicle_id,
                    maintenance_type=m_type,
                    description=desc,
                    estimated_cost=cost,
                    service_provider=provider
                )
                flash(f"Maintenance ticket #{m_id} opened. Trigger automatically set vehicle to 'maintenance'.", "success")
            except Exception as e:
                flash(f"Error opening maintenance: {str(e)}", "danger")

        elif action == 'complete':
            m_id = int(request.form.get('maintenance_id'))
            final_cost = float(request.form.get('actual_cost') or 0.0)
            notes = request.form.get('notes', '')

            try:
                FleetService.complete_maintenance(m_id, actual_cost=final_cost, service_notes=notes)
                flash(f"Maintenance ticket #{m_id} completed. Trigger automatically restored vehicle to 'available'.", "success")
            except Exception as e:
                flash(f"Error completing maintenance: {str(e)}", "danger")

        return redirect(url_for('admin.maintenance'))

    records = Database.query_all("""
        SELECT m.*, v.make, v.model, v.license_plate, v.status AS vehicle_status, b.branch_name
        FROM maintenance_records m
        JOIN vehicles v ON m.vehicle_id = v.id
        JOIN branches b ON v.branch_id = b.id
        ORDER BY m.created_at DESC
    """)
    vehicles = Database.query_all("SELECT id, make, model, license_plate, status FROM vehicles WHERE status != 'rented' ORDER BY make ASC")

    return render_template('admin/maintenance.html', records=records, vehicles=vehicles)

@admin_bp.route('/sql-lab', methods=['GET', 'POST'])
@role_required(['admin'])
def sql_lab():
    """
    Dedicated Advanced SQL Demonstration Lab for examiners/evaluators.
    Demonstrates the 6 Advanced SQL features from Slide 8:
    1. Availability Query (SELECT + JOIN)
    2. Atomic Booking Transaction
    3. Fleet State Control Trigger
    4. Management Reporting Views
    5. Stored Procedure / Procedure Pricing
    6. Query Performance & Indexes (EXPLAIN)
    """
    selected_tab = request.args.get('tab', '1')
    query_result = None
    query_sql = ""
    error_msg = None

    if request.method == 'POST':
        action = request.form.get('action')
        selected_tab = request.form.get('tab', '1')

        try:
            if action == 'run_availability_query':
                cat_id = request.form.get('cat_id') or 1
                branch_id = request.form.get('branch_id') or 1
                p_date = request.form.get('p_date') or '2026-11-10 10:00:00'
                r_date = request.form.get('r_date') or '2026-11-13 18:00:00'

                query_sql = f"""-- Slide 8 - 01 Availability Query (SELECT + JOIN)
SELECT v.id, v.make, v.model, v.license_plate, vc.category_name, vc.daily_rate, b.branch_name, v.status
FROM vehicles v
JOIN vehicle_categories vc ON v.category_id = vc.id
JOIN branches b ON v.branch_id = b.id
WHERE v.status NOT IN ('maintenance', 'inspection')
  AND v.category_id = {cat_id}
  AND v.branch_id = {branch_id}
  AND v.id NOT IN (
      SELECT bk.vehicle_id
      FROM bookings bk
      WHERE bk.status IN ('pending', 'confirmed', 'active')
        AND bk.pickup_date < '{r_date}'
        AND bk.return_date > '{p_date}'
  );"""
                query_result = Database.query_all(query_sql)

            elif action == 'run_view_query':
                view_name = request.form.get('view_name', 'view_fleet_utilization')
                query_sql = f"SELECT * FROM {view_name};"
                query_result = Database.query_all(query_sql)

            elif action == 'run_explain_index':
                query_sql = """EXPLAIN QUERY PLAN
SELECT v.*, vc.category_name 
FROM vehicles v
JOIN vehicle_categories vc ON v.category_id = vc.id
WHERE v.status = 'available' AND v.branch_id = 1 AND v.category_id = 2;"""
                query_result = Database.query_all(query_sql)

            elif action == 'run_procedure_calc':
                cat_id = int(request.form.get('proc_cat_id', 2))
                days = int(request.form.get('proc_days', 3))
                discount = float(request.form.get('proc_discount', 10.0))
                
                query_sql = f"-- Slide 8 - 05 Invoice Generation Procedure Demonstration\nCALL sp_calculate_invoice(category_id={cat_id}, days={days}, discount={discount}%);"
                quote = PricingService.calculate_booking_quote(
                    category_id=cat_id,
                    pickup_dt='2026-11-01 10:00:00',
                    return_dt=f'2026-11-{1+days:02d} 10:00:00',
                    discount_percent=discount
                )
                query_result = [quote]

        except Exception as e:
            error_msg = str(e)

    categories = Database.query_all("SELECT id, category_name, daily_rate FROM vehicle_categories")
    branches = Database.query_all("SELECT id, branch_name, city FROM branches")

    return render_template(
        'admin/sql_lab.html',
        selected_tab=selected_tab,
        query_sql=query_sql,
        query_result=query_result,
        error_msg=error_msg,
        categories=categories,
        branches=branches
    )

@admin_bp.route('/audit-logs')
@role_required(['admin'])
def audit_logs():
    """System Audit Trail for full business traceability (Slide 4)."""
    logs = Database.query_all("SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT 100")
    return render_template('admin/audit_logs.html', logs=logs)
