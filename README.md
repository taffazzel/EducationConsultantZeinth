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

## Add the supplied images

Place these files in `static/images/`:

- `homepage-Countries_we_work.webp` — optional destination image (the current design uses clean flag cards and does not require it)
- `dharmendra-singh.jpg` — founder portrait

The homepage hero no longer uses an image (`homepage-1.jpg`) — it's a text-and-stats layout instead.

The layout includes polished fallbacks, so it still runs before the images are added.

## Email confirmation

Copy `.env.example` to `.env` and provide the mail settings. For Gmail, use an App Password rather than the normal account password. If email settings are omitted, bookings are still saved and the confirmation page explains that email delivery is not active.

## AWS Lightsail

For production, run with Gunicorn behind Nginx:

```bash
gunicorn --bind 127.0.0.1:8000 app:app
```

Set a strong `SECRET_KEY`, protect the `.env` file, configure HTTPS, and back up `instance/bookings.db`. For larger usage, move bookings to PostgreSQL.
