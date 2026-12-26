-- ============================================================================
-- VEHICLE RENTAL SYSTEM - SQLite 3 COMPATIBLE SCHEMA
-- Full Triggers, Foreign Keys, Indexes, and Views
-- SRM Institute of Science and Technology - School of Computing
-- Project by: Dibyanshu Dash (RA241003012446) & Ayush Das (RA2411003012378)
-- Supervisor: Dr. B. Sharmila | Department: CTECH
-- ============================================================================

PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------------
-- 1. USERS & ROLES TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'customer' CHECK(role IN ('customer', 'staff', 'admin')),
    email TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    phone TEXT,
    is_active INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_user_role ON users(role);
CREATE INDEX IF NOT EXISTS idx_user_email ON users(email);

-- ----------------------------------------------------------------------------
-- 2. CUSTOMERS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,
    driver_license_number TEXT NOT NULL UNIQUE,
    address TEXT,
    city TEXT DEFAULT 'Chennai',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_customer_license ON customers(driver_license_number);
CREATE INDEX IF NOT EXISTS idx_customer_email ON customers(email);

-- ----------------------------------------------------------------------------
-- 3. BRANCHES TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS branches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    branch_name TEXT NOT NULL,
    city TEXT NOT NULL,
    address TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    operating_hours TEXT DEFAULT '07:00 AM - 10:00 PM',
    is_active INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_branch_city ON branches(city);

-- ----------------------------------------------------------------------------
-- 4. VEHICLE CATEGORIES TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS vehicle_categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE,
    description TEXT,
    daily_rate REAL NOT NULL,
    deposit_amount REAL NOT NULL,
    mileage_limit_per_day INTEGER DEFAULT 250,
    excess_mileage_fee REAL DEFAULT 12.00,
    image_url TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_cat_rate ON vehicle_categories(daily_rate);

-- ----------------------------------------------------------------------------
-- 5. VEHICLES TABLE (FLEET)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    branch_id INTEGER NOT NULL,
    vin TEXT NOT NULL UNIQUE,
    make TEXT NOT NULL,
    model TEXT NOT NULL,
    year INTEGER NOT NULL,
    license_plate TEXT NOT NULL UNIQUE,
    color TEXT DEFAULT 'Silver',
    current_mileage INTEGER NOT NULL DEFAULT 0,
    fuel_level INTEGER NOT NULL DEFAULT 100,
    transmission TEXT DEFAULT 'Automatic' CHECK(transmission IN ('Automatic', 'Manual')),
    fuel_type TEXT DEFAULT 'Petrol' CHECK(fuel_type IN ('Petrol', 'Diesel', 'Electric', 'Hybrid')),
    seating_capacity INTEGER DEFAULT 5,
    status TEXT NOT NULL DEFAULT 'available' CHECK(status IN ('available', 'reserved', 'rented', 'maintenance', 'inspection')),
    image_url TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES vehicle_categories(id) ON UPDATE CASCADE,
    FOREIGN KEY (branch_id) REFERENCES branches(id) ON UPDATE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_vehicles_status_branch_cat ON vehicles(status, branch_id, category_id);
CREATE INDEX IF NOT EXISTS idx_vehicle_plate ON vehicles(license_plate);

