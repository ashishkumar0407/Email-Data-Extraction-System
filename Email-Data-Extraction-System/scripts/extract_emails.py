"""Extract emails from Microsoft Outlook (win32com) with a graceful dummy-data fallback.

Usage:
    python -m scripts.extract_emails
"""
from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd

from .config import RAW_CSV, OUTLOOK_FOLDER, EXTRACT_LIMIT
from .logger import get_logger
from . import generate_dummy_data

log = get_logger(__name__)

def _extract_outlook(folder_name: str = OUTLOOK_FOLDER, limit: int = EXTRACT_LIMIT) -> pd.DataFrame:
    """Connect to local Outlook via win32com and pull messages from `folder_name`."""
    import win32com.client  # type: ignore  # Windows only
    log.info("Connecting to Outlook (folder=%s, limit=%d)", folder_name, limit)

    outlook = win32com.client.Dispatch("Outlook.Application").GetNamespace("MAPI")
    inbox   = outlook.GetDefaultFolder(6)  # 6 = Inbox
    folder  = inbox if folder_name.lower() == "inbox" else inbox.Folders[folder_name]
    msgs    = folder.Items
    msgs.Sort("[ReceivedTime]", True)

    rows = []
    for i, m in enumerate(msgs):
        if i >= limit: break
        try:
            atts = [a.FileName for a in m.Attachments] if m.Attachments.Count else []
            rows.append({
                "id": i + 1,
                "sender_name":  getattr(m, "SenderName", ""),
                "sender_email": getattr(m, "SenderEmailAddress", ""),
                "subject":      getattr(m, "Subject", ""),
                "date":         m.ReceivedTime.isoformat() if m.ReceivedTime else "",
                "body":         (getattr(m, "Body", "") or "")[:5000],
                "has_attachment": bool(atts),
                "attachment_names": ";".join(atts),
            })
        except Exception as e:
            log.warning("Skipping a message due to error: %s", e)
    return pd.DataFrame(rows)

def extract() -> pd.DataFrame:
    """Try Outlook first, fall back to generated dummy data."""
    try:
        df = _extract_outlook()
        if df.empty:
            raise RuntimeError("Outlook returned 0 rows")
        df.to_csv(RAW_CSV, index=False)
        log.info("Saved %d Outlook emails to %s", len(df), RAW_CSV)
        return df
    except Exception as e:
        log.warning("Outlook extraction failed (%s). Falling back to dummy dataset.", e)
        return generate_dummy_data.generate()

if __name__ == "__main__":
    extract()
