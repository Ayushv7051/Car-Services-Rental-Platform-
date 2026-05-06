import mysql.connector
from app import db_config
try:
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute("SELECT id, user_id, vehicle_model, created_at, status FROM bookings ORDER BY id DESC LIMIT 5")
    with open('check_db.txt', 'w', encoding='utf-8') as f:
        for b in cursor.fetchall():
            f.write(f"ID={b[0]} USER={b[1]} MODEL={b[2]} DATE={b[3]} STAT={b[4]}\n")
except Exception as e:
    with open('check_db.txt', 'w', encoding='utf-8') as f:
        f.write(str(e))
