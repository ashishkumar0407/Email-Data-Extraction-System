"""Generate matplotlib PNG charts and summary tables."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .config import PROCESSED_CSV, REPORTS_DIR
from .logger import get_logger

log = get_logger(__name__)

def _save(fig, name: str) -> Path:
    out = REPORTS_DIR / name
    fig.tight_layout(); fig.savefig(out, dpi=130); plt.close(fig)
    return out

def build_charts(df: pd.DataFrame | None = None) -> list[Path]:
    if df is None:
        df = pd.read_csv(PROCESSED_CSV, parse_dates=["date"])
    paths: list[Path] = []

    # Daily volume
    daily = df.groupby(df["date"].dt.date).size()
    fig, ax = plt.subplots(figsize=(10, 4))
    daily.plot(ax=ax, color="#2563eb")
    ax.set_title("Daily Email Volume"); ax.set_ylabel("Emails"); ax.set_xlabel("Date")
    paths.append(_save(fig, "daily_volume.png"))

    # Top senders
    top = df["sender_email"].value_counts().head(10)
    fig, ax = plt.subplots(figsize=(8, 5))
    top.plot.barh(ax=ax, color="#16a34a")
    ax.invert_yaxis(); ax.set_title("Top 10 Senders"); ax.set_xlabel("Emails")
    paths.append(_save(fig, "top_senders.png"))

    # Category pie
    cats = df["category"].value_counts()
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(cats, labels=cats.index, autopct="%1.1f%%", startangle=90)
    ax.set_title("Category Distribution")
    paths.append(_save(fig, "category_distribution.png"))

    log.info("Generated %d chart(s)", len(paths))
    return paths

if __name__ == "__main__":
    build_charts()
