
import requests
import json
from app import get_db_connection

BASE_URL = "http://127.0.0.1:5000"

def get_test_user():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users LIMIT 1")
    user = cursor.fetchone()
    conn.close()
    return user

def get_test_seller():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM showrooms LIMIT 1")
    seller = cursor.fetchone()
    conn.close()
    return seller

def test_endpoint(name, method, url, params=None, data=None):
    print(f"Testing {name} [{method} {url}]...", end=" ")
    try:
        if method == 'GET':
            res = requests.get(f"{BASE_URL}{url}", params=params)
        elif method == 'POST':
            res = requests.post(f"{BASE_URL}{url}", json=data)
        elif method == 'PUT':
            res = requests.put(f"{BASE_URL}{url}", json=data)
        elif method == 'DELETE':
            res = requests.delete(f"{BASE_URL}{url}", params=params)
        
        if res.status_code in [200, 201]:
            print("[PASS] PASS")
            return True, res.json() if res.content else None
        else:
            print(f"[FAIL] FAIL ({res.status_code})")
            print(f"   Response: {res.text[:100]}")
            return False, None
    except Exception as e:
        print(f"[FAIL] ERROR: {e}")
        return False, None

def run_tests():
    print("=== STARTING SYSTEM VERIFICATION ===\n")
    
    # 1. Setup Data
    user = get_test_user()
    if not user:
        print("[FAIL] SKIPPING: No test user found in DB.")
        return
    
    seller = get_test_seller()
    if not seller: # Try creating one if missing
        print("⚠️ No seller found. Please create a showroom via the app first.")
        # Proceeding with user tests at least
    
    user_id = user['id']
    print(f"Using Test User ID: {user_id} ({user['name']})")
    if seller:
        print(f"Using Test Seller ID: {seller['id']} ({seller['showroom_name']})")

    params_user = {'user_id': user_id}

    # 2. User User Endpoints
    print("\n--- User Activity Endpoints ---")
    test_endpoint("Rentals", "GET", "/api/user/bookings", params_user)
    test_endpoint("Mechanic Requests", "GET", "/api/user/mechanic_bookings", params_user)
    test_endpoint("Test Drives", "GET", "/api/user/test_drives", params_user)
    test_endpoint("Service Appointments", "GET", "/api/user/service_appointments", params_user)
    
    # 3. Seller Dashboard Endpoints
    if seller:
        seller_id = seller['id']
        params_seller = {'showroom_id': seller_id}
        
        print("\n--- Seller Dashboard Endpoints ---")
        test_endpoint("Seller Profile", "GET", "/api/seller/profile", {'user_id': seller_id})
        test_endpoint("Inventory", "GET", "/api/seller/inventory", params_seller)
        test_endpoint("Service Centers", "GET", "/api/seller/service_centers", params_seller)
        test_endpoint("Service Appointments", "GET", "/api/seller/service_appointments", params_seller)
        test_endpoint("Seller Test Drives", "GET", "/api/seller/test_drives", params_seller)
        test_endpoint("Branches", "GET", "/api/seller/branches", params_seller)
        test_endpoint("Reviews", "GET", "/api/seller/reviews", {'ref_id': seller_id, 'type': 'showroom'})

    print("\n=== VERIFICATION COMPLETE ===")

if __name__ == "__main__":
    run_tests()
