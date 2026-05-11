"""Central configuration for the Email Data Extraction System."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# --- Paths ---
DATA_DIR     = BASE_DIR / "data"
DB_DIR       = BASE_DIR / "database"
REPORTS_DIR  = BASE_DIR / "reports"
LOGS_DIR     = BASE_DIR / "logs"

RAW_CSV       = DATA_DIR / "emails.csv"
PROCESSED_CSV = DATA_DIR / "processed_emails.csv"
SQLITE_DB     = DB_DIR  / "email_data.db"
EXCEL_REPORT  = REPORTS_DIR / "analytics_report.xlsx"
LOG_FILE      = LOGS_DIR / "app.log"

for d in (DATA_DIR, DB_DIR, REPORTS_DIR, LOGS_DIR):
    d.mkdir(parents=True, exist_ok=True)

# --- Outlook ---
OUTLOOK_FOLDER   = "Inbox"
EXTRACT_LIMIT    = 500   # max emails to pull per run

# --- MySQL (optional) ---
MYSQL_CONFIG = {
    "host": "localhost", "port": 3306,
    "user": "root", "password": "", "database": "email_db",
}

# --- Google Sheets (optional) ---
GSHEETS_CREDENTIALS = BASE_DIR / "credentials.json"
GSHEETS_SHEET_NAME  = "Email Analytics"

# --- Categorization keywords ---
CATEGORY_KEYWORDS = {
    "Job Related":     ["job", "vacancy", "hiring", "interview", "resume", "cv", "opportunity", "recruit"],
    "Client Inquiry":  ["inquiry", "quote", "proposal", "pricing", "estimate", "requirement"],
    "Business Lead":   ["lead", "partnership", "collaboration", "deal", "contract", "demo", "trial"],
    "Support Request": ["help", "issue", "problem", "support", "ticket", "error", "bug", "not working"],
    "Spam":            ["lottery", "winner", "prize", "free money", "click here", "viagra", "crypto giveaway"],
}

BUSINESS_KEYWORDS = [
    "invoice", "payment", "purchase order", "po", "contract", "meeting",
    "schedule", "demo", "proposal", "discount", "renewal", "subscription",
    "deadline", "delivery", "shipment", "refund",
]

# --- Scheduler ---
REFRESH_INTERVAL_MIN = 30
