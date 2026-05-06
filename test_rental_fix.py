import requests
from app import db_config
import mysql.connector

# Start by inserting a dummy vehicle and rental partner if they don't exist
try:
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    # create a dummy partner
    cursor.execute("INSERT IGNORE INTO rental_partners (id, name, email) VALUES (999, 'Test Partner', 'test@example.com')")
    # create a dummy vehicle
    cursor.execute("INSERT IGNORE INTO vehicles (id, partner_id, model) VALUES (999, 999, 'Test Vehicle')")
    conn.commit()
    conn.close()
except:
    pass

# Test Booking creation with a fake user_id
payload = {
    "user_id": 999999, # FAKE USER ID, does not exist in `users`
    "user_name": "Ghost User",
    "user_phone": "1234567890",
    "vehicle_id": 999,
    "vehicle_model": "Test Vehicle",
    "agency_name": "Test Partner",
    "start_date": "2026-12-01",
    "days": 2,
    "total_amount": 1000,
    "payment_mode": "Cash"
}

print("-> Booking vehicle with phantom user...")
res = requests.post("http://localhost:5500/api/book-vehicle", json=payload)
print(res.status_code, res.text)

print("-> Fetching rental bookings for partner 999...")
res2 = requests.get("http://localhost:5500/api/rental/bookings?partner_id=999")
data = res2.json()
print("Bookings fetched:", len(data))
found = any(str(b['user_id']) == "999999" for b in data)
print("Phantom booking visible in list:", found)
if found:
    book_id = next(b['id'] for b in data if str(b['user_id']) == "999999")
    print("-> Updating status for booking id", book_id)
    res3 = requests.post("http://localhost:5500/api/rental/booking/status", json={"booking_id": book_id, "status": "Approved"})
    print(res3.status_code, res3.text)

