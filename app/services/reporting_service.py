import csv
import io
from app.database import Database

class ReportingService:
    @staticmethod
    def get_fleet_utilization():
        """Fetches data from `view_fleet_utilization` (Slide 8 - View 1)."""
        return Database.query_all("SELECT * FROM view_fleet_utilization ORDER BY branch_name ASC")

    @staticmethod
    def get_branch_revenue():
        """Fetches data from `view_branch_revenue` (Slide 8 - View 2)."""
        return Database.query_all("SELECT * FROM view_branch_revenue ORDER BY gross_rental_revenue DESC")

    @staticmethod
    def get_overdue_rentals():
        """Fetches live overdue rentals from `view_overdue_rentals` (Slide 8 - View 3)."""
        return Database.query_all("SELECT * FROM view_overdue_rentals ORDER BY hours_overdue DESC")

    @staticmethod
    def get_fleet_health():
        """Fetches vehicle health & maintenance logs from `view_fleet_health` (Slide 8 - View 4)."""
        return Database.query_all("SELECT * FROM view_fleet_health ORDER BY total_maintenance_spend DESC, maintenance_count DESC")

    @staticmethod
    def get_executive_summary():
        """Calculates global KPIs for executive dashboard."""
        vehicles = Database.query_all("SELECT status FROM vehicles")
        total_vehicles = len(vehicles)
        rented_vehicles = sum(1 for v in vehicles if v['status'] == 'rented')
        maintenance_vehicles = sum(1 for v in vehicles if v['status'] == 'maintenance')
        available_vehicles = sum(1 for v in vehicles if v['status'] == 'available')
        
        utilization_rate = round((rented_vehicles / total_vehicles * 100), 1) if total_vehicles > 0 else 0.0

        revenue_row = Database.query_one("""
            SELECT 
                COALESCE(SUM(base_rental_fee - discount_amount), 0.0) as total_revenue,
                COALESCE(SUM(tax_amount), 0.0) as total_tax,
                COUNT(id) as total_bookings
            FROM bookings
            WHERE status != 'cancelled'
        """)

        overdue_count = Database.query_one("SELECT COUNT(*) as cnt FROM view_overdue_rentals")['cnt']
        maintenance_spend = Database.query_one("SELECT COALESCE(SUM(cost), 0.0) as total_cost FROM maintenance_records")['total_cost']

        return {
            'total_vehicles': total_vehicles,
            'rented_vehicles': rented_vehicles,
            'available_vehicles': available_vehicles,
            'maintenance_vehicles': maintenance_vehicles,
            'utilization_rate': utilization_rate,
            'total_revenue': round(revenue_row['total_revenue'], 2),
            'total_tax': round(revenue_row['total_tax'], 2),
            'total_bookings': revenue_row['total_bookings'],
            'overdue_count': overdue_count,
            'total_maintenance_spend': round(maintenance_spend, 2)
        }

    @staticmethod
    def get_chart_data():
        """Prepares JSON-ready datasets for Chart.js in admin dashboard."""
        # 1. Branch Revenue
        branch_rev = ReportingService.get_branch_revenue()
        branch_labels = [b['branch_name'] for b in branch_rev]
        branch_totals = [float(b['gross_rental_revenue']) for b in branch_rev]

        # 2. Category Share
        cat_data = Database.query_all("""
            SELECT vc.category_name, COUNT(bk.id) as booking_count
            FROM vehicle_categories vc
            LEFT JOIN vehicles v ON vc.id = v.category_id
            LEFT JOIN bookings bk ON v.id = bk.vehicle_id
            GROUP BY vc.id, vc.category_name
            ORDER BY booking_count DESC
        """)
        cat_labels = [c['category_name'] for c in cat_data]
        cat_counts = [int(c['booking_count']) for c in cat_data]

        # 3. Fleet Status Distribution
        vehicles = Database.query_all("SELECT status FROM vehicles")
        status_counts = {'available': 0, 'rented': 0, 'maintenance': 0, 'reserved': 0, 'inspection': 0}
        for v in vehicles:
            st = v['status']
            if st in status_counts:
                status_counts[st] += 1
            else:
                status_counts[st] = 1

        return {
            'branch_labels': branch_labels,
            'branch_revenues': branch_totals,
            'category_labels': cat_labels,
            'category_counts': cat_counts,
            'fleet_status': status_counts
        }

    @staticmethod
    def export_csv_report(report_type):
        """Generates downloadable CSV content for operational reports (Slide 6)."""
        output = io.StringIO()
        writer = csv.writer(output)

        if report_type == 'fleet_utilization':
            rows = ReportingService.get_fleet_utilization()
            writer.writerow(['Branch ID', 'Branch Name', 'City', 'Total Vehicles', 'Rented', 'Available', 'In Maintenance', 'Reserved', 'Utilization Rate (%)'])
            for r in rows:
                writer.writerow([r['branch_id'], r['branch_name'], r['city'], r['total_vehicles'], r['rented_vehicles'], r['available_vehicles'], r['maintenance_vehicles'], r['reserved_vehicles'], r['utilization_rate_percent']])

        elif report_type == 'branch_revenue':
            rows = ReportingService.get_branch_revenue()
            writer.writerow(['Branch ID', 'Branch Name', 'City', 'Total Bookings', 'Completed Bookings', 'Active Bookings', 'Gross Revenue (INR)', 'Tax Collected (INR)', 'Total Payments (INR)', 'Total Penalties (INR)'])
            for r in rows:
                writer.writerow([r['branch_id'], r['branch_name'], r['city'], r['total_bookings'], r['completed_bookings'], r['ongoing_bookings'], r['gross_rental_revenue'], r['tax_collected'], r['total_payments_collected'], r['total_penalty_fees']])

        elif report_type == 'overdue_rentals':
            rows = ReportingService.get_overdue_rentals()
            writer.writerow(['Booking ID', 'Booking Code', 'Customer Name', 'Phone', 'Email', 'License Plate', 'Vehicle', 'Return Branch', 'Scheduled Return', 'Hours Overdue', 'Estimated Late Penalty (INR)'])
            for r in rows:
                writer.writerow([r['booking_id'], r['booking_code'], r['customer_name'], r['customer_phone'], r['customer_email'], r['license_plate'], r['vehicle_name'], r['return_branch_name'], r['scheduled_return_date'], r['hours_overdue'], r['estimated_late_penalty']])

        elif report_type == 'fleet_health':
            rows = ReportingService.get_fleet_health()
            writer.writerow(['Vehicle ID', 'License Plate', 'Vehicle Model', 'Current Odometer (km)', 'Fuel Level (%)', 'Status', 'Branch', 'Category', 'Maintenance Count', 'Total Spend (INR)', 'Last Service Date'])
            for r in rows:
                writer.writerow([r['vehicle_id'], r['license_plate'], r['vehicle_name'], r['current_mileage'], r['fuel_level'], r['status'], r['branch_name'], r['category_name'], r['maintenance_count'], r['total_maintenance_spend'], r['last_service_date']])

        output.seek(0)
        return output.getvalue()
