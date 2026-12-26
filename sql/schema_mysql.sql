-- ============================================================================
-- VEHICLE RENTAL SYSTEM - ADVANCED SQL DATABASE SCHEMA (MySQL 8.0+)
-- SRM Institute of Science and Technology - School of Computing
-- Project by: Dibyanshu Dash (RA241003012446) & Ayush Das (RA2411003012378)
-- Supervisor: Dr. B. Sharmila | Department: CTECH
-- ============================================================================

DROP DATABASE IF EXISTS vehicle_rental_db;
CREATE DATABASE vehicle_rental_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE vehicle_rental_db;

-- ----------------------------------------------------------------------------
-- 1. USERS & ROLES TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('customer', 'staff', 'admin') NOT NULL DEFAULT 'customer',
    email VARCHAR(100) NOT NULL UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_role (role),
    INDEX idx_user_email (email)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 2. CUSTOMERS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE customers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    driver_license_number VARCHAR(50) NOT NULL UNIQUE,
    address VARCHAR(255),
    city VARCHAR(50) DEFAULT 'Chennai',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_customer_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_customer_license (driver_license_number),
    INDEX idx_customer_email (email)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 3. BRANCHES TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE branches (
    id INT AUTO_INCREMENT PRIMARY KEY,
    branch_name VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL,
    address VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(100),
    operating_hours VARCHAR(100) DEFAULT '07:00 AM - 10:00 PM',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_branch_city (city)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 4. VEHICLE CATEGORIES TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE vehicle_categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,
    daily_rate DECIMAL(10, 2) NOT NULL,
    deposit_amount DECIMAL(10, 2) NOT NULL,
    mileage_limit_per_day INT DEFAULT 250,
    excess_mileage_fee DECIMAL(10, 2) DEFAULT 12.00,
    image_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_cat_rate (daily_rate)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 5. VEHICLES TABLE (FLEET)
-- ----------------------------------------------------------------------------
CREATE TABLE vehicles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT NOT NULL,
    branch_id INT NOT NULL,
    vin VARCHAR(50) NOT NULL UNIQUE,
    make VARCHAR(50) NOT NULL,
    model VARCHAR(50) NOT NULL,
    year INT NOT NULL,
    license_plate VARCHAR(20) NOT NULL UNIQUE,
    color VARCHAR(30) DEFAULT 'Silver',
    current_mileage INT NOT NULL DEFAULT 0,
    fuel_level INT NOT NULL DEFAULT 100, -- percentage 0-100
    transmission ENUM('Automatic', 'Manual') DEFAULT 'Automatic',
    fuel_type ENUM('Petrol', 'Diesel', 'Electric', 'Hybrid') DEFAULT 'Petrol',
    seating_capacity INT DEFAULT 5,
    status ENUM('available', 'reserved', 'rented', 'maintenance', 'inspection') NOT NULL DEFAULT 'available',
    image_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_vehicle_category FOREIGN KEY (category_id) REFERENCES vehicle_categories(id) ON UPDATE CASCADE,
    CONSTRAINT fk_vehicle_branch FOREIGN KEY (branch_id) REFERENCES branches(id) ON UPDATE CASCADE,
    INDEX idx_vehicles_status_branch_cat (status, branch_id, category_id),
    INDEX idx_vehicle_plate (license_plate)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 6. BOOKINGS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    booking_code VARCHAR(20) NOT NULL UNIQUE,
    customer_id INT NOT NULL,
    vehicle_id INT NOT NULL,
    pickup_branch_id INT NOT NULL,
    return_branch_id INT NOT NULL,
    pickup_date DATETIME NOT NULL,
    return_date DATETIME NOT NULL,
    status ENUM('pending', 'confirmed', 'active', 'completed', 'cancelled') NOT NULL DEFAULT 'confirmed',
    daily_rate DECIMAL(10, 2) NOT NULL,
    rental_duration_days INT NOT NULL,
    base_rental_fee DECIMAL(10, 2) NOT NULL,
    discount_percent DECIMAL(5, 2) DEFAULT 0.00,
    discount_amount DECIMAL(10, 2) DEFAULT 0.00,
    tax_amount DECIMAL(10, 2) DEFAULT 0.00, -- 18% GST standard
    deposit_amount DECIMAL(10, 2) NOT NULL,
    total_estimated_amount DECIMAL(10, 2) NOT NULL,
    start_mileage INT NULL,
    start_fuel_level INT NULL,
    handover_notes TEXT,
    handover_at DATETIME NULL,
    handed_over_by INT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_booking_customer FOREIGN KEY (customer_id) REFERENCES customers(id) ON UPDATE CASCADE,
    CONSTRAINT fk_booking_vehicle FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON UPDATE CASCADE,
    CONSTRAINT fk_booking_pickup_branch FOREIGN KEY (pickup_branch_id) REFERENCES branches(id),
    CONSTRAINT fk_booking_return_branch FOREIGN KEY (return_branch_id) REFERENCES branches(id),
    CONSTRAINT fk_booking_handed_by FOREIGN KEY (handed_over_by) REFERENCES users(id) ON DELETE SET NULL,
    CONSTRAINT chk_booking_dates CHECK (pickup_date < return_date),
    INDEX idx_bookings_dates_status (vehicle_id, pickup_date, return_date, status),
    INDEX idx_bookings_customer (customer_id),
    INDEX idx_bookings_status (status)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 7. PAYMENTS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE payments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    payment_type ENUM('initial_deposit', 'rental_fee', 'final_settlement', 'late_fee', 'damage_fee', 'fuel_surcharge', 'deposit_refund') NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    payment_method ENUM('credit_card', 'debit_card', 'upi', 'cash', 'net_banking') NOT NULL DEFAULT 'upi',
    transaction_reference VARCHAR(60) NOT NULL UNIQUE,
    status ENUM('paid', 'refunded', 'failed') NOT NULL DEFAULT 'paid',
    paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_payment_booking FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE,
    INDEX idx_payment_booking (booking_id),
    INDEX idx_payment_type (payment_type)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 8. RETURN RECORDS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE return_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL UNIQUE,
    actual_return_date DATETIME NOT NULL,
    return_mileage INT NOT NULL,
    return_fuel_level INT NOT NULL,
    vehicle_condition ENUM('excellent', 'good', 'fair', 'damaged') NOT NULL DEFAULT 'good',
    damage_notes TEXT,
    excess_mileage_km INT DEFAULT 0,
    excess_mileage_fee DECIMAL(10, 2) DEFAULT 0.00,
    fuel_difference_percent INT DEFAULT 0,
    fuel_charge DECIMAL(10, 2) DEFAULT 0.00,
    late_hours INT DEFAULT 0,
    late_fee DECIMAL(10, 2) DEFAULT 0.00,
    damage_fee DECIMAL(10, 2) DEFAULT 0.00,
    deposit_refunded DECIMAL(10, 2) DEFAULT 0.00,
    additional_amount_due DECIMAL(10, 2) DEFAULT 0.00,
    final_settlement_amount DECIMAL(10, 2) NOT NULL,
    processed_by INT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_return_booking FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE,
    CONSTRAINT fk_return_user FOREIGN KEY (processed_by) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_returns_booking (booking_id)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 9. MAINTENANCE RECORDS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE maintenance_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id INT NOT NULL,
    maintenance_type VARCHAR(50) NOT NULL,
    description TEXT,
    cost DECIMAL(10, 2) DEFAULT 0.00,
    start_date DATE NOT NULL,
    end_date DATE NULL,
    status ENUM('scheduled', 'ongoing', 'completed') NOT NULL DEFAULT 'ongoing',
    service_provider VARCHAR(100),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_maintenance_vehicle FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON UPDATE CASCADE,
    INDEX idx_maintenance_vehicle_status (vehicle_id, status)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 10. AUDIT LOGS TABLE
-- ----------------------------------------------------------------------------
CREATE TABLE audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    table_name VARCHAR(50) NOT NULL,
    record_id INT NOT NULL,
    action VARCHAR(20) NOT NULL,
    changed_by VARCHAR(100) DEFAULT 'system',
    old_values JSON,
    new_values JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_audit_table (table_name, record_id)
) ENGINE=InnoDB;

