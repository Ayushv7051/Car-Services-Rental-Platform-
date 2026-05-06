import json
from app import get_db_connection

conn = get_db_connection()
cursor = conn.cursor(dictionary=True)
cursor.execute('SELECT * FROM vehicles WHERE id IN (6, 7)')
data = cursor.fetchall()
with open('db_vehicles_dump.json', 'w') as f:
    json.dump(data, f, default=str, indent=4)
