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

BUSINESS_NAME = "Zenith Overseas Consultancy"
BUSINESS_EMAIL = os.getenv("BUSINESS_EMAIL", "info@zenithoc.com")

OFFICES = [
    {
        "name": "Corporate Office",
        "lines": ["Wembley", "London", "United Kingdom"],
        "phone": "+44 7778 063555",
        "phone_link": "+447778063555",
    },
    {
        "name": "India Office",
        "lines": [
            "Gokulam Building, Sabari Towers",
            "W-110, 3rd Avenue, Anna Nagar",
            "Chennai, Tamil Nadu 600040",
        ],
        "phone": "",
        "phone_link": "",
    },
]

CONSULTANTS = {
    "john": {
        "name": "John",
        "credentials": "MSc, PGCE",
        "role": "Senior Education Consultant",
        "initials": "JO",
        "linkedin": "https://www.linkedin.com/in/john-zenithoc",
    },
    "alia": {
        "name": "Alia",
        "credentials": "MA",
        "role": "Education Consultant",
        "initials": "AL",
        "linkedin": "https://www.linkedin.com/in/alia-zenithoc",
    },
    "karan": {
        "name": "Karan",
        "credentials": "MBA",
        "role": "Education Consultant",
        "initials": "KA",
        "linkedin": "https://www.linkedin.com/in/karan-zenithoc",
    },
    "ahmed": {
        "name": "Ahmed",
        "credentials": "",
        "role": "Education Consultant",
        "initials": "AH",
        "linkedin": "https://www.linkedin.com/in/ahmed-zenithoc",
    },
}

COUNTRIES = [
    {"slug": "europe", "name": "Europe", "flag": "🇪🇺", "universities": ["University of Amsterdam", "KU Leuven", "Trinity College Dublin", "University of Copenhagen", "University of Helsinki"]},
    {"slug": "uk", "name": "United Kingdom", "flag": "🇬🇧", "universities": ["University of Birmingham", "University of Leeds", "University of Nottingham", "University of Leicester", "University of Sheffield"]},
    {"slug": "us", "name": "United States", "flag": "🇺🇸", "universities": ["Arizona State University", "Northeastern University", "Purdue University", "University of South Florida", "University at Buffalo"]},
    {"slug": "russia", "name": "Russia", "flag": "🇷🇺", "universities": ["Lomonosov Moscow State University", "HSE University", "Saint Petersburg State University", "Kazan Federal University", "RUDN University"]},
    {"slug": "new-zealand", "name": "New Zealand", "flag": "🇳🇿", "universities": ["University of Auckland", "University of Otago", "Victoria University of Wellington", "University of Canterbury", "Massey University"]},
    {"slug": "australia", "name": "Australia", "flag": "🇦🇺", "universities": ["Griffith University", "Deakin University", "University of Wollongong", "Curtin University", "RMIT University"]},
    {"slug": "turkey", "name": "Turkey", "flag": "🇹🇷", "universities": ["Istanbul Technical University", "Bogazici University", "Middle East Technical University", "Koc University", "Sabanci University"]},
    {"slug": "south-america", "name": "South America", "flag": "🌎", "universities": ["Universidad de Buenos Aires", "Universidade de São Paulo", "Pontificia Universidad Católica de Chile", "Universidad Nacional de Colombia", "Universidad de los Andes"]},
]

