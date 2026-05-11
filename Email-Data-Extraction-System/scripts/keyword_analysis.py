"""Keyword frequency analysis using simple counting + TF-IDF.

Usage:
    python -m scripts.keyword_analysis
"""
from __future__ import annotations
from collections import Counter
import re
import pandas as pd

from .config import PROCESSED_CSV
from .logger import get_logger

log = get_logger(__name__)

STOPWORDS = set("""
a an the and or but if while of in on at to for with from by is are was were be been being
this that these those it its as not no yes you your we our they their he she his her i me my
have has had do does did will would could should can may might must just so than then there here
hi hello dear regards thanks thank please kindly best
""".split())

WORD_RE = re.compile(r"[A-Za-z]{3,}")

def keyword_frequency(df: pd.DataFrame, top_n: int = 30) -> pd.DataFrame:
    text = " ".join((df["subject_clean"].fillna("") + " " + df["body_clean"].fillna("")).tolist()).lower()
    words = [w for w in WORD_RE.findall(text) if w not in STOPWORDS]
    common = Counter(words).most_common(top_n)
    return pd.DataFrame(common, columns=["keyword", "frequency"])

def tfidf_keywords(df: pd.DataFrame, top_n: int = 30) -> pd.DataFrame:
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
    except ImportError:
        log.warning("scikit-learn not installed; skipping TF-IDF.")
        return pd.DataFrame(columns=["keyword", "tfidf"])
    docs = (df["subject_clean"].fillna("") + " " + df["body_clean"].fillna("")).tolist()
    vec  = TfidfVectorizer(stop_words="english", max_features=top_n, ngram_range=(1, 2))
    X = vec.fit_transform(docs)
    scores = X.sum(axis=0).A1
    return pd.DataFrame({"keyword": vec.get_feature_names_out(), "tfidf": scores})\
             .sort_values("tfidf", ascending=False).reset_index(drop=True)

if __name__ == "__main__":
    df = pd.read_csv(PROCESSED_CSV)
    print(keyword_frequency(df).head(15))
