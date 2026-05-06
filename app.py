print("--- [STARTUP] Loading Python Libraries... ---", flush=True)
from flask import Flask, request, jsonify, send_from_directory, make_response
from flask_cors import CORS
import mysql.connector
import json
from datetime import datetime, date
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import sys
import requests
import os

print("--- [STARTUP] Libraries Loaded. Initializing App... ---", flush=True)

app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)

# --- Enable Gzip Compression for all responses ---
try:
    from flask_compress import Compress
    Compress(app)
    print("--- [STARTUP] Gzip compression enabled ---", flush=True)
except ImportError:
    print("--- [STARTUP] flask-compress not installed, skipping compression ---", flush=True)

# --- Static file caching (1 week for CSS/JS/images) ---
@app.after_request
def add_cache_headers(response):
    # Only cache static assets, not API responses
    req_path = request.path.lower()
    if any(req_path.endswith(ext) for ext in ('.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.ico', '.woff', '.woff2')):
        response.headers['Cache-Control'] = 'public, max-age=604800'  # 1 week
    elif req_path.endswith('.html'):
        response.headers['Cache-Control'] = 'no-cache'  # Always revalidate HTML
    return response

# ================= DATABASE CONFIGURATION =================
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Default XAMPP password is empty
    'database': 'car_connect_db',
    'connect_timeout': 5  # Timeout in seconds (prevents hanging)
}

def get_db_connection():
    try:
        conn = mysql.connector.connect(**db_config)
        conn.autocommit = True
        return conn
    except mysql.connector.Error as err:
        print(f"!!! [ERROR] DB Connection Failed: {err}", flush=True)
        return None

# ================= EMAIL CONFIGURATION =================
EMAIL_ADDRESS =  "pagdharediptesh11@gmail.com" 
EMAIL_PASSWORD = "sztq anbh pirq jbgy"

# ================= GEMINI API KEY =================
GEMINI_API_KEY = "AIzaSyDfmxfBMTraGIOhEuyaU4bXKFZsgm4zPuA" # <--- PASTE YOUR API KEY HERE
GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"

def send_email_notification(to_email, subject, body):
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD or "your_email" in EMAIL_ADDRESS:
        print(f" [EMAIL SIMULATION] To: {to_email} | Subject: {subject}")
        return

    if not to_email:
        print(" [EMAIL ERROR] No recipient email provided.")
        return

    try:
        print(f" [EMAIL DEBUG] Attempting to send email to {to_email}...", flush=True)
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        text = msg.as_string()
        server.sendmail(EMAIL_ADDRESS, to_email, text)
        server.quit()
        print(f" [EMAIL SENT] To: {to_email}", flush=True)
    except Exception as e:
        print(f" [EMAIL ERROR] {str(e)}", flush=True)

