from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import datetime

doc = Document()

# ── Page margins ──────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin   = Cm(2.5)
    section.right_margin  = Cm(2.5)

# ── Helper functions ──────────────────────────────────────────
def set_heading(text, level=1, color=None):
    h = doc.add_heading(text, level=level)
    run = h.runs[0] if h.runs else h.add_run(text)
    if color:
        run.font.color.rgb = RGBColor(*color)
    return h

def add_para(text, bold=False, italic=False, size=11, color=None, align=None):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor(*color)
    if align:
        p.alignment = align
    return p

def add_code(text):
    """Add a code block paragraph."""
    p = doc.add_paragraph()
    p.style = doc.styles['No Spacing']
    run = p.add_run(text)
    run.font.name = 'Courier New'
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x1a, 0x1a, 0x2e)
    shading = OxmlElement('w:shd')
    shading.set(qn('w:val'), 'clear')
    shading.set(qn('w:color'), 'auto')
    shading.set(qn('w:fill'), 'F0F0F0')
    p._p.pPr.append(shading) if p._p.pPr is not None else None
    return p

def add_bullet(text, indent=0):
    p = doc.add_paragraph(style='List Bullet')
    run = p.add_run(text)
    run.font.size = Pt(11)
    return p

def add_table_row(table, cells_data, header=False):
    row = table.add_row()
    for i, cell_text in enumerate(cells_data):
        cell = row.cells[i]
        cell.text = cell_text
        for run in cell.paragraphs[0].runs:
            run.bold = header
            run.font.size = Pt(10)
    return row

def highlight_cell(cell, hex_color='1F3864'):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

# ═══════════════════════════════════════════════════════════════
#  COVER PAGE
# ═══════════════════════════════════════════════════════════════
doc.add_paragraph()
doc.add_paragraph()
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("CarConnect")
run.bold = True
run.font.size = Pt(36)
run.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run2 = subtitle.add_run("Complete Car Services Platform")
run2.font.size = Pt(18)
run2.font.color.rgb = RGBColor(0x2E, 0x86, 0xAB)

doc.add_paragraph()
line = doc.add_paragraph("━" * 60)
line.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph()
desc = doc.add_paragraph()
desc.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = desc.add_run("Full Project Documentation  |  Technical Report  |  Code Guide")
r.font.size = Pt(13)
r.italic = True
r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

doc.add_paragraph()
date_p = doc.add_paragraph()
date_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
dr = date_p.add_run(f"Date: {datetime.date.today().strftime('%d %B %Y')}")
dr.font.size = Pt(11)
dr.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  TABLE OF CONTENTS (manual)
# ═══════════════════════════════════════════════════════════════
set_heading("Table of Contents", level=1, color=(0x1F, 0x38, 0x64))
toc_items = [
    ("1", "Project Overview"),
    ("2", "Technology Stack"),
    ("3", "Project File Structure"),
    ("4", "Database Design"),
    ("5", "Core Backend – app.py Explained"),
    ("6", "Key API Endpoints"),
    ("7", "Frontend Pages"),
    ("8", "Email Notification System"),
    ("9", "AI Chatbot Integration (CarBot)"),
    ("10", "User Roles & Access"),
    ("11", "How to Run the Project"),
    ("12", "Troubleshooting Guide"),
    ("13", "Summary"),
]
for num, title_text in toc_items:
    p = doc.add_paragraph()
    p.add_run(f"  {num}.  ").bold = True
    p.add_run(title_text).font.size = Pt(11)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  1. PROJECT OVERVIEW
# ═══════════════════════════════════════════════════════════════
set_heading("1.  Project Overview", level=1, color=(0x1F, 0x38, 0x64))

add_para(
    "CarConnect is a full-stack web application that brings together all car-related services "
    "under one platform. Whether a customer wants to buy a car, rent a vehicle, book a mechanic, "
    "or get a service appointment – everything is handled from a single website.",
    size=11
)
doc.add_paragraph()
add_para("What the platform does:", bold=True, size=12)
features = [
    "🚗  Buy/sell new and used cars through verified showrooms",
    "🔑  Rent cars from trusted rental agencies",
    "🔧  Book appointments with local mechanics",
    "🏭  Schedule service centre appointments (pickup/drop available)",
    "🧪  Book test drives at showrooms",
    "📋  User marketplace listings (sell your own car/bike)",
    "💬  AI Chatbot (CarBot) powered by Google Gemini",
    "📩  Email notifications for every action",
    "🛡️  Admin panel to manage and approve all partners & listings",
    "🆘  SOS emergency mechanic request feature",
]
for f in features:
    add_bullet(f)

