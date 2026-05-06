import mysql.connector

def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='', # explicit password from previous context if known, or default
            database='car_connect_db' # assumed based on context
        )
        return conn
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return None

def migrate():
    conn = get_db_connection()
    if not conn:
        # Try with empty password if 'password' fails, or check app.py for config.
        # I'll rely on app.py content if this fails, but for now assuming standard local dev.
        # Actually, let's look at app.py first to be sure of credentials.
        return

    cursor = conn.cursor()

    try:
        print("Adding mechanic_id column to showroom_service_centers...")
        cursor.execute("ALTER TABLE showroom_service_centers ADD COLUMN mechanic_id INT NULL AFTER showroom_id")
        cursor.execute("ALTER TABLE showroom_service_centers ADD CONSTRAINT fk_ssc_mechanic FOREIGN KEY (mechanic_id) REFERENCES mechanics(id) ON DELETE CASCADE")
        conn.commit()
        print("Migration successful: mechanic_id column added.")
    except mysql.connector.Error as err:
        if "Duplicate column name" in str(err):
            print("Column mechanic_id already exists.")
        else:
            print(f"Error: {err}")

    cursor.close()
    conn.close()

if __name__ == "__main__":
    migrate()
