import uuid
from datetime import datetime
from app.database import Database
from app.services.pricing_service import PricingService

class FleetService:
    @staticmethod
    def process_handover(booking_id, start_mileage, start_fuel_level, handover_notes="", staff_user_id=None):
        """
        Staff Handover step (Slide 9 - Staff journey: Verify identity, Hand over).
        Records vehicle start state and activates booking (trigger updates vehicle to 'rented').
        """
        with Database.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, vehicle_id, status FROM bookings WHERE id = ?", (booking_id,))
            booking = cursor.fetchone()
            if not booking:
                raise ValueError("Booking not found.")

            b_status = booking['status'] if isinstance(booking, dict) else booking[2]
            vehicle_id = booking['vehicle_id'] if isinstance(booking, dict) else booking[1]

            if b_status != 'confirmed':
                raise ValueError(f"Cannot hand over booking with status '{b_status}'. Must be 'confirmed'.")

            # Update booking to active
            cursor.execute("""
                UPDATE bookings
                SET status = 'active',
                    start_mileage = ?,
                    start_fuel_level = ?,
                    handover_notes = ?,
                    handover_at = datetime('now'),
                    handed_over_by = ?,
                    updated_at = datetime('now')
                WHERE id = ?
            """, (int(start_mileage), int(start_fuel_level), handover_notes, staff_user_id, booking_id))

            # In SQLite / MySQL, the trigger sets vehicle to 'rented'. Also explicitly update to ensure consistency.
            cursor.execute("""
                UPDATE vehicles
                SET status = 'rented',
                    current_mileage = ?,
                    fuel_level = ?
                WHERE id = ?
            """, (int(start_mileage), int(start_fuel_level), vehicle_id))

            # Audit log
            cursor.execute("""
                INSERT INTO audit_logs (table_name, record_id, action, changed_by, new_values, created_at)
                VALUES ('bookings', ?, 'HANDOVER', ?, ?, datetime('now'))
            """, (booking_id, str(staff_user_id or 'staff'), f'{{"status": "active", "start_mileage": {start_mileage}}}'))

            return True

    @staticmethod
    def process_return(booking_id, return_mileage, return_fuel_level, vehicle_condition='good', damage_notes="", damage_fee=0.0, staff_user_id=None):
        """
        Staff Return step (Slide 9 - Staff journey: Process return, Close booking).
        Calculates fuel/late/excess penalties, saves return record, handles deposit refund or extra payment,
        and restores vehicle to 'available' or 'maintenance' (if damaged).
        """
        return_dt = datetime.now()
        settlement = PricingService.calculate_return_settlement(
            booking_id=booking_id,
            return_dt=return_dt,
            return_mileage=return_mileage,
            return_fuel_level=return_fuel_level,
            vehicle_condition=vehicle_condition,
            damage_fee=damage_fee
        )

        with Database.connection_scope() as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT id, vehicle_id, status FROM bookings WHERE id = ?", (booking_id,))
            booking = cursor.fetchone()
            if not booking:
                raise ValueError("Booking not found.")

            vehicle_id = booking['vehicle_id'] if isinstance(booking, dict) else booking[1]

            # 1. Insert return record
            cursor.execute("""
                INSERT INTO return_records (
                    booking_id, actual_return_date, return_mileage, return_fuel_level,
                    vehicle_condition, damage_notes, excess_mileage_km, excess_mileage_fee,
                    fuel_difference_percent, fuel_charge, late_hours, late_fee,
                    damage_fee, deposit_refunded, additional_amount_due,
                    final_settlement_amount, processed_by, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (
                booking_id, return_dt.isoformat(), int(return_mileage), int(return_fuel_level),
                vehicle_condition, damage_notes, settlement['excess_mileage_km'], settlement['excess_mileage_fee'],
                settlement['fuel_difference_percent'], settlement['fuel_charge'], settlement['late_hours'],
                settlement['late_fee'], settlement['damage_fee'], settlement['deposit_refunded'],
                settlement['additional_amount_due'], settlement['final_settlement_amount'],
                staff_user_id
            ))
            return_id = cursor.lastrowid

            # 2. Record payment record for settlement / refund
            if settlement['deposit_refunded'] > 0:
                refund_ref = f"REF-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4].upper()}"
                cursor.execute("""
                    INSERT INTO payments (booking_id, payment_type, amount, payment_method, transaction_reference, status, paid_at)
                    VALUES (?, 'deposit_refund', ?, 'upi', ?, 'refunded', datetime('now'))
                """, (booking_id, -settlement['deposit_refunded'], refund_ref))
            elif settlement['additional_amount_due'] > 0:
                due_ref = f"SETTLE-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4].upper()}"
                cursor.execute("""
                    INSERT INTO payments (booking_id, payment_type, amount, payment_method, transaction_reference, status, paid_at)
                    VALUES (?, 'final_settlement', ?, 'upi', ?, 'paid', datetime('now'))
                """, (booking_id, settlement['additional_amount_due'], due_ref))

            # 3. Close booking
            cursor.execute("""
                UPDATE bookings
                SET status = 'completed', updated_at = datetime('now')
                WHERE id = ?
            """, (booking_id,))

            # 4. Update vehicle status and odometer/fuel
            # If vehicle is damaged, send directly to inspection/maintenance; otherwise restore to available
            new_vehicle_status = 'maintenance' if vehicle_condition in ('damaged', 'fair') and settlement['damage_fee'] > 0 else 'available'
            cursor.execute("""
                UPDATE vehicles
                SET status = ?,
                    current_mileage = ?,
                    fuel_level = ?
                WHERE id = ?
            """, (new_vehicle_status, int(return_mileage), int(return_fuel_level), vehicle_id))

            # 5. If damaged, open auto-maintenance ticket
            if new_vehicle_status == 'maintenance':
                cursor.execute("""
                    INSERT INTO maintenance_records (vehicle_id, maintenance_type, description, cost, start_date, status, notes)
                    VALUES (?, 'Post-Rental Damage Inspection', ?, ?, date('now'), 'ongoing', 'Automatically flagged during return inspection.')
                """, (vehicle_id, damage_notes or "Bodywork/mechanical repair needed.", settlement['damage_fee']))

            # 6. Audit log
            cursor.execute("""
                INSERT INTO audit_logs (table_name, record_id, action, changed_by, new_values, created_at)
                VALUES ('return_records', ?, 'RETURN_COMPLETED', ?, ?, datetime('now'))
            """, (return_id, str(staff_user_id or 'staff'), f'{{"booking_id": {booking_id}, "refund": {settlement["deposit_refunded"]}}}'))

            settlement['return_id'] = return_id
            return settlement

    @staticmethod
    def open_maintenance(vehicle_id, maintenance_type, description, estimated_cost=0.0, service_provider=None, notes=None):
        """
        Opens a maintenance ticket (Slide 8 - 03 Fleet state control TRIGGER).
        The database trigger or service automatically changes vehicle status to 'maintenance'.
        """
        with Database.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO maintenance_records (
                    vehicle_id, maintenance_type, description, cost,
                    start_date, status, service_provider, notes, created_at
                ) VALUES (?, ?, ?, ?, date('now'), 'ongoing', ?, ?, datetime('now'))
            """, (vehicle_id, maintenance_type, description, float(estimated_cost or 0), service_provider, notes))
            m_id = cursor.lastrowid

            # Trigger handles this, but also enforce explicitly:
            cursor.execute("UPDATE vehicles SET status = 'maintenance' WHERE id = ?", (vehicle_id,))

            cursor.execute("""
                INSERT INTO audit_logs (table_name, record_id, action, changed_by, new_values, created_at)
                VALUES ('maintenance_records', ?, 'OPEN_MAINTENANCE', 'system', ?, datetime('now'))
            """, (m_id, f'{{"vehicle_id": {vehicle_id}, "type": "{maintenance_type}"}}'))

            return m_id

    @staticmethod
    def complete_maintenance(maintenance_id, actual_cost=None, service_notes=None):
        """
        Completes a maintenance ticket (Slide 8 - 03 Fleet state control TRIGGER).
        The database trigger or service automatically restores vehicle status to 'available'.
        """
        with Database.connection_scope() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, vehicle_id, cost, status FROM maintenance_records WHERE id = ?", (maintenance_id,))
            record = cursor.fetchone()
            if not record:
                raise ValueError("Maintenance record not found.")

            vehicle_id = record['vehicle_id'] if isinstance(record, dict) else record[1]
            cost = actual_cost if actual_cost is not None else (record['cost'] if isinstance(record, dict) else record[2])

            cursor.execute("""
                UPDATE maintenance_records
                SET status = 'completed',
                    end_date = date('now'),
                    cost = ?,
                    notes = CASE WHEN ? != '' THEN ? ELSE notes END
                WHERE id = ?
            """, (float(cost), service_notes or '', service_notes or '', maintenance_id))

            # Restore vehicle to available
            cursor.execute("UPDATE vehicles SET status = 'available' WHERE id = ?", (vehicle_id,))

            cursor.execute("""
                INSERT INTO audit_logs (table_name, record_id, action, changed_by, new_values, created_at)
                VALUES ('maintenance_records', ?, 'COMPLETE_MAINTENANCE', 'system', ?, datetime('now'))
            """, (maintenance_id, f'{{"vehicle_id": {vehicle_id}, "status": "completed"}}'))

            return True
