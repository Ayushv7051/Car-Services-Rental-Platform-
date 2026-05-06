import requests
import json
import time

BASE = "http://localhost:5500/api"

print("1. Fetching vehicles...")
vs = requests.get(f"{BASE}/rental/vehicles").json()
if not vs:
    print("NO VEHICLES FOUND")
    exit()

first_v = vs[0]
print(f"Using Vehicle ID: {first_v['id']}, Partner ID: {first_v['partner_id']}")

payload = {
    "user_id": 7,
    "user_name": "Test Python User",
    "user_phone": "999999999",
    "vehicle_id": first_v['id'],
    "vehicle_model": first_v['model'],
    "agency_name": first_v['agency_name'],
    "start_date": "2026-05-01",
    "days": 3,
    "total_amount": 1500,
    "payment_mode": "Online"
}

print("\n2. Booking vehicle...")
b_res = requests.post(f"{BASE}/book-vehicle", json=payload)
print("Booking response:", b_res.status_code, b_res.text)

print("\n3. Checking USER website endpoint (user_id=7)...")
u_req = requests.get(f"{BASE}/user/bookings?user_id=7").json()
print("Bookings found for User 7:", len(u_req))
my_u_bookings = [b for b in u_req if b['user_name'] == 'Test Python User']
print("Did it appear in user bookings?", len(my_u_bookings) > 0)

print(f"\n4. Checking RENTAL website endpoint (partner_id={first_v['partner_id']})...")
r_req = requests.get(f"{BASE}/rental/bookings?partner_id={first_v['partner_id']}").json()
print(f"Bookings found for Partner {first_v['partner_id']}:", len(r_req))
my_r_bookings = [b for b in r_req if b['user_name'] == 'Test Python User']
print("Did it appear in rental bookings?", len(my_r_bookings) > 0)

