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
        print(json.dumps({"bookings": bookings}, default=default))
        
        cursor.execute("SELECT id, name, email FROM users ORDER BY id DESC LIMIT 5")
        users = cursor.fetchall()
        print(json.dumps({"users": users}, default=default))
    except Exception as e:
        print("ERROR:", e)

if __name__ == "__main__":
    main()
