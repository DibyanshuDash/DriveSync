import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'srm-vehicle-rental-system-dev-key-2026-c-tech')
    
    # Database mode: 'sqlite' or 'mysql'
    # Configured to use MySQL 9.6 running locally on port 3306
    DB_ENGINE = os.environ.get('DB_ENGINE', 'sqlite')
    
    # SQLite configuration (fallback)
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLITE_DB_PATH = os.environ.get('SQLITE_DB_PATH', os.path.join(BASE_DIR, 'rental.db'))
    
    # MySQL configuration (matches local MySQL server in MySQL Workbench)
    MYSQL_HOST = os.environ.get('MYSQL_HOST', '127.0.0.1')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'vehicle_rental_db')
    
    # Business Rules Constants (from presentation specifications)
    GST_TAX_RATE = 0.18 # 18% GST
    LATE_FEE_HOURLY_RATE = 150.00 # ₹150 per hour overdue
    FUEL_DEFICIT_RATE_PER_10_PERCENT = 300.00 # ₹300 per 10% deficit
    DEFAULT_DAILY_MILEAGE_ALLOWANCE = 250 # 250 km/day
    
    # Commercial Branding & Corporate Metadata
    COMPANY_NAME = "DriveSync Mobility Solutions Inc."
    SUPPORT_PHONE = "+91 800-425-3344"
    SUPPORT_EMAIL = "support@drivesync-rentals.com"
    GSTIN = "33AAACD1234F1Z5"
