"""Optional ML-based category classifier (Logistic Regression on TF-IDF)."""
from __future__ import annotations
import pandas as pd
from .logger import get_logger

log = get_logger(__name__)

def train_and_predict(df: pd.DataFrame) -> pd.DataFrame:
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import Pipeline
    except ImportError:
        log.warning("scikit-learn missing; returning rule-based category only.")
        return df

    if "category" not in df.columns or df["category"].nunique() < 2:
        return df
    text = (df["subject_clean"].fillna("") + " " + df["body_clean"].fillna(""))
    pipe = Pipeline([("tfidf", TfidfVectorizer(max_features=3000, stop_words="english")),
                     ("clf",   LogisticRegression(max_iter=400))])
    pipe.fit(text, df["category"])
    df["category_ml"] = pipe.predict(text)
    log.info("ML categorization complete.")
    return df