doc.add_paragraph()
add_para("Who uses it:", bold=True, size=12)
roles = [
    ("Customer / User",      "Browses cars, makes bookings, manages profile"),
    ("Seller / Showroom",    "Lists cars for sale, manages branches, test drives, service centres"),
    ("Mechanic",             "Receives and manages repair appointment requests"),
    ("Rental Partner",       "Adds vehicles, manages rental bookings"),
    ("Admin",                "Approves partners, manages listings, support tickets, analytics"),
]
tbl = doc.add_table(rows=1, cols=2)
tbl.style = 'Table Grid'
hdr = tbl.rows[0].cells
hdr[0].text = "Role"
hdr[1].text = "Responsibility"
for cell in hdr:
    highlight_cell(cell, '1F3864')
    for run in cell.paragraphs[0].runs:
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(11)
for role, resp in roles:
    row = tbl.add_row()
    row.cells[0].text = role
    row.cells[1].text = resp
    for cell in row.cells:
        for run in cell.paragraphs[0].runs:
            run.font.size = Pt(10)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  2. TECHNOLOGY STACK
# ═══════════════════════════════════════════════════════════════
set_heading("2.  Technology Stack", level=1, color=(0x1F, 0x38, 0x64))

stack = [
    ("Backend Language",   "Python 3.8+",           "Runs the server and handles all logic"),
    ("Web Framework",      "Flask",                  "Lightweight Python web framework (like Django but simpler)"),
    ("Database",           "MySQL (via XAMPP)",      "Stores all users, bookings, vehicles, reviews etc."),
    ("DB Connector",       "mysql-connector-python", "Python library that talks to MySQL"),
    ("CORS",               "Flask-CORS",             "Allows the HTML frontend to call the Python backend"),
    ("Email",              "smtplib + Gmail SMTP",   "Sends automatic email notifications"),
    ("AI Chatbot",         "Google Gemini API",      "Powers the CarBot AI assistant"),
    ("Compression",        "flask-compress",          "Speeds up the website by compressing responses"),
    ("Frontend",           "HTML + CSS + JavaScript","The web pages users see and interact with"),
    ("Styling",            "Tailwind CSS",           "Utility-first CSS framework for beautiful styling"),
    ("HTTP Requests",      "requests (Python)",      "Python library to call external APIs like Gemini"),
]

tbl2 = doc.add_table(rows=1, cols=3)
tbl2.style = 'Table Grid'
headers = ["Layer", "Technology", "Purpose"]
for i, h in enumerate(headers):
    cell = tbl2.rows[0].cells[i]
    cell.text = h
    highlight_cell(cell, '2E86AB')
    for run in cell.paragraphs[0].runs:
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.size = Pt(11)
for layer, tech, purpose in stack:
    row = tbl2.add_row()
    row.cells[0].text = layer
    row.cells[1].text = tech
    row.cells[2].text = purpose
    for cell in row.cells:
        for run in cell.paragraphs[0].runs:
            run.font.size = Pt(10)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  3. FILE STRUCTURE
# ═══════════════════════════════════════════════════════════════
set_heading("3.  Project File Structure", level=1, color=(0x1F, 0x38, 0x64))
add_para(
    "Below are the most important files in the project and what each one does:",
    size=11
)
doc.add_paragraph()

files = [
    ("app.py",              "MAIN SERVER FILE",    "The heart of the project. Contains all API routes, database setup, email logic, and AI chat."),
    ("index.html",          "MAIN WEBSITE",        "The homepage that customers see. Has car listings, search, chatbot, and booking forms."),
    ("seller.html",         "SELLER PORTAL",       "Dashboard for showrooms to manage cars, test drives, service centres, and branches."),
    ("mechanic.html",       "MECHANIC PORTAL",     "Dashboard for mechanics to manage appointment requests and their shop profile."),
    ("rental.html",         "RENTAL PORTAL",       "Dashboard for rental partners to manage their vehicle fleet and bookings."),
    ("admin.html",          "ADMIN PANEL",         "Super-admin dashboard to approve partners, manage listings, tickets, and view analytics."),
    ("about.html",          "ABOUT PAGE",          "Information page about the CarConnect platform."),
    ("support.html",        "SUPPORT PAGE",        "Customer support ticket system."),
    ("privacy.html",        "PRIVACY POLICY",      "Platform privacy policy page."),
    ("theme.css",           "STYLING",             "Custom CSS stylesheet for shared visual styles."),
    ("theme.js",            "THEME SCRIPT",        "JavaScript for dark/light mode and shared UI functions."),
    ("manager.py",          "CLI UTILITY",         "Command-line tool for DB management, creating admin users, and running tests."),
    ("requirements.txt",    "DEPENDENCIES",        "List of Python packages needed to run the project."),
    ("database.db",         "OLD DB FILE",         "SQLite database (legacy). Current version uses MySQL."),
]

