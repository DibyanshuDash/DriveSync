import unittest
import json
import os
import sys

# Add root directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.database import Database

class TestHttpEndpointsSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Database.init_database(force_reseed=True)
        cls.app = create_app()
        cls.client = cls.app.test_client()

    def test_01_home_page_endpoint(self):
        """Test public Home Landing page renders with HTTP 200 OK."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'DriveSync', response.data)
        self.assertIn(b'Reserve', response.data)

    def test_02_fleet_catalog_endpoint(self):
        """Test Fleet Catalog page renders with vehicle listings."""
        response = self.client.get('/fleet')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Fleet', response.data)

    def test_03_vehicle_detail_endpoint(self):
        """Test individual vehicle specs page."""
        response = self.client.get('/vehicle/1')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Specifications', response.data)

    def test_04_api_quote_pricing(self):
        """Test live REST API pricing quote calculation."""
        payload = {
            'category_id': 1,
            'pickup_date': '2026-11-01T10:00:00',
            'return_date': '2026-11-04T10:00:00',
            'discount_percent': 10
        }
        response = self.client.post('/api/quote', json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['status'], 'success')
        self.assertEqual(data['quote']['rental_duration_days'], 3)
        self.assertGreater(data['quote']['total_estimated_amount'], 0)

    def test_05_api_chart_data(self):
        """Test Chart.js data feed for Executive BI Dashboard."""
        response = self.client.get('/api/chart-data')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['status'], 'success')
        self.assertIn('branch_labels', data['data'])
        self.assertIn('fleet_status', data['data'])

    def test_06_csv_export_fleet_utilization(self):
        """Test operational report export to CSV (Slide 6)."""
        response = self.client.get('/api/export-report/fleet_utilization')
        self.assertEqual(response.status_code, 200)
        self.assertTrue('text/csv' in response.headers.get('Content-Type', ''))
        lines = response.data.decode('utf-8').splitlines()
        self.assertIn('Branch ID,Branch Name,City', lines[0])

    def test_07_admin_sql_lab_access_and_queries(self):
        """Test 1-click persona switch and access to the Advanced SQL Lab."""
        # 1. Switch persona to Admin
        switch_res = self.client.get('/switch-persona/admin', follow_redirects=True)
        self.assertEqual(switch_res.status_code, 200)
        
        # 2. Access SQL Lab
        lab_res = self.client.get('/admin/sql-lab')
        self.assertEqual(lab_res.status_code, 200)
        self.assertIn(b'Advanced SQL', lab_res.data)

        # 3. Test View Query in SQL Lab (view_fleet_utilization)
        view_res = self.client.post('/admin/sql-lab', data={
            'action': 'run_view_query',
            'tab': '4',
            'view_name': 'view_fleet_utilization'
        })
        self.assertEqual(view_res.status_code, 200)
        self.assertIn(b'Query Execution Output', view_res.data)

        # 4. Test Stored Procedure Pricing Simulation in SQL Lab
        proc_res = self.client.post('/admin/sql-lab', data={
            'action': 'run_procedure_calc',
            'tab': '5',
            'proc_cat_id': '2',
            'proc_days': '3',
            'proc_discount': '10'
        })
        self.assertEqual(proc_res.status_code, 200)
        self.assertIn(b'sp_calculate_invoice', proc_res.data)

if __name__ == '__main__':
    unittest.main()
