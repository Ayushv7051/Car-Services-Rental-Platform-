import mysql.connector
from app import db_config
try:
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM bookings ORDER BY created_at DESC LIMIT 10")
    for b in cursor.fetchall():
        print(f"ID={b['id']} USER={b['user_id']} VEH={b['vehicle_id']} STATUS={b['status']} CREATED={b['created_at']}")
except Exception as e:
    print(e)
