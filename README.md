# DriveSync — Full-Stack Vehicle Rental & Fleet Management Platform

DriveSync is a full-stack car rental and fleet operations platform built with Python, Flask, and a dual-engine relational database layer (SQLite and MySQL). It supports end-to-end vehicle discovery, conflict-free interval reservations, dynamic GST billing, mock UPI/card payment checkout, staff dispatch & return inspections, and an administrative BI dashboard.

## Architecture & Key Features

- **Conflict-Free Reservation Engine**: Enforces interval-overlap checks (`pickup_date < requested_return AND return_date > requested_pickup`) inside atomic database transactions to prevent double bookings.
- **Dual-Engine Database Layer**: Runs out of the box on SQLite (`rental.db`) with foreign keys, triggers, and views enabled, and supports MySQL 8.0+ / 9.0+ via `PyMySQL` (`sql/schema_mysql.sql`, `sql/mysql_workbench_setup.sql`).
- **Dynamic Pricing & Invoicing**: Computes rental duration, category tariffs, promotional discounts, 18% GST, refundable security deposits, and post-return settlement penalties (excess mileage, fuel deficit, late return, and damage fees).
- **Automated Fleet State Control**: Database triggers (`trg_maintenance_after_insert`, `trg_maintenance_after_update`) synchronize vehicle availability automatically when maintenance tickets are opened or closed.
- **Role-Based Portals**:
  - **Customer**: Fleet catalog filtering, vehicle specifications, booking wizard, mock payment gateway, digital tax invoices, and trip history.
  - **Staff**: Operations hub with pickup queue, handover odometer/fuel logging, return inspection & penalty settlement, and overdue rental alerts.
  - **Admin**: Executive BI dashboard (Chart.js), fleet CRUD management, maintenance ticketing, interactive SQL console, and audit logs.
- **Reporting & Exports**: SQL reporting views (`view_fleet_utilization`, `view_branch_revenue`, `view_overdue_rentals`, `view_fleet_health`) with CSV report export endpoints.

## Tech Stack

- **Backend**: Python 3.13, Flask 3.0, Werkzeug (Scrypt/PBKDF2 password hashing), PyMySQL
- **Database**: SQLite 3 / MySQL 8.0+
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (ES6+), Jinja2, Chart.js
- **Testing**: Python `unittest` (unit, constraint, integration, and HTTP endpoint tests)

## Project Structure

```text
.
├── app/
│   ├── __init__.py          # Flask application factory and blueprint registration
│   ├── database.py          # Dual-engine connection and transaction manager
│   ├── routes/              # Customer, Auth, Payment, Staff, Admin, and REST API blueprints
│   ├── services/            # Booking, Pricing, Fleet, Auth, and Reporting business logic
│   ├── static/              # Stylesheets, client-side scripts, and fleet imagery
│   └── templates/           # Jinja2 views for customer, staff, admin, and checkout flows
├── sql/
│   ├── schema_mysql.sql     # MySQL DDL (tables, triggers, stored procedure, views, indexes)
│   ├── schema_sqlite.sql    # SQLite DDL (tables, triggers, views, indexes)
│   ├── seed_data.sql        # Initial branches, categories, fleet, and sample bookings
│   └── mysql_workbench_setup.sql
├── scripts/
│   ├── download_real_cars.py
│   └── generate_graphics.py
├── tests/
│   ├── test_rental_system.py
│   └── test_http_endpoints.py
├── config.py
├── requirements.txt
├── run.py
└── .env.example
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment (Optional)

By default, the application uses SQLite and initializes `rental.db` automatically on first launch. To use MySQL instead, copy `.env.example` to `.env` and configure your MySQL credentials:

```env
DB_ENGINE=mysql
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DB=vehicle_rental_db
```

If using MySQL, import `sql/mysql_workbench_setup.sql` in MySQL Workbench or via the MySQL CLI before starting the server.

### 3. Run the Application

```bash
python run.py
```

The server starts at `http://127.0.0.1:5000`.

### 4. Run Automated Tests

```bash
python -m unittest discover -s tests -v
```

## Demo Accounts

| Role | Username | Password |
| :--- | :--- | :--- |
| Admin | `admin` | `admin123` |
| Staff | `staff1` | `staff123` |
| Customer | `dibyanshu` | `customer123` |
