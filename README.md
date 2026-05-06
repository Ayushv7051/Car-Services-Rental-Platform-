# Car Project Setup Guide

Follow these steps to run the project on a new laptop.

## Prerequisites

1.  **Install Python**: Download and install Python (version 3.8 or higher) from [python.org](https://www.python.org/).  
    *Make sure to check the box "Add Python to PATH" during installation.*

2.  **Install XAMPP**: Download and install XAMPP from [apachefriends.org](https://www.apachefriends.org/).  
    *This is needed for the MySQL database.*

## Step-by-Step Setup

### 1. Start the Database
1.  Open **XAMPP Control Panel**.
2.  Start **MySQL** by clicking the "Start" button next to it.
3.  (Optional) Start **Apache** if you want to use phpMyAdmin, but it's not strictly required for the Python app.

### 2. Configure the Project
1.  Open `app.py` in a text editor (like VS Code or Notepad).
2.  Find the `GEMINI_API_KEY` variable (around line 42) and replace `"YOUR_GEMINI_API_KEY"` with your actual Google Gemini API key.
3.  Find the `EMAIL_ADDRESS` and `EMAIL_PASSWORD` variables (around line 38) and update them if you want to use email features.

### 3. Install Dependencies
Open a terminal (Command Prompt or PowerShell) in the project folder and run:
```bash
pip install -r requirements.txt
```

### 4. Run the Application
In the same terminal, run:
```bash
python app.py
```

### 5. Access the App
Open your web browser and go to:
[http://127.0.0.1:5000](http://127.0.0.1:5000) or simply open `index.html` directly if it's a static site (though `app.py` suggests a Flask backend).
Since `app.py` is a Flask app, you should access it via the localhost URL.

## Troubleshooting

-   **Database Error**: Ensure MySQL is running in XAMPP. The app will automatically create the database `car_connect_db` and tables on the first run.
-   **Missing Modules**: If you see errors about missing modules, run `pip install -r requirements.txt` again.
