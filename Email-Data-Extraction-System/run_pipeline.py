"""End-to-end pipeline runner.

    python run_pipeline.py
"""
from scripts.logger import get_logger
from scripts.extract_emails  import extract
from scripts.clean_data      import clean
from scripts.sentiment_analysis import add_sentiment
from scripts.database_store  import store_all
from scripts.generate_reports import build_charts

log = get_logger("pipeline")

def main() -> None:
    log.info("STEP 1/5 — Extract")
    df = extract()
    log.info("STEP 2/5 — Clean & enrich")
    df = clean(df)
    log.info("STEP 3/5 — Sentiment + spam")
    df = add_sentiment(df)
    log.info("STEP 4/5 — Store (SQLite / Excel / GSheets)")
    store_all(df)
    log.info("STEP 5/5 — Charts")
    build_charts(df)
    log.info("Pipeline complete. Rows processed: %d", len(df))

if __name__ == "__main__":
    main()
