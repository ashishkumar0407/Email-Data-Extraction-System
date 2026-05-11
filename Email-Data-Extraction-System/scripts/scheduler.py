"""Run the full pipeline on a schedule."""
from __future__ import annotations
import time
import schedule

from .config import REFRESH_INTERVAL_MIN
from .logger import get_logger
from .extract_emails  import extract
from .clean_data      import clean
from .database_store  import store_all
from .generate_reports import build_charts

log = get_logger(__name__)

def job() -> None:
    log.info("=== Scheduled pipeline run starting ===")
    try:
        df = extract()
        df = clean(df)
        store_all(df)
        build_charts(df)
        log.info("=== Scheduled pipeline run finished ===")
    except Exception as e:
        log.exception("Pipeline run failed: %s", e)

if __name__ == "__main__":
    job()  # run once immediately
    schedule.every(REFRESH_INTERVAL_MIN).minutes.do(job)
    log.info("Scheduler armed: every %d min", REFRESH_INTERVAL_MIN)
    while True:
        schedule.run_pending()
        time.sleep(30)