tbl3 = doc.add_table(rows=1, cols=3)
tbl3.style = 'Table Grid'
for i, h in enumerate(["File Name", "Type", "What it Does"]):
    cell = tbl3.rows[0].cells[i]
    cell.text = h
    highlight_cell(cell, '1F3864')
    for run in cell.paragraphs[0].runs:
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF,0xFF,0xFF)
        run.font.size = Pt(11)
for fname, ftype, desc in files:
    row = tbl3.add_row()
    row.cells[0].text = fname
    row.cells[1].text = ftype
    row.cells[2].text = desc
    for run in row.cells[0].paragraphs[0].runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(9)
    for cell in row.cells[1:]:
        for run in cell.paragraphs[0].runs:
            run.font.size = Pt(10)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  4. DATABASE DESIGN
# ═══════════════════════════════════════════════════════════════
set_heading("4.  Database Design", level=1, color=(0x1F, 0x38, 0x64))
add_para(
    "The project uses a MySQL database named car_connect_db. "
    "The database is automatically created and all tables are set up when app.py starts. "
    "Think of each table as a spreadsheet that stores a specific type of information.",
    size=11
)
doc.add_paragraph()

tables = [
    ("users",                 "Stores all customer/user accounts (name, email, contact, password, role)"),
    ("mechanics",             "Stores mechanic shop details (shop name, location, timings, approval status)"),
    ("rental_partners",       "Stores rental agency details (agency name, fleet info, approval status)"),
    ("showrooms",             "Stores car showroom details (GST number, location, logo, approval status)"),
    ("admin",                 "Stores admin login credentials (separate from regular users)"),
    ("vehicles",              "Stores rental vehicles linked to a rental partner (model, rate, fuel type)"),
    ("bookings",              "Stores car rental bookings made by users"),
    ("cars_for_sale",         "Stores new/used cars listed by showrooms for sale"),
    ("listings",              "Stores user-submitted car/bike listings for peer-to-peer sale"),
    ("test_drives",           "Stores test drive requests made by users at showrooms"),
    ("mechanic_bookings",     "Stores repair appointment requests from users to mechanics"),
    ("service_centers",       "Stores authorized service centre details linked to showrooms"),
    ("showroom_appointments", "Stores service appointment bookings (with pickup/drop option)"),
    ("showroom_branches",     "Stores multiple branch locations of a showroom"),
    ("reviews",               "Stores star ratings and comments for mechanics, rentals, and showrooms"),
    ("sos_requests",          "Stores emergency SOS requests with user location"),
    ("support_tickets",       "Stores help/support requests raised by users"),
    ("support_messages",      "Stores chat messages inside a support ticket thread"),
]

tbl4 = doc.add_table(rows=1, cols=2)
tbl4.style = 'Table Grid'
for i, h in enumerate(["Table Name", "What It Stores"]):
    cell = tbl4.rows[0].cells[i]
    cell.text = h
    highlight_cell(cell, '2E86AB')
    for run in cell.paragraphs[0].runs:
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF,0xFF,0xFF)
        run.font.size = Pt(11)
for tname, tdesc in tables:
    row = tbl4.add_row()
    row.cells[0].text = tname
    row.cells[1].text = tdesc
    for run in row.cells[0].paragraphs[0].runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(9)
    for run in row.cells[1].paragraphs[0].runs:
        run.font.size = Pt(10)

doc.add_paragraph()
add_para("How Tables Link Together (Relationships):", bold=True, size=12)
rels = [
    "vehicles  →  rental_partners     (each vehicle belongs to one rental agency)",
    "bookings  →  users + vehicles    (booking links a user to a rented vehicle)",
    "cars_for_sale  →  showrooms      (each car for sale belongs to a showroom)",
    "test_drives  →  users + showrooms",
    "mechanic_bookings  →  users + mechanics",
    "service_centers  →  showrooms    (a showroom can have multiple service centres)",
    "showroom_appointments  →  service_centers",
    "reviews  →  mechanics / vehicles / showrooms (via ref_id + type column)",
    "support_messages  →  support_tickets",
]
for r in rels:
    add_bullet(r)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  5. CORE BACKEND – app.py
# ═══════════════════════════════════════════════════════════════
set_heading("5.  Core Backend – app.py Explained", level=1, color=(0x1F, 0x38, 0x64))
add_para(
    "app.py is the main server file. It is written in Python using the Flask framework. "
    "When you run 'python app.py', it starts a web server that listens on port 5500. "
    "The HTML pages in the browser talk to this server using API calls.",
    size=11
)
doc.add_paragraph()

