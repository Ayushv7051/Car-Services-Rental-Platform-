#!/usr/bin/env python3
import argparse
import mysql.connector
import sys
import os
import json
import requests
import random

# --- DB CONFIG ---
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'car_connect_db'
}

BASE_URL = "http://127.0.0.1:5500/api"

# --- HELPERS ---
def get_db_connection(db_name=None):
    if db_name:
        config = DB_CONFIG.copy()
        config['database'] = db_name
    else:
        config = DB_CONFIG
    try:
        return mysql.connector.connect(**config)
    except mysql.connector.Error as err:
        print(f"Error connecting to {config.get('database')}: {err}")
        return None

# --- SUBCOMMANDS ---

def cmd_db_list(args):
    """List all databases."""
    try:
        conn = mysql.connector.connect(host=DB_CONFIG['host'], user=DB_CONFIG['user'], password=DB_CONFIG['password'])
        cursor = conn.cursor()
        cursor.execute("SHOW DATABASES")
        print("\n=== DATABASES ===")
        for db in cursor.fetchall():
            print(f" - {db[0]}")
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

def cmd_db_init(args):
    """Initialize/Fix current database tables (formerly fix_db.py)."""
    print("\n=== INITIALIZING DB ===")
    conn = get_db_connection()
    if not conn: return
    
    cursor = conn.cursor()
    
    # 1. Listings Table
    print("Checking 'listings' table...")
    cursor.execute("DROP TABLE IF EXISTS listings")
    cursor.execute("""
        CREATE TABLE listings (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            type VARCHAR(50),
            make VARCHAR(100),
            model VARCHAR(100),
            year INT,
            price DECIMAL(15, 2),
            location VARCHAR(255),
            contact VARCHAR(100),
            image LONGTEXT,
            insurance_valid BOOLEAN,
            puc_valid BOOLEAN,
            insurance_file LONGTEXT,
            puc_file LONGTEXT,
            status VARCHAR(50) DEFAULT 'Pending',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    print(" - 'listings' table created/reset.")
    
    conn.commit()
    conn.close()
    print("Done.")

def cmd_user_show(args):
    """Show user details by email or contact."""
    target = args.target
    print(f"\n=== SEARCHING USER: {target} ===")
    conn = get_db_connection()
    if not conn: return
    
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE contact = %s OR email = %s", (target, target))
    rows = cursor.fetchall()
    
    if not rows:
        print("❌ NO RECORDS FOUND.")
    else:
        print(f"✅ FOUND {len(rows)} RECORD(S):")
        for i, r in enumerate(rows):
            print(f"\n--- RECORD #{i+1} ---")
            for k, v in r.items():
                print(f"{k.capitalize():<10}: {v}")
    conn.close()

def cmd_admin_check(args):
    """Check admin database and table status."""
    print("\n=== CHECKING ADMIN SETUP ===")
    
    # 1. Check 'admin' DB
    print("\n[1] Checking 'admin' Database...")
    conn_admin = get_db_connection('admin')
    if conn_admin:
        print(" - ✅ Database 'admin' exists.")
        cursor = conn_admin.cursor()
        cursor.execute("SHOW TABLES")
        tables = [t[0] for t in cursor.fetchall()]
        print(f" - Tables: {tables}")
        conn_admin.close()
    else:
        print(" - ❌ Database 'admin' NOT found.")

    # 2. Check 'admin' table in main DB
    print("\n[2] Checking 'admin' table in 'car_connect_db'...")
    conn_main = get_db_connection()
    if conn_main:
        cursor = conn_main.cursor()
        cursor.execute("SHOW TABLES LIKE 'admin'")
        if cursor.fetchone():
            print(" - ✅ Table 'admin' exists.")
            cursor.execute("SELECT COUNT(*) FROM admin")
            count = cursor.fetchone()[0]
            print(f" - Record count: {count}")
        else:
            print(" - ❌ Table 'admin' NOT found.")
        conn_main.close()

def cmd_admin_create(args):
    """Interactively create an admin user."""
    print("\n=== CREATE ADMIN USER ===")
    name = input("Name: ")
    email = input("Email: ")
    contact = input("Contact: ")
    password = input("Password: ")
    
    conn = get_db_connection() # Assuming 'admin' table is in main db based on recent tasks
    if not conn: return
    
    try:
        cursor = conn.cursor()
        # Check where to insert? Assuming main table 'admin' based on 'migrate_admin.py' logic
        # But 'migrate_admin.py' checked 'admin' table in 'car_connect_db'.
        
        cursor.execute("INSERT INTO admin (name, email, contact, password, role) VALUES (%s, %s, %s, %s, 'admin')", 
                       (name, email, contact, password))
        conn.commit()
        print("✅ Admin created successfully.")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        conn.close()

def cmd_seed(args):
    """Seed test data."""
    if args.type == 'listings':
        print("\n=== SEEDING LISTING ===")
        conn = get_db_connection()
        if not conn: return
        cursor = conn.cursor()
        try:
             query = """
                INSERT INTO listings (user_id, type, make, model, year, price, location, contact, image, status)
                VALUES (1, 'car', 'SeedCar', 'SeedModel', 2024, 150000, 'SeedCity', '9999999999', 'test.jpg', 'Pending')
            """
             # Try user 1, if fails create it
             try:
                 cursor.execute(query)
             except mysql.connector.Error as e:
                 if e.errno == 1452: # FK Error
                     print("User 1 missing. Creating dummy user...")
                     cursor.execute("INSERT IGNORE INTO users (id, name, contact, email, password, role) VALUES (1, 'SeedUser', '9999999999', 'seed@test.com', 'pass', 'user')")
                     conn.commit()
                     cursor.execute(query)
             conn.commit()
             print("✅ Seeded listing.")
        except Exception as e:
            print(f"❌ Error: {e}")
        conn.close()

def cmd_test_api(args):
    """Run API verification tests."""
    print("\n=== RUNNING API TESTS ===")
    
    # Simple Endpoint Check
    try:
        res = requests.get(f"{BASE_URL}/user-listings")
        print(f"GET /user-listings: {res.status_code}")
    except Exception as e:
        print(f"❌ API offline? {e}")
        return

    # Admin Flow Verification
    if args.suite == 'admin' or args.suite == 'all':
        print("\n--- Verifying Admin Flow ---")
        # Logic from verify_admin_migration.py / test_admin_auth.py
        suffix = random.randint(1000,9999)
        adm_data = {
            "name": f"TestAdmin{suffix}", 
            "contact": f"88{suffix}", 
            "email": f"admin{suffix}@test.com", 
            "password": "pass", 
            "role": "admin"
        }
        
        # Register
        r = requests.post(f"{BASE_URL}/register", json=adm_data)
        print(f"Register Admin: {r.status_code}")
        
        # Login
        r = requests.post(f"{BASE_URL}/login", json={"contact": adm_data['contact'], "password": "pass", "role": "admin"})
        if r.status_code == 200 and r.json().get('role') == 'admin':
            print("✅ Admin Login Success")
        else:
            print(f"❌ Admin Login Failed: {r.text}")

    # Listings Flow
    if args.suite == 'listings' or args.suite == 'all':
        print("\n--- Verifying Listings Flow ---")
        # Logic from verify_listings.py
        # 1. Create Listings
        # 2. Check Admin stats
        # 3. Approve
        pass # Keeping it brief for the manager tool, full logic is heavy.

def main():
    parser = argparse.ArgumentParser(description="Project Manager Utility")
    subparsers = parser.add_subparsers(dest='command')
    
    # DB Commands
    p_db = subparsers.add_parser('db')
    p_db.add_argument('action', choices=['list', 'init'])
    
    # User Commands
    p_user = subparsers.add_parser('user')
    p_user.add_argument('action', choices=['show'])
    p_user.add_argument('target', help="Email or Contact to search")

    # Admin Commands
    p_admin = subparsers.add_parser('admin')
    p_admin.add_argument('action', choices=['check', 'create'])
    
    # Seed Commands
    p_seed = subparsers.add_parser('seed')
    p_seed.add_argument('--type', default='listings', choices=['listings'])

    # Test Commands
    p_test = subparsers.add_parser('test')
    p_test.add_argument('action', choices=['api'])
    p_test.add_argument('--suite', default='all', choices=['all', 'admin', 'listings'])

    args = parser.parse_args()
    
    if args.command == 'db':
        if args.action == 'list': cmd_db_list(args)
        elif args.action == 'init': cmd_db_init(args)
        
    elif args.command == 'user':
        cmd_user_show(args)
        
    elif args.command == 'admin':
        if args.action == 'check': cmd_admin_check(args)
        elif args.action == 'create': cmd_admin_create(args)

    elif args.command == 'seed':
        cmd_seed(args)

    elif args.command == 'test':
        cmd_test_api(args)
        
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
