-- ============================================================================
-- VEHICLE RENTAL SYSTEM - SEED DATA SCRIPT
-- SRM Institute of Science and Technology - School of Computing
-- Project by: Dibyanshu Dash (RA241003012446) & Ayush Das (RA2411003012378)
-- Supervisor: Dr. B. Sharmila | Department: CTECH
-- ============================================================================

-- Clean previous data if present
DELETE FROM audit_logs;
DELETE FROM return_records;
DELETE FROM payments;
DELETE FROM bookings;
DELETE FROM maintenance_records;
DELETE FROM vehicles;
DELETE FROM vehicle_categories;
DELETE FROM branches;
DELETE FROM customers;
DELETE FROM users;

-- ----------------------------------------------------------------------------
-- 1. USERS (Roles: admin, staff, customer)
-- Passwords:
--   admin -> admin123
--   staff1, staff2 -> staff123
--   dibyanshu, ayush, priya, rohit -> customer123
-- ----------------------------------------------------------------------------
INSERT INTO users (id, username, password_hash, role, email, full_name, phone, is_active) VALUES
(1, 'admin', 'scrypt:32768:8:1$6OQMHWKWIS6YtGSi$f54c319bd91072e5094b01e285bc1a89ed8b01123e9abaf4dc677288f9ee766de9f3d8d7f1be46b02753c9c6db29bb9703d94c5a3c38f3018eb40f7179125a4b', 'admin', 'admin@srm-rentals.edu.in', 'Dr. B. Sharmila (System Admin)', '+91 98765 00001', 1),
(2, 'staff1', 'scrypt:32768:8:1$k7b3ZjCz5mrb3v6V$9cdcf41c8a75410de503baccab3cdeb3675c5c068d078de22e0197dddc1305f0eb49603a75d212bda5b2dcaabe88a14731626cd5c43fcc0dd12fd3fba4e261da', 'staff', 'kattankulathur.staff@srm-rentals.edu.in', 'Ravi Kumar (Fleet Supervisor)', '+91 98765 00002', 1),
(3, 'staff2', 'scrypt:32768:8:1$k7b3ZjCz5mrb3v6V$9cdcf41c8a75410de503baccab3cdeb3675c5c068d078de22e0197dddc1305f0eb49603a75d212bda5b2dcaabe88a14731626cd5c43fcc0dd12fd3fba4e261da', 'staff', 'airport.staff@srm-rentals.edu.in', 'Meera Nair (Airport Hub Agent)', '+91 98765 00003', 1),
(4, 'dibyanshu', 'scrypt:32768:8:1$5tv4kJQwGqUbReNN$015fe6b99be4d4cfb4788083dd15a3122b6551a82fac0be8431298d82fa6d1015ed41ff262368d7801db71cbe2f1a30ece8b5de08708c01dd449548a7f589233', 'customer', 'dibyanshu@srmist.edu.in', 'Dibyanshu Dash', '+91 94391 12446', 1),
(5, 'ayush', 'scrypt:32768:8:1$5tv4kJQwGqUbReNN$015fe6b99be4d4cfb4788083dd15a3122b6551a82fac0be8431298d82fa6d1015ed41ff262368d7801db71cbe2f1a30ece8b5de08708c01dd449548a7f589233', 'customer', 'ayush@srmist.edu.in', 'Ayush Das', '+91 94391 12378', 1),
(6, 'priya', 'scrypt:32768:8:1$5tv4kJQwGqUbReNN$015fe6b99be4d4cfb4788083dd15a3122b6551a82fac0be8431298d82fa6d1015ed41ff262368d7801db71cbe2f1a30ece8b5de08708c01dd449548a7f589233', 'customer', 'priya.sharma@gmail.com', 'Priya Sharma', '+91 91234 56789', 1),
(7, 'rohit', 'scrypt:32768:8:1$5tv4kJQwGqUbReNN$015fe6b99be4d4cfb4788083dd15a3122b6551a82fac0be8431298d82fa6d1015ed41ff262368d7801db71cbe2f1a30ece8b5de08708c01dd449548a7f589233', 'customer', 'rohit.v@outlook.com', 'Rohit Verma', '+91 98451 98765', 1);