-- ============================================================================
-- ADVANCED SQL COMPONENT 1: TRIGGERS FOR FLEET STATE CONTROL (Slide 8)
-- ============================================================================

DELIMITER $$

-- Trigger 1: Opening maintenance automatically changes vehicle status to 'maintenance'
CREATE TRIGGER trg_maintenance_after_insert
AFTER INSERT ON maintenance_records
FOR EACH ROW
BEGIN
    IF NEW.status = 'ongoing' THEN
        UPDATE vehicles
        SET status = 'maintenance'
        WHERE id = NEW.vehicle_id;
    END IF;
END$$

-- Trigger 2: Completing maintenance restores vehicle status to 'available'
CREATE TRIGGER trg_maintenance_after_update
AFTER UPDATE ON maintenance_records
FOR EACH ROW
BEGIN
    IF NEW.status = 'completed' AND OLD.status != 'completed' THEN
        UPDATE vehicles
        SET status = 'available'
        WHERE id = NEW.vehicle_id;
    END IF;
END$$

-- Trigger 3: Booking status transition audit and vehicle state synchronization
CREATE TRIGGER trg_booking_status_after_update
AFTER UPDATE ON bookings
FOR EACH ROW
BEGIN
    -- When booking is handed over (active), mark vehicle as rented
    IF NEW.status = 'active' AND OLD.status != 'active' THEN
        UPDATE vehicles
        SET status = 'rented'
        WHERE id = NEW.vehicle_id;
    -- When booking is returned or cancelled, restore vehicle to available
    ELSEIF (NEW.status = 'completed' OR NEW.status = 'cancelled') AND OLD.status = 'active' THEN
        UPDATE vehicles
        SET status = 'available'
        WHERE id = NEW.vehicle_id;
    END IF;
