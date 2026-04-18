# Online Quiz Web Application

This project is a simple online quiz web application built with:

- Python Flask for the backend
- MySQL for the database
- HTML, CSS, and JavaScript for the frontend

## Features

- User registration and login
- Quiz listing dashboard
- Timed quiz attempts
- Score storage in MySQL
- Quiz leaderboard and result history

## Project Structure

- `app.py` - Flask application
- `schema.sql` - MySQL database schema and seed data
- `templates/` - HTML templates
- `static/css/style.css` - Frontend styles
- `static/js/app.js` - Frontend interactivity

## Setup

1. Create a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Make sure your MySQL server is running and the configured user can create databases:

4. Set environment variables if needed:

```powershell
$env:DB_HOST="localhost"
$env:DB_PORT="3306"
$env:DB_USER="root"
$env:DB_PASSWORD="your_password"
$env:DB_NAME="online_quiz"
$env:SECRET_KEY="replace-this"
```

5. Run the app:

```powershell
python app.py
```

The app now creates the `online_quiz` database and runs `schema.sql` automatically the first time it connects, if that database does not already exist.

6. Open the browser:

```text
http://127.0.0.1:5000
```

## Notes

- Passwords are stored as hashes using Werkzeug.
- Seed quizzes are included in `schema.sql` so the app has content immediately after setup.