-- ----------------------------------------------------------------------------
-- 2. CUSTOMERS
-- ----------------------------------------------------------------------------
INSERT INTO customers (id, user_id, full_name, email, phone, driver_license_number, address, city) VALUES
(1, 4, 'Dibyanshu Dash', 'dibyanshu@srmist.edu.in', '+91 94391 12446', 'DL-TN-04-2023-0091244', 'Room 402, Kaveri Hostel, SRM University', 'Kattankulathur'),
(2, 5, 'Ayush Das', 'ayush@srmist.edu.in', '+91 94391 12378', 'DL-OD-02-2022-0078237', 'Room 312, Oori Hostel, SRM University', 'Kattankulathur'),
(3, 6, 'Priya Sharma', 'priya.sharma@gmail.com', '+91 91234 56789', 'DL-TN-07-2021-0045123', 'Flat 4B, Ceebros Heights, Vadapalani', 'Chennai'),
(4, 7, 'Rohit Verma', 'rohit.v@outlook.com', '+91 98451 98765', 'DL-KA-03-2020-0089456', 'Villa 12, Palm Meadows, Ramapuram', 'Chennai');

-- ----------------------------------------------------------------------------
-- 3. BRANCHES
-- ----------------------------------------------------------------------------
INSERT INTO branches (id, branch_name, city, address, phone, email, operating_hours, is_active) VALUES
(1, 'SRM Kattankulathur Main Hub', 'Kattankulathur', 'SRM University Tech Park Gate 1, GST Road', '+91 44 2741 7000', 'ktr.hub@srm-rentals.edu.in', '06:00 AM - 11:00 PM', 1),
(2, 'SRM Ramapuram City Center', 'Chennai', 'Bharathi Salai, Ramapuram', '+91 44 4392 3000', 'rmp.hub@srm-rentals.edu.in', '07:00 AM - 10:00 PM', 1),
(3, 'SRM Vadapalani Metro Hub', 'Chennai', 'No. 1 Jawaharlal Nehru Salai, Near Vadapalani Metro', '+91 44 4396 9966', 'vdp.hub@srm-rentals.edu.in', '07:00 AM - 10:30 PM', 1),
(4, 'Chennai International Airport Hub', 'Chennai', 'Terminal 2 Arrivals Ground Concourse, Meenambakkam', '+91 44 2256 0551', 'airport.hub@srm-rentals.edu.in', '24 Hours / 7 Days', 1);

-- ----------------------------------------------------------------------------
-- 4. VEHICLE CATEGORIES
-- ----------------------------------------------------------------------------
INSERT INTO vehicle_categories (id, category_name, description, daily_rate, deposit_amount, mileage_limit_per_day, excess_mileage_fee, image_url) VALUES
(1, 'Economy Hatchback', 'Agile, fuel-efficient city hatchback. Easy parking, high mileage.', 1499.00, 3000.00, 250, 10.00, '/static/img/swift.png'),
(2, 'Executive Sedan', 'Comfortable ride with refined cabin, roomy boot, and smooth cruising.', 2499.00, 5000.00, 300, 12.00, '/static/img/city.png'),
(3, 'Compact SUV', 'High ground clearance, elevated driving stance, perfect for highways.', 3299.00, 6000.00, 300, 14.00, '/static/img/creta.png'),
(4, 'Family 7-Seater MPV', 'Spacious multi-utility vehicle for group road trips and campus tours.', 4499.00, 8000.00, 350, 16.00, '/static/img/innova.png'),
(5, 'Green EV (Electric)', '100% emission-free with instant torque and complimentary fast charging.', 2899.00, 5000.00, 280, 12.00, '/static/img/nexon_ev.png'),
(6, 'Luxury Sport Sedan', 'German engineering, plush leather seats, panoramic sunroof, top performance.', 7999.00, 15000.00, 200, 25.00, '/static/img/bmw.png');

