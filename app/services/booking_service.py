import uuid
from datetime import datetime
from app.database import Database
from app.services.pricing_service import PricingService

class BookingService:
    @staticmethod
    def check_vehicle_availability(vehicle_id, pickup_dt, return_dt, exclude_booking_id=None):
        """
        Validates if a specific vehicle has any conflicting reservation during [pickup_dt, return_dt].
        Implements Slide 8 rule:
        pickup_date < return_date AND no active reservation intersects requested interval.
        """
        if isinstance(pickup_dt, str):
            pickup_dt = datetime.fromisoformat(pickup_dt.replace('Z', ''))
        if isinstance(return_dt, str):
            return_dt = datetime.fromisoformat(return_dt.replace('Z', ''))

        if pickup_dt >= return_dt:
            return False, "Pickup date must be earlier than return date."

        # Check vehicle operational state
        vehicle = Database.query_one("SELECT status FROM vehicles WHERE id = ?", (vehicle_id,))
        if not vehicle:
            return False, "Vehicle not found."
        if vehicle['status'] in ('maintenance', 'inspection'):
            return False, f"Vehicle is currently under {vehicle['status']}."

        # Date-overlap query excluding self if updating
        overlap_sql = """
            SELECT id, booking_code, pickup_date, return_date, status
            FROM bookings
            WHERE vehicle_id = ?
              AND status IN ('pending', 'confirmed', 'active')
              AND pickup_date < ?
              AND return_date > ?
        """
        params = [vehicle_id, return_dt.isoformat(), pickup_dt.isoformat()]
        if exclude_booking_id:
            overlap_sql += " AND id != ?"
            params.append(exclude_booking_id)

        conflicts = Database.query_all(overlap_sql, params)
        if conflicts:
            return False, f"Conflicting reservation ({conflicts[0]['booking_code']}) already exists for this interval."

        return True, "Available"

    @staticmethod
    def search_available_vehicles(category_id=None, branch_id=None, pickup_dt=None, return_dt=None, max_daily_rate=None, transmission=None, fuel_type=None):
        """
        Advanced SQL availability search (Slide 8 - 01 Availability query SELECT + JOIN):
        Matches category, branch, and requested dates while excluding any vehicle
        that overlaps the requested interval or is in maintenance.
        """
        sql = """
            SELECT 
                v.id,
                v.category_id,
                v.branch_id,
                v.make,
                v.model,
                v.year,
                v.license_plate,
                v.color,
                v.current_mileage,
                v.fuel_level,
                v.transmission,
                v.fuel_type,
                v.seating_capacity,
                v.status,
                v.image_url,
                vc.category_name,
                vc.daily_rate,
                vc.deposit_amount,
                vc.mileage_limit_per_day,
                vc.excess_mileage_fee,
                b.branch_name,
                b.city AS branch_city
            FROM vehicles v
            JOIN vehicle_categories vc ON v.category_id = vc.id
            JOIN branches b ON v.branch_id = b.id
            WHERE v.status NOT IN ('maintenance', 'inspection')
        """
        params = []

        if category_id:
            sql += " AND v.category_id = ?"
            params.append(int(category_id))

        if branch_id:
            sql += " AND v.branch_id = ?"
            params.append(int(branch_id))

        if max_daily_rate:
            sql += " AND vc.daily_rate <= ?"
            params.append(float(max_daily_rate))

        if transmission:
            sql += " AND v.transmission = ?"
            params.append(transmission)

        if fuel_type:
            sql += " AND v.fuel_type = ?"
            params.append(fuel_type)

        # Apply date interval overlap filter if dates are specified
        if pickup_dt and return_dt:
            if isinstance(pickup_dt, str):
                p_str = pickup_dt
            else:
                p_str = pickup_dt.isoformat()
            if isinstance(return_dt, str):
                r_str = return_dt
            else:
                r_str = return_dt.isoformat()

            sql += """
                AND v.id NOT IN (
                    SELECT bk.vehicle_id
                    FROM bookings bk
                    WHERE bk.status IN ('pending', 'confirmed', 'active')
                      AND bk.pickup_date < ?
                      AND bk.return_date > ?
                )
            """
            params.extend([r_str, p_str])

        sql += " ORDER BY vc.daily_rate ASC, v.make ASC, v.model ASC"
        return Database.query_all(sql, params)

    @staticmethod
    def create_atomic_booking(customer_id, vehicle_id, pickup_branch_id, return_branch_id, pickup_dt, return_dt, payment_method='upi', discount_percent=0.0, user_id=None):
        """
        Atomic booking transaction (Slide 8 - 02 Atomic booking TRANSACTION):
        Insert reservation, calculate charge, update vehicle state, and record payment
        as one all-or-nothing operation.
        """
        if isinstance(pickup_dt, str):
            p_dt = datetime.fromisoformat(pickup_dt.replace('Z', ''))
        else:
            p_dt = pickup_dt
        if isinstance(return_dt, str):
            r_dt = datetime.fromisoformat(return_dt.replace('Z', ''))
        else:
            r_dt = return_dt

        if p_dt >= r_dt:
            raise ValueError("Invalid rental period: Pickup date must precede return date.")

        with Database.connection_scope() as conn:
            cursor = conn.cursor()

            # 1. Verification of vehicle existence and status
            cursor.execute("SELECT id, category_id, branch_id, status FROM vehicles WHERE id = ?", (vehicle_id,))
            vehicle = cursor.fetchone()
            if not vehicle:
                raise ValueError("Vehicle does not exist.")
            
            # Map column name depending on row dict vs sqlite.Row
            v_status = vehicle['status'] if isinstance(vehicle, dict) else vehicle[3]
            v_cat_id = vehicle['category_id'] if isinstance(vehicle, dict) else vehicle[1]

            if v_status in ('maintenance', 'inspection'):
                raise ValueError(f"Vehicle is not rentable: status is {v_status}.")

            # 2. Strict overlap lock check inside transaction
            cursor.execute("""
                SELECT id, booking_code FROM bookings
                WHERE vehicle_id = ?
                  AND status IN ('pending', 'confirmed', 'active')
                  AND pickup_date < ?
                  AND return_date > ?
            """, (vehicle_id, r_dt.isoformat(), p_dt.isoformat()))
            conflict = cursor.fetchone()
            if conflict:
                c_code = conflict['booking_code'] if isinstance(conflict, dict) else conflict[1]
                raise ValueError(f"Double-booking conflict: active reservation {c_code} intersects this interval.")

            # 3. Calculate pricing using PricingService
            quote = PricingService.calculate_booking_quote(v_cat_id, p_dt, r_dt, discount_percent)

            # Generate unique booking reference
            booking_code = f"SRM-BK-{datetime.now().strftime('%Y%m')}-{uuid.uuid4().hex[:6].upper()}"

            # 4. Insert booking record
            cursor.execute("""
                INSERT INTO bookings (
                    booking_code, customer_id, vehicle_id, pickup_branch_id, return_branch_id,
                    pickup_date, return_date, status, daily_rate, rental_duration_days,
                    base_rental_fee, discount_percent, discount_amount, tax_amount,
                    deposit_amount, total_estimated_amount, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 'confirmed', ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
            """, (
                booking_code, customer_id, vehicle_id, pickup_branch_id, return_branch_id,
                p_dt.isoformat(), r_dt.isoformat(), quote['daily_rate'], quote['rental_duration_days'],
                quote['base_rental_fee'], quote['discount_percent'], quote['discount_amount'],
                quote['tax_amount'], quote['deposit_amount'], quote['total_estimated_amount']
            ))
            booking_id = cursor.lastrowid

            # 5. Insert atomic payment record (Full estimated charge including deposit)
            txn_ref = f"PAY-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4].upper()}"
            cursor.execute("""
                INSERT INTO payments (
                    booking_id, payment_type, amount, payment_method,
                    transaction_reference, status, paid_at
                ) VALUES (?, 'initial_deposit', ?, ?, ?, 'paid', datetime('now'))
            """, (booking_id, quote['total_estimated_amount'], payment_method, txn_ref))
            payment_id = cursor.lastrowid

            # 6. Audit log entry
            cursor.execute("""
                INSERT INTO audit_logs (
                    table_name, record_id, action, changed_by, new_values, created_at
                ) VALUES ('bookings', ?, 'INSERT', ?, ?, datetime('now'))
            """, (
                booking_id,
                str(user_id or customer_id),
                f'{{"booking_code": "{booking_code}", "total": {quote["total_estimated_amount"]}, "status": "confirmed"}}'
            ))

            # The transaction automatically commits upon leaving with block!
            return {
                'booking_id': booking_id,
                'booking_code': booking_code,
                'payment_id': payment_id,
                'transaction_reference': txn_ref,
                'quote': quote
            }

    @staticmethod
    def get_booking_details(booking_id_or_code):
        """Fetches complete booking details with customer, vehicle, category, and payment history."""
        query = """
            SELECT 
                bk.*,
                c.full_name AS customer_name,
                c.email AS customer_email,
                c.phone AS customer_phone,
                c.driver_license_number,
                c.address AS customer_address,
                v.license_plate,
                v.make,
                v.model,
                v.year,
                v.color,
                v.fuel_type,
                v.transmission,
                v.current_mileage,
                v.fuel_level,
                v.image_url AS vehicle_image,
                vc.category_name,
                vc.excess_mileage_fee,
                vc.mileage_limit_per_day,
                pb.branch_name AS pickup_branch_name,
                pb.address AS pickup_branch_address,
                rb.branch_name AS return_branch_name,
                rb.address AS return_branch_address
            FROM bookings bk
            JOIN customers c ON bk.customer_id = c.id
            JOIN vehicles v ON bk.vehicle_id = v.id
            JOIN vehicle_categories vc ON v.category_id = vc.id
            JOIN branches pb ON bk.pickup_branch_id = pb.id
            JOIN branches rb ON bk.return_branch_id = rb.id
            WHERE bk.id = ? OR bk.booking_code = ?
        """
        booking = Database.query_one(query, (booking_id_or_code, str(booking_id_or_code)))
        if not booking:
            return None

        # Fetch payments associated with this booking
        payments = Database.query_all("SELECT * FROM payments WHERE booking_id = ? ORDER BY paid_at ASC", (booking['id'],))
        return_rec = Database.query_one("SELECT * FROM return_records WHERE booking_id = ?", (booking['id'],))

        booking['payments'] = payments
        booking['return_record'] = return_rec
        return booking
