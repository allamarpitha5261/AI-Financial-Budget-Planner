# AI Financial Budget Planner

A Flask app for tracking income, expenses, budget limits, savings goals, and financial summaries. Data is stored in SQLite.

## Run locally

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Deploy on Render

The repository includes `render.yaml` for Render Blueprint deployment. Import this repository as a Blueprint. It runs Flask through Gunicorn and stores SQLite data on a persistent disk mounted at `/var/data`.

The persistent disk requires a paid Render web service plan. The database is a simple single-file SQLite store and should be treated as a demo, not a production financial service. Do not enter bank credentials or sensitive real financial data.

## Recovered project files

The app source was recovered from the ZIP archive previously committed to this repository. The recovered home page was missing, so `/` now opens the dashboard. Existing financial entries were not present in the archive; the app will create a new database on startup.
