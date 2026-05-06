import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'car_connect_db'
}

def add_mechanic_center():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)

        # 1. Get a Mechanic
        cursor.execute("SELECT id, name FROM mechanics LIMIT 1")
        mechanic = cursor.fetchone()
        
        mechanic_id = None
        if not mechanic:
            print("No mechanic found. Creating a test mechanic...")
            cursor.execute("INSERT INTO mechanics (name, contact, email, password, role, approval_status) VALUES ('Test Mechanic', '9999999999', 'mechanic@test.com', '123456', 'mechanic', 'Approved')")
            conn.commit()
            mechanic_id = cursor.lastrowid
            print(f"Created Test Mechanic (ID: {mechanic_id})")
        else:
            mechanic_id = mechanic['id']
            print(f"Using Mechanic: {mechanic['name']} (ID: {mechanic_id})")

        # 2. Add Service Center
        print("Adding Service Center for this mechanic...")
        query = """
            INSERT INTO service_centers (
                mechanic_id, name, city, state, district, contact, 
                opening_time, closing_time, working_days, address, latitude, longitude
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        # Using dummy coordinates
        cursor.execute(query, (
            mechanic_id, "Mechanic's Multi-Brand Hub", "Mumbai", "Maharashtra", "Mumbai City", "9876543210",
            "09:00", "20:00", "Mon - Sat", "123, Garage Lane, Mechanic Nagar", 19.0760, 72.8777
        ))
        conn.commit()
        print("Successfully added 'Mechanic's Multi-Brand Hub' to service_centers table.")

        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    add_mechanic_center()
