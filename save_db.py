import mysql.connector
import json
import datetime
from app import db_config

def default(o):
    if isinstance(o, (datetime.date, datetime.datetime)):
        return o.isoformat()

def main():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT user_id, vehicle_id, vehicle_model, status FROM bookings ORDER BY created_at DESC LIMIT 5")
        bookings = cursor.fetchall()
        
        cursor.execute("SELECT id, name, email FROM users ORDER BY id DESC LIMIT 5")
        users = cursor.fetchall()
        
        with open('db_results.txt', 'w', encoding='utf-8') as f:
            f.write(json.dumps({"bookings": bookings, "users": users}, default=default, indent=2))
    except Exception as e:
        with open('db_results.txt', 'w', encoding='utf-8') as f:
            f.write("ERROR: " + str(e))

if __name__ == "__main__":
    main()
