# Setup Guide

## Prerequisites
- Python 3.10+
- (Optional, Windows) Microsoft Outlook desktop client for live extraction
- (Optional) MySQL server if you want to use the MySQL sink
- (Optional) Google Cloud service-account JSON for Google Sheets

## Steps

```bash
git clone <repo>
cd Email-Data-Extraction-System
python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

Edit `scripts/config.py`:
- `OUTLOOK_FOLDER` — Outlook folder to extract from (default `Inbox`)
- `EXTRACT_LIMIT` — max messages per run
- `MYSQL_CONFIG`  — MySQL connection details (only if used)
- `GSHEETS_CREDENTIALS` — path to your service-account JSON
- `REFRESH_INTERVAL_MIN` — scheduler cadence

## Running

```bash
# Full pipeline (extract → clean → store → charts)
python run_pipeline.py

# Dashboard
streamlit run dashboard/streamlit_app.py

# Scheduled mode
python -m scripts.scheduler
```

## Google Sheets (optional)
1. Create a service account in Google Cloud Console.
2. Enable the Google Sheets API and Drive API.
3. Download the JSON key as `credentials.json` in the project root.
4. Share the destination sheet with the service-account email.
