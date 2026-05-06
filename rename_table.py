import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'car_connect_db'
}

def rename_table():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        print("Renaming table 'showroom_service_centers' to 'service_centers'...")
        try:
            cursor.execute("RENAME TABLE showroom_service_centers TO service_centers")
            print("Table renamed successfully.")
        except mysql.connector.Error as err:
            print(f"Error renaming table: {err}")

        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Connection Error: {e}")

if __name__ == "__main__":
    rename_table()
