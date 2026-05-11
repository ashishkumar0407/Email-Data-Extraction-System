"""Bonus: sentiment scoring + naive spam probability."""
from __future__ import annotations
import pandas as pd
from .logger import get_logger

log = get_logger(__name__)

SPAM_TOKENS = ["winner", "prize", "free money", "click here", "lottery", "crypto giveaway", "claim"]

def add_sentiment(df: pd.DataFrame) -> pd.DataFrame:
    try:
        from textblob import TextBlob
    except ImportError:
        log.warning("textblob not installed; skipping sentiment.")
        df["sentiment"] = 0.0
    else:
        df["sentiment"] = df["body_clean"].fillna("").map(lambda t: TextBlob(t).sentiment.polarity)

    body_lower = df["body_clean"].fillna("").str.lower()
    df["spam_score"] = body_lower.map(lambda t: sum(1 for s in SPAM_TOKENS if s in t) / len(SPAM_TOKENS))
    df["is_spam"] = df["spam_score"] > 0.15
    return df