END$$

DELIMITER ;

-- ============================================================================
-- ADVANCED SQL COMPONENT 2: STORED PROCEDURE FOR INVOICE GENERATION (Slide 8)
-- ============================================================================

DELIMITER $$

CREATE PROCEDURE sp_calculate_invoice(
    IN p_category_id INT,
    IN p_pickup_date DATETIME,
    IN p_return_date DATETIME,
    IN p_discount_percent DECIMAL(5, 2),
    OUT out_duration_days INT,
    OUT out_daily_rate DECIMAL(10, 2),
    OUT out_base_fee DECIMAL(10, 2),
    OUT out_discount_amount DECIMAL(10, 2),
    OUT out_tax_amount DECIMAL(10, 2),
    OUT out_deposit_amount DECIMAL(10, 2),
    OUT out_total_amount DECIMAL(10, 2)
)
BEGIN
    DECLARE v_daily_rate DECIMAL(10, 2);
    DECLARE v_deposit DECIMAL(10, 2);
    DECLARE v_hours INT;
    DECLARE v_days INT;
    DECLARE v_subtotal DECIMAL(10, 2);
    DECLARE v_discount DECIMAL(10, 2);
    DECLARE v_tax DECIMAL(10, 2);

    -- Fetch category rates
    SELECT daily_rate, deposit_amount
    INTO v_daily_rate, v_deposit
    FROM vehicle_categories
    WHERE id = p_category_id;

    -- Calculate duration: minimum 1 day, ceil by 24h
    SET v_hours = TIMESTAMPDIFF(HOUR, p_pickup_date, p_return_date);
    IF v_hours <= 0 THEN
        SET v_days = 1;
    ELSE
        SET v_days = CEIL(v_hours / 24.0);
    END IF;

    SET v_subtotal = v_days * v_daily_rate;
    SET v_discount = ROUND(v_subtotal * (p_discount_percent / 100.0), 2);
    -- 18% GST on rental charge
    SET v_tax = ROUND((v_subtotal - v_discount) * 0.18, 2);

    SET out_duration_days = v_days;
    SET out_daily_rate = v_daily_rate;
    SET out_base_fee = v_subtotal;
    SET out_discount_amount = v_discount;
    SET out_tax_amount = v_tax;
    SET out_deposit_amount = v_deposit;
    SET out_total_amount = (v_subtotal - v_discount) + v_tax + v_deposit;
END$$

DELIMITER ;

-- ============================================================================
-- ADVANCED SQL COMPONENT 3: REPORTING VIEWS (Slide 8)
-- ============================================================================

-- View 1: Fleet Utilization View by Branch
CREATE OR REPLACE VIEW view_fleet_utilization AS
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
            ELSE (SUM(CASE WHEN v.status = 'rented' THEN 1 ELSE 0 END) * 100.0) / COUNT(v.id)
        END, 2
    ) AS utilization_rate_percent
FROM branches b
LEFT JOIN vehicles v ON b.id = v.branch_id
GROUP BY b.id, b.branch_name, b.city;

-- View 2: Branch Financial Revenue Performance View
CREATE OR REPLACE VIEW view_branch_revenue AS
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

-- View 3: Overdue Rentals View (Crucial for Staff and Operations)
CREATE OR REPLACE VIEW view_overdue_rentals AS
SELECT 
    bk.id AS booking_id,
    bk.booking_code,
    c.full_name AS customer_name,
    c.phone AS customer_phone,
    c.email AS customer_email,
    v.license_plate,
    CONCAT(v.make, ' ', v.model, ' (', v.year, ')') AS vehicle_name,
    b.branch_name AS return_branch_name,
    bk.return_date AS scheduled_return_date,
    NOW() AS current_check_time,
    TIMESTAMPDIFF(HOUR, bk.return_date, NOW()) AS hours_overdue,
    ROUND(TIMESTAMPDIFF(HOUR, bk.return_date, NOW()) * 150.0, 2) AS estimated_late_penalty
FROM bookings bk
JOIN customers c ON bk.customer_id = c.id
JOIN vehicles v ON bk.vehicle_id = v.id
JOIN branches b ON bk.return_branch_id = b.id
WHERE bk.status = 'active' 
  AND bk.return_date < NOW();

-- View 4: Fleet Health & Maintenance Analytics View
CREATE OR REPLACE VIEW view_fleet_health AS
SELECT 
    v.id AS vehicle_id,
    v.license_plate,
    CONCAT(v.make, ' ', v.model) AS vehicle_name,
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
