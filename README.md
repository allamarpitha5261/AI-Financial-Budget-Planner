# AI Financial Budget Planner

A Flask demo for tracking income, expenses, budget limits, savings goals, and financial summaries. It stores data in SQLite.

## Run locally

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Deploy on Render

The `render.yaml` Blueprint runs the app with Gunicorn on Render's free web service plan. Free service filesystems are temporary, so SQLite entries can disappear after a restart or redeploy. Use sample data only; do not enter bank credentials or sensitive real financial information.

## Recovered project files

The Flask app was recovered from the ZIP archive previously committed to this repository. The original home page was missing, so `/` now opens the dashboard. The archive did not include the original database, so the app creates a fresh one at startup.