-- ----------------------------------------------------------------------------
-- 5. VEHICLES FLEET
-- ----------------------------------------------------------------------------
INSERT INTO vehicles (id, category_id, branch_id, vin, make, model, year, license_plate, color, current_mileage, fuel_level, transmission, fuel_type, seating_capacity, status, image_url) VALUES
-- Economy Hatchbacks
(1, 1, 1, 'VIN-IND-MAR-2023-01', 'Maruti Suzuki', 'Swift ZXi+', 2023, 'TN-19-AH-4122', 'Pearl White', 18450, 95, 'Manual', 'Petrol', 5, 'available', '/static/img/swift.png'),
(2, 1, 2, 'VIN-IND-HYU-2023-02', 'Hyundai', 'Grand i10 Nios Asta', 2023, 'TN-09-CD-8819', 'Aqua Teal', 22100, 80, 'Automatic', 'Petrol', 5, 'available', '/static/img/i10.png'),
(3, 1, 4, 'VIN-IND-MAR-2024-03', 'Maruti Suzuki', 'Baleno Alpha AMT', 2024, 'TN-22-EX-3390', 'Nexa Blue', 9800, 100, 'Automatic', 'Petrol', 5, 'available', '/static/img/baleno.png'),

-- Executive Sedans
(4, 2, 1, 'VIN-IND-HON-2023-04', 'Honda', 'City ZX CVT', 2023, 'TN-19-BK-9021', 'Platinum White', 27300, 90, 'Automatic', 'Petrol', 5, 'available', '/static/img/city.png'),
(5, 2, 3, 'VIN-IND-HYU-2024-05', 'Hyundai', 'Verna SX(O) Turbo', 2024, 'TN-07-FF-1144', 'Abyss Black', 11400, 75, 'Automatic', 'Petrol', 5, 'rented', '/static/img/verna.png'),
(6, 2, 4, 'VIN-IND-SKO-2023-06', 'Skoda', 'Slavia Style 1.5 TSI', 2023, 'TN-22-GH-7782', 'Candy White', 24800, 85, 'Automatic', 'Petrol', 5, 'available', '/static/img/slavia.png'),

-- Compact SUVs
(7, 3, 1, 'VIN-IND-HYU-2024-07', 'Hyundai', 'Creta SX(O) Diesel AT', 2024, 'TN-19-DL-5521', 'Ranger Khaki', 14200, 90, 'Automatic', 'Diesel', 5, 'available', '/static/img/creta.png'),
(8, 3, 2, 'VIN-IND-KIA-2023-08', 'Kia', 'Seltos GTX+ Dark', 2023, 'TN-09-MN-4402', 'Gravity Grey', 28900, 60, 'Automatic', 'Diesel', 5, 'rented', '/static/img/seltos.png'),
(9, 3, 4, 'VIN-IND-TAT-2024-09', 'Tata', 'Harrier Fearless+', 2024, 'TN-22-RT-9910', 'Sunlit Yellow', 8500, 95, 'Automatic', 'Diesel', 5, 'available', '/static/img/harrier.png'),

-- Family MPVs
(10, 4, 1, 'VIN-IND-TOY-2023-10', 'Toyota', 'Innova Crysta 2.4 VX', 2023, 'TN-19-CR-8833', 'Silver Metallic', 41200, 85, 'Manual', 'Diesel', 7, 'available', '/static/img/innova.png'),
(11, 4, 4, 'VIN-IND-TOY-2024-11', 'Toyota', 'Innova Hycross ZX(O)', 2024, 'TN-22-HC-1001', 'Attitude Black', 15600, 100, 'Automatic', 'Hybrid', 7, 'available', '/static/img/hycross.png'),