# ================= DATABASE INITIALIZATION & AUTO-PATCH =================
def init_db():
    print("--- [STARTUP] Initializing Database... ---", flush=True)
    
    # 1. Attempt to Create Database if not exists
    try:
        temp_config = {k: v for k, v in db_config.items() if k != 'database'}
        temp_conn = mysql.connector.connect(**temp_config)
        temp_cursor = temp_conn.cursor()
        temp_cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_config['database']}")
        temp_conn.close()
    except mysql.connector.Error as err:
        print(f"!!! [CRITICAL] Could not connect to MySQL Server: {err}", flush=True)
        return

    # 2. Connect to specific DB
    conn = get_db_connection()
    if not conn: return
    
    cursor = conn.cursor(buffered=True)
    
    try:
        # Create Tables (Existing)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                contact VARCHAR(100) UNIQUE,
                email VARCHAR(100),
                password VARCHAR(100),
                role VARCHAR(20) DEFAULT 'user'
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mechanics (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                contact VARCHAR(100) UNIQUE,
                email VARCHAR(100),
                password VARCHAR(100),
                shop_name VARCHAR(255),
                city VARCHAR(100),
                state VARCHAR(100),
                district VARCHAR(100),
                pincode VARCHAR(20),
                address TEXT,
                latitude DECIMAL(10, 8),
                longitude DECIMAL(11, 8),
                certification TEXT,
                experience INT DEFAULT 0,
                total_repairs INT DEFAULT 0,
                shop_est_date VARCHAR(50),
                store_image LONGTEXT,
                opening_days VARCHAR(100),
                opening_time VARCHAR(50),
                closing_time VARCHAR(50),
                lunch_break VARCHAR(50),
                role VARCHAR(20) DEFAULT 'mechanic',
                approval_status VARCHAR(50) DEFAULT 'Pending'
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS shops (
                id INT AUTO_INCREMENT PRIMARY KEY,
                mechanic_id INT,
                shop_name VARCHAR(255),
                city VARCHAR(100),
                state VARCHAR(100),
                district VARCHAR(100),
                pincode VARCHAR(20),
                address TEXT,
                latitude DECIMAL(10, 8),
                longitude DECIMAL(11, 8),
                certification TEXT,
                experience INT DEFAULT 0,
                shop_est_date VARCHAR(50),
                store_image LONGTEXT,
                opening_days VARCHAR(100),
                opening_time VARCHAR(50),
                closing_time VARCHAR(50),
                lunch_break VARCHAR(50),
                approval_status VARCHAR(50) DEFAULT 'Pending',
                FOREIGN KEY (mechanic_id) REFERENCES mechanics(id) ON DELETE CASCADE
            )
        """)

        # REVIEWS TABLE
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                id INT AUTO_INCREMENT PRIMARY KEY,
                mechanic_id INT NULL,
                user_name VARCHAR(100),
                rating INT,
                comment TEXT,
                type VARCHAR(50) DEFAULT 'mechanic',
                ref_id INT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (mechanic_id) REFERENCES mechanics(id) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sos_requests (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                lat DECIMAL(10, 8),
                lng DECIMAL(11, 8),
                issue TEXT,
                status VARCHAR(50) DEFAULT 'Pending',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rental_partners (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                contact VARCHAR(100) UNIQUE,
                email VARCHAR(100),
                password VARCHAR(100),
                agency_name VARCHAR(255),
                city VARCHAR(100),
                state VARCHAR(100),
                district VARCHAR(100),
                address TEXT,
                latitude DECIMAL(10, 8),
                longitude DECIMAL(11, 8),
                agency_image LONGTEXT,
                opening_time VARCHAR(50),
                closing_time VARCHAR(50),
                role VARCHAR(20) DEFAULT 'rental',
                approval_status VARCHAR(50) DEFAULT 'Pending',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS vehicles (
                id INT AUTO_INCREMENT PRIMARY KEY,
                partner_id INT,
                vehicle_type VARCHAR(50),
                model VARCHAR(100),
                number_plate VARCHAR(50),
                fuel_type VARCHAR(50),
                transmission VARCHAR(50),
                seats INT,
                rate_per_day DECIMAL(10, 2),
                image LONGTEXT,
                status VARCHAR(50) DEFAULT 'Available',
                FOREIGN KEY (partner_id) REFERENCES rental_partners(id) ON DELETE CASCADE
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                user_name VARCHAR(100),
                user_phone VARCHAR(50),
                vehicle_id INT,
                vehicle_model VARCHAR(100),
                agency_name VARCHAR(100),
                start_date DATE,
                days INT,
                total_amount DECIMAL(10, 2),
                status VARCHAR(50) DEFAULT 'Confirmed',
                payment_mode VARCHAR(50),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS showrooms (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                contact VARCHAR(100) UNIQUE,
                email VARCHAR(100),
                password VARCHAR(100),
                showroom_name VARCHAR(255),
                city VARCHAR(100),
                state VARCHAR(100),
                district VARCHAR(100),
                address TEXT,
                latitude DECIMAL(10, 8),
                longitude DECIMAL(11, 8),
                gst_number VARCHAR(50),
                logo_image LONGTEXT,
                opening_time VARCHAR(50),
                closing_time VARCHAR(50),
                role VARCHAR(20) DEFAULT 'seller',
                approval_status VARCHAR(50) DEFAULT 'Pending',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS listings (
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

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS showroom_branches (
                id INT AUTO_INCREMENT PRIMARY KEY,
                showroom_id INT,
                branch_name VARCHAR(255),
                city VARCHAR(100),
                state VARCHAR(100),
                district VARCHAR(100),
                address TEXT,
                latitude DECIMAL(10, 8),
                longitude DECIMAL(11, 8),
                contact_number VARCHAR(50),
                opening_time VARCHAR(50),
                closing_time VARCHAR(50),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (showroom_id) REFERENCES showrooms(id) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cars_for_sale (
                id INT AUTO_INCREMENT PRIMARY KEY,
                showroom_id INT,
                make VARCHAR(50),
                model VARCHAR(100),
                year INT,
                price DECIMAL(15, 2),
                fuel_type VARCHAR(50),
                transmission VARCHAR(50),
                km_driven INT,
                ownership INT,
                description TEXT,
                image LONGTEXT,
                status VARCHAR(50) DEFAULT 'Available',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (showroom_id) REFERENCES showrooms(id) ON DELETE CASCADE
            )
        """)
        
        # --- NEW TABLES FOR SERVICE CENTER FEATURE ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS service_centers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                showroom_id INT,
                name VARCHAR(255),
                address TEXT,
                city VARCHAR(100),
                state VARCHAR(100),
                district VARCHAR(100),
                contact VARCHAR(50),
                opening_time VARCHAR(50),
                closing_time VARCHAR(50),
                lunch_break VARCHAR(50),
                working_days VARCHAR(100),
                image LONGTEXT,
                latitude DECIMAL(10, 8),
                longitude DECIMAL(11, 8),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (showroom_id) REFERENCES showrooms(id) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS showroom_appointments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                center_id INT,
                user_id INT,
                customer_name VARCHAR(100),
                customer_phone VARCHAR(50),
                customer_email VARCHAR(100),
                vehicle_model VARCHAR(100),
                service_date DATE,
                service_time VARCHAR(50),
                issue TEXT,
                pickup_drop VARCHAR(20) DEFAULT 'No',
                pickup_address TEXT,
                pickup_lat DECIMAL(10, 8),
                pickup_lng DECIMAL(11, 8),
                status VARCHAR(50) DEFAULT 'Pending',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (center_id) REFERENCES service_centers(id) ON DELETE CASCADE
            )
        """)
        # ---------------------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_listings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                type VARCHAR(20),
                make VARCHAR(50),
                model VARCHAR(100),
                year INT,
                price DECIMAL(15, 2),
                contact VARCHAR(20),
                location VARCHAR(100),
                description TEXT,
                image LONGTEXT,
                status VARCHAR(20) DEFAULT 'Available',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS listings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                type ENUM('car', 'bike') NOT NULL,
                make VARCHAR(50),
                model VARCHAR(50),
                year INT,
                price DECIMAL(10, 2),
                fuel_type VARCHAR(20),
                transmission VARCHAR(20),
                location VARCHAR(100),
                image LONGTEXT, -- Base64
                puc BOOLEAN DEFAULT FALSE,
                insurance BOOLEAN DEFAULT FALSE,
                status ENUM('pending', 'active', 'rejected', 'sold') DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                foreign key (user_id) references users(id) on delete cascade
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS support_tickets (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                user_name VARCHAR(100),
                user_email VARCHAR(100),
                subject VARCHAR(255),
                status VARCHAR(20) DEFAULT 'Open',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ticket_messages (
                id INT AUTO_INCREMENT PRIMARY KEY,
                ticket_id INT,
                sender_role VARCHAR(20),
                message TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (ticket_id) REFERENCES support_tickets(id) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS mechanic_bookings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                mechanic_id INT,
                mechanic_name VARCHAR(100),
                user_name VARCHAR(100),
                user_phone VARCHAR(50),
                booking_date DATE,
                booking_time VARCHAR(50),
                status VARCHAR(50) DEFAULT 'Pending', 
                amount DECIMAL(10, 2) DEFAULT 100.00,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (mechanic_id) REFERENCES mechanics(id) ON DELETE CASCADE
            )
        """)

        
        
        # --- TEST DRIVES TABLE (UPDATED) ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_drives (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                car_id INT,
                showroom_id INT, -- Added to fix data leakage
                car_model VARCHAR(100),
                showroom_name VARCHAR(100),
                user_name VARCHAR(100),
                user_phone VARCHAR(50),
                preferred_date DATE,
                preferred_time VARCHAR(50),
                status VARCHAR(50) DEFAULT 'Pending',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # --- SUPPORT TABLES ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS support_tickets (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                user_role VARCHAR(50),
                user_name VARCHAR(100),
                subject VARCHAR(255),
                status VARCHAR(50) DEFAULT 'Open',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS support_messages (
                id INT AUTO_INCREMENT PRIMARY KEY,
                ticket_id INT,
                sender_role VARCHAR(50),
                message TEXT,
                attachment_type VARCHAR(20) DEFAULT 'text',
                attachment_data LONGTEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (ticket_id) REFERENCES support_tickets(id) ON DELETE CASCADE
            )
        """)
        
        # --- AUTO-PATCH (Fix Missing Columns) ---
        print("   > Checking for schema updates...", flush=True)
        try:
            # 1. Patch Users Table
            cursor.execute("SHOW COLUMNS FROM users LIKE 'email'")
            if not cursor.fetchone():
                cursor.execute("ALTER TABLE users ADD COLUMN email VARCHAR(100)")
            
            # 2. Patch Mechanics Table
            cursor.execute("SHOW COLUMNS FROM mechanics LIKE 'email'")
            if not cursor.fetchone():
                cursor.execute("ALTER TABLE mechanics ADD COLUMN email VARCHAR(100)")

            # 3. Patch Mechanic Bookings Table
            cols_mech = [('mechanic_name', 'VARCHAR(100)'), ('user_name', 'VARCHAR(100)'), ('user_phone', 'VARCHAR(50)')]
            for col_name, col_type in cols_mech:
                cursor.execute(f"SHOW COLUMNS FROM mechanic_bookings LIKE '{col_name}'")
                if not cursor.fetchone():
                    cursor.execute(f"ALTER TABLE mechanic_bookings ADD COLUMN {col_name} {col_type}")
            
            # 4. Patch Rental Bookings Table
            cols_rent = [
                ('user_name', 'VARCHAR(100)'), 
                ('user_phone', 'VARCHAR(50)'),
                ('agency_name', 'VARCHAR(100)'),
                ('vehicle_model', 'VARCHAR(100)'),
                ('days', 'INT'),
                ('start_date', 'DATE'),
                ('payment_mode', 'VARCHAR(50)'),
                ('status', 'VARCHAR(50)')
            ]
            for col_name, col_type in cols_rent:
                cursor.execute(f"SHOW COLUMNS FROM bookings LIKE '{col_name}'")
                if not cursor.fetchone():
                    cursor.execute(f"ALTER TABLE bookings ADD COLUMN {col_name} {col_type}")

            # 5. Patch Showrooms Table
            cols_showroom = [('opening_time', 'VARCHAR(50)'), ('closing_time', 'VARCHAR(50)')]
            for col_name, col_type in cols_showroom:
                cursor.execute(f"SHOW COLUMNS FROM showrooms LIKE '{col_name}'")
                if not cursor.fetchone():
                    cursor.execute(f"ALTER TABLE showrooms ADD COLUMN {col_name} {col_type} DEFAULT '09:00 AM'")

            # 6. Patch Rental Partners Table
            for col_name, col_type in cols_showroom:
                cursor.execute(f"SHOW COLUMNS FROM rental_partners LIKE '{col_name}'")
                if not cursor.fetchone():
                    cursor.execute(f"ALTER TABLE rental_partners ADD COLUMN {col_name} {col_type} DEFAULT '09:00 AM'")
            
            # 7. Patch Reviews Table
            cursor.execute("SHOW COLUMNS FROM reviews LIKE 'type'")
            if not cursor.fetchone():
                print("   > Patching Reviews Table...", flush=True)
                try:
                    cursor.execute("ALTER TABLE reviews MODIFY mechanic_id INT NULL")
                except: pass
                cursor.execute("ALTER TABLE reviews ADD COLUMN type VARCHAR(50) DEFAULT 'mechanic'")
                cursor.execute("ALTER TABLE reviews ADD COLUMN ref_id INT")
                cursor.execute("UPDATE reviews SET ref_id = mechanic_id WHERE mechanic_id IS NOT NULL")
            else:
                try: cursor.execute("ALTER TABLE reviews MODIFY mechanic_id INT NULL")
                except: pass
            
            # 8. Patch Service Centers Table
            cols_svc = [
                ('state', 'VARCHAR(100)'), 
                ('district', 'VARCHAR(100)'),
                ('opening_time', 'VARCHAR(50)'),
                ('closing_time', 'VARCHAR(50)'),
                ('lunch_break', 'VARCHAR(50)'),
                ('working_days', 'VARCHAR(100)'),
                ('latitude', 'DECIMAL(10, 8)'),
                ('longitude', 'DECIMAL(11, 8)')
            ]
            for col_name, col_type in cols_svc:
                cursor.execute(f"SHOW COLUMNS FROM service_centers LIKE '{col_name}'")
                if not cursor.fetchone():
                    cursor.execute(f"ALTER TABLE service_centers ADD COLUMN {col_name} {col_type}")

            # 9. Patch Service Appointments Table
            cols_appt = [
                ('user_id', 'INT'),
                ('customer_email', 'VARCHAR(100)'),
                ('pickup_drop', 'VARCHAR(20) DEFAULT "No"'),
                ('pickup_address', 'TEXT'),
                ('pickup_lat', 'DECIMAL(10, 8)'),
                ('pickup_lng', 'DECIMAL(11, 8)')
            ]
            for col_name, col_type in cols_appt:
                cursor.execute(f"SHOW COLUMNS FROM showroom_appointments LIKE '{col_name}'")
                if not cursor.fetchone():
                    cursor.execute(f"ALTER TABLE showroom_appointments ADD COLUMN {col_name} {col_type}")

            # 10. Patch Support Messages Table
            cols_support = [('attachment_type', 'VARCHAR(20) DEFAULT "text"'), ('attachment_data', 'LONGTEXT')]
            for col_name, col_type in cols_support:
                cursor.execute(f"SHOW COLUMNS FROM support_messages LIKE '{col_name}'")
                if not cursor.fetchone():
                    cursor.execute(f"ALTER TABLE support_messages ADD COLUMN {col_name} {col_type}")

            # 11. Patch Test Drives Table
            cursor.execute("SHOW COLUMNS FROM test_drives LIKE 'showroom_id'")
            if not cursor.fetchone():
                cursor.execute("ALTER TABLE test_drives ADD COLUMN showroom_id INT")
                cursor.execute("UPDATE test_drives t JOIN cars_for_sale c ON t.car_id = c.id SET t.showroom_id = c.showroom_id WHERE t.showroom_id IS NULL")

            # 10. Patch Support Messages Table
            cursor.execute("SHOW COLUMNS FROM support_tickets LIKE 'status'")
            if not cursor.fetchone():
                cursor.execute("ALTER TABLE support_tickets ADD COLUMN status VARCHAR(20) DEFAULT 'Open'")
                
        except Exception as e:
            print(f"   > Schema Update Error: {e}", flush=True)

        # --- ADMIN TABLE (Requested by User) ---
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admin (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100),
                email VARCHAR(100) UNIQUE,
                contact VARCHAR(50),
                password VARCHAR(255),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # ---------------------------------------

        conn.commit()
        print("--- [STARTUP] Database initialized successfully! ---", flush=True)
    except Exception as e:
        print(f"--- [STARTUP] Database Error: {e} ---", flush=True)
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()

# Initialize DB on startup
# init_db() # Moved to if __name__ == "__main__" block to prevent run on import

# ================= AUTH ROUTES =================

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    contact = data.get('contact', '').strip().lower() # Can be email or phone
    password = data.get('password', '').strip()
    role_intent = data.get('role', 'user') # 'admin' or 'user' (optional hint)

    if not contact or not password:
        return jsonify({"error": "Missing credentials"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        user = None
        
        # 1. Check ADMIN table if intent is admin
        if role_intent == 'admin':
            print(f" [LOGIN] Checking ADMIN table for: {contact}", flush=True)
            cursor.execute("SELECT * FROM admin WHERE email=%s OR contact=%s", (contact, contact))
            admin_user = cursor.fetchone()
            
            if admin_user:
                # Direct Password Check (Add Hashing later if needed)
                if admin_user['password'] == password: 
                    return jsonify({
                        "message": "Login Successful",
                        "user_id": admin_user['id'],
                        "name": admin_user['name'],
                        "role": "admin",
                        "email": admin_user['email']
                    }), 200
                else:
                    return jsonify({"error": "Invalid Admin Credentials"}), 401
            # If not found in admin table, fall through to check main users table? 
            # User requested "admin table only". So fail here?
            # Let's be strict for admin.
            return jsonify({"error": "Admin account not found"}), 404

        # 2. Check partner or regular user tables based on role
        if role_intent == 'seller':
            query = "SELECT * FROM showrooms WHERE (contact=%s OR email=%s)"
        elif role_intent == 'mechanic':
            query = "SELECT * FROM mechanics WHERE (contact=%s OR email=%s)"
        elif role_intent == 'rental':
            query = "SELECT * FROM rental_partners WHERE (contact=%s OR email=%s)"
        else:
            query = "SELECT * FROM users WHERE (contact=%s OR email=%s)"

        cursor.execute(query, (contact, contact))
        user = cursor.fetchone()

        if user:
            # Check password
            if user['password'] == password:
                return jsonify({
                    "message": "Login Successful", 
                    "user_id": user['id'], 
                    "role": user.get('role', role_intent),
                    "name": user.get('name', user.get('showroom_name', user.get('agency_name', 'User'))),
                    "email": user.get('email', ''),
                    "contact": user.get('contact', '')
                }), 200
            else:
                return jsonify({"error": "Incorrect password"}), 401
        
        return jsonify({"error": "User not found"}), 404

    except Exception as e:
        print(f"Login Error: {e}", flush=True)
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('name')
    contact = data.get('contact', '').strip().lower()
    email = data.get('email', '').strip().lower()
    password = data.get('password')
    role = data.get('role', 'user') # 'user', 'mechanic', 'admin', 'showroom', 'rental'

    if not all([name, contact, password]):
        return jsonify({"error": "Missing required fields"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # --- ADMIN REGISTRATION (New Table) ---
        if role == 'admin':
            # Check for existing admin
            cursor.execute("SELECT * FROM admin WHERE email=%s OR contact=%s", (email, contact))
            if cursor.fetchone():
                return jsonify({"error": "Admin account already exists with this email/contact"}), 400
            
            # Insert into ADMIN table
            cursor.execute("INSERT INTO admin (name, email, contact, password) VALUES (%s, %s, %s, %s)", 
                           (name, email, contact, password)) # Note: In production, hash this password!
            conn.commit()
            uid = cursor.lastrowid
            return jsonify({"message": "Admin Registered Successfully", "user_id": uid, "role": "admin"}), 201
        
        # --- REGULAR USER/PARTNER REGISTRATION ---
        else:
            # Determine table based on role
            table = 'users'
            if role == 'mechanic': table = 'mechanics'
            elif role == 'rental': table = 'rental_partners'
            elif role == 'seller': table = 'showrooms'
            
            # Check for existing user
            cursor.execute(f"SELECT id FROM {table} WHERE contact = %s OR email = %s", (contact, email))
            if cursor.fetchone(): 
                return jsonify({"error": "User already exists with this contact/email"}), 400

            # Insert based on table type
            if table == 'mechanics':
                query = f"INSERT INTO {table} (name, contact, password, role, approval_status, email) VALUES (%s, %s, %s, %s, 'Pending', %s)"
                cursor.execute(query, (name, contact, password, role, email))
            elif table == 'showrooms':
                showroom_name = data.get('showroom_name') or f"{name}'s Showroom"
                query = f"INSERT INTO showrooms (name, contact, password, role, email, showroom_name, city, state, district, latitude, longitude) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
                cursor.execute(query, (name, contact, password, role, email, showroom_name, data.get('city'), data.get('state'), data.get('district'), data.get('latitude'), data.get('longitude')))
            elif table == 'rental_partners':
                query = f"INSERT INTO {table} (name, contact, password, role, approval_status, email) VALUES (%s, %s, %s, %s, 'Pending', %s)"
                cursor.execute(query, (name, contact, password, role, email))
            else:
                # Regular user
                query = f"INSERT INTO {table} (name, contact, password, role, email) VALUES (%s, %s, %s, %s, %s)"
                cursor.execute(query, (name, contact, password, role, email))
                
            conn.commit()
            uid = cursor.lastrowid
            return jsonify({"message": "Registered Successfully", "user_id": uid, "role": role}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# ================= NEW: USER AGGREGATED ACTIVITY =================
@app.route('/api/user/my_activity', methods=['GET'])
def get_user_activity():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'User ID required'}), 400
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    response_data = {'rentals': [], 'services': [], 'mechanics': []}
    cursor = conn.cursor(dictionary=True)
    
    try:
        # 1. Rentals (bookings table)
        cursor.execute("""
            SELECT b.*, v.model as vehicle_name, r.agency_name 
            FROM bookings b 
            LEFT JOIN vehicles v ON b.vehicle_id = v.id 
            LEFT JOIN rental_partners r ON v.partner_id = r.id
            WHERE b.user_id = %s ORDER BY b.created_at DESC
        """, (user_id,))
        response_data['rentals'] = cursor.fetchall()
        
        # 2. Mechanics (mechanic_bookings table)
        cursor.execute("""
            SELECT mb.*, m.shop_name 
            FROM mechanic_bookings mb 
            LEFT JOIN mechanics m ON mb.mechanic_id = m.id 
            WHERE mb.user_id = %s ORDER BY mb.created_at DESC
        """, (user_id,))
        response_data['mechanics'] = cursor.fetchall()
        
        # 3. Services (showroom_appointments table)
        # We need to find the user's email/phone first because appointments don't always have user_id
        cursor.execute("SELECT email, contact FROM users WHERE id = %s", (user_id,))
        user_info = cursor.fetchone()
        
        if user_info:
            email = user_info['email']
            contact = user_info['contact']
            
            cursor.execute("""
                SELECT sa.*, ssc.name as center_name 
                FROM showroom_appointments sa 
                LEFT JOIN service_centers ssc ON sa.center_id = ssc.id 
                WHERE sa.customer_email = %s OR sa.customer_phone = %s
                ORDER BY sa.created_at DESC
            """, (email, contact))
            response_data['services'] = cursor.fetchall()
        
        return jsonify(response_data)
    except Exception as e:
        print(f"Activity Error: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()


# ================= NEW: USER INDIVIDUAL BOOKING ENDPOINTS =================


@app.route('/api/user/bookings', methods=['GET'])
def fetch_user_rentals():
    user_id = request.args.get('user_id')
    if not user_id: return jsonify([]), 400
    conn = get_db_connection()
    if not conn: return jsonify([]), 500
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT b.*, v.model as vehicle_model, r.agency_name, v.image 
            FROM bookings b 
            LEFT JOIN vehicles v ON b.vehicle_id = v.id 
            LEFT JOIN rental_partners r ON v.partner_id = r.id
            WHERE b.user_id = %s ORDER BY b.created_at DESC
        """, (user_id,))
        return jsonify(cursor.fetchall())
    except Exception as e:
        print(f"Error fetching rentals: {e}")
        return jsonify([]), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/user/mechanic_bookings', methods=['GET'])