-- ----------------------------------------------------------------------------
-- 6. BOOKINGS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_code TEXT NOT NULL UNIQUE,
    customer_id INTEGER NOT NULL,
    vehicle_id INTEGER NOT NULL,
    pickup_branch_id INTEGER NOT NULL,
    return_branch_id INTEGER NOT NULL,
    pickup_date DATETIME NOT NULL,
    return_date DATETIME NOT NULL,
    status TEXT NOT NULL DEFAULT 'confirmed' CHECK(status IN ('pending', 'confirmed', 'active', 'completed', 'cancelled')),
    daily_rate REAL NOT NULL,
    rental_duration_days INTEGER NOT NULL,
    base_rental_fee REAL NOT NULL,
    discount_percent REAL DEFAULT 0.00,
    discount_amount REAL DEFAULT 0.00,
    tax_amount REAL DEFAULT 0.00,
    deposit_amount REAL NOT NULL,
    total_estimated_amount REAL NOT NULL,
    start_mileage INTEGER NULL,
    start_fuel_level INTEGER NULL,
    handover_notes TEXT,
    handover_at DATETIME NULL,
    handed_over_by INTEGER NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    CHECK (pickup_date < return_date),
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON UPDATE CASCADE,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON UPDATE CASCADE,
    FOREIGN KEY (pickup_branch_id) REFERENCES branches(id),
    FOREIGN KEY (return_branch_id) REFERENCES branches(id),
    FOREIGN KEY (handed_over_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_bookings_dates_status ON bookings(vehicle_id, pickup_date, return_date, status);
CREATE INDEX IF NOT EXISTS idx_bookings_customer ON bookings(customer_id);
CREATE INDEX IF NOT EXISTS idx_bookings_status ON bookings(status);

-- ----------------------------------------------------------------------------
-- 7. PAYMENTS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL,
    payment_type TEXT NOT NULL CHECK(payment_type IN ('initial_deposit', 'rental_fee', 'final_settlement', 'late_fee', 'damage_fee', 'fuel_surcharge', 'deposit_refund')),
    amount REAL NOT NULL,
    payment_method TEXT NOT NULL DEFAULT 'upi' CHECK(payment_method IN ('credit_card', 'debit_card', 'upi', 'cash', 'net_banking')),
    transaction_reference TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL DEFAULT 'paid' CHECK(status IN ('paid', 'refunded', 'failed')),
    paid_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_payment_booking ON payments(booking_id);
CREATE INDEX IF NOT EXISTS idx_payment_type ON payments(payment_type);

-- ----------------------------------------------------------------------------
-- 8. RETURN RECORDS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS return_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL UNIQUE,
    actual_return_date DATETIME NOT NULL,
    return_mileage INTEGER NOT NULL,
    return_fuel_level INTEGER NOT NULL,
    vehicle_condition TEXT NOT NULL DEFAULT 'good' CHECK(vehicle_condition IN ('excellent', 'good', 'fair', 'damaged')),
    damage_notes TEXT,
    excess_mileage_km INTEGER DEFAULT 0,
    excess_mileage_fee REAL DEFAULT 0.00,
    fuel_difference_percent INTEGER DEFAULT 0,
    fuel_charge REAL DEFAULT 0.00,
    late_hours INTEGER DEFAULT 0,
    late_fee REAL DEFAULT 0.00,
    damage_fee REAL DEFAULT 0.00,
    deposit_refunded REAL DEFAULT 0.00,
    additional_amount_due REAL DEFAULT 0.00,
    final_settlement_amount REAL NOT NULL,
    processed_by INTEGER NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE,
    FOREIGN KEY (processed_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_returns_booking ON return_records(booking_id);

-- ----------------------------------------------------------------------------
-- 9. MAINTENANCE RECORDS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS maintenance_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id INTEGER NOT NULL,
    maintenance_type TEXT NOT NULL,
    description TEXT,
    cost REAL DEFAULT 0.00,
    start_date DATE NOT NULL,
    end_date DATE NULL,
    status TEXT NOT NULL DEFAULT 'ongoing' CHECK(status IN ('scheduled', 'ongoing', 'completed')),
    service_provider TEXT,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON UPDATE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_maintenance_vehicle_status ON maintenance_records(vehicle_id, status);

-- ----------------------------------------------------------------------------
-- 10. AUDIT LOGS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_name TEXT NOT NULL,
    record_id INTEGER NOT NULL,
    action TEXT NOT NULL,
    changed_by TEXT DEFAULT 'system',
    old_values TEXT,
    new_values TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_audit_table ON audit_logs(table_name, record_id);

-- ============================================================================
-- ADVANCED SQL COMPONENT 1: SQLITE TRIGGERS FOR FLEET STATE CONTROL
-- ============================================================================

-- Trigger 1: Opening maintenance automatically changes vehicle status to 'maintenance'
CREATE TRIGGER IF NOT EXISTS trg_maintenance_after_insert
AFTER INSERT ON maintenance_records
FOR EACH ROW
WHEN NEW.status = 'ongoing'
BEGIN
    UPDATE vehicles
    SET status = 'maintenance'
    WHERE id = NEW.vehicle_id;
END;

-- Trigger 2: Completing maintenance restores vehicle status to 'available'
CREATE TRIGGER IF NOT EXISTS trg_maintenance_after_update
AFTER UPDATE OF status ON maintenance_records
FOR EACH ROW
WHEN NEW.status = 'completed' AND OLD.status != 'completed'
BEGIN
    UPDATE vehicles
    SET status = 'available'
    WHERE id = NEW.vehicle_id;
END;

-- Trigger 3: Booking handover changes vehicle status to 'rented'
CREATE TRIGGER IF NOT EXISTS trg_booking_handover_after_update
AFTER UPDATE OF status ON bookings
FOR EACH ROW
WHEN NEW.status = 'active' AND OLD.status != 'active'
BEGIN
    UPDATE vehicles
    SET status = 'rented'
    WHERE id = NEW.vehicle_id;
END;

-- Trigger 4: Booking return/completion restores vehicle status to 'available'
CREATE TRIGGER IF NOT EXISTS trg_booking_completion_after_update
AFTER UPDATE OF status ON bookings
FOR EACH ROW
WHEN (NEW.status = 'completed' OR NEW.status = 'cancelled') AND OLD.status = 'active'
BEGIN
    UPDATE vehicles
    SET status = 'available'
    WHERE id = NEW.vehicle_id;
END;

-- ============================================================================
-- ADVANCED SQL COMPONENT 2: SQLITE REPORTING VIEWS
-- ============================================================================

-- View 1: Fleet Utilization View
CREATE VIEW IF NOT EXISTS view_fleet_utilization AS
SELECT 
    b.id AS branch_id,
    b.branch_name,
    b.city,
    COUNT(v.id) AS total_vehicles,
    SUM(CASE WHEN v.status = 'rented' THEN 1 ELSE 0 END) AS rented_vehicles,
    SUM(CASE WHEN v.status = 'available' THEN 1 ELSE 0 END) AS available_vehicles,
    SUM(CASE WHEN v.status = 'maintenance' THEN 1 ELSE 0 END) AS maintenance_vehicles,
    SUM(CASE WHEN v.status = 'reserved' THEN 1 ELSE 0 END) AS reserved_vehicles,
    ROUND(
        CASE 
            WHEN COUNT(v.id) = 0 THEN 0.0
            ELSE (CAST(SUM(CASE WHEN v.status = 'rented' THEN 1 ELSE 0 END) AS REAL) * 100.0) / COUNT(v.id)
        END, 2
    ) AS utilization_rate_percent
FROM branches b
LEFT JOIN vehicles v ON b.id = v.branch_id
GROUP BY b.id, b.branch_name, b.city;

-- View 2: Branch Financial Revenue Performance View
CREATE VIEW IF NOT EXISTS view_branch_revenue AS
SELECT 
    b.id AS branch_id,
    b.branch_name,
    b.city,
    COUNT(bk.id) AS total_bookings,
    SUM(CASE WHEN bk.status = 'completed' THEN 1 ELSE 0 END) AS completed_bookings,
    SUM(CASE WHEN bk.status = 'active' THEN 1 ELSE 0 END) AS ongoing_bookings,
    COALESCE(SUM(bk.base_rental_fee - bk.discount_amount), 0.00) AS gross_rental_revenue,
    COALESCE(SUM(bk.tax_amount), 0.00) AS tax_collected,
    COALESCE(SUM(p.amount), 0.00) AS total_payments_collected,
    COALESCE(SUM(ret.damage_fee + ret.late_fee + ret.fuel_charge + ret.excess_mileage_fee), 0.00) AS total_penalty_fees
FROM branches b
LEFT JOIN bookings bk ON b.id = bk.pickup_branch_id
LEFT JOIN payments p ON bk.id = p.booking_id AND p.status = 'paid'
LEFT JOIN return_records ret ON bk.id = ret.booking_id
GROUP BY b.id, b.branch_name, b.city;

-- View 3: Overdue Rentals View
CREATE VIEW IF NOT EXISTS view_overdue_rentals AS
SELECT 
    bk.id AS booking_id,
    bk.booking_code,
    c.full_name AS customer_name,
    c.phone AS customer_phone,
    c.email AS customer_email,
    v.license_plate,
    (v.make || ' ' || v.model || ' (' || v.year || ')') AS vehicle_name,
    b.branch_name AS return_branch_name,
    bk.return_date AS scheduled_return_date,
    CURRENT_TIMESTAMP AS current_check_time,
    CAST((strftime('%s', 'now') - strftime('%s', bk.return_date)) / 3600 AS INTEGER) AS hours_overdue,
    ROUND(CAST((strftime('%s', 'now') - strftime('%s', bk.return_date)) / 3600 AS REAL) * 150.0, 2) AS estimated_late_penalty
FROM bookings bk
JOIN customers c ON bk.customer_id = c.id
JOIN vehicles v ON bk.vehicle_id = v.id
JOIN branches b ON bk.return_branch_id = b.id
WHERE bk.status = 'active' 
  AND bk.return_date < datetime('now');

-- View 4: Fleet Health & Maintenance Analytics View
CREATE VIEW IF NOT EXISTS view_fleet_health AS
SELECT 
    v.id AS vehicle_id,
    v.license_plate,
    (v.make || ' ' || v.model) AS vehicle_name,
    v.current_mileage,
    v.fuel_level,
    v.status,
    b.branch_name,
    vc.category_name,
    COUNT(m.id) AS maintenance_count,
    COALESCE(SUM(m.cost), 0.00) AS total_maintenance_spend,
    MAX(m.end_date) AS last_service_date
FROM vehicles v
JOIN vehicle_categories vc ON v.category_id = vc.id
JOIN branches b ON v.branch_id = b.id
LEFT JOIN maintenance_records m ON v.id = m.vehicle_id
GROUP BY v.id, v.license_plate, v.make, v.model, v.current_mileage, v.fuel_level, v.status, b.branch_name, vc.category_name;
