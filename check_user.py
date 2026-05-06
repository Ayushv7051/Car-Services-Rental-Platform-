import mysql.connector
import json

def get_db_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='car_connect_db'
    )

def check_user_email(name):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    print(f"Checking for user: {name}")
    
    # Check Users
    cursor.execute("SELECT * FROM users WHERE email = %s", (name,))
    users = cursor.fetchall()
    print(f"--- USER DETAILS ---")
    for u in users:
        print(f"ID: {u['id']}")
        print(f"Name: {u['name']}")
        print(f"Email: {u['email']}")
        print(f"Contact: {u.get('contact', 'N/A')}")
        print(f"Role: {u['role']}")
        print(f"Password: {u['password']}") # Temporary check
        print("--------------------")
        
        # Test API
        try:
            import requests
            print(f"Testing API for User ID: {u['id']}")
            res = requests.get(f"http://127.0.0.1:5500/api/user/{u['id']}")
            print(f"API Status: {res.status_code}")
            print(f"API Response: {res.json()}")
            
            # Test API Update
            print(f"Testing Update API for User ID: {u['id']}")
            update_payload = {
                "user_id": u['id'],
                "name": u['name'],
                "email": u['email'],
                "contact": "1234598760" 
            }
            res = requests.put(f"http://127.0.0.1:5500/api/user/update", json=update_payload)
            print(f"Update Status: {res.status_code}")
            print(f"Update Response: {res.json()}")
            
            # Verify Update
            res_verify = requests.get(f"http://127.0.0.1:5500/api/user/{u['id']}")
            print(f"After Update Contact: {res_verify.json().get('contact')}")
            
        except Exception as e:
            print(f"Test Failed: {e}")

    # Check Admin
    cursor.execute("SELECT * FROM admin WHERE email = %s", (name,))
    admins = cursor.fetchall()
    print(f"Found {len(admins)} in admin table:")
    for a in admins:
         print(f" - ID: {a['id']}, Name: {a['name']}, Email: {a['email']}")
         
    conn.close()

if __name__ == '__main__':
    check_user_email('ayushvarma7051@gmail.com')