-- Green EV
(12, 5, 1, 'VIN-IND-TAT-2024-12', 'Tata', 'Nexon.ev Empowered+ LR', 2024, 'TN-19-EV-2024', 'Empowered Oxide', 7200, 98, 'Automatic', 'Electric', 5, 'available', '/static/img/nexon_ev.png'),
(13, 5, 3, 'VIN-IND-MG-2023-13', 'MG', 'ZS EV Exclusive Pro', 2023, 'TN-07-EV-5566', 'Starry Black', 19800, 40, 'Automatic', 'Electric', 5, 'maintenance', '/static/img/mg_ev.png'),

-- Luxury Sport
(14, 6, 4, 'VIN-IND-BMW-2023-14', 'BMW', '3 Series Gran Limousine M Sport', 2023, 'TN-22-BM-0003', 'Portimao Blue', 16500, 85, 'Automatic', 'Petrol', 5, 'available', '/static/img/bmw.png'),
(15, 6, 2, 'VIN-IND-AUD-2023-15', 'Audi', 'A4 Technology 40 TFSI', 2023, 'TN-09-AU-0004', 'Ibis White', 21300, 90, 'Automatic', 'Petrol', 5, 'available', '/static/img/audi.png'),
(16, 1, 1, 'VIN-IND-TAT-2023-16', 'Tata', 'Altroz XZ+ i-Turbo', 2023, 'TN-19-AL-6611', 'Opera Blue', 31200, 50, 'Manual', 'Petrol', 5, 'maintenance', '/static/img/i10.png');

-- ----------------------------------------------------------------------------
-- 6. MAINTENANCE RECORDS
-- ----------------------------------------------------------------------------
INSERT INTO maintenance_records (id, vehicle_id, maintenance_type, description, cost, start_date, end_date, status, service_provider, notes) VALUES
(1, 13, 'Battery System Diagnostics', 'Quarterly high-voltage cooling and cell balancing check.', 4500.00, '2026-10-28', NULL, 'ongoing', 'MG EV Authorized Service Guindy', 'Undergoing final diagnostic calibration.'),
(2, 16, 'Front Brake Pad & Disc Resurfacing', 'Routine brake inspection detected worn friction pads.', 6200.00, '2026-10-27', NULL, 'ongoing', 'Tata Motors Authorized Hub Maraimalai Nagar', 'Awaiting OEM brake caliper clips.'),
(3, 4, 'Engine Oil & Filter Service (20k km)', 'Synthetic oil flush, engine filter, cabin AC pollen filter replacement.', 5400.00, '2026-09-15', '2026-09-16', 'completed', 'Sundaram Honda Chennai', 'Vehicle road tested and certified fit for long distance rental.'),
(4, 10, 'All-Terrain Tire Replacement', 'Replaced 4 Bridgestone Dueler tires and completed wheel alignment.', 28000.00, '2026-08-10', '2026-08-11', 'completed', 'Lanson Toyota Koyambedu', 'Mileage reset at 39,500 km. Balanced at 110 km/h.');

-- ----------------------------------------------------------------------------
-- 7. BOOKINGS
-- ----------------------------------------------------------------------------
-- Booking 1: Past completed rental by Dibyanshu
INSERT INTO bookings (
    id, booking_code, customer_id, vehicle_id, pickup_branch_id, return_branch_id,
    pickup_date, return_date, status, daily_rate, rental_duration_days,
    base_rental_fee, discount_percent, discount_amount, tax_amount, deposit_amount,
    total_estimated_amount, start_mileage, start_fuel_level, handover_notes, handover_at, handed_over_by,
    created_at
) VALUES (
    1, 'SRM-BK-2026-001', 1, 1, 1, 1,
    '2026-10-01 09:00:00', '2026-10-04 18:00:00', 'completed', 1499.00, 4,
    5996.00, 10.00, 599.60, 971.35, 3000.00,
    9367.75, 17800, 100, 'Customer verified with DigiLocker driving license. Vehicle spotless.', '2026-10-01 09:15:00', 2,
    '2026-09-28 14:20:00'
);

