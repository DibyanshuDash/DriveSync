import os
from flask import Flask, session
from config import Config
from app.database import Database

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize database tables and seed records if needed
    with app.app_context():
        Database.init_database()

    # Register blueprints
    from app.routes.customer_routes import customer_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.staff_routes import staff_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.api_routes import api_bp
    from app.routes.payment_routes import payment_bp

    app.register_blueprint(customer_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(staff_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(payment_bp)

    # Custom Jinja filters
    @app.template_filter('to_str')
    def to_str_filter(value):
        """Convert any value to string for safe slicing in templates."""
        if value is None:
            return ''
        return str(value)

    # Context processors to supply metadata and user info to all Jinja templates
    @app.context_processor
    def inject_global_metadata():
        return {
            'app_title': 'DriveSync | Premium Car Rentals & Self-Drive Fleet',
            'company_name': 'DriveSync Mobility Inc.',
            'support_phone': '+91 800-425-3344',
            'support_email': 'support@drivesync-rentals.com',
            'current_user': {
                'id': session.get('user_id'),
                'username': session.get('username'),
                'full_name': session.get('full_name'),
                'role': session.get('role', 'guest'),
                'email': session.get('email')
            }
        }

    return app
