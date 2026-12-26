import math
from datetime import datetime
from config import Config
from app.database import Database

class PricingService:
    @staticmethod
    def calculate_booking_quote(category_id, pickup_dt, return_dt, discount_percent=0.0):
        """
        Reusable pricing calculation matching stored procedure `sp_calculate_invoice` (Slide 8).
        Calculates rental days, subtotal, discount, GST tax, and security deposit.
        """
        # Fetch category daily rate and deposit
        category = Database.query_one(
            "SELECT daily_rate, deposit_amount, mileage_limit_per_day, excess_mileage_fee FROM vehicle_categories WHERE id = ?",
            (category_id,)
        )
        if not category:
            raise ValueError(f"Vehicle category with id {category_id} not found.")

        daily_rate = float(category['daily_rate'])
        deposit_amount = float(category['deposit_amount'])
        mileage_limit = int(category.get('mileage_limit_per_day', 250))
        excess_fee_rate = float(category.get('excess_mileage_fee', 12.0))

        if isinstance(pickup_dt, str):
            pickup_dt = datetime.fromisoformat(pickup_dt.replace('Z', ''))
        if isinstance(return_dt, str):
            return_dt = datetime.fromisoformat(return_dt.replace('Z', ''))

        if pickup_dt >= return_dt:
            raise ValueError("Return date must be strictly after pickup date.")

        duration_seconds = (return_dt - pickup_dt).total_seconds()
        duration_hours = max(1.0, duration_seconds / 3600.0)
        # Minimum 1 day, ceil by 24h
        rental_days = max(1, math.ceil(duration_hours / 24.0))

        base_rental_fee = round(rental_days * daily_rate, 2)
        discount_percent = float(discount_percent)
        discount_amount = round(base_rental_fee * (discount_percent / 100.0), 2)
        taxable_amount = base_rental_fee - discount_amount
        tax_amount = round(taxable_amount * Config.GST_TAX_RATE, 2)
        total_estimated = round(taxable_amount + tax_amount + deposit_amount, 2)
        total_mileage_allowance = rental_days * mileage_limit

        return {
            'rental_duration_days': rental_days,
            'duration_hours': round(duration_hours, 1),
            'daily_rate': daily_rate,
            'base_rental_fee': base_rental_fee,
            'discount_percent': discount_percent,
            'discount_amount': discount_amount,
            'taxable_amount': taxable_amount,
            'tax_rate_percent': int(Config.GST_TAX_RATE * 100),
            'tax_amount': tax_amount,
            'deposit_amount': deposit_amount,
            'total_estimated_amount': total_estimated,
            'mileage_allowance_km': total_mileage_allowance,
            'excess_mileage_rate': excess_fee_rate
        }

    @staticmethod
    def calculate_return_settlement(booking_id, return_dt, return_mileage, return_fuel_level, vehicle_condition, damage_fee=0.0):
        """
        Calculates return penalties, excess mileage, fuel difference, late fees, and final settlement.
        """
        booking = Database.query_one("""
            SELECT b.*, v.current_mileage, v.fuel_level, vc.excess_mileage_fee, vc.mileage_limit_per_day
            FROM bookings b
            JOIN vehicles v ON b.vehicle_id = v.id
            JOIN vehicle_categories vc ON v.category_id = vc.id
            WHERE b.id = ?
        """, (booking_id,))

        if not booking:
            raise ValueError(f"Booking {booking_id} not found.")

        if isinstance(return_dt, str):
            return_dt = datetime.fromisoformat(return_dt.replace('Z', ''))

        scheduled_return = datetime.fromisoformat(booking['return_date'])
        start_mileage = booking['start_mileage'] or booking['current_mileage']
        start_fuel = booking['start_fuel_level'] if booking['start_fuel_level'] is not None else 100
        deposit_amount = float(booking['deposit_amount'])
        duration_days = int(booking['rental_duration_days'])
        mileage_limit_per_day = int(booking['mileage_limit_per_day'])
        excess_rate = float(booking['excess_mileage_fee'])

        # 1. Mileage check
        driven_km = max(0, int(return_mileage) - int(start_mileage))
        allowed_km = duration_days * mileage_limit_per_day
        excess_km = max(0, driven_km - allowed_km)
        excess_mileage_fee = round(excess_km * excess_rate, 2)

        # 2. Fuel check
        fuel_diff = max(0, int(start_fuel) - int(return_fuel_level))
        fuel_charge = round((fuel_diff / 10.0) * Config.FUEL_DEFICIT_RATE_PER_10_PERCENT, 2)

        # 3. Late fee check
        late_hours = 0
        late_fee = 0.0
        if return_dt > scheduled_return:
            overdue_seconds = (return_dt - scheduled_return).total_seconds()
            late_hours = max(1, math.ceil(overdue_seconds / 3600.0))
            late_fee = round(late_hours * Config.LATE_FEE_HOURLY_RATE, 2)

        # 4. Damage fee
        damage_fee = round(float(damage_fee), 2)

        total_penalties = round(excess_mileage_fee + fuel_charge + late_fee + damage_fee, 2)

        # Settle against deposit
        if deposit_amount >= total_penalties:
            deposit_refunded = round(deposit_amount - total_penalties, 2)
            additional_due = 0.00
        else:
            deposit_refunded = 0.00
            additional_due = round(total_penalties - deposit_amount, 2)

        final_settlement_amount = round(float(booking['base_rental_fee']) - float(booking['discount_amount']) + float(booking['tax_amount']) + total_penalties, 2)

        return {
            'booking_id': booking_id,
            'start_mileage': start_mileage,
            'return_mileage': int(return_mileage),
            'driven_km': driven_km,
            'allowed_km': allowed_km,
            'excess_mileage_km': excess_km,
            'excess_mileage_fee': excess_mileage_fee,
            'start_fuel_level': start_fuel,
            'return_fuel_level': int(return_fuel_level),
            'fuel_difference_percent': fuel_diff,
            'fuel_charge': fuel_charge,
            'scheduled_return': scheduled_return.strftime('%Y-%m-%d %H:%M'),
            'actual_return': return_dt.strftime('%Y-%m-%d %H:%M'),
            'late_hours': late_hours,
            'late_fee': late_fee,
            'vehicle_condition': vehicle_condition,
            'damage_fee': damage_fee,
            'total_penalties': total_penalties,
            'deposit_amount': deposit_amount,
            'deposit_refunded': deposit_refunded,
            'additional_amount_due': additional_due,
            'final_settlement_amount': final_settlement_amount
        }