sections_code = [
    (
        "5.1  App Initialization",
        "The very top of app.py sets up the Flask app, enables CORS (so browser pages can call the server), "
        "and enables Gzip compression to make the site faster.",
        'app = Flask(__name__, static_folder=\'.\', static_url_path=\'\')\nCORS(app)\nCompress(app)  # Gzip compression',
        "Flask(__name__) creates the app. static_folder='.' means it serves HTML files from the same folder. "
        "CORS allows the JavaScript frontend to make requests without getting 'blocked by browser' errors."
    ),
    (
        "5.2  Database Configuration",
        "This section defines how to connect to MySQL. It stores the host, username, password, and database name.",
        'db_config = {\n    \'host\': \'localhost\',\n    \'user\': \'root\',\n    \'password\': \'\',\n    \'database\': \'car_connect_db\',\n    \'connect_timeout\': 5\n}',
        "host='localhost' means the database is on the same computer. user='root' and password='' is the default "
        "XAMPP setup. connect_timeout=5 prevents the app from hanging forever if MySQL is offline."
    ),
    (
        "5.3  Database Auto-Setup (init_db)",
        "When the app starts, init_db() runs automatically. It creates the database if it doesn't exist, "
        "then creates all the tables. It also has an 'auto-patch' section that adds missing columns to old tables.",
        'def init_db():\n    # Step 1: Create database if missing\n    temp_conn = mysql.connector.connect(...)\n    temp_cursor.execute("CREATE DATABASE IF NOT EXISTS car_connect_db")\n    \n    # Step 2: Create all tables\n    cursor.execute("CREATE TABLE IF NOT EXISTS users (...)")\n    \n    # Step 3: Auto-patch missing columns\n    cursor.execute("SHOW COLUMNS FROM users LIKE \'email\'")\n    if not cursor.fetchone():\n        cursor.execute("ALTER TABLE users ADD COLUMN email VARCHAR(100)")',
        "CREATE TABLE IF NOT EXISTS means 'only create it if it doesn't already exist'. "
        "The auto-patch section checks if a column is missing and adds it automatically – "
        "this prevents errors when deploying updates to an already-running database."
    ),
    (
        "5.4  get_db_connection() Helper",
        "Every API route that needs the database calls this function to get a connection.",
        'def get_db_connection():\n    try:\n        conn = mysql.connector.connect(**db_config)\n        conn.autocommit = True\n        return conn\n    except mysql.connector.Error as err:\n        print(f"DB Error: {err}")\n        return None',
        "**db_config unpacks the dictionary into keyword arguments (like host=..., user=...). "
        "autocommit=True means every SQL change is saved immediately without needing conn.commit()."
    ),
]

for heading, intro, code, explanation in sections_code:
    set_heading(heading, level=2, color=(0x2E, 0x86, 0xAB))
    add_para(intro, size=11)
    doc.add_paragraph()
    add_para("Code:", bold=True, size=10)
    add_code(code)
    doc.add_paragraph()
    add_para("Easy Explanation: " + explanation, italic=True, size=10, color=(0x44, 0x44, 0x44))
    doc.add_paragraph()

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  6. KEY API ENDPOINTS
# ═══════════════════════════════════════════════════════════════
set_heading("6.  Key API Endpoints", level=1, color=(0x1F, 0x38, 0x64))
add_para(
    "An API endpoint is a URL that the frontend JavaScript calls to get or save data. "
    "All endpoints start with /api/. The server responds with JSON data.",
    size=11
)
doc.add_paragraph()