def fetch_user_mechanic_bookings():
    user_id = request.args.get('user_id')
    if not user_id: return jsonify([]), 400
    conn = get_db_connection()
    if not conn: return jsonify([]), 500
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT mb.*, m.shop_name as mechanic_name 
            FROM mechanic_bookings mb 
            LEFT JOIN mechanics m ON mb.mechanic_id = m.id 
            WHERE mb.user_id = %s ORDER BY mb.created_at DESC
        """, (user_id,))
        return jsonify(cursor.fetchall())
    except Exception as e:
        print(f"Error fetching mechanic bookings: {e}")
        return jsonify([]), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/user/test_drives', methods=['GET'])
def fetch_user_test_drives():
    user_id = request.args.get('user_id')
    if not user_id: return jsonify([]), 400
    conn = get_db_connection()
    if not conn: return jsonify([]), 500
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT t.*, s.showroom_name 
            FROM test_drives t
            LEFT JOIN showrooms s ON t.showroom_id = s.id
            WHERE t.user_id = %s ORDER BY t.created_at DESC
        """, (user_id,))
        return jsonify(cursor.fetchall())
    except Exception as e:
        print(f"Error fetching test drives: {e}")
        return jsonify([]), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/user/service_appointments', methods=['GET'])
def fetch_user_service_appointments():
    user_id = request.args.get('user_id')
    if not user_id: return jsonify([]), 400
    conn = get_db_connection()
    if not conn: return jsonify([]), 500
    cursor = conn.cursor(dictionary=True)
    try:
        # Get user contact to link appointments (since some might not have user_id if booked via guest flow, though here we enforce login)
        cursor.execute("SELECT email, contact FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        if not user: return jsonify([])
        
        cursor.execute("""
            SELECT sa.*, ssc.name as center_name 
            FROM showroom_appointments sa 
            LEFT JOIN service_centers ssc ON sa.center_id = ssc.id 
            WHERE sa.user_id = %s OR sa.customer_phone = %s OR sa.customer_email = %s
            ORDER BY sa.created_at DESC
        """, (user_id, user['contact'], user['email']))
        return jsonify(cursor.fetchall())
    except Exception as e:
        print(f"Error fetching service appointments: {e}")
        return jsonify([]), 500
    finally:
        cursor.close()
        conn.close()
@app.route('/api/chat', methods=['POST'])
def chat_with_ai():
    data = request.json
    user_message = data.get('message')

    if not GEMINI_API_KEY or "YOUR_GEMINI" in GEMINI_API_KEY:
        return jsonify({'reply': "I'm currently offline (API Key not configured). Please tell the admin to update app.py."}), 200

    url = GEMINI_API_URL
    
    headers = {
        'Content-Type': 'application/json'
    }
    
    payload = {
        "contents": [{
            "parts": [{
                "text": f"You are 'CarBot', a helpful automotive assistant for the CarTrade website. You help users with buying cars, booking rentals, finding mechanics, and service appointments. Keep answers concise and friendly. User asks: {user_message}"
            }]
        }]
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        
        if response.status_code != 200:
            return jsonify({'reply': f"AI Error ({response.status_code}): {response.text}"}), 200

        result = response.json()
        
        if 'candidates' in result and result['candidates']:
            bot_reply = result['candidates'][0]['content']['parts'][0]['text']
        else:
            bot_reply = "I couldn't generate a response. Please try again."

        return jsonify({'reply': bot_reply})
        
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return jsonify({'reply': "Sorry, I'm having trouble connecting to the AI server right now."})

# ================= NEW: SELLER DASHBOARD ENDPOINTS =================


# 1. Inventory Management
@app.route('/api/seller/inventory', methods=['GET', 'POST', 'PUT', 'DELETE'])
def api_manage_seller_inventory():
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(dictionary=True)
    
    try:
        if request.method == 'GET':
            sid = request.args.get('showroom_id')
            if not sid: return jsonify([]), 400
            cursor.execute("SELECT * FROM cars_for_sale WHERE showroom_id = %s ORDER BY created_at DESC", (sid,))
            return jsonify(cursor.fetchall())
            
        elif request.method == 'POST':
            d = request.json
            cursor.execute("""
                INSERT INTO cars_for_sale (showroom_id, make, model, year, price, fuel_type, transmission, km_driven, description, image, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Available')
            """, (d['showroom_id'], d['make'], d['model'], d['year'], d['price'], d['fuel_type'], d['transmission'], d.get('km_driven', 0), d.get('description', ''), d.get('image', '')))
            conn.commit()
            return jsonify({"message": "Car Added"}), 201
            
        elif request.method == 'PUT':
            d = request.json
            cursor.execute("""
                UPDATE cars_for_sale SET make=%s, model=%s, year=%s, price=%s, fuel_type=%s, transmission=%s, km_driven=%s, description=%s, image=%s WHERE id=%s
            """, (d['make'], d['model'], d['year'], d['price'], d['fuel_type'], d['transmission'], d.get('km_driven', 0), d.get('description', ''), d.get('image', ''), d['id']))
            conn.commit()
            return jsonify({"message": "Car Updated"}), 200
            
        elif request.method == 'DELETE':
            cid = request.args.get('id')
            cursor.execute("DELETE FROM cars_for_sale WHERE id = %s", (cid,))
            conn.commit()
            return jsonify({"message": "Car Deleted"}), 200
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()



# 3. Service Appointments


# 4. Test Drives
@app.route('/api/seller/test_drives', methods=['GET'])
def api_get_seller_test_drives():
    sid = request.args.get('showroom_id')
    if not sid: return jsonify([]), 400
    
    conn = get_db_connection()
    if not conn: return jsonify([]), 500
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM test_drives WHERE showroom_id = %s ORDER BY created_at DESC", (sid,))
        return jsonify(cursor.fetchall())
    finally:
        cursor.close()
        conn.close()

@app.route('/api/seller/test_drive/status', methods=['POST'])
def api_update_test_drive_status():
    d = request.json
    conn = get_db_connection()
    if not conn: return jsonify([]), 500
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE test_drives SET status = %s WHERE id = %s", (d['status'], d['test_drive_id']))
        conn.commit()
        return jsonify({"message": "Updated"}), 200
    finally:
        cursor.close()
        conn.close()

# 5. Branches
@app.route('/api/seller/branches', methods=['GET', 'POST', 'DELETE'])
def api_manage_seller_branches():
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(dictionary=True)
    
    try:
        if request.method == 'GET':
            sid = request.args.get('showroom_id')
            cursor.execute("SELECT * FROM showroom_branches WHERE showroom_id = %s", (sid,))
            return jsonify(cursor.fetchall())
            
        elif request.method == 'POST':
            d = request.json
            cursor.execute("""
                INSERT INTO showroom_branches (showroom_id, branch_name, city, state, district, address, latitude, longitude, contact_number)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (d['showroom_id'], d['branch_name'], d['city'], d['state'], d['district'], d['address'], d['latitude'], d['longitude'], d['contact_number']))
            conn.commit()
            return jsonify({"message": "Branch Added"}), 201
            
        elif request.method == 'DELETE':
            cursor.execute("DELETE FROM showroom_branches WHERE id = %s", (request.args.get('id'),))
            conn.commit()
            return jsonify({"message": "Deleted"}), 200
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()







# ================= REVIEWS =================

@app.route('/api/reviews', methods=['GET', 'POST'])
def handle_reviews():
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        if request.method == 'GET':
            # Support both old mechanic_id and new type/ref_id params
            mech_id = request.args.get('mechanic_id')
            ref_id = request.args.get('ref_id')
            review_type = request.args.get('type')

            if mech_id:
                # Old style
                cursor.execute("SELECT * FROM reviews WHERE mechanic_id = %s ORDER BY created_at DESC", (mech_id,))
            elif ref_id and review_type:
                # New style
                cursor.execute("SELECT * FROM reviews WHERE ref_id = %s AND type = %s ORDER BY created_at DESC", (ref_id, review_type))
            else:
                return jsonify({"reviews": [], "average_rating": 0}), 200

            reviews = cursor.fetchall()
            avg = 0
            if reviews:
                total = sum(r['rating'] for r in reviews)
                avg = round(total / len(reviews), 1)
            return jsonify({"reviews": reviews, "average_rating": avg}), 200

        elif request.method == 'POST':
            data = request.json
            user_name = data.get('user_name') or 'Anonymous'
            rating = data.get('rating')
            comment = data.get('comment')
            review_type = data.get('type') or 'mechanic'
            ref_id = data.get('ref_id')

            # Backward compatibility for mechanics
            mechanic_id = ref_id if review_type == 'mechanic' else None

            # IMPORTANT: Ensure mechanic_id is None if not a mechanic review
            query = """
                INSERT INTO reviews (mechanic_id, user_name, rating, comment, type, ref_id)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (mechanic_id, user_name, rating, comment, review_type, ref_id))
            conn.commit()
            return jsonify({"message": "Review added successfully!"}), 201

    except Exception as e:
        print(f"Review Error: {str(e)}") # Log error to console for debugging
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/rental/reviews', methods=['GET'])
def get_rental_reviews():
    partner_id = request.args.get('partner_id')
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Connection Failed"}), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        # Fetch reviews linked to vehicles owned by this partner
        query = """
            SELECT r.*, v.model as vehicle_name 
            FROM reviews r
            JOIN vehicles v ON r.ref_id = v.id
            WHERE r.type = 'rental' AND v.partner_id = %s
            ORDER BY r.created_at DESC
        """
        cursor.execute(query, (partner_id,))
        reviews = cursor.fetchall()
        
        # Calculate Average Rating
        avg_rating = 0
        if reviews:
            total_stars = sum(r['rating'] for r in reviews)
            avg_rating = round(total_stars / len(reviews), 1)

        return jsonify({"reviews": reviews, "average_rating": avg_rating}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/seller/reviews', methods=['GET'])
def get_seller_reviews():
    showroom_id = request.args.get('showroom_id')
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Connection Failed"}), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        # Fetch reviews linked to the showroom directly
        query = """
            SELECT * FROM reviews 
            WHERE type = 'showroom' AND ref_id = %s
            ORDER BY created_at DESC
        """
        cursor.execute(query, (showroom_id,))
        reviews = cursor.fetchall()
        
        # Calculate Average Rating
        avg_rating = 0
        if reviews:
            total_stars = sum(r['rating'] for r in reviews)
            avg_rating = round(total_stars / len(reviews), 1)

        return jsonify({"reviews": reviews, "average_rating": avg_rating}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()



# ================= MECHANIC BOOKING ROUTES =================

@app.route('/api/mechanic/book', methods=['POST'])
def book_mechanic_appointment():
    data = request.json
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(buffered=True)
    try:
        query = """
            INSERT INTO mechanic_bookings 
            (user_id, mechanic_id, mechanic_name, user_name, user_phone, booking_date, booking_time, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'Pending')
        """
        values = (
            data.get('user_id'), 
            data.get('mechanic_id'),
            data.get('mechanic_name'),
            data.get('user_name'),
            data.get('user_phone'),
            data.get('booking_date'),
            data.get('booking_time')
        )
        cursor.execute(query, values)
        conn.commit()

        # --- EMAIL NOTIFICATION TO MECHANIC ---
        try:
            cursor.execute("SELECT email FROM mechanics WHERE id = %s", (data.get('mechanic_id'),))
            mech_email_res = cursor.fetchone()
            if mech_email_res:
                mech_email = mech_email_res[0]
                subject = "New Booking Request Received"
                body = f"""Hello Mechanic,

You have received a new appointment request.

Customer: {data.get('user_name')}
Phone: {data.get('user_phone')}
Date: {data.get('booking_date')}
Time: {data.get('booking_time')}

Please login to your portal to Approve or Reject this request.

Regards,
CarTrade Team
"""
                send_email_notification(mech_email, subject, body)
        except Exception as mail_err:
            print(f"Mail Error: {mail_err}")
            
        # --- EMAIL RECEIPT TO USER ---
        try:
            cursor.execute("SELECT email FROM users WHERE id = %s", (data.get('user_id'),))
            user_data = cursor.fetchone()
            if user_data and user_data[0]:
                user_email = user_data[0]
                user_subject = f"Payment Receipt: {data.get('mechanic_name')}"
                txn = data.get('txn_id', 'N/A')
                amt = data.get('amount', 99)
                user_body = f"""Hello {data.get('user_name')},

Thank you for your booking! This email serves as your official payment receipt.

-------------------------------------------------
RECEIPT INVOICE
-------------------------------------------------
Transaction ID: {txn}
Service Name: Mechanic Appointment
Mechanic: {data.get('mechanic_name')}
Date: {data.get('booking_date')}
Time: {data.get('booking_time')}
Total Paid: RS {amt}
Payment Mode: Online
Status: Paid / Booking Pending Approval
-------------------------------------------------

You can track the approval status in your dashboard under 'My Bookings'.

Regards,
CarTrade Team"""
                send_email_notification(user_email, user_subject, user_body)
        except Exception as e:
            print(f"User Receipt Email Error (Mechanic): {e}")
        
        return jsonify({"message": "Appointment Request Sent! Waiting for Mechanic Approval."}), 201
    except mysql.connector.Error as err:
        if err.errno == 1452: 
            return jsonify({"error": "User or Mechanic not found. Please log out and log in again."}), 400
        return jsonify({"error": f"DB Error: {err.errno} ({err.sqlstate}): {err.msg}"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/mechanic/bookings', methods=['GET'])
def get_mechanic_appointments():
    # For Mechanic Dashboard
    mech_id = request.args.get('mechanic_id')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        cursor.execute("SELECT * FROM mechanic_bookings WHERE mechanic_id = %s ORDER BY created_at DESC", (mech_id,))
        return jsonify(cursor.fetchall()), 200
    except:
        return jsonify([]), 200
    finally:
        cursor.close()
        conn.close()

@app.route('/api/user/mechanic_bookings', methods=['GET'])
def get_user_mechanic_bookings():
    user_id = request.args.get('user_id')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        # UPDATED QUERY to fetch location info from mechanics table
        cursor.execute("""
            SELECT mb.*, m.latitude, m.longitude, m.address, m.city
            FROM mechanic_bookings mb
            LEFT JOIN mechanics m ON mb.mechanic_id = m.id
            WHERE mb.user_id = %s 
            ORDER BY mb.created_at DESC
        """, (user_id,))
        return jsonify(cursor.fetchall()), 200
    except:
        return jsonify([]), 200
    finally:
        cursor.close()
        conn.close()

@app.route('/api/mechanic/booking/status', methods=['POST'])
def update_booking_status():
    data = request.json
    booking_id = data.get('booking_id')
    status = data.get('status')
    
    conn = get_db_connection()
    cursor = conn.cursor(buffered=True)
    try:
        cursor.execute("UPDATE mechanic_bookings SET status = %s WHERE id = %s", (status, booking_id))
        conn.commit()

        # --- EMAIL NOTIFICATION TO USER ---
        try:
            # Join with users table to get email
            cursor.execute("""
                SELECT u.email, m.mechanic_name, m.booking_date, m.booking_time 
                FROM mechanic_bookings m 
                JOIN users u ON m.user_id = u.id 
                WHERE m.id = %s
            """, (booking_id,))
            res = cursor.fetchone()
            
            if res:
                user_email, mech_name, b_date, b_time = res
                subject = f"Appointment Update: {status}"
                
                # Custom body based on status
                if status == 'Approved':
                    body = f"""Hello,

Your appointment with {mech_name} for {b_date} at {b_time} has been Approved.

Please pay 100 rupees for booking confirm.

Status: {status}

Regards,
CarTrade Team
"""
                else:
                    body = f"""Hello,

Your appointment with {mech_name} for {b_date} at {b_time} has been {status}.

Status: {status}

Regards,
CarTrade Team
"""
                send_email_notification(user_email, subject, body)
        except Exception as mail_err:
            print(f"Mail Error: {mail_err}")

        return jsonify({"message": f"Booking {status}"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/user/booking/pay', methods=['POST'])
def pay_booking():
    data = request.json
    booking_id = data.get('booking_id')
    
    conn = get_db_connection()
    cursor = conn.cursor(buffered=True)
    try:
        cursor.execute("UPDATE mechanic_bookings SET status = 'Paid' WHERE id = %s", (booking_id,))
        # Send Email
        cursor.execute("""
            SELECT u.email as user_email, mb.mechanic_name, mb.booking_date, mb.booking_time 
            FROM mechanic_bookings mb 
            LEFT JOIN users u ON mb.user_id = u.id 
            WHERE mb.id = %s
        """, (booking_id,))
        b_data = cursor.fetchone()
        
        if b_data and b_data.get('user_email'):
            user_email = b_data['user_email']
            mech_name = b_data['mechanic_name']
            b_date = b_data['booking_date']
            b_time = b_data['booking_time']
            subject = "Booking Confirmed - Payment Received"
            body = f"""Hello,

Your payment for the appointment with {mech_name} on {b_date} at {b_time} has been successfully processed.
Your booking is now confirmed.

Regards,
CarTrade Team
"""
            send_email_notification(user_email, subject, body)

        conn.commit()
        return jsonify({"message": "Payment Successful! Booking Confirmed."}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# ================= EXISTING ROUTES =================

# Used Cars Public Route (Actually New Cars from Showroom)
@app.route('/api/used-cars', methods=['GET'])
def get_public_used_cars():
    conn = get_db_connection()
    if not conn: return jsonify([]), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        # FIX: Include both 'Available' and NULL status (for legacy data)
        cursor.execute("""
            SELECT c.*, s.showroom_name, s.city, s.contact as seller_contact, 
                   s.email, s.address, s.latitude, s.longitude, 
                   s.opening_time, s.closing_time
            FROM cars_for_sale c 
            JOIN showrooms s ON c.showroom_id = s.id 
            WHERE (c.status = 'Available' OR c.status IS NULL)
            ORDER BY c.created_at DESC
        """)
        return jsonify(cursor.fetchall()), 200
    finally:
        cursor.close()
        conn.close()

# SELLER / SHOWROOM ROUTES
@app.route('/api/seller/profile', methods=['GET', 'POST'])
def seller_profile():
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        if request.method == 'GET':
            user_id = request.args.get('user_id')
            cursor.execute("SELECT * FROM showrooms WHERE id = %s", (user_id,))
            profile = cursor.fetchone()
            return jsonify(profile) if profile else (jsonify({"error": "Not found"}), 404)

        elif request.method == 'POST':
            data = request.json
            user_id = data.get('user_id')
            
            def safe_float(val):
                try: return float(val) if val and str(val).strip() != '' else None
                except: return None

            query = """
                UPDATE showrooms 
                SET showroom_name=%s, city=%s, state=%s, district=%s, address=%s, gst_number=%s, 
                    latitude=%s, longitude=%s, logo_image=COALESCE(%s, logo_image)
                WHERE id=%s
            """
            values = (
                data.get('showroom_name'), data.get('city'), data.get('state'), data.get('district'),
                data.get('address'), data.get('gst_number'),
                safe_float(data.get('latitude')), safe_float(data.get('longitude')),
                data.get('logo_image'), 
                user_id
            )
            cursor.execute(query, values)
            conn.commit()
            return jsonify({"message": "Profile updated"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/seller/inventory', methods=['GET', 'POST', 'PUT', 'DELETE'])
def seller_inventory():
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        if request.method == 'GET':
            showroom_id = request.args.get('showroom_id')
            if showroom_id:
                cursor.execute("SELECT * FROM cars_for_sale WHERE showroom_id = %s ORDER BY created_at DESC", (showroom_id,))
            else:
                cursor.execute("SELECT c.*, s.showroom_name, s.city FROM cars_for_sale c JOIN showrooms s ON c.showroom_id = s.id WHERE c.status = 'Available'")
            return jsonify(cursor.fetchall()), 200

        elif request.method == 'POST':
            data = request.json
            # --- FIX: Explicitly set status to 'Available' ---
            query = """
                INSERT INTO cars_for_sale (showroom_id, make, model, year, price, fuel_type, transmission, km_driven, ownership, description, image, status) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Available')
            """
            values = (
                data.get('showroom_id'), data.get('make'), data.get('model'), data.get('year'), 
                data.get('price'), data.get('fuel_type'), data.get('transmission'), 
                data.get('km_driven'), data.get('ownership'), data.get('description'), data.get('image')
            )
            cursor.execute(query, values)
            conn.commit()
            return jsonify({"message": "Car Added"}), 201
            
        elif request.method == 'PUT':
            data = request.json
            # --- FIX: Use COALESCE to preserve existing status if not sent ---
            query = """
                UPDATE cars_for_sale 
                SET make=%s, model=%s, year=%s, price=%s, fuel_type=%s, transmission=%s, 
                    km_driven=%s, ownership=%s, description=%s, status=COALESCE(%s, status), image=COALESCE(%s, image)
                WHERE id=%s
            """
            values = (
                data.get('make'), data.get('model'), data.get('year'), data.get('price'),
                data.get('fuel_type'), data.get('transmission'), data.get('km_driven'),
                data.get('ownership'), data.get('description'), data.get('status'),
                data.get('image'), data.get('id')
            )
            cursor.execute(query, values)
            conn.commit()
            return jsonify({"message": "Car Updated"}), 200

        elif request.method == 'DELETE':
            car_id = request.args.get('id')
            cursor.execute("DELETE FROM cars_for_sale WHERE id = %s", (car_id,))
            conn.commit()
            return jsonify({"message": "Car Deleted"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# RENTAL ROUTES
@app.route('/api/rental/profile', methods=['GET', 'POST'])
def rental_profile_route():
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        if request.method == 'GET':
            user_id = request.args.get('user_id')
            cursor.execute("SELECT * FROM rental_partners WHERE id = %s", (user_id,))
            profile = cursor.fetchone()
            return jsonify(profile) if profile else (jsonify({"error": "Not found"}), 404)

        elif request.method == 'POST':
            data = request.json
            user_id = data.get('user_id')
            query = """
                UPDATE rental_partners 
                SET agency_name=%s, city=%s, state=%s, district=%s, address=%s, latitude=%s, longitude=%s, agency_image=COALESCE(%s, agency_image)
                WHERE id=%s
            """
            values = (data.get('agency_name'), data.get('city'), data.get('state'), data.get('district'), data.get('address'), data.get('latitude'), data.get('longitude'), data.get('agency_image'), user_id)
            cursor.execute(query, values)
            conn.commit()
            return jsonify({"message": "Profile updated"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/rental/vehicles', methods=['GET', 'POST', 'PUT', 'DELETE'])
def rental_vehicles_route():
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        if request.method == 'GET':
            partner_id = request.args.get('partner_id')
            vehicle_type = request.args.get('type')
            
            # Base query selecting extra details for the frontend
            base_query = """
                SELECT v.*, r.agency_name, r.city, r.agency_image, 
                       r.contact, r.email, r.address, 
                       r.opening_time, r.closing_time,
                       r.latitude, r.longitude
                FROM vehicles v 
                JOIN rental_partners r ON v.partner_id = r.id 
                WHERE v.status = 'Available'
            """
            
            if partner_id:
                # Specific partner inventory
                cursor.execute("SELECT * FROM vehicles WHERE partner_id = %s", (partner_id,))
            elif vehicle_type and vehicle_type != 'All':
                cursor.execute(base_query + " AND v.vehicle_type = %s", (vehicle_type,))
            else:
                 cursor.execute(base_query)
            return jsonify(cursor.fetchall()), 200

        elif request.method == 'POST':
            data = request.json
            query = "INSERT INTO vehicles (partner_id, vehicle_type, model, number_plate, fuel_type, transmission, seats, rate_per_day, image) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
            values = (data.get('partner_id'), data.get('vehicle_type'), data.get('model'), data.get('number_plate'), data.get('fuel_type'), data.get('transmission'), data.get('seats'), data.get('rate_per_day'), data.get('image'))
            cursor.execute(query, values)
            conn.commit()
            return jsonify({"message": "Vehicle Added"}), 201
            
        elif request.method == 'PUT':
            data = request.json
            query = """
                UPDATE vehicles 
                SET vehicle_type=%s, model=%s, number_plate=%s, fuel_type=%s, transmission=%s, seats=%s, rate_per_day=%s, image=COALESCE(%s, image)
                WHERE id=%s
            """
            values = (
                data.get('vehicle_type'), data.get('model'), data.get('number_plate'),
                data.get('fuel_type'), data.get('transmission'), data.get('seats'), 
                data.get('rate_per_day'), data.get('image'), data.get('id')
            )
            cursor.execute(query, values)
            conn.commit()
            return jsonify({"message": "Vehicle Updated"}), 200

        elif request.method == 'DELETE':
            vid = request.args.get('id')
            cursor.execute("DELETE FROM vehicles WHERE id = %s", (vid,))
            conn.commit()
            return jsonify({"message": "Vehicle Deleted"}), 200
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# MECHANIC ROUTES
@app.route('/api/mechanic/profile', methods=['GET', 'POST'])
def mechanic_profile():
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        if request.method == 'GET':
            user_id = request.args.get('user_id')
            cursor.execute("SELECT * FROM mechanics WHERE id = %s", (user_id,))
            profile = cursor.fetchone()
            return jsonify(profile) if profile else (jsonify({"error": "Not found"}), 404)

        elif request.method == 'POST':
            data = request.json
            user_id = data.get('user_id')
            
            def safe_float(val): return float(val) if val and str(val).strip() != '' else None
            def safe_int(val): return int(val) if val and str(val).strip() != '' else 0

            query = """
                UPDATE mechanics 
                SET shop_name=%s, city=%s, state=%s, district=%s, pincode=%s, 
                    address=%s, latitude=%s, longitude=%s, certification=%s, 
                    experience=%s, opening_days=%s, opening_time=%s, 
                    closing_time=%s, lunch_break=%s, store_image=COALESCE(%s, store_image),
                    shop_est_date=%s
                WHERE id=%s
            """
            values = (
                data.get('shopName'), data.get('city'), data.get('state'), data.get('district'), data.get('pincode'),
                data.get('address'), safe_float(data.get('latitude')), safe_float(data.get('longitude')), data.get('certification'),
                safe_int(data.get('experience')), data.get('opening_days'), data.get('opening_time'),
                data.get('closing_time'), data.get('lunch_break'), data.get('store_image'),
                data.get('shop_est_date'), user_id
            )
            cursor.execute(query, values)
            conn.commit()
            return jsonify({"message": "Profile updated"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/mechanic/shops', methods=['GET', 'POST', 'DELETE'])
def mechanic_shops():
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        if request.method == 'GET':
            mech_id = request.args.get('mechanic_id')
            cursor.execute("SELECT * FROM shops WHERE mechanic_id = %s", (mech_id,))
            return jsonify(cursor.fetchall()), 200

        elif request.method == 'POST':
            data = request.json
            def safe_float(val): 
                try: return float(val) if val and str(val).strip() != '' else None
                except: return None
            def safe_int(val): 
                try: return int(val) if val and str(val).strip() != '' else 0
                except: return 0

            if data.get('shop_id'): 
                 query = """
                    UPDATE shops 
                    SET shop_name=%s, city=%s, state=%s, district=%s, pincode=%s, 
                        address=%s, latitude=%s, longitude=%s, certification=%s, 
                        experience=%s, opening_days=%s, opening_time=%s, 
                        closing_time=%s, lunch_break=%s, store_image=COALESCE(%s, store_image)
                    WHERE id=%s
                """
                 values = (
                    data.get('shopName'), data.get('city'), data.get('state'), data.get('district'), data.get('pincode'),
                    data.get('address'), safe_float(data.get('latitude')), safe_float(data.get('longitude')), data.get('certification'),
                    safe_int(data.get('experience')), data.get('opening_days'), data.get('opening_time'),
                    data.get('closing_time'), data.get('lunch_break'), data.get('store_image'),
                    data.get('shop_id')
                )
                 cursor.execute(query, values)
            else:
                query = """
                    INSERT INTO shops (mechanic_id, shop_name, city, state, district, pincode, address, latitude, longitude, certification, experience, opening_days, opening_time, closing_time, lunch_break, store_image, shop_est_date)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                values = (
                    data.get('user_id'), data.get('shopName'), data.get('city'), data.get('state'), data.get('district'), data.get('pincode'),
                    data.get('address'), safe_float(data.get('latitude')), safe_float(data.get('longitude')), data.get('certification'),
                    safe_int(data.get('experience')), data.get('opening_days'), data.get('opening_time'),
                    data.get('closing_time'), data.get('lunch_break'), data.get('store_image'), data.get('shop_est_date')
                )
                cursor.execute(query, values)
            conn.commit()
            return jsonify({"message": "Shop saved"}), 200

        elif request.method == 'DELETE':
            shop_id = request.args.get('shop_id')
            cursor.execute("DELETE FROM shops WHERE id = %s", (shop_id,))
            conn.commit()
            return jsonify({"message": "Shop deleted"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/mechanic/sos', methods=['GET'])
def mechanic_sos():
    conn = get_db_connection()
    if not conn: return jsonify([]), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        status = request.args.get('status', 'Pending')
        cursor.execute("SELECT * FROM sos_requests WHERE status = %s ORDER BY created_at DESC", (status,))
        return jsonify(cursor.fetchall()), 200
    finally:
        cursor.close()
        conn.close()

@app.route('/api/mechanic/sos/respond', methods=['POST'])
def respond_sos():
    data = request.json
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(buffered=True)
    try:
        cursor.execute("UPDATE sos_requests SET status = %s WHERE id = %s", (data['status'], data['sos_id']))
        conn.commit()
        return jsonify({"message": "Status updated"}), 200
    finally:
        cursor.close()
        conn.close()

@app.route('/api/mechanics/search', methods=['GET'])
def search_mechanics():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        location = request.args.get('location', '').lower()
        query = "SELECT * FROM mechanics WHERE approval_status = 'Approved'"
        if location:
            query += f" AND (LOWER(city) LIKE '%{location}%' OR LOWER(address) LIKE '%{location}%')"
        cursor.execute(query)
        return jsonify(cursor.fetchall()), 200
    finally:
        cursor.close()
        conn.close()

# BOOKING ROUTES (Vehicle Rental)
@app.route('/api/book-vehicle', methods=['POST'])
def book_vehicle():
    data = request.json
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(buffered=True)
    try:
        # 0. Check Availability (Prevent Double Booking)
        vehicle_id = data.get('vehicle_id')
        start_date = data.get('start_date')
        days = int(data.get('days'))

        check_query = """
            SELECT id FROM bookings 
            WHERE vehicle_id = %s 
            AND status IN ('Confirmed', 'Pending', 'Approved')
            AND start_date < DATE_ADD(%s, INTERVAL %s DAY)
            AND DATE_ADD(start_date, INTERVAL days DAY) > %s
        """
        cursor.execute(check_query, (vehicle_id, start_date, days, start_date))
        if cursor.fetchone():
            return jsonify({"error": "Vehicle is unavailable for these dates."}), 409

        # 1. Insert Booking
        query = """
            INSERT INTO bookings (user_id, user_name, user_phone, vehicle_id, vehicle_model, agency_name, start_date, days, total_amount, payment_mode, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Pending')
        """
        values = (
            data.get('user_id'), data.get('user_name'), data.get('user_phone'),
            vehicle_id, data.get('vehicle_model'),
            data.get('agency_name'), start_date, days,
            data.get('total_amount'), data.get('payment_mode')
        )
        cursor.execute(query, values)
        conn.commit()

        # 2. Email Notification to Partner
        cursor.execute("SELECT r.email, r.name FROM vehicles v JOIN rental_partners r ON v.partner_id = r.id WHERE v.id = %s", (vehicle_id,))
        partner_data = cursor.fetchone()
        if partner_data and partner_data[0]:
            send_email_notification(partner_data[0], "New Booking", f"New booking for {data.get('vehicle_model')}. Please check portal.")
        else:
            print(f" [EMAIL WARNING] No partner email found for vehicle_id: {vehicle_id}", flush=True)

        # 3. Email Receipt to User
        try:
            cursor.execute("SELECT email FROM users WHERE id = %s", (data.get('user_id'),))
            user_data = cursor.fetchone()
            if user_data and user_data[0]:
                user_email = user_data[0]
                user_subject = f"Payment Receipt: {data.get('vehicle_model')}"
                txn = data.get('txn_id', 'N/A')
                amt = data.get('amount', data.get('total_amount', 0))
                user_body = f"""Hello {data.get('user_name')},

Thank you for your booking! This email serves as your official payment receipt.

-------------------------------------------------
RECEIPT INVOICE
-------------------------------------------------
Transaction ID: {txn}
Service Name: Car Rental ({data.get('vehicle_model')})
Agency: {data.get('agency_name')}
From: {start_date} (for {days} days)
Total Paid: RS {amt}
Payment Mode: Online
Status: Paid / Booking Pending Approval
-------------------------------------------------

You can track the approval status in your dashboard under 'My Bookings'.

Regards,
CarTrade Team"""
                send_email_notification(user_email, user_subject, user_body)
        except Exception as e:
            print(f"User Receipt Email Error (Rental): {e}")

        return jsonify({"message": "Booking requested. Waiting for approval."}), 201
    except mysql.connector.Error as err:
        return jsonify({"error": f"DB Error: {err.errno} - {err.msg}"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/user/bookings', methods=['GET'])
def get_user_bookings():
    user_id = request.args.get('user_id')
    conn = get_db_connection()
    if not conn: return jsonify([]), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        # UPDATED QUERY to fetch location info
        cursor.execute("""
            SELECT b.*, r.latitude, r.longitude, r.address, r.city
            FROM bookings b
            LEFT JOIN vehicles v ON b.vehicle_id = v.id
            LEFT JOIN rental_partners r ON v.partner_id = r.id
            WHERE b.user_id = %s 
            ORDER BY b.created_at DESC
        """, (user_id,))
        return jsonify(cursor.fetchall()), 200
    finally:
        cursor.close()
        conn.close()

# RENTAL BOOKINGS FOR PARTNER DASHBOARD
@app.route('/api/rental/bookings', methods=['GET'])
def get_rental_bookings():
    partner_id = request.args.get('partner_id')
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Connection Failed"}), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        query = """
            SELECT b.*, 
                   COALESCE(b.user_name, u.name) as user_name, 
                   COALESCE(b.user_phone, u.contact) as user_phone, 
                   u.email as user_email, 
                   v.image as vehicle_image
            FROM bookings b
            JOIN vehicles v ON b.vehicle_id = v.id
            LEFT JOIN users u ON b.user_id = u.id
            WHERE v.partner_id = %s
            ORDER BY b.created_at DESC
        """
        cursor.execute(query, (partner_id,))
        results = cursor.fetchall()
        return jsonify(results), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/rental/booking/status', methods=['POST'])
def update_rental_booking():
    data = request.json
    booking_id = data.get('booking_id')
    status = data.get('status')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        cursor.execute("UPDATE bookings SET status = %s WHERE id = %s", (status, booking_id))
        conn.commit()

        cursor.execute("SELECT b.*, u.email as user_email, COALESCE(b.user_name, u.name) as user_name FROM bookings b LEFT JOIN users u ON b.user_id = u.id WHERE b.id = %s", (booking_id,))
        booking_data = cursor.fetchone()

        if booking_data:
            subject = f"Rental Booking Update: {status}"
            body = f"Hello {booking_data['user_name']},\n\nYour booking for {booking_data['vehicle_model']} is now {status}.\n\nRegards,\nCarTrade Team"
            if booking_data['user_email']:
                send_email_notification(booking_data['user_email'], subject, body)
            else:
                print(f" [EMAIL WARNING] No user email found for booking_id: {booking_id}", flush=True)

        return jsonify({"message": f"Booking {status}"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# TEST DRIVE ROUTES

# 1. BOOK TEST DRIVE (UPDATED WITH EMAIL)
@app.route('/api/book-test-drive', methods=['POST'])
def book_test_drive():
    data = request.json
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(buffered=True, dictionary=True)
    try:
        # Determine showroom_id from car_id
        showroom_id = None
        if data.get('car_id'):
            cursor.execute("SELECT showroom_id FROM cars_for_sale WHERE id = %s", (data.get('car_id'),))
            res = cursor.fetchone()
            if res: showroom_id = res['showroom_id']

        query = """
            INSERT INTO test_drives (user_id, car_id, showroom_id, car_model, showroom_name, user_name, user_phone, preferred_date, preferred_time, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'Pending')
        """
        values = (
            data.get('user_id'), data.get('car_id'), showroom_id, data.get('car_model'),
            data.get('showroom_name'), data.get('user_name'), data.get('user_phone'),
            data.get('preferred_date'), data.get('preferred_time')
        )
        cursor.execute(query, values)
        conn.commit()

        # --- EMAIL TO SHOWROOM ---
        try:
            if showroom_id:
                cursor.execute("SELECT email FROM showrooms WHERE id = %s", (showroom_id,))
                res = cursor.fetchone()
                if res and res['email']:
                    showroom_email = res['email']
                    subject = "New Test Drive Request"
                    body = f"""Hello {data.get('showroom_name')},

You have a new test drive request.

Customer: {data.get('user_name')}
Phone: {data.get('user_phone')}
Vehicle: {data.get('car_model')}
Date: {data.get('preferred_date')}
Time: {data.get('preferred_time')}

Please login to your dashboard to Approve/Reject.

Regards,
CarTrade Team
"""
                    send_email_notification(showroom_email, subject, body)
        except Exception as mail_err:
            print(f"Mail Error: {mail_err}")

        # --- EMAIL RECEIPT TO USER ---
        try:
            cursor.execute("SELECT email FROM users WHERE id = %s", (data.get('user_id'),))
            user_data = cursor.fetchone()
            if user_data and user_data['email']:
                user_email = user_data['email']
                user_subject = f"Payment Receipt: Test Drive ({data.get('car_model')})"
                txn = data.get('txn_id', 'N/A')
                amt = data.get('amount', 0)
                user_body = f"""Hello {data.get('user_name')},

Thank you for your booking! This email serves as your official payment receipt.

-------------------------------------------------
RECEIPT INVOICE
-------------------------------------------------
Transaction ID: {txn}
Service Name: Test Drive Request
Vehicle: {data.get('car_model')}
Showroom: {data.get('showroom_name')}
Date: {data.get('preferred_date')}
Time: {data.get('preferred_time')}
Total Paid: RS {amt} (Free)
Status: Booking Pending Approval
-------------------------------------------------

You can track the approval status in your dashboard under 'My Bookings'.

Regards,
CarTrade Team"""
                send_email_notification(user_email, user_subject, user_body)
        except Exception as e:
            print(f"User Receipt Email Error (Test Drive): {e}")

        return jsonify({"message": "Test Drive Requested Successfully!"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# 2. GET TEST DRIVES FOR SELLER (NEW)
@app.route('/api/seller/test_drives', methods=['GET'])
def get_seller_test_drives():
    showroom_id = request.args.get('showroom_id')
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        # Get showroom name for fallback on old data
        cursor.execute("SELECT showroom_name FROM showrooms WHERE id = %s", (showroom_id,))
        res = cursor.fetchone()
        showroom_name = res['showroom_name'] if res else None

        # Fetch by Showroom ID (Correct) OR fallback to Name if ID is NULL (Legacy data support)
        query = """
            SELECT * FROM test_drives 
            WHERE showroom_id = %s OR (showroom_name = %s AND showroom_id IS NULL)
            ORDER BY created_at DESC
        """
        cursor.execute(query, (showroom_id, showroom_name))
        results = cursor.fetchall()

        return jsonify(results), 200
    finally:
        cursor.close()
        conn.close()

# 3. UPDATE TEST DRIVE STATUS (NEW)
@app.route('/api/seller/test_drive/status', methods=['POST'])
def update_test_drive_status():
    data = request.json
    td_id = data.get('test_drive_id')
    status = data.get('status')
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        cursor.execute("UPDATE test_drives SET status = %s WHERE id = %s", (status, td_id))
        conn.commit()

        # --- EMAIL TO USER ---
        try:
            # Get user info from test_drives joined with users
            cursor.execute("""
                SELECT td.*, u.email 
                FROM test_drives td 
                JOIN users u ON td.user_id = u.id 
                WHERE td.id = %s
            """, (td_id,))
            res = cursor.fetchone()
            
            if res and res['email']:
                user_email = res['email']
                subject = f"Test Drive Update: {status}"
                body = f"""Hello {res['user_name']},

Your test drive request for {res['car_model']} on {res['preferred_date']} has been {status}.

Showroom: {res['showroom_name']}

Regards,
CarTrade Team
"""
                send_email_notification(user_email, subject, body)
        except Exception as mail_err:
            print(f"Mail Error: {mail_err}")

        return jsonify({"message": "Status updated"}), 200
    finally:
        cursor.close()
        conn.close()

# 4. GET USER TEST DRIVES (NEW)
@app.route('/api/user/test_drives', methods=['GET'])
def get_user_test_drives():
    user_id = request.args.get('user_id')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        cursor.execute("SELECT * FROM test_drives WHERE user_id = %s ORDER BY created_at DESC", (user_id,))
        return jsonify(cursor.fetchall()), 200
    finally:
        cursor.close()
        conn.close()


# ADMIN ROUTES


# SOS
@app.route('/api/sos', methods=['POST'])
def create_sos():
    data = request.json
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(buffered=True)
    try:
        user_id = data.get('user_id')
        if user_id == 'Anonymous' or not user_id: user_id = 0
        cursor.execute("INSERT INTO sos_requests (user_id, lat, lng, issue) VALUES (%s, %s, %s, %s)", (user_id, data.get('lat'), data.get('lng'), data.get('issue')))
        conn.commit()
        return jsonify({"message": "SOS Request Sent"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# ================= NEW: SERVICE CENTER ENDPOINTS FOR SELLERS =================

@app.route('/api/seller/service_centers', methods=['GET', 'POST', 'PUT', 'DELETE'])
def seller_service_centers():
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        if request.method == 'GET':
            showroom_id = request.args.get('showroom_id')
            mechanic_id = request.args.get('mechanic_id')

            if showroom_id:
                # Seller fetching own centers
                cursor.execute("SELECT * FROM service_centers WHERE showroom_id = %s ORDER BY created_at DESC", (showroom_id,))
            elif mechanic_id:
                # Mechanic fetching own centers
                cursor.execute("SELECT * FROM service_centers WHERE mechanic_id = %s ORDER BY created_at DESC", (mechanic_id,))
            else:
                # User fetching all centers (PUBLIC ROUTE) - UPDATED to include Mechanics
                cursor.execute("""
                    SELECT sc.*, 
                           COALESCE(s.showroom_name, m.shop_name) as showroom_name
                    FROM service_centers sc
                    LEFT JOIN showrooms s ON sc.showroom_id = s.id
                    LEFT JOIN mechanics m ON sc.mechanic_id = m.id
                    WHERE sc.showroom_id IS NOT NULL OR sc.mechanic_id IS NOT NULL
                    ORDER BY sc.created_at DESC
                """)
            return jsonify(cursor.fetchall()), 200

        elif request.method == 'POST':
            data = request.json
            print(f"Adding Service Center: {data.get('name')}", flush=True) # Debug
            
            def safe_float(val): 
                try: return float(val) if val and str(val).strip() != '' else None
                except: return None

            query = """
                INSERT INTO service_centers (showroom_id, mechanic_id, name, address, city, state, district, contact, opening_time, closing_time, lunch_break, working_days, image, latitude, longitude)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                data.get('showroom_id'), data.get('mechanic_id'), data.get('name'), data.get('address'), 
                data.get('city'), data.get('state'), data.get('district'),
                data.get('contact'), 
                data.get('opening_time'), data.get('closing_time'), data.get('lunch_break'), data.get('working_days'),
                data.get('image'),
                safe_float(data.get('latitude')), safe_float(data.get('longitude'))
            ))
            conn.commit()
            return jsonify({"message": "Service Center Added Successfully"}), 201
        
        elif request.method == 'PUT':
            data = request.json
            print(f"Updating Service Center ID: {data.get('id')}", flush=True) # Debug
            
            def safe_float(val): 
                try: return float(val) if val and str(val).strip() != '' else None
                except: return None

            query = """
                UPDATE service_centers 
                SET name=%s, address=%s, city=%s, state=%s, district=%s, 
                    contact=%s, opening_time=%s, closing_time=%s, lunch_break=%s, 
                    working_days=%s, latitude=%s, longitude=%s, image=COALESCE(%s, image)
                WHERE id=%s
            """
            cursor.execute(query, (
                data.get('name'), data.get('address'), data.get('city'), data.get('state'), data.get('district'),
                data.get('contact'), data.get('opening_time'), data.get('closing_time'), data.get('lunch_break'),
                data.get('working_days'), safe_float(data.get('latitude')), safe_float(data.get('longitude')),
                data.get('image'), data.get('id')
            ))
            conn.commit()
            return jsonify({"message": "Service Center Updated Successfully"}), 200

        elif request.method == 'DELETE':
            center_id = request.args.get('id')
            cursor.execute("DELETE FROM service_centers WHERE id = %s", (center_id,))
            conn.commit()
            return jsonify({"message": "Service Center Deleted"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/seller/service_appointments', methods=['GET', 'POST'])
def seller_service_appointments():
    conn = get_db_connection()
    if not conn: return jsonify({"error": "DB Error"}), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        if request.method == 'GET':
            showroom_id = request.args.get('showroom_id')
            mechanic_id = request.args.get('mechanic_id')
            
            if showroom_id:
                query = """
                    SELECT sa.*, ssc.name as center_name 
                    FROM showroom_appointments sa
                    JOIN service_centers ssc ON sa.center_id = ssc.id
                    WHERE ssc.showroom_id = %s
                    ORDER BY sa.created_at DESC
                """
                cursor.execute(query, (showroom_id,))
            elif mechanic_id:
                query = """
                    SELECT sa.*, ssc.name as center_name 
                    FROM showroom_appointments sa
                    JOIN service_centers ssc ON sa.center_id = ssc.id
                    WHERE ssc.mechanic_id = %s
                    ORDER BY sa.created_at DESC
                """
                cursor.execute(query, (mechanic_id,))
            else:
                 return jsonify([]), 200 # No ID provided
            return jsonify(cursor.fetchall()), 200

        elif request.method == 'POST':
            data = request.json
            action = data.get('action')

            if action == 'create':
                query = """
                    INSERT INTO showroom_appointments 
                    (center_id, user_id, customer_name, customer_phone, customer_email, vehicle_model, service_date, service_time, issue, pickup_drop, pickup_address, pickup_lat, pickup_lng, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Pending')
                """
                
                def safe_float(val): 
                    try: return float(val) if val and str(val).strip() != '' else None
                    except: return None

                cursor.execute(query, (
                    data.get('center_id'), 
                    data.get('user_id'),
                    data.get('customer_name'), 
                    data.get('customer_phone'),
                    data.get('customer_email'),
                    data.get('vehicle_model'), 
                    data.get('service_date'), 
                    data.get('service_time'),
                    data.get('issue'),
                    data.get('pickup_drop'),
                    data.get('pickup_address'),
                    safe_float(data.get('pickup_lat')),
                    safe_float(data.get('pickup_lng'))
                ))
                conn.commit()

                # Send Email to Showroom Owner
                try:
                    # Try fetching Showroom Owner
                    cursor.execute("""
                        SELECT s.email, s.showroom_name as owner_name
                        FROM showrooms s
                        JOIN service_centers sc ON s.id = sc.showroom_id
                        WHERE sc.id = %s
                    """, (data.get('center_id'),))
                    owner_data = cursor.fetchone()

                    # If not showroom, try fetching Mechanic Owner
                    if not owner_data:
                        cursor.execute("""
                            SELECT m.email, m.name as owner_name
                            FROM mechanics m
                            JOIN service_centers sc ON m.id = sc.mechanic_id
                            WHERE sc.id = %s
                        """, (data.get('center_id'),))
                        owner_data = cursor.fetchone()
                    
                    if owner_data and owner_data['email']:
                        subject = "New Service Appointment Request"
                        body = f"""Hello {owner_data['owner_name']},
                        
                        You have a new service booking request.
                        
                        Customer: {data.get('customer_name')}
                        Phone: {data.get('customer_phone')}
                        Vehicle: {data.get('vehicle_model')}
                        Date: {data.get('service_date')} {data.get('service_time')}
                        Issue: {data.get('issue')}
                        Pickup Required: {data.get('pickup_drop')}
                        
                        Please login to your portal to manage this appointment.
                        """
                        send_email_notification(owner_data['email'], subject, body)
                except Exception as mail_err:
                    print(f"Mail Error: {mail_err}")
                    
                # --- EMAIL RECEIPT TO USER ---
                try:
                    user_email = data.get('customer_email')
                    if user_email:
                        user_subject = f"Payment Receipt: Service Booking"
                        txn = data.get('txn_id', 'N/A')
                        amt = data.get('amount', 99)
                        user_body = f"""Hello {data.get('customer_name')},

Thank you for your booking! This email serves as your official payment receipt.

-------------------------------------------------
RECEIPT INVOICE
-------------------------------------------------
Transaction ID: {txn}
Service Name: Service Center Appointment
Vehicle: {data.get('vehicle_model')}
Date: {data.get('service_date')}
Time: {data.get('service_time')}
Total Paid: RS {amt}
Payment Mode: Online
Status: Paid / Booking Pending Approval
-------------------------------------------------

You can track the approval status in your dashboard under 'My Bookings'.

Regards,
CarTrade Team"""
                        send_email_notification(user_email, user_subject, user_body)
                except Exception as e:
                    print(f"User Receipt Email Error (Service Center): {e}")

                return jsonify({"message": "Appointment Booked Successfully"}), 201

            elif action == 'update_status':
                new_status = data.get('status')
                appt_id = data.get('appointment_id')
                
                print(f" [DEBUG] Updating Appointment {appt_id} to {new_status}", flush=True)

                query = "UPDATE showroom_appointments SET status = %s WHERE id = %s"
                cursor.execute(query, (new_status, appt_id))
                conn.commit()

                # FIX: Send Email to User
                try:
                    cursor.execute("SELECT customer_email, customer_name, vehicle_model, service_date, service_time, status FROM showroom_appointments WHERE id = %s", (appt_id,))
                    appt = cursor.fetchone()
                    
                    if appt and appt['customer_email']:
                        subject = f"Service Appointment Update: {appt['status']}"
                        body = f"""Hello {appt['customer_name']},
                        
                        Your service appointment for {appt['vehicle_model']} on {appt['service_date']} at {appt['service_time']} has been updated.
                        
                        New Status: {appt['status']}
                        
                        Regards,
                        CarTrade Team
                        """
                        send_email_notification(appt['customer_email'], subject, body)
                    else:
                         print(" [DEBUG] No customer email found for appointment.", flush=True)

                except Exception as mail_err:
                    print(f"Mail Error: {mail_err}")

                return jsonify({"message": "Status Updated"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# NEW: SERVICE APPOINTMENTS FOR USER (FIXED LOGIC)
@app.route('/api/user/service_appointments', methods=['GET'])
def get_user_service_appointments():
    user_id = request.args.get('user_id')
    user_email = request.args.get('email')
    
    print(f" [DEBUG] Fetching appointments for User ID: {user_id}, Email: {user_email}", flush=True)

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        user_contact = None
        
        # If user_id provided, fetch email AND contact to broaden search
        if user_id:
            cursor.execute("SELECT email, contact FROM users WHERE id = %s", (user_id,))
            user = cursor.fetchone()
            if user:
                # Prioritize database values if available
                if not user_email: user_email = user['email']
                user_contact = user['contact']
        
        print(f" [DEBUG] Searching appointments for Email: {user_email} OR Contact: {user_contact}", flush=True)

        # Fetch service center appointments by User ID OR Email OR Phone
        query = """
            SELECT sa.*, ssc.name as center_name, ssc.address as center_address
            FROM showroom_appointments sa
            JOIN service_centers ssc ON sa.center_id = ssc.id
            WHERE (sa.user_id = %s)
               OR (sa.customer_email = %s AND sa.customer_email IS NOT NULL AND sa.customer_email != '')
               OR (sa.customer_phone = %s AND sa.customer_phone IS NOT NULL AND sa.customer_phone != '')
            ORDER BY sa.created_at DESC
        """
        cursor.execute(query, (user_id, user_email, user_contact))
        results = cursor.fetchall()
        
        # Date Serialization helper
        for r in results:
            if 'created_at' in r and r['created_at']: r['created_at'] = str(r['created_at'])
            if 'appointment_date' in r and r['appointment_date']: r['appointment_date'] = str(r['appointment_date'])
            if 'service_date' in r and r['service_date']: r['service_date'] = str(r['service_date'])

        print(f" [DEBUG] Found {len(results)} appointments.", flush=True)
        return jsonify(results), 200
    finally:
        cursor.close()
        conn.close()

# ================= SUPPORT CHAT ROUTES =================

@app.route('/api/support/create_ticket', methods=['POST'])
def create_support_ticket():
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor(buffered=True)
    try:
        # Check if an open ticket already exists for this user/role
        cursor.execute("SELECT id FROM support_tickets WHERE user_id = %s AND user_role = %s AND status = 'Open'", 
                       (data.get('user_id'), data.get('role')))
        existing = cursor.fetchone()
        
        if existing:
            return jsonify({"message": "Existing ticket found", "ticket_id": existing[0]}), 200

        query = "INSERT INTO support_tickets (user_id, user_role, user_name, subject) VALUES (%s, %s, %s, %s)"
        cursor.execute(query, (data.get('user_id'), data.get('role'), data.get('name'), data.get('subject')))
        conn.commit()
        ticket_id = cursor.lastrowid
        
        # Add initial welcome message
        cursor.execute("INSERT INTO ticket_messages (ticket_id, sender_role, message) VALUES (%s, 'System', 'Welcome to CarTrade Support. An admin will join shortly.')", (ticket_id,))
        conn.commit()
        
        return jsonify({"message": "Ticket Created", "ticket_id": ticket_id}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/support/messages', methods=['GET'])
def get_support_messages():
    ticket_id = request.args.get('ticket_id')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        cursor.execute("SELECT * FROM ticket_messages WHERE ticket_id = %s ORDER BY created_at ASC", (ticket_id,))
        return jsonify(cursor.fetchall()), 200
    finally:
        cursor.close()
        conn.close()

@app.route('/api/support/send', methods=['POST'])
def send_support_message():
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor(buffered=True)
    try:
        query = "INSERT INTO ticket_messages (ticket_id, sender_role, message, attachment_type, attachment_data) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(query, (data.get('ticket_id'), data.get('sender_role'), data.get('message'), data.get('attachment_type', 'text'), data.get('attachment_data')))
        conn.commit()
        
        # Simulate Admin Auto-Reply for Demo purposes
        if "admin" not in data.get('sender_role').lower():
            msg_lower = data.get('message').lower() if data.get('message') else ""
            reply = None
            if "urgent" in msg_lower:
                reply = "We have marked this as urgent. Please hold on."
            elif "hello" in msg_lower:
                reply = "Hi there! How can we assist you today?"
            
            if reply:
                cursor.execute("INSERT INTO ticket_messages (ticket_id, sender_role, message) VALUES (%s, 'Admin', %s)", (data.get('ticket_id'), reply))
                conn.commit()

        return jsonify({"message": "Sent"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# ================= ADMIN ROUTES =================



@app.route('/api/user-listings', methods=['GET', 'POST', 'PUT', 'DELETE'])
def handle_user_listings():
    conn = get_db_connection()
    if not conn: return jsonify([]), 500
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        if request.method == 'GET':
            user_id = request.args.get('user_id')
            if user_id:
                # Fetch ALL listings for specific user (Manage View)
                cursor.execute("SELECT * FROM listings WHERE user_id=%s ORDER BY created_at DESC", (user_id,))
            else:
                # Fetch ACTIVE listings for public (Public View)
                cursor.execute("SELECT * FROM listings WHERE status='Active' ORDER BY created_at DESC")
            return jsonify(cursor.fetchall()), 200

        elif request.method == 'POST':
            data = request.json
            query = """
                INSERT INTO listings (user_id, type, make, model, year, price, location, contact, image, insurance_valid, puc_valid, insurance_file, puc_file, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Pending')
            """
            values = (
                data.get('user_id'), data.get('type'), data.get('make'), data.get('model'),
                data.get('year'), data.get('price'), data.get('location'), data.get('contact'),
                data.get('image'), data.get('insurance_valid'), data.get('puc_valid'),
                data.get('insurance_file'), data.get('puc_file')
            )
            debug_info = f"Query: {query} Values: {values}"
            cursor.execute(query, values)
            conn.commit()
            lid = cursor.lastrowid
            return jsonify({"message": "Listing Submitted", "id": lid, "debug": debug_info}), 201

        elif request.method == 'PUT':
            data = request.json
            lid = data.get('id')
            query = """
                UPDATE listings 
                SET type=%s, make=%s, model=%s, year=%s, price=%s, location=%s, contact=%s, 
                    image=%s, insurance_valid=%s, puc_valid=%s, status='Pending'
                WHERE id=%s AND user_id=%s
            """
            values = (
                data.get('type'), data.get('make'), data.get('model'),
                data.get('year'), data.get('price'), data.get('location'), data.get('contact'),
                data.get('image'), data.get('insurance_valid'), data.get('puc_valid'),
                lid, data.get('user_id')
            )
            cursor.execute(query, values)
            conn.commit()
            return jsonify({"message": "Listing Updated & Pending Approval"}), 200

        elif request.method == 'DELETE':
            lid = request.args.get('id')
            user_id = request.args.get('user_id')
            cursor.execute("DELETE FROM listings WHERE id=%s AND user_id=%s", (lid, user_id))
            conn.commit()
            return jsonify({"message": "Listing Deleted"}), 200

    except Exception as e:
        print(f"Listings Error: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()



@app.route('/api/admin/delete_partner', methods=['POST'])
def delete_partner_action():
    data = request.json
    role_type = data.get('type')
    uid = data.get('id')
    
    table = ''
    if role_type == 'mechanic': table = 'mechanics'
    elif role_type == 'rental': table = 'rental_partners'
    elif role_type == 'seller': table = 'showrooms'
    
    if not table: return jsonify({"error": "Invalid Type"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"DELETE FROM {table} WHERE id=%s", (uid,))
        conn.commit()
        conn.close()
        return jsonify({"message": "Deleted"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- UPDATED: Shop Details with Reviews ---
@app.route('/api/admin/shop_details', methods=['GET'])
def get_shop_details():
    uid = request.args.get('id')
    role_type = request.args.get('type')
    
    table = ''
    if role_type == 'mechanic': table = 'mechanics'
    elif role_type == 'rental': table = 'rental_partners'
    elif role_type == 'seller': table = 'showrooms'
    
    if not table: return jsonify({"error": "Invalid Type"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(f"SELECT * FROM {table} WHERE id=%s", (uid,))
        details = cursor.fetchone()
        
        if details:
            # 1. Calculate Rating
            if role_type == 'mechanic':
                cursor.execute("SELECT AVG(rating) as avg_rating FROM reviews WHERE mechanic_id = %s OR (ref_id = %s AND type = 'mechanic')", (uid, uid))
            elif role_type == 'rental':
                 cursor.execute("""
                    SELECT AVG(r.rating) as avg_rating 
                    FROM reviews r 
                    JOIN vehicles v ON r.ref_id = v.id 
                    WHERE r.type='rental' AND v.partner_id = %s
                 """, (uid,))
            elif role_type == 'seller':
                 cursor.execute("SELECT AVG(rating) as avg_rating FROM reviews WHERE ref_id = %s AND type = 'showroom'", (uid,))
            
            res = cursor.fetchone()
            details['rating'] = round(res['avg_rating'], 1) if res and res['avg_rating'] else 0.0

            # 2. Fetch Latest Review for Display
            if role_type == 'mechanic':
                cursor.execute("SELECT comment FROM reviews WHERE mechanic_id = %s OR (ref_id = %s AND type = 'mechanic') ORDER BY created_at DESC LIMIT 1", (uid, uid))
            elif role_type == 'rental':
                 cursor.execute("""
                    SELECT r.comment 
                    FROM reviews r 
                    JOIN vehicles v ON r.ref_id = v.id 
                    WHERE r.type='rental' AND v.partner_id = %s
                    ORDER BY r.created_at DESC LIMIT 1
                 """, (uid,))
            elif role_type == 'seller':
                 cursor.execute("SELECT comment FROM reviews WHERE ref_id = %s AND type = 'showroom' ORDER BY created_at DESC LIMIT 1", (uid,))
            
            rev = cursor.fetchone()
            details['reviews'] = rev['comment'] if rev else "No reviews available yet."

        conn.close()
        return jsonify(details) if details else (jsonify({}), 404)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/stats', methods=['GET'])
def get_admin_stats():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # 1. Total Users
        cursor.execute("SELECT COUNT(*) as count FROM users WHERE role='user'")
        users = cursor.fetchone()['count']
        
        # 2. Active Mechanics
        cursor.execute("SELECT COUNT(*) as count FROM mechanics WHERE approval_status='Approved'")
        mechanics = cursor.fetchone()['count']
        
        # 3. Pending Listings
        cursor.execute("SELECT COUNT(*) as count FROM listings WHERE status='pending'")
        listings = cursor.fetchone()['count']
        
        # 4. Active Tickets
        cursor.execute("SELECT COUNT(*) as count FROM support_tickets WHERE status='Open'")
        tickets = cursor.fetchone()['count']
        
        # 5. Pending Rent Requests
        cursor.execute("SELECT COUNT(*) as count FROM bookings WHERE status='Pending'")
        pending_bookings = cursor.fetchone()['count']
        
        # 6. Pending Service Appointments
        cursor.execute("SELECT COUNT(*) as count FROM showroom_appointments WHERE status='Pending'")
        pending_appointments = cursor.fetchone()['count']
        
        conn.close()
        return jsonify({
            "total_users": users,
            "active_mechanics": mechanics,
            "pending_listings": listings,
            "active_tickets": tickets,
            "pending_bookings": pending_bookings,
            "pending_appointments": pending_appointments
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/pending_<type>', methods=['GET'])
def get_pending_partners(type):
    table = ''
    if type == 'mechanics': table = 'mechanics'
    elif type == 'rentals': table = 'rental_partners'
    elif type == 'sellers': table = 'showrooms'
    
    if not table: return jsonify({"error": "Invalid Type"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(f"SELECT * FROM {table} WHERE approval_status='Pending'")
        data = cursor.fetchall()
        
        # Clean decimals for JSON serialization
        for item in data:
            if 'latitude' in item and item['latitude']: item['latitude'] = float(item['latitude'])
            if 'longitude' in item and item['longitude']: item['longitude'] = float(item['longitude'])
            
        conn.close()
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/active_<type>', methods=['GET'])
def get_active_partners(type):
    table = ''
    if type == 'mechanics': table = 'mechanics'
    elif type == 'rentals': table = 'rental_partners'
    elif type == 'sellers': table = 'showrooms'
    
    if not table: return jsonify({"error": "Invalid Type"}), 400

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(f"SELECT * FROM {table} WHERE approval_status='Approved'")
        data = cursor.fetchall()
        
        # Calculate Ratings
        for item in data:
            uid = item['id']
            if type == 'mechanics':
                cursor.execute("SELECT AVG(rating) as avg FROM reviews WHERE mechanic_id=%s", (uid,))
            elif type == 'rentals':
                cursor.execute("SELECT AVG(r.rating) as avg FROM reviews r JOIN vehicles v ON r.ref_id=v.id WHERE r.type='rental' AND v.partner_id=%s", (uid,))
            elif type == 'sellers':
                cursor.execute("SELECT AVG(rating) as avg FROM reviews WHERE ref_id=%s AND type='showroom'", (uid,))
            
            res = cursor.fetchone()
            item['rating'] = round(res['avg'], 1) if res and res['avg'] else 0.0
            
            if 'latitude' in item and item['latitude']: item['latitude'] = float(item['latitude'])
            if 'longitude' in item and item['longitude']: item['longitude'] = float(item['longitude'])
            
        conn.close()
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/approve_partner', methods=['POST'])
def approve_partner():
    data = request.json
    role = data.get('type') # mechanic, rental, seller
    uid = data.get('id')
    
    table = ''
    if role == 'mechanic': table = 'mechanics'
    elif role == 'rental': table = 'rental_partners'
    elif role == 'seller': table = 'showrooms'
    
    if not table: return jsonify({"error": "Invalid Type"}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"UPDATE {table} SET approval_status='Approved' WHERE id=%s", (uid,))
        conn.commit()
        conn.close()
        return jsonify({"message": "Approved Successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/pending_listings', methods=['GET'])
def get_pending_listings():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Use LOWER() to match regardless of how status was stored (Pending vs pending)
        cursor.execute("SELECT * FROM listings WHERE LOWER(status)='pending' ORDER BY created_at DESC")
        data = cursor.fetchall()
        
        # Convert Decimals
        for item in data:
            if 'price' in item and item['price']: item['price'] = float(item['price'])
            
        conn.close()
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/listing_action', methods=['POST'])
def listing_action():
    data = request.json
    lid = data.get('id')
    action = data.get('action') # approve, reject
    
    # Use capitalized status to match what user-side checks (status='Active')
    status = 'Active' if action == 'approve' else 'Rejected'
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE listings SET status=%s WHERE id=%s", (status, lid))
        conn.commit()
        conn.close()
        return jsonify({"message": f"Listing {status}"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/support_tickets', methods=['GET'])
def get_support_tickets():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM support_tickets WHERE status='Open' ORDER BY created_at DESC")
        data = cursor.fetchall()
        conn.close()
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500



@app.route('/api/admin/bookings', methods=['GET'])
def admin_get_bookings():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Fetch status='Pending' bookings
        cursor.execute("""
            SELECT b.*, u.name as user_name, u.contact as user_phone
            FROM bookings b 
            LEFT JOIN users u ON b.user_id = u.id 
            WHERE b.status = 'Pending' 
            ORDER BY b.created_at DESC
        """)
        bookings = cursor.fetchall()
        
        # Format types
        for b in bookings:
            if 'total_amount' in b and b['total_amount']: b['total_amount'] = float(b['total_amount'])
            
        return jsonify(bookings), 200
    except Exception as e:
        print(f"Admin Bookings Error: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/admin/approve-booking', methods=['POST'])
def admin_approve_booking():
    data = request.json
    booking_id = data.get('id')
    action = data.get('action') # 'Approve' or 'Reject'
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        new_status = 'Confirmed' if action == 'Approve' else 'Rejected'
        cursor.execute("UPDATE bookings SET status = %s WHERE id = %s", (new_status, booking_id))
        conn.commit()
        
        # Send Email Notification
        cursor.execute("SELECT user_id, vehicle_model FROM bookings WHERE id=%s", (booking_id,))
        booking_data = cursor.fetchone()
        if booking_data:
            uid, model = booking_data
            cursor.execute("SELECT email FROM users WHERE id=%s", (uid,))
            user_res = cursor.fetchone()
            if user_res:
                user_email = user_res[0]
                send_email_notification(
                    user_email, 
                    f"Booking Update: {model}", 
                    f"Your booking for {model} has been {new_status}."
                )

        return jsonify({"message": f"Booking {new_status}"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/admin/appointments', methods=['GET'])
def admin_get_appointments():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT s.*, sc.name as center_name 
            FROM showroom_appointments s 
            LEFT JOIN service_centers sc ON s.center_id = sc.id 
            WHERE s.status = 'Pending' 
            ORDER BY s.created_at DESC
        """)
        appointments = cursor.fetchall()
        return jsonify(appointments), 200
    except Exception as e:
        print(f"Admin Appointments Error: {e}")
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/admin/approve-appointment', methods=['POST'])
def admin_approve_appointment():
    data = request.json
    ppt_id = data.get('id')
    action = data.get('action') # 'Approve' or 'Reject'
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        new_status = 'Approved' if action == 'Approve' else 'Rejected'
        cursor.execute("UPDATE showroom_appointments SET status = %s WHERE id = %s", (new_status, ppt_id))
        conn.commit()
        
        # Email Notification
        cursor.execute("SELECT customer_email, vehicle_model FROM showroom_appointments WHERE id=%s", (ppt_id,))
        ppt_data = cursor.fetchone()
        if ppt_data:
            email, model = ppt_data
            if email:
                send_email_notification(
                    email, 
                    f"Service Appointment Update: {model}", 
                    f"Your service appointment for {model} has been {new_status}."
                )
        
        return jsonify({"message": f"Appointment {new_status}"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# --- USER PROFILE API ---

@app.route('/api/user/<int:user_id>', methods=['GET'])
def get_user_details(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, name, email, contact, role FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        if user:
            return jsonify(user), 200
        return jsonify({"error": "User not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/user/update', methods=['PUT'])
def update_user_profile():
    data = request.json
    user_id = data.get('user_id')
    name = data.get('name')
    email = data.get('email')
    contact = data.get('contact', '').strip()
    
    if not user_id or not name or not email:
        return jsonify({"error": "Missing fields"}), 400
        
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("UPDATE users SET name=%s, email=%s, contact=%s WHERE id=%s", (name, email, contact, user_id))
        conn.commit()
        return jsonify({"message": "Profile updated successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/api/user/change_password', methods=['POST'])
def change_password():
    data = request.json
    user_id = data.get('user_id')
    old_pass = data.get('old_password')
    new_pass = data.get('new_password')
    
    if not all([user_id, old_pass, new_pass]):
        return jsonify({"error": "Missing fields"}), 400
        
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Verify old password
        cursor.execute("SELECT password FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        if not user or user['password'] != old_pass:
            return jsonify({"error": "Incorrect old password"}), 401
            
        # Update password
        cursor.execute("UPDATE users SET password=%s WHERE id=%s", (new_pass, user_id))
        conn.commit()
        return jsonify({"message": "Password changed successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    init_db()
    print("--- [STARTUP] Starting Flask Server on Port 5500... ---", flush=True)
    app.run(debug=True, port=5500)