import os
import smtplib
import sqlite3
from datetime import date, datetime, timedelta
from email.message import EmailMessage
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

try:
    from dotenv import load_dotenv
except ImportError:  # Keeps the app runnable before optional local dependencies are installed.
    def load_dotenv(*args, **kwargs):
        return False

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "local-development-key-change-me")
DB_PATH = BASE_DIR / "instance" / "bookings.db"

CONSULTANTS = {
    "dharmendra-singh": {"name": "Dharmendra Singh", "credentials": "MS, MTech", "role": "Founder & Certified Education Consultant", "initials": "DS"},
    "garima-singh": {"name": "Garima Singh", "credentials": "MTech", "role": "Certified Education Consultant", "initials": "GS"},
    "karan-singh": {"name": "Karan Singh", "credentials": "", "role": "Experienced Certified Education Consultant", "initials": "KS"},
    "naved-ahmed": {"name": "Naved Ahmed", "credentials": "", "role": "Experienced Certified Education Consultant", "initials": "NA"},
}

COUNTRIES = [
    {"slug": "europe", "name": "Europe", "flag": "🇪🇺", "universities": ["University of Amsterdam", "KU Leuven", "Trinity College Dublin", "University of Copenhagen", "University of Helsinki"]},
    {"slug": "uk", "name": "United Kingdom", "flag": "🇬🇧", "universities": ["University of Birmingham", "University of Leeds", "University of Nottingham", "University of Leicester", "University of Sheffield"]},
    {"slug": "us", "name": "United States", "flag": "🇺🇸", "universities": ["Arizona State University", "Northeastern University", "Purdue University", "University of South Florida", "University at Buffalo"]},
    {"slug": "russia", "name": "Russia", "flag": "🇷🇺", "universities": ["Lomonosov Moscow State University", "HSE University", "Saint Petersburg State University", "Kazan Federal University", "RUDN University"]},
    {"slug": "new-zealand", "name": "New Zealand", "flag": "🇳🇿", "universities": ["University of Auckland", "University of Otago", "Victoria University of Wellington", "University of Canterbury", "Massey University"]},
    {"slug": "australia", "name": "Australia", "flag": "🇦🇺", "universities": ["Griffith University", "Deakin University", "University of Wollongong", "Curtin University", "RMIT University"]},
]


def get_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                consultant_slug TEXT NOT NULL,
                booking_date TEXT NOT NULL,
                booking_time TEXT NOT NULL,
                client_name TEXT NOT NULL,
                client_email TEXT NOT NULL,
                client_phone TEXT,
                notes TEXT,
                created_at TEXT NOT NULL,
                UNIQUE(consultant_slug, booking_date, booking_time)
            )
        """)


def send_confirmation(booking, consultant):
    username = os.getenv("MAIL_USERNAME")
    password = os.getenv("MAIL_PASSWORD")
    if not username or not password:
        return False
    msg = EmailMessage()
    msg["Subject"] = f"Consultation confirmed with {consultant['name']}"
    msg["From"] = os.getenv("MAIL_FROM", username)
    msg["To"] = booking["client_email"]
    msg.set_content(
        f"Hello {booking['client_name']},\n\nYour one-hour consultation with {consultant['name']} is confirmed for "
        f"{booking['booking_date']} at {booking['booking_time']} (UK time).\n\nStudy in West Education Consultancy"
    )
    with smtplib.SMTP(os.getenv("MAIL_HOST", "smtp.gmail.com"), int(os.getenv("MAIL_PORT", "587"))) as server:
        server.starttls()
        server.login(username, password)
        server.send_message(msg)
    admin = os.getenv("BUSINESS_EMAIL")
    if admin:
        msg.replace_header("To", admin)
        msg.replace_header("Subject", f"New consultation booking: {booking['client_name']}")
        with smtplib.SMTP(os.getenv("MAIL_HOST", "smtp.gmail.com"), int(os.getenv("MAIL_PORT", "587"))) as server:
            server.starttls()
            server.login(username, password)
            server.send_message(msg)
    return True


@app.context_processor
def globals_for_templates():
    return {"consultants": CONSULTANTS, "current_year": datetime.now().year}


@app.route("/")
def home():
    return render_template("home.html", countries=COUNTRIES)


@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.route("/consultants")
def consultant_list():
    return render_template("consultants.html")


@app.route("/countries/<slug>")
def country(slug):
    selected = next((item for item in COUNTRIES if item["slug"] == slug), None)
    if not selected:
        return redirect(url_for("home"))
    return render_template("country.html", country=selected)


@app.route("/book")
def book():
    return render_template("select_consultant.html")


@app.route("/book/<consultant_slug>", methods=["GET", "POST"])
def consultant_calendar(consultant_slug):
    consultant = CONSULTANTS.get(consultant_slug)
    if not consultant:
        return redirect(url_for("book"))
    start = date.today()
    days = [start + timedelta(days=i) for i in range(28) if (start + timedelta(days=i)).weekday() < 5]
    slots = [f"{hour:02d}:00" for hour in range(9, 17)]
    with get_db() as db:
        taken = {(row["booking_date"], row["booking_time"]) for row in db.execute(
            "SELECT booking_date, booking_time FROM bookings WHERE consultant_slug = ?", (consultant_slug,)
        ).fetchall()}
    if request.method == "POST":
        booking = {key: request.form.get(key, "").strip() for key in ["booking_date", "booking_time", "client_name", "client_email", "client_phone", "notes"]}
        valid_dates = {d.isoformat() for d in days}
        if booking["booking_date"] not in valid_dates or booking["booking_time"] not in slots or not booking["client_name"] or "@" not in booking["client_email"]:
            flash("Please complete all required fields and select an available time.", "error")
        else:
            try:
                with get_db() as db:
                    db.execute("INSERT INTO bookings (consultant_slug, booking_date, booking_time, client_name, client_email, client_phone, notes, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                               (consultant_slug, booking["booking_date"], booking["booking_time"], booking["client_name"], booking["client_email"], booking["client_phone"], booking["notes"], datetime.now().isoformat()))
                emailed = send_confirmation(booking, consultant)
                return render_template("confirmation.html", booking=booking, consultant=consultant, emailed=emailed)
            except sqlite3.IntegrityError:
                flash("That appointment has just been booked. Please choose another time.", "error")
    return render_template("calendar.html", consultant=consultant, consultant_slug=consultant_slug, days=days, slots=slots, taken=taken)


init_db()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5003)
