import unittest
import os
import sys
from datetime import datetime, timedelta

# Add root directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import Config
from app.database import Database
from app.services.pricing_service import PricingService
from app.services.booking_service import BookingService
from app.services.fleet_service import FleetService
from app.services.reporting_service import ReportingService

class TestRentalSystemSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Initialize test database
        Database.init_database(force_reseed=True)

    # -------------------------------------------------------------------------
    # A. UNIT TESTS (Pricing, Date Validation, Fee Calculations)
    # -------------------------------------------------------------------------
    def test_unit_pricing_calculation(self):
        """Verify daily rate, duration, discount, GST tax, and deposit math."""
        # Category 2: Executive Sedan (daily_rate=2499.00, deposit=5000.00)
        p_dt = '2026-11-01T10:00:00'
        r_dt = '2026-11-04T10:00:00' # Exactly 3 days
        quote = PricingService.calculate_booking_quote(
            category_id=2,
            pickup_dt=p_dt,
            return_dt=r_dt,
            discount_percent=10.0
        )
        self.assertEqual(quote['rental_duration_days'], 3)
        self.assertEqual(quote['base_rental_fee'], 7497.00) # 3 * 2499
        self.assertEqual(quote['discount_amount'], 749.70) # 10%
        expected_taxable = 7497.00 - 749.70 # 6747.30
        self.assertEqual(quote['taxable_amount'], expected_taxable)
        self.assertEqual(quote['tax_amount'], round(expected_taxable * 0.18, 2)) # 1214.51
        self.assertEqual(quote['deposit_amount'], 5000.00)
        expected_total = expected_taxable + quote['tax_amount'] + 5000.00
        self.assertEqual(quote['total_estimated_amount'], round(expected_total, 2))

    def test_unit_invalid_date_interval(self):
        """Verify that pickup_date >= return_date raises ValueError."""
        with self.assertRaises(ValueError):
            PricingService.calculate_booking_quote(
                category_id=1,
                pickup_dt='2026-11-05T10:00:00',
                return_dt='2026-11-03T10:00:00'
            )

    def test_unit_return_penalties_calculation(self):
        """Verify excess mileage, fuel drop, and late return penalties."""
        # Booking 1 has deposit of 3000.00, duration 4 days, limit 250 km/day (1000 km allowed)
        settlement = PricingService.calculate_return_settlement(
            booking_id=1,
            return_dt='2026-10-04T22:00:00',
            return_mileage=18900, # 1100 km driven vs 1000 km allowed -> 100 km excess
            return_fuel_level=80, # 20% deficit
            vehicle_condition='good',
            damage_fee=0.0
        )
        self.assertEqual(settlement['excess_mileage_km'], 100)
        self.assertEqual(settlement['excess_mileage_fee'], 1000.00) # 100 * 10
        self.assertEqual(settlement['fuel_difference_percent'], 20)
        self.assertEqual(settlement['fuel_charge'], 600.00) # (20/10)*300
        self.assertGreaterEqual(settlement['total_penalties'], 1600.00)

    # -------------------------------------------------------------------------
    # B. INTEGRATION TESTS (Atomic Booking & End-to-End Handover/Return Flow)
    # -------------------------------------------------------------------------
    def test_integration_atomic_booking_flow(self):
        """Run complete path: create booking -> atomic payment -> handover -> return."""
        # Step 1: Create atomic booking for vehicle 7 (Hyundai Creta)
        p_dt = datetime.now() + timedelta(days=20)
        r_dt = p_dt + timedelta(days=3)
        res = BookingService.create_atomic_booking(
            customer_id=1,
            vehicle_id=7,
            pickup_branch_id=1,
            return_branch_id=1,
            pickup_dt=p_dt,
            return_dt=r_dt,
            payment_method='upi',
            discount_percent=0.0,
            user_id=1
        )
        b_id = res['booking_id']
        self.assertIsNotNone(b_id)
        self.assertTrue(res['booking_code'].startswith('SRM-BK-'))

        # Verify payment was atomically inserted
        payment = Database.query_one("SELECT * FROM payments WHERE booking_id = ?", (b_id,))
        self.assertIsNotNone(payment)
        self.assertEqual(payment['status'], 'paid')

        # Step 2: Handover
        handover_ok = FleetService.process_handover(b_id, start_mileage=14200, start_fuel_level=90, handover_notes="Inspection clear", staff_user_id=2)
        self.assertTrue(handover_ok)
        veh = Database.query_one("SELECT status FROM vehicles WHERE id = 7")
        self.assertEqual(veh['status'], 'rented')

        # Step 3: Return
        ret = FleetService.process_return(b_id, return_mileage=14600, return_fuel_level=90, vehicle_condition='good', staff_user_id=2)
        self.assertIsNotNone(ret['return_id'])
        veh_after = Database.query_one("SELECT status, current_mileage FROM vehicles WHERE id = 7")
        self.assertEqual(veh_after['status'], 'available')
        self.assertEqual(veh_after['current_mileage'], 14600)

    # -------------------------------------------------------------------------
    # C. CONSTRAINT TESTS (Overlap Prevention & Unique License)
    # -------------------------------------------------------------------------
    def test_constraint_double_booking_rejection(self):
        """Verify that double-booking the same vehicle in overlapping interval is rejected."""
        # Booking 5 is on vehicle 12 from 2026-11-05 09:00 to 2026-11-08 19:00
        # Try booking vehicle 12 during overlapping dates (2026-11-06 to 2026-11-07)
        with self.assertRaises(ValueError) as context:
            BookingService.create_atomic_booking(
                customer_id=2,
                vehicle_id=12,
                pickup_branch_id=1,
                return_branch_id=1,
                pickup_dt='2026-11-06T10:00:00',
                return_dt='2026-11-07T18:00:00',
                payment_method='credit_card'
            )
        self.assertIn("Double-booking conflict", str(context.exception))

    def test_constraint_maintenance_trigger(self):
        """Verify that opening maintenance triggers vehicle status to 'maintenance'."""
        # Vehicle 15 (Audi A4) is available
        m_id = FleetService.open_maintenance(
            vehicle_id=15,
            maintenance_type="Spark Plug Diagnostics",
            description="Diagnostic test",
            estimated_cost=2000.00
        )
        veh = Database.query_one("SELECT status FROM vehicles WHERE id = 15")
        self.assertEqual(veh['status'], 'maintenance')

        # Completing maintenance triggers vehicle status back to 'available'
        FleetService.complete_maintenance(m_id)
        veh_restored = Database.query_one("SELECT status FROM vehicles WHERE id = 15")
        self.assertEqual(veh_restored['status'], 'available')

    # -------------------------------------------------------------------------
    # D. REPORT RECONCILIATION (Database Views vs Expected Values)
    # -------------------------------------------------------------------------
    def test_report_reconciliation_views(self):
        """Compare view_fleet_utilization and view_overdue_rentals against known state."""
        util = ReportingService.get_fleet_utilization()
        self.assertGreater(len(util), 0)
        total_veh_sum = sum(row['total_vehicles'] for row in util)
        self.assertEqual(total_veh_sum, 16) # All 16 vehicles accounted for

        # Overdue rentals view must capture Booking 3 (scheduled return was 2026-10-28)
        overdue = ReportingService.get_overdue_rentals()
        self.assertGreater(len(overdue), 0)
        overdue_codes = [o['booking_code'] for o in overdue]
        self.assertIn('SRM-BK-2026-003', overdue_codes)

if __name__ == '__main__':
    unittest.main()
