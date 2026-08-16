<<<<<<< HEAD
# Zenith Overseas Consultancy

A professional multi-page Flask website for Zenith Overseas Consultancy, with consultant-specific booking calendars, a student registration form, a contact enquiry form, SQLite storage, double-booking protection, and optional email confirmations.

## Run locally on macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Open `http://127.0.0.1:5003`.

## Run locally on Windows

**PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python app.py
```

**Command Prompt (cmd.exe):**

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
copy .env.example .env
python app.py
```

Then open `http://127.0.0.1:5003` in your browser.

Notes:

- Requires [Python 3.10+](https://www.python.org/downloads/windows/) installed and on your `PATH` (check with `python --version`). During install, tick "Add python.exe to PATH".
- If PowerShell blocks the activation script with an execution-policy error, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` in that same window, then activate again.
- To stop the server, press `Ctrl+C` in the terminal.
- To come back later, you only need `.venv\Scripts\Activate.ps1` (or `activate.bat`) followed by `python app.py` — no need to reinstall dependencies.

## Images

These files live in `static/images/`:

- `zenith-logo.png` — brand logo, used in the header and footer
- `khaleel-founder.jpeg` — founder portrait, used on the About page
- `homepage-Countries_we_work.webp` — global network image on the homepage
- `homepage-1.jpg` — image on the "Why Zenith?" page

The layout includes polished fallbacks, so it still runs if any image is missing.

## Email confirmation

Copy `.env.example` to `.env` and provide the mail settings. For Gmail, use an App Password rather than the normal account password. If email settings are omitted, bookings are still saved and the confirmation page explains that email delivery is not active.

## AWS Lightsail

For production, run with Gunicorn behind Nginx:

```bash
gunicorn --bind 127.0.0.1:8000 app:app
```

Set a strong `SECRET_KEY`, protect the `.env` file, configure HTTPS, and back up `instance/bookings.db`. For larger usage, move bookings to PostgreSQL.
=======
# EducationConsultantZeinth
>>>>>>> 6ed05b30a0eb7a2c2006f8bc351b015a05d43850
