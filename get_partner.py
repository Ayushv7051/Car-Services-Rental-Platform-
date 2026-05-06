import mysql.connector
from app import db_config
try:
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT partner_id FROM vehicles WHERE id=6")
    print("Partner:", cursor.fetchone())
except Exception as e:
    print(e)
