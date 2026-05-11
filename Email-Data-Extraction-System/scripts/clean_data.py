"""Clean and enrich the raw email dataset.

Usage:
    python -m scripts.clean_data
"""
from __future__ import annotations
import re
import pandas as pd

from .config import RAW_CSV, PROCESSED_CSV, CATEGORY_KEYWORDS, BUSINESS_KEYWORDS
from .logger import get_logger

log = get_logger(__name__)

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{2,4}\)?[\s-]?)?\d{3,4}[\s-]?\d{3,4}")
WS_RE    = re.compile(r"\s+")

def _clean_text(s: str) -> str:
    if not isinstance(s, str): return ""
    s = re.sub(r"<[^>]+>", " ", s)            # strip HTML
    s = re.sub(r"http\S+", " ", s)            # strip URLs
    s = WS_RE.sub(" ", s).strip()
    return s

def _categorize(text: str) -> str:
    t = text.lower()
    scores = {cat: sum(1 for kw in kws if kw in t) for cat, kws in CATEGORY_KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "Other"

def _extract_keywords(text: str) -> str:
    t = text.lower()
    found = [kw for kw in BUSINESS_KEYWORDS if kw in t]
    return ";".join(sorted(set(found)))

def clean(df: pd.DataFrame | None = None) -> pd.DataFrame:
    if df is None:
        log.info("Loading raw CSV: %s", RAW_CSV)
        df = pd.read_csv(RAW_CSV)

    log.info("Cleaning %d rows...", len(df))

    # null handling
    for col in ("sender_name", "sender_email", "subject", "body", "attachment_names"):
        if col in df.columns: df[col] = df[col].fillna("")
    if "has_attachment" in df.columns:
        df["has_attachment"] = df["has_attachment"].fillna(False).astype(bool)

    # text cleaning
    df["subject_clean"] = df["subject"].map(_clean_text)
    df["body_clean"]    = df["body"].map(_clean_text)

    # timestamp normalization
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["date_only"] = df["date"].dt.date
    df["month"]     = df["date"].dt.to_period("M").astype(str)
    df["weekday"]   = df["date"].dt.day_name()
    df["hour"]      = df["date"].dt.hour

    # regex extraction
    full_text = df["subject_clean"] + " " + df["body_clean"]
    df["extracted_emails"] = full_text.map(lambda t: ";".join(sorted(set(EMAIL_RE.findall(t)))))
    df["extracted_phones"] = full_text.map(lambda t: ";".join(sorted({p.strip() for p in PHONE_RE.findall(t) if len(re.sub(r"\D","",p)) >= 7})))

    # categorization + keywords
    df["category"] = full_text.map(_categorize)
    df["keywords"] = full_text.map(_extract_keywords)

    # dedup
    before = len(df)
    df = df.drop_duplicates(subset=["sender_email", "subject_clean", "date"]).reset_index(drop=True)
    log.info("Removed %d duplicates", before - len(df))

    df = df.dropna(subset=["date"])
    df.to_csv(PROCESSED_CSV, index=False)
    log.info("Saved processed dataset to %s (%d rows)", PROCESSED_CSV, len(df))
    return df

if __name__ == "__main__":
    clean()