-- Booking 2: Past completed rental by Ayush
INSERT INTO bookings (
    id, booking_code, customer_id, vehicle_id, pickup_branch_id, return_branch_id,
    pickup_date, return_date, status, daily_rate, rental_duration_days,
    base_rental_fee, discount_percent, discount_amount, tax_amount, deposit_amount,
    total_estimated_amount, start_mileage, start_fuel_level, handover_notes, handover_at, handed_over_by,
    created_at
) VALUES (
    2, 'SRM-BK-2026-002', 2, 4, 1, 4,
    '2026-10-10 10:00:00', '2026-10-13 12:00:00', 'completed', 2499.00, 3,
    7497.00, 5.00, 374.85, 1281.99, 5000.00,
    13404.14, 26800, 95, 'Vehicle issued with clean fastag and toll pass.', '2026-10-10 10:10:00', 2,
    '2026-10-08 11:30:00'
);

-- Booking 3: Active Ongoing Rental (Overdue rental by Priya Sharma to showcase View 3!)
INSERT INTO bookings (
    id, booking_code, customer_id, vehicle_id, pickup_branch_id, return_branch_id,
    pickup_date, return_date, status, daily_rate, rental_duration_days,
    base_rental_fee, discount_percent, discount_amount, tax_amount, deposit_amount,
    total_estimated_amount, start_mileage, start_fuel_level, handover_notes, handover_at, handed_over_by,
    created_at
) VALUES (
    3, 'SRM-BK-2026-003', 3, 5, 3, 3,
    '2026-10-25 08:00:00', '2026-10-28 20:00:00', 'active', 2499.00, 4,
    9996.00, 0.00, 0.00, 1799.28, 5000.00,
    16795.28, 10800, 90, 'Handover completed at Vadapalani metro facility. Customer advised on return cutoff.', '2026-10-25 08:30:00', 2,
    '2026-10-24 16:15:00'
);

-- Booking 4: Active ongoing rental by Rohit Verma
INSERT INTO bookings (
    id, booking_code, customer_id, vehicle_id, pickup_branch_id, return_branch_id,
    pickup_date, return_date, status, daily_rate, rental_duration_days,
    base_rental_fee, discount_percent, discount_amount, tax_amount, deposit_amount,
    total_estimated_amount, start_mileage, start_fuel_level, handover_notes, handover_at, handed_over_by,
    created_at
) VALUES (
    4, 'SRM-BK-2026-004', 4, 8, 2, 4,
    '2026-10-29 07:00:00', '2026-11-02 21:00:00', 'active', 3299.00, 5,
    16495.00, 5.00, 824.75, 2820.65, 6000.00,
    24490.90, 28400, 85, 'SUV dispatched for Bangalore road trip.', '2026-10-29 07:15:00', 3,
    '2026-10-28 19:40:00'
);

-- Booking 5: Future Confirmed Booking by Dibyanshu Dash
INSERT INTO bookings (
    id, booking_code, customer_id, vehicle_id, pickup_branch_id, return_branch_id,
    pickup_date, return_date, status, daily_rate, rental_duration_days,
    base_rental_fee, discount_percent, discount_amount, tax_amount, deposit_amount,
    total_estimated_amount, start_mileage, start_fuel_level, handover_notes, handover_at, handed_over_by,
    created_at
) VALUES (
    5, 'SRM-BK-2026-005', 1, 12, 1, 1,
    '2026-11-05 09:00:00', '2026-11-08 19:00:00', 'confirmed', 2899.00, 4,
    11596.00, 15.00, 1739.40, 1774.19, 5000.00,
    16630.79, NULL, NULL, 'Student EV special coupon applied (SRMEV15).', NULL, NULL,
    '2026-10-29 21:00:00'
);

-- ----------------------------------------------------------------------------
-- 8. PAYMENTS
-- ----------------------------------------------------------------------------
-- Booking 1 payments
INSERT INTO payments (id, booking_id, payment_type, amount, payment_method, transaction_reference, status, paid_at) VALUES
(1, 1, 'initial_deposit', 9367.75, 'upi', 'UPI-TXN-20261001-98711', 'paid', '2026-10-01 09:10:00'),
(2, 1, 'deposit_refund', -3000.00, 'upi', 'UPI-REF-20261004-98712', 'refunded', '2026-10-04 18:30:00');

