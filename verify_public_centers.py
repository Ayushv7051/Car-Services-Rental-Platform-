import requests
import json

def verify_public_centers():
    url = "http://127.0.0.1:5500/api/seller/service_centers"
    print(f"GET {url}")
    
    try:
        resp = requests.get(url)
        if resp.status_code == 200:
            data = resp.json()
            print(f"Status: 200 OK")
            print(f"Total Centers Found: {len(data)}")
            
            mechanic_centers = [c for c in data if c.get('mechanic_id') is not None]
            print(f"Mechanic Owned Centers: {len(mechanic_centers)}")
            
            if len(mechanic_centers) > 0:
                print("SUCCESS: Mechanic centers are visible in public API.")
                print(f"Sample: {mechanic_centers[0]['name']} (Owner: {mechanic_centers[0].get('showroom_name')})")
            else:
                print("FAILURE: No mechanic centers found in public list.")
        else:
            print(f"FAILURE: Status Code {resp.status_code}")
            print(resp.text)
    except Exception as e:
        print(f"API Error: {e}")

if __name__ == "__main__":
    verify_public_centers()