endpoint_groups = [
    ("Authentication", [
        ("POST", "/api/login",    "Log in as user, seller, mechanic, rental partner, or admin"),
        ("POST", "/api/register", "Register a new account for any role"),
    ]),
    ("User Activity", [
        ("GET",  "/api/user/my_activity",          "Get all bookings, mechanic appointments, and service appointments for a user"),
        ("GET",  "/api/user/bookings",             "Get rental bookings for a user"),
        ("GET",  "/api/user/mechanic_bookings",    "Get mechanic appointment history for a user"),
        ("GET",  "/api/user/test_drives",          "Get test drive bookings for a user"),
        ("GET",  "/api/user/service_appointments", "Get service centre appointments for a user"),
        ("PUT",  "/api/user/update",               "Update user profile (name, email, contact)"),
        ("POST", "/api/user/change_password",      "Change account password"),
    ]),
    ("Seller / Showroom", [
        ("GET/POST",           "/api/seller/profile",    "Get or update showroom profile"),
        ("GET/POST/PUT/DELETE","/api/seller/inventory",  "Manage cars for sale"),
        ("GET",                "/api/seller/test_drives","Get test drive requests for a showroom"),
        ("POST",               "/api/seller/test_drive/status", "Approve or reject a test drive"),
        ("GET/POST/DELETE",    "/api/seller/branches",   "Manage showroom branch locations"),
        ("GET",                "/api/seller/reviews",    "Get customer reviews for a showroom"),
    ]),
    ("Mechanic", [
        ("POST", "/api/mechanic/book",            "Book a mechanic appointment"),
        ("GET",  "/api/mechanic/bookings",        "Get all bookings for a mechanic (mechanic dashboard)"),
        ("POST", "/api/mechanic/booking/status",  "Approve or reject a booking request"),
    ]),
    ("Rental", [
        ("GET/POST/PUT/DELETE", "/api/rental/vehicles",  "Manage rental vehicle fleet"),
        ("POST",                "/api/rental/book",      "Book a rental vehicle"),
        ("GET",                 "/api/rental/bookings",  "Get bookings for a rental partner"),
        ("POST",                "/api/rental/booking/status", "Approve or reject a rental booking"),
    ]),
    ("Service Centres", [
        ("GET/POST/DELETE", "/api/service-centers",          "Manage service centres"),
        ("POST",            "/api/service-center/book",      "Book a service appointment"),
        ("GET",             "/api/service-center/appointments", "Get appointments for a service centre"),
    ]),
    ("Public / Browse", [
        ("GET", "/api/used-cars",       "Get all available cars for sale from showrooms"),
        ("GET", "/api/mechanics",       "Get all approved mechanics for the public map"),
        ("GET", "/api/rental-vehicles", "Get all available rental vehicles"),
    ]),
    ("Admin", [
        ("GET",  "/api/admin/stats",            "Dashboard overview numbers"),
        ("GET",  "/api/admin/pending_mechanics","List mechanics awaiting approval"),
        ("POST", "/api/admin/approve_partner",  "Approve a mechanic/rental/seller"),
        ("GET",  "/api/admin/pending_listings", "Get user listings awaiting approval"),
        ("POST", "/api/admin/listing_action",   "Approve or reject a user listing"),
        ("GET",  "/api/admin/bookings",         "Get pending rental bookings"),
        ("POST", "/api/admin/approve-booking",  "Approve or reject a rental booking"),
        ("GET",  "/api/admin/appointments",     "Get pending service appointments"),
        ("POST", "/api/admin/approve-appointment","Approve or reject an appointment"),
    ]),
    ("AI & Reviews", [
        ("POST", "/api/chat",     "Send a message to CarBot AI (powered by Google Gemini)"),
        ("GET",  "/api/reviews",  "Get reviews for a mechanic, rental, or showroom"),
        ("POST", "/api/reviews",  "Submit a new review/rating"),
    ]),
]

for group, endpoints in endpoint_groups:
    set_heading(f"6.x  {group}", level=2, color=(0x2E, 0x86, 0xAB))
    tbl_ep = doc.add_table(rows=1, cols=3)
    tbl_ep.style = 'Table Grid'
    for i, h in enumerate(["Method", "Endpoint", "Description"]):
        cell = tbl_ep.rows[0].cells[i]
        cell.text = h
        highlight_cell(cell, '1F3864')
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor(0xFF,0xFF,0xFF)
            run.font.size = Pt(10)
    for method, endpoint, desc in endpoints:
        row = tbl_ep.add_row()
        row.cells[0].text = method
        row.cells[1].text = endpoint
        row.cells[2].text = desc
        for run in row.cells[0].paragraphs[0].runs:
            run.bold = True
            run.font.size = Pt(9)
        for run in row.cells[1].paragraphs[0].runs:
            run.font.name = 'Courier New'
            run.font.size = Pt(9)
        for run in row.cells[2].paragraphs[0].runs:
            run.font.size = Pt(10)
    doc.add_paragraph()

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  7. FRONTEND PAGES
# ═══════════════════════════════════════════════════════════════
set_heading("7.  Frontend Pages", level=1, color=(0x1F, 0x38, 0x64))
add_para(
    "The frontend is built with plain HTML, CSS, and JavaScript. "
    "Each HTML file is a complete portal for a specific type of user.",
    size=11
)
doc.add_paragraph()

