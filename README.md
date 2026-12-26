# DriveSync Mobility — Consumer Vehicle Rental Platform
## Enterprise Fleet Management & Reservation Web Platform

- **Platform Name:** DriveSync Mobility Solutions Inc.
- **Local Web Server:** [http://localhost:5000](http://localhost:5000) (or [http://127.0.0.1:5000](http://127.0.0.1:5000))
- **One-Click Batch Launcher:** `start.bat`
- **MySQL Workbench Setup Script:** `sql/mysql_workbench_setup.sql` (also at `C:\Users\Dibya\vehicle_rental_workbench_setup.sql`)

---

## 📌 Platform Overview
DriveSync Mobility is a full-stack, commercial-grade car rental platform connecting **customers, real vehicle fleet, branch stations, bookings, payments, and dispatch/return inspections** through a reliable dual-engine relational database (SQLite / MySQL) and Python/Flask web architecture.

### Key Highlights:
1. **Real Fleet Showroom:** 15 high-definition vehicle photographs representing Hatchbacks, Sedans, SUVs, MPVs, EVs, and Luxury Sedans.
2. **Dual-Engine Database Layer:** Runs out-of-the-box with **SQLite 3** (`rental.db`) and includes full **MySQL 8.0/9.0+** schema, triggers, stored procedures, and views for **MySQL Workbench**.
3. **Consumer Authentication Flow:** Modern sign-in with password reveal toggle, remember-me persistence, customer registration with driving license verification, and avatar profile dropdown.
4. **ACID-Compliant Conflict-Free Bookings:** Date-overlap prevention algorithm eliminating double-booking risks.
5. **Advanced SQL Business Rules:**
   - **Stored Procedure (`sp_calculate_invoice`):** Computes rental duration, 18% GST tax, promo discounts (`SRMSTUDENT10`, `SRMEV15`), and security deposits.
   - **Fleet State Triggers (`trg_maintenance_after_insert`, `trg_maintenance_after_update`):** Automatically synchronizes vehicle status between `available` and `maintenance`.
   - **Management Reporting Views (`view_fleet_utilization`, `view_branch_revenue`, `view_overdue_rentals`, `view_fleet_health`):** Real-time operational intelligence.

---

## 🚀 Quick Start Guide

### 1. Launch the Website
Double-click `start.bat` in this folder, or execute via PowerShell:
```powershell
& "C:\Users\Dibya\AppData\Local\Programs\Python\Python313\python.exe" run.py
```
Open your browser and navigate to:
👉 **`http://localhost:5000`**

### 2. MySQL Workbench Integration
To inspect and manage all tables, views, stored procedures, and triggers in MySQL Workbench:
1. Open **MySQL Workbench** and connect to your local MySQL instance.
2. Go to **File** ➔ **Open SQL Script...** and select `C:\Users\Dibya\vehicle_rental_workbench_setup.sql`.
3. Click the yellow ⚡ **Execute** button.
4. Refresh your **Schemas** panel to see `vehicle_rental_db`.

### 3. Run Automated Tests
```powershell
& "C:\Users\Dibya\AppData\Local\Programs\Python\Python313\python.exe" -m unittest discover -s tests -v
```

---

## 👥 Access Accounts & Credentials

| Role | Username | Password | Purpose & Capabilities |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin` | `admin123` | Executive BI dashboard, Chart.js visualizations, Fleet CRUD, Maintenance triggers, SQL Lab |
| **Staff** | `staff1` | `staff123` | Pickups, Customer ID check, Handover dispatch, Return inspection & penalty calculator |
| **Customer** | `customer` | `customer123` | Vehicle search, live quote calculator, atomic booking, digital tax invoices |
| **Customer Demo** | `dibyanshu` | `customer123` | Customer account with reservation and invoice history |

---

## 📄 Complete System Review Documentation
For full architectural details, code organization, and database models, see:
👉 **`C:\Users\Dibya\VEHICLE_RENTAL_SYSTEM_CODE_REVIEW.md`**
