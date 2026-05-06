import urllib.request
import urllib.error

PAGES = [
    "index.html",
    "about.html",
    "admin.html",
    "mechanic.html",
    "privacy.html",
    "rental.html",
    "seller.html",
    "support.html"
]

BASE_FRONTEND_URL = "http://localhost:5000/"

def check_pages():
    print("Verifying Frontend Pages...")
    has_errors = False
    for page in PAGES:
        url = BASE_FRONTEND_URL + page
        try:
            req = urllib.request.urlopen(url)
            if req.getcode() == 200:
                print(f"[OK] {page}")
            else:
                print(f"[ERROR] {page} returned {req.getcode()}")
                has_errors = True
        except urllib.error.URLError as e:
            print(f"[ERROR] failed to reach {page}: {e}")
            has_errors = True
            
    if has_errors:
        print("\n❌ Frontend Verification Failed")
    else:
        print("\n✅ All Frontend Pages Accessible")

if __name__ == "__main__":
    check_pages()