pages = [
    (
        "index.html – Main Customer Website",
        [
            "Homepage with hero banner, search, and car listings",
            "Browse cars for sale from verified showrooms",
            "Browse rental vehicles and make bookings",
            "Find and book mechanics on an interactive map",
            "Book test drives at showrooms",
            "Book service centre appointments",
            "AI Chatbot (CarBot) floating chat button",
            "User dashboard: view all bookings and history",
            "User profile management and password change",
            "Dark mode toggle, SOS emergency button",
        ]
    ),
    (
        "seller.html – Showroom / Seller Portal",
        [
            "Seller login and profile setup",
            "Add, edit, delete cars for sale (with image upload)",
            "View and manage test drive requests",
            "Add and manage branch locations",
            "Create and manage service centres",
            "View service appointments and update their status",
            "View customer reviews and ratings",
        ]
    ),
    (
        "mechanic.html – Mechanic Portal",
        [
            "Mechanic login and shop profile setup",
            "View incoming appointment requests",
            "Approve or Reject appointments",
            "Mark payments as received",
            "View customer reviews",
            "Shop analytics dashboard",
        ]
    ),
    (
        "rental.html – Rental Partner Portal",
        [
            "Rental partner login and agency profile setup",
            "Add vehicles to fleet (type, model, rate, image)",
            "Mark vehicles as Available or Unavailable",
            "View rental booking requests",
            "Approve or reject bookings",
            "Customer reviews section",
        ]
    ),
    (
        "admin.html – Admin Panel",
        [
            "Secure admin-only login",
            "Dashboard with key statistics (total users, pending items)",
            "Approve or reject mechanic/seller/rental partner registrations",
            "Manage user-submitted buy/sell listings",
            "View and manage rental bookings",
            "View and manage service appointments",
            "Handle customer support tickets",
        ]
    ),
    (
        "support.html – Support Centre",
        [
            "Users can submit help tickets",
            "Live chat-style messaging between user and admin",
            "Image/file attachments in messages",
        ]
    ),
]

for page_title, page_features in pages:
    set_heading(page_title, level=2, color=(0x2E, 0x86, 0xAB))
    for feat in page_features:
        add_bullet(feat)
    doc.add_paragraph()

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  8. EMAIL NOTIFICATION SYSTEM
# ═══════════════════════════════════════════════════════════════
set_heading("8.  Email Notification System", level=1, color=(0x1F, 0x38, 0x64))
add_para(
    "The project sends automatic email notifications using Gmail's SMTP server. "
    "This is done using Python's built-in smtplib library.",
    size=11
)
doc.add_paragraph()

add_para("Configuration (in app.py):", bold=True)
add_code("EMAIL_ADDRESS  = \"kshitizvarma7051@gmail.com\"\nEMAIL_PASSWORD = \"xxxx xxxx xxxx xxxx\"  # Gmail App Password")
doc.add_paragraph()
add_para(
    "Important: The EMAIL_PASSWORD is NOT your Gmail password. It is a special 'App Password' "
    "generated from your Google Account security settings. This is because Google blocks "
    "normal passwords for automated scripts.",
    italic=True, size=10, color=(0x66, 0x00, 0x00)
)
doc.add_paragraph()

add_para("When Are Emails Sent?", bold=True, size=12)
email_events = [
    "When a user books a mechanic appointment → Receipt email sent to the user, notification to the mechanic",
    "When a mechanic approves/rejects a booking → Status update email to the user",
    "When a user completes payment → Confirmation email with booking details",
    "When admin approves/rejects a rental booking → Email to the user",
    "When admin approves/rejects a service appointment → Email to the customer",
]
for e in email_events:
    add_bullet(e)

doc.add_paragraph()
add_para("How the send_email_notification function works:", bold=True)
add_code(
    "def send_email_notification(to_email, subject, body):\n"
    "    msg = MIMEMultipart()\n"
    "    msg['From'] = EMAIL_ADDRESS\n"
    "    msg['To']   = to_email\n"
    "    msg['Subject'] = subject\n"
    "    msg.attach(MIMEText(body, 'plain'))\n"
    "\n"
    "    server = smtplib.SMTP('smtp.gmail.com', 587)  # Gmail's mail server\n"
    "    server.starttls()                              # Secure the connection\n"
    "    server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)    # Log in to Gmail\n"
    "    server.sendmail(EMAIL_ADDRESS, to_email, msg.as_string())\n"
    "    server.quit()"
)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  9. AI CHATBOT
# ═══════════════════════════════════════════════════════════════
set_heading("9.  AI Chatbot – CarBot", level=1, color=(0x1F, 0x38, 0x64))
add_para(
    "CarBot is an AI-powered customer assistant built into the main website. "
    "It is powered by Google's Gemini 2.5 Flash model.",
    size=11
)
doc.add_paragraph()

add_para("Configuration:", bold=True)
add_code(
    "GEMINI_API_KEY = \"AIzaSy...\"   # Your Google AI Studio API Key\n"
    "GEMINI_API_URL = f\"https://generativelanguage.googleapis.com/v1beta/\"\n"
    "                  \"models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}\""
)
doc.add_paragraph()

