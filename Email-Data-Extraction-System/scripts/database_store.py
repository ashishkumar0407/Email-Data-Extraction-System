"""Persist processed emails to SQLite (default), MySQL, Excel and Google Sheets."""
from __future__ import annotations
import sqlite3
import pandas as pd

from .config import (SQLITE_DB, EXCEL_REPORT, MYSQL_CONFIG,
                     GSHEETS_CREDENTIALS, GSHEETS_SHEET_NAME, PROCESSED_CSV)
from .logger import get_logger

log = get_logger(__name__)

EXPORT_COLS = [
    "id", "sender_name", "sender_email", "subject", "date", "body_clean",
    "has_attachment", "attachment_names", "extracted_emails", "extracted_phones",
    "category", "keywords", "month", "weekday", "hour",
]

def _slim(df: pd.DataFrame) -> pd.DataFrame:
    cols = [c for c in EXPORT_COLS if c in df.columns]
    return df[cols].copy()

# --- SQLite -----------------------------------------------------------------
def to_sqlite(df: pd.DataFrame, db_path=SQLITE_DB, table: str = "emails") -> None:
    log.info("Writing %d rows to SQLite %s [%s]", len(df), db_path, table)
    with sqlite3.connect(db_path) as conn:
        _slim(df).to_sql(table, conn, if_exists="replace", index=False)
        conn.execute(f"CREATE INDEX IF NOT EXISTS idx_{table}_sender ON {table}(sender_email);")
        conn.execute(f"CREATE INDEX IF NOT EXISTS idx_{table}_date   ON {table}(date);")

# --- MySQL ------------------------------------------------------------------
def to_mysql(df: pd.DataFrame, table: str = "emails") -> None:
    try:
        from sqlalchemy import create_engine
        cfg = MYSQL_CONFIG
        url = f"mysql+pymysql://{cfg['user']}:{cfg['password']}@{cfg['host']}:{cfg['port']}/{cfg['database']}"
        engine = create_engine(url)
        _slim(df).to_sql(table, engine, if_exists="replace", index=False)
        log.info("Wrote %d rows to MySQL", len(df))
    except Exception as e:
        log.warning("MySQL write skipped: %s", e)

# --- Excel ------------------------------------------------------------------
def to_excel(df: pd.DataFrame, path=EXCEL_REPORT) -> None:
    log.info("Writing Excel report to %s", path)
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        _slim(df).to_excel(xw, sheet_name="Emails", index=False)
        df.groupby("category").size().rename("count").to_frame()\
          .to_excel(xw, sheet_name="By Category")
        df.groupby("month").size().rename("count").to_frame()\
          .to_excel(xw, sheet_name="Monthly Volume")
        df["sender_email"].value_counts().head(20).rename("count").to_frame()\
          .to_excel(xw, sheet_name="Top Senders")

# --- Google Sheets ----------------------------------------------------------
def to_gsheets(df: pd.DataFrame, sheet_name: str = GSHEETS_SHEET_NAME) -> None:
    if not GSHEETS_CREDENTIALS.exists():
        log.warning("Google Sheets credentials not found at %s — skipping.", GSHEETS_CREDENTIALS)
        return
    try:
        import gspread
        from oauth2client.service_account import ServiceAccountCredentials
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name(str(GSHEETS_CREDENTIALS), scope)
        client = gspread.authorize(creds)
        try:
            sh = client.open(sheet_name)
        except Exception:
            sh = client.create(sheet_name)
        ws = sh.sheet1
        ws.clear()
        slim = _slim(df).astype(str)
        ws.update([slim.columns.tolist()] + slim.values.tolist())
        log.info("Wrote %d rows to Google Sheet '%s'", len(df), sheet_name)
    except Exception as e:
        log.warning("Google Sheets write skipped: %s", e)

def store_all(df: pd.DataFrame | None = None) -> None:
    if df is None:
        df = pd.read_csv(PROCESSED_CSV)
    to_sqlite(df)
    to_excel(df)
    to_gsheets(df)

if __name__ == "__main__":
    store_all()
