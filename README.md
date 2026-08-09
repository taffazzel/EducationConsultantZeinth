# Study in West Education Consultancy

A professional multi-page Flask website with consultant-specific booking calendars, SQLite booking storage, double-booking protection, and optional email confirmations.

## Run locally on macOS

```bash
cd flask_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Open `http://127.0.0.1:5000`.

## Add the supplied images

Place these files in `static/images/`:

- `homepage-1.jpg` — homepage hero image
- `homepage-Countries_we_work.webp` — optional destination image (the current design uses clean flag cards and does not require it)
- `dharmendra-singh.jpg` — founder portrait

The layout includes polished fallbacks, so it still runs before the images are added.

## Email confirmation

Copy `.env.example` to `.env` and provide the mail settings. For Gmail, use an App Password rather than the normal account password. If email settings are omitted, bookings are still saved and the confirmation page explains that email delivery is not active.

## AWS Lightsail

For production, run with Gunicorn behind Nginx:

```bash
gunicorn --bind 127.0.0.1:8000 app:app
```

Set a strong `SECRET_KEY`, protect the `.env` file, configure HTTPS, and back up `instance/bookings.db`. For larger usage, move bookings to PostgreSQL.
