#!/usr/bin/env python3
"""
DRIVESYNC MOBILITY - CONSUMER VEHICLE RENTAL PLATFORM
Main Application Entry Point
Production-ready car rental portal with real-time fleet reservations,
dynamic pricing, and commercial fleet management.
"""

import sys
import os

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
os.chdir(os.path.abspath(os.path.dirname(__file__)))

from app import create_app

app = create_app()

if __name__ == '__main__':
    print("=" * 75)
    print(" [DRIVESYNC MOBILITY] PREMIUM CAR RENTAL & FLEET RESERVATION PLATFORM")
    print("=" * 75)
    print(" Commercial Fleet Engine & Enterprise Billing Ready")
    print("-" * 75)
    print(" Default Access Credentials:")
    print("   * Admin Portal:    Username: 'admin'     | Password: 'admin123'")
    print("   * Fleet Staff:     Username: 'staff1'    | Password: 'staff123'")
    print("   * Customer:        Username: 'customer'  | Password: 'customer123'")
    print("   * Customer Demo:   Username: 'dibyanshu' | Password: 'customer123'")
    print("-" * 75)
    print(" Web Server Active at:")
    print("   -> http://localhost:5000")
    print("   -> http://127.0.0.1:5000")
    print("=" * 75)
    app.run(host='0.0.0.0', port=5000, debug=True)

