import json
from app import get_db_connection

conn = get_db_connection()
cursor = conn.cursor(dictionary=True)
cursor.execute('SELECT * FROM bookings ORDER BY id DESC LIMIT 5')
data = cursor.fetchall()
with open('db_bookings_dump.json', 'w') as f:
    json.dump(data, f, default=str, indent=4)