add_para("How It Works (step by step):", bold=True)
steps = [
    "User types a message in the chat widget on index.html",
    "JavaScript sends the message to the /api/chat endpoint (POST request)",
    "app.py receives the message and sends it to Google's Gemini API",
    "The system prompt tells Gemini: 'You are CarBot, a car services assistant'",
    "Gemini returns a reply which is sent back to the browser",
    "The chat widget displays the reply to the user",
]
for i, s in enumerate(steps, 1):
    add_para(f"  Step {i}: {s}", size=10)

doc.add_paragraph()
add_para("API Call Code:", bold=True)
add_code(
    "payload = {\n"
    "    \"contents\": [{\n"
    "        \"parts\": [{\n"
    "            \"text\": f\"You are 'CarBot'... User asks: {user_message}\"\n"
    "        }]\n"
    "    }]\n"
    "}\n"
    "response = requests.post(GEMINI_API_URL, json=payload)\n"
    "bot_reply = response.json()['candidates'][0]['content']['parts'][0]['text']"
)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  10. USER ROLES
# ═══════════════════════════════════════════════════════════════
set_heading("10.  User Roles & Access Control", level=1, color=(0x1F, 0x38, 0x64))
add_para(
    "Each user type has a specific role stored in the database. The login API checks "
    "which table to look in based on the role.",
    size=11
)
doc.add_paragraph()
add_code(
    "# In /api/login:\n"
    "if role_intent == 'seller':   query = \"SELECT * FROM showrooms WHERE ...\"\n"
    "elif role_intent == 'mechanic': query = \"SELECT * FROM mechanics WHERE ...\"\n"
    "elif role_intent == 'rental':   query = \"SELECT * FROM rental_partners WHERE ...\"\n"
    "elif role_intent == 'admin':    query = \"SELECT * FROM admin WHERE ...\"\n"
    "else:                           query = \"SELECT * FROM users WHERE ...\""
)
doc.add_paragraph()

add_para("Role Summary:", bold=True)
role_details = [
    ("user",     "users",           "Regular customer – bookings, listings, reviews, profile"),
    ("seller",   "showrooms",       "Showroom owner – cars, test drives, service centres, branches"),
    ("mechanic", "mechanics",       "Mechanic shop – appointments, payment receipts, reviews"),
    ("rental",   "rental_partners", "Rental agency – vehicle fleet, bookings, reviews"),
    ("admin",    "admin",           "Super admin – approve partners, manage all data"),
]
tbl_roles = doc.add_table(rows=1, cols=3)
tbl_roles.style = 'Table Grid'
for i, h in enumerate(["Role", "Database Table", "Access Level"]):
    cell = tbl_roles.rows[0].cells[i]
    cell.text = h
    highlight_cell(cell, '1F3864')
    for run in cell.paragraphs[0].runs:
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF,0xFF,0xFF)
        run.font.size = Pt(11)
for role, table, access in role_details:
    row = tbl_roles.add_row()
    row.cells[0].text = role
    row.cells[1].text = table
    row.cells[2].text = access
    for run in row.cells[0].paragraphs[0].runs:
        run.font.name = 'Courier New'
        run.font.size = Pt(9)
    for cell in row.cells[1:]:
        for run in cell.paragraphs[0].runs:
            run.font.size = Pt(10)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  11. HOW TO RUN
# ═══════════════════════════════════════════════════════════════
set_heading("11.  How to Run the Project", level=1, color=(0x1F, 0x38, 0x64))

steps_run = [
    (
        "Step 1: Install Python",
        "Download Python 3.8 or higher from python.org and install it.\n"
        "IMPORTANT: During installation, check the box that says 'Add Python to PATH'."
    ),
    (
        "Step 2: Install XAMPP",
        "Download XAMPP from apachefriends.org and install it.\n"
        "XAMPP provides the MySQL database server that the project needs."
    ),
    (
        "Step 3: Start MySQL",
        "Open the XAMPP Control Panel and click 'Start' next to MySQL.\n"
        "The button should turn green when MySQL is running."
    ),
    (
        "Step 4: Install Python Packages",
        "Open Command Prompt or PowerShell in the project folder and run:\n"
        "  pip install -r requirements.txt\n\n"
        "This installs: flask, flask-cors, mysql-connector-python, requests"
    ),
    (
        "Step 5: Configure app.py (optional)",
        "Open app.py and update:\n"
        "  • GEMINI_API_KEY  – your Google AI Studio API key (for chatbot)\n"
        "  • EMAIL_ADDRESS   – your Gmail address (for email notifications)\n"
        "  • EMAIL_PASSWORD  – your Gmail App Password"
    ),
    (
        "Step 6: Run the Server",
        "In the terminal, run:\n"
        "  python app.py\n\n"
        "The server starts and the database tables are created automatically."
    ),
    (
        "Step 7: Open the Website",
        "Open your browser and go to:\n  http://127.0.0.1:5500\n\n"
        "The homepage (index.html) will load."
    ),
]

