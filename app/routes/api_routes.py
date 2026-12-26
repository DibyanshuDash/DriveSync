from flask import Blueprint, request, jsonify, Response
from app.services.pricing_service import PricingService
from app.services.booking_service import BookingService
from app.services.reporting_service import ReportingService

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/quote', methods=['GET', 'POST'])
def get_quote():
    """Calculates live quote for frontend booking form and wizard."""
    try:
        data = request.get_json(silent=True) or request.values
        cat_id = int(data.get('category_id'))
        pickup_dt = data.get('pickup_date')
        return_dt = data.get('return_date')
        discount = float(data.get('discount_percent', 0.0) or 0.0)

        quote = PricingService.calculate_booking_quote(
            category_id=cat_id,
            pickup_dt=pickup_dt,
            return_dt=return_dt,
            discount_percent=discount
        )
        return jsonify({'status': 'success', 'quote': quote})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@api_bp.route('/check-availability', methods=['GET'])
def check_availability():
    """Checks vehicle availability against date-overlap constraints."""
    try:
        vehicle_id = int(request.args.get('vehicle_id'))
        pickup_dt = request.args.get('pickup_date')
        return_dt = request.args.get('return_date')

        is_avail, reason = BookingService.check_vehicle_availability(vehicle_id, pickup_dt, return_dt)
        return jsonify({'status': 'success', 'available': is_avail, 'reason': reason})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@api_bp.route('/chart-data', methods=['GET'])
def get_chart_data():
    """Returns Chart.js datasets for interactive dashboards."""
    try:
        data = ReportingService.get_chart_data()
        return jsonify({'status': 'success', 'data': data})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/export-report/<report_type>', methods=['GET'])
def export_report(report_type):
    """Generates and serves downloadable CSV operational reports."""
    try:
        csv_data = ReportingService.export_csv_report(report_type)
        filename = f"{report_type}_report.csv"
        return Response(
            csv_data,
            mimetype="text/csv",
            headers={"Content-disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400
