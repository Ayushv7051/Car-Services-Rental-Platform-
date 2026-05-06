import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'car_connect_db'
}

def inspect():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        print("--- SHOWROOM SERVICE CENTERS ---")
        try:
            cursor.execute("SELECT * FROM showroom_service_centers")
            centers = cursor.fetchall()
            for c in centers:
                print(c)
        except Exception as e:
            print(f"Error reading service centers: {e}")

        print("\n--- MECHANICS ---")
        try:
            cursor.execute("SELECT id, full_name, email FROM mechanics LIMIT 5")
            mechanics = cursor.fetchall()
            for m in mechanics:
                print(m)
        except Exception as e:
            print(f"Error reading mechanics: {e}")

        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Connection Error: {e}")

if __name__ == "__main__":
    inspect()