for title_s, body_s in steps_run:
    set_heading(title_s, level=2, color=(0x2E, 0x86, 0xAB))
    add_para(body_s, size=11)
    doc.add_paragraph()

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  12. TROUBLESHOOTING
# ═══════════════════════════════════════════════════════════════
set_heading("12.  Troubleshooting Guide", level=1, color=(0x1F, 0x38, 0x64))

problems = [
    (
        "Error: Can't connect to MySQL server",
        "MySQL is not running.",
        "Open XAMPP Control Panel and start MySQL. Make sure it shows 'Running'."
    ),
    (
        "Error: ModuleNotFoundError (flask, requests, etc.)",
        "Python packages are not installed.",
        "Run:  pip install -r requirements.txt  in the project folder."
    ),
    (
        "Error: 403 Forbidden or CORS error in browser",
        "The browser is blocking the API call.",
        "Make sure you are accessing the site via http://127.0.0.1:5500 (not by opening the HTML file directly)."
    ),
    (
        "Emails are not being sent",
        "Email configuration is missing or incorrect.",
        "Check that EMAIL_ADDRESS and EMAIL_PASSWORD are set correctly in app.py. "
        "Use a Gmail App Password, not your normal password. "
        "Also check your Gmail account has 2-Step Verification enabled."
    ),
    (
        "ChatBot says 'API Key not configured'",
        "Gemini API key is missing.",
        "Get a free API key from aistudio.google.com and paste it into the GEMINI_API_KEY variable in app.py."
    ),
    (
        "Page loads but no data appears",
        "The Flask server is not running.",
        "Make sure 'python app.py' is still running in the terminal. Do not close the terminal."
    ),
    (
        "Login fails even with correct credentials",
        "Wrong role selected during login, or password case mismatch.",
        "Make sure you select the correct portal (user/seller/mechanic/rental/admin) before logging in."
    ),
]

tbl_ts = doc.add_table(rows=1, cols=3)
tbl_ts.style = 'Table Grid'
for i, h in enumerate(["Problem", "Likely Cause", "Solution"]):
    cell = tbl_ts.rows[0].cells[i]
    cell.text = h
    highlight_cell(cell, '8B0000')
    for run in cell.paragraphs[0].runs:
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF,0xFF,0xFF)
        run.font.size = Pt(11)
for problem, cause, solution in problems:
    row = tbl_ts.add_row()
    row.cells[0].text = problem
    row.cells[1].text = cause
    row.cells[2].text = solution
    for cell in row.cells:
        for run in cell.paragraphs[0].runs:
            run.font.size = Pt(10)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════
#  13. SUMMARY
# ═══════════════════════════════════════════════════════════════
set_heading("13.  Summary", level=1, color=(0x1F, 0x38, 0x64))
add_para(
    "CarConnect is a complete, production-ready car services platform built with "
    "Python (Flask) on the backend and HTML/CSS/JavaScript on the frontend, "
    "using MySQL for data storage.",
    size=11
)
doc.add_paragraph()
add_para("Key achievements of this project:", bold=True, size=12)
achievements = [
    "Multi-role authentication system (user, seller, mechanic, rental, admin)",
    "Fully automated database setup with migration/patching support",
    "Real-time email notification system for all booking events",
    "AI-powered chatbot using Google Gemini 2.5 Flash",
    "Interactive map integration for finding mechanics and service centres",
    "Peer-to-peer car marketplace with admin moderation",
    "Gzip compression and static file caching for performance",
    "Multi-portal architecture: separate dashboards for each user type",
    "Support ticket system with live messaging",
    "SOS emergency mechanic request feature",
]
for a in achievements:
    add_bullet(a)

doc.add_paragraph()
doc.add_paragraph()
footer_p = doc.add_paragraph()
footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
fr = footer_p.add_run(f"CarConnect Project Documentation  |  Generated on {datetime.date.today().strftime('%d %B %Y')}")
fr.italic = True
fr.font.size = Pt(10)
fr.font.color.rgb = RGBColor(0x99, 0x99, 0x99)

# ── Save ──────────────────────────────────────────────────────
output_path = r"c:\Users\kshit\OneDrive\Desktop\e\car project\CarConnect_Project_Documentation.docx"
doc.save(output_path)
print(f"\n✅  Document saved to:\n    {output_path}")