QUALIFICATIONS = ["High School", "Diploma", "Bachelor's Degree", "Master's Degree", "Other"]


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
        db.execute("""
            CREATE TABLE IF NOT EXISTS enquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject_interested TEXT NOT NULL,
                country_interested TEXT NOT NULL,
                qualification TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def send_mail(to_address, subject, body):
    username = os.getenv("MAIL_USERNAME")
    password = os.getenv("MAIL_PASSWORD")
    if not username or not password:
        return False
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = os.getenv("MAIL_FROM", username)
    msg["To"] = to_address
    msg.set_content(body)
    with smtplib.SMTP(os.getenv("MAIL_HOST", "smtp.gmail.com"), int(os.getenv("MAIL_PORT", "587"))) as server:
        server.starttls()
        server.login(username, password)
        server.send_message(msg)
    return True


def send_confirmation(booking, consultant):
    emailed = send_mail(
        booking["client_email"],
        f"Consultation confirmed with {consultant['name']}",
        f"Hello {booking['client_name']},\n\nYour one-hour consultation with {consultant['name']} is confirmed for "
        f"{booking['booking_date']} at {booking['booking_time']} (UK time).\n\n{BUSINESS_NAME}",
    )
    if emailed and BUSINESS_EMAIL:
        send_mail(
            BUSINESS_EMAIL,
            f"New consultation booking: {booking['client_name']}",
            f"{booking['client_name']} ({booking['client_email']}, {booking['client_phone'] or 'no phone given'}) "
            f"booked {consultant['name']} for {booking['booking_date']} at {booking['booking_time']}.\n\n"
            f"Notes: {booking['notes'] or 'none'}",
        )
    return emailed


def send_registration_confirmation(registration):
    emailed = send_mail(
        registration["email"],
        f"Thanks for registering with {BUSINESS_NAME}",
        f"Hello {registration['name']},\n\nThank you for registering with {BUSINESS_NAME}. We've received your "
        f"interest in studying {registration['subject_interested']} in {registration['country_interested']} "
        f"({registration['qualification']}). One of our consultants will be in touch shortly to guide you through "
        f"the next steps.\n\nWarm regards,\n{BUSINESS_NAME}",
    )
    if emailed and BUSINESS_EMAIL:
        send_mail(
            BUSINESS_EMAIL,
            f"New student registration: {registration['name']}",
            f"{registration['name']} ({registration['email']}) registered interest in "
            f"{registration['subject_interested']} in {registration['country_interested']}, "
            f"qualification: {registration['qualification']}.",
        )
    return emailed


@app.context_processor
def globals_for_templates():
    return {
        "consultants": CONSULTANTS,
        "current_year": datetime.now().year,
        "business_name": BUSINESS_NAME,
        "business_email": BUSINESS_EMAIL,
        "offices": OFFICES,
        "countries_nav": COUNTRIES,
    }


@app.route("/")
def home():
    return render_template("home.html", countries=COUNTRIES)


@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/why-zenith")
def why_zenith():
    return render_template("why_zenith.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    submitted = False
    if request.method == "POST":
        enquiry = {key: request.form.get(key, "").strip() for key in ["name", "email", "subject", "message"]}
        if not enquiry["name"] or "@" not in enquiry["email"] or not enquiry["subject"] or not enquiry["message"]:
            flash("Please complete all fields with a valid email address.", "error")
        else:
            with get_db() as db:
                db.execute(
                    "INSERT INTO enquiries (name, email, subject, message, created_at) VALUES (?, ?, ?, ?, ?)",
                    (enquiry["name"], enquiry["email"], enquiry["subject"], enquiry["message"], datetime.now().isoformat()),
                )
            if BUSINESS_EMAIL:
                send_mail(
                    BUSINESS_EMAIL,
                    f"New enquiry: {enquiry['subject']}",
                    f"From: {enquiry['name']} ({enquiry['email']})\n\n{enquiry['message']}",
                )
            submitted = True
    return render_template("contact.html", submitted=submitted)


@app.route("/consultants")
def consultant_list():
    return render_template("consultants.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        registration = {key: request.form.get(key, "").strip() for key in ["name", "email", "subject_interested", "country_interested", "qualification"]}
        if not all(registration.values()) or "@" not in registration["email"]:
            flash("Please complete all fields with a valid email address.", "error")
        else:
            with get_db() as db:
                db.execute(
                    "INSERT INTO registrations (name, email, subject_interested, country_interested, qualification, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (registration["name"], registration["email"], registration["subject_interested"], registration["country_interested"], registration["qualification"], datetime.now().isoformat()),
                )
            emailed = send_registration_confirmation(registration)
            return render_template("registration_confirmation.html", registration=registration, emailed=emailed)
    return render_template("register.html", countries=COUNTRIES, qualifications=QUALIFICATIONS)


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