-- Booking 2 payments
INSERT INTO payments (id, booking_id, payment_type, amount, payment_method, transaction_reference, status, paid_at) VALUES
(3, 2, 'initial_deposit', 13404.14, 'credit_card', 'CC-AUTH-20261010-44910', 'paid', '2026-10-10 10:05:00'),
(4, 2, 'deposit_refund', -5000.00, 'credit_card', 'CC-REF-20261013-44919', 'refunded', '2026-10-13 12:45:00');

-- Booking 3 payment (Active)
INSERT INTO payments (id, booking_id, payment_type, amount, payment_method, transaction_reference, status, paid_at) VALUES
(5, 3, 'initial_deposit', 16795.28, 'net_banking', 'NB-AXIS-20261025-11029', 'paid', '2026-10-25 08:15:00');

-- Booking 4 payment (Active)
INSERT INTO payments (id, booking_id, payment_type, amount, payment_method, transaction_reference, status, paid_at) VALUES
(6, 4, 'initial_deposit', 24490.90, 'credit_card', 'CC-HDFC-20261029-77189', 'paid', '2026-10-29 07:10:00');

-- Booking 5 payment (Confirmed future)
INSERT INTO payments (id, booking_id, payment_type, amount, payment_method, transaction_reference, status, paid_at) VALUES
(7, 5, 'initial_deposit', 16630.79, 'upi', 'UPI-GPAY-20261029-55019', 'paid', '2026-10-29 21:05:00');

-- ----------------------------------------------------------------------------
-- 9. RETURN RECORDS
-- ----------------------------------------------------------------------------
-- Return record for Booking 1
INSERT INTO return_records (
    id, booking_id, actual_return_date, return_mileage, return_fuel_level,
    vehicle_condition, damage_notes, excess_mileage_km, excess_mileage_fee,
    fuel_difference_percent, fuel_charge, late_hours, late_fee, damage_fee,
    deposit_refunded, additional_amount_due, final_settlement_amount, processed_by, created_at
) VALUES (
    1, 1, '2026-10-04 18:15:00', 18450, 95,
    'good', 'Minor minor dust on floor mats, exterior clean.', 0, 0.00,
    5, 300.00, 0, 0.00, 0.00,
    2700.00, 0.00, 6367.75, 2, '2026-10-04 18:30:00'
);

-- Return record for Booking 2
INSERT INTO return_records (
    id, booking_id, actual_return_date, return_mileage, return_fuel_level,
    vehicle_condition, damage_notes, excess_mileage_km, excess_mileage_fee,
    fuel_difference_percent, fuel_charge, late_hours, late_fee, damage_fee,
    deposit_refunded, additional_amount_due, final_settlement_amount, processed_by, created_at
) VALUES (
    2, 2, '2026-10-13 12:20:00', 27300, 90,
    'excellent', 'Vehicle returned in showroom condition.', 0, 0.00,
    5, 250.00, 0, 0.00, 0.00,
    4750.00, 0.00, 8404.14, 3, '2026-10-13 12:45:00'
);

-- ----------------------------------------------------------------------------
-- 10. AUDIT LOG INITIAL SEED
-- ----------------------------------------------------------------------------
INSERT INTO audit_logs (id, table_name, record_id, action, changed_by, old_values, new_values) VALUES
(1, 'bookings', 1, 'UPDATE', 'staff1', '{"status": "active"}', '{"status": "completed"}'),
(2, 'return_records', 1, 'INSERT', 'staff1', NULL, '{"booking_id": 1, "return_mileage": 18450}'),
(3, 'bookings', 2, 'UPDATE', 'staff2', '{"status": "active"}', '{"status": "completed"}'),
(4, 'maintenance_records', 1, 'INSERT', 'admin', NULL, '{"vehicle_id": 13, "status": "ongoing"}');
