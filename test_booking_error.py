import urllib.request, json, urllib.error
req = urllib.request.Request('http://127.0.0.1:5500/api/book-vehicle', 
    data=json.dumps({
        'user_id': '1', 'user_name': 'Ayush', 'user_phone': '1234567890', 
        'vehicle_id': '7', 'vehicle_model': 'Royal Enfield Classic 350', 
        'agency_name': 'ayush shop', 'start_date': '2026-03-24', 
        'days': '1', 'total_amount': 4500, 'payment_mode': 'Online'
    }).encode(), 
    headers={'Content-Type': 'application/json'}
)
try:
    print(urllib.request.urlopen(req).read().decode())
except urllib.error.HTTPError as e:
    print("HTTP ERROR:", e.code)
    print(e.read().decode())
