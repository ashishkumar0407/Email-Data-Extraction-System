# Interview Preparation

## 15 Project-Specific Q&A

1. **Walk me through this project.**
   End-to-end Python system that extracts Outlook emails using `win32com`, cleans them with Pandas/Regex, categorizes via rule-based + ML logic, persists to SQLite/Excel/Google Sheets, and exposes a Streamlit dashboard with KPIs and downloadable reports.

2. **Why SQLite as the default store?**
   Zero-config, file-based, supports SQL, perfect for a single-user analytics use case. MySQL is plugged in via SQLAlchemy when scaling out.

3. **How do you connect to Outlook from Python?**
   `win32com.client.Dispatch("Outlook.Application").GetNamespace("MAPI")` — then iterate `Items` of the desired folder. Falls back to a dummy generator on non-Windows machines.

4. **How do you extract phone numbers and emails?**
   Pre-compiled `re` patterns with sane min-length checks for phones and a standard RFC-lite pattern for email addresses.

5. **How is categorization done?**
   Rule-based scoring against a keyword dictionary (`config.CATEGORY_KEYWORDS`) and an optional `LogisticRegression` over TF-IDF for ML categorization.

6. **How do you handle duplicates?**
   `df.drop_duplicates(subset=["sender_email","subject_clean","date"])`.

7. **How do you deal with missing values?**
   Fill text columns with `""`, coerce booleans, and `pd.to_datetime(..., errors="coerce")` then drop rows whose date couldn't be parsed.

8. **Why TF-IDF for keywords?**
   It surfaces words/phrases that are frequent in a document but rare in the corpus, giving a much better "signal" than raw counts.

9. **How would you scale this to millions of emails?**
   Switch to MySQL/Postgres + partitioned tables, replace Pandas with chunked processing or Spark, replace `win32com` with Microsoft Graph API + a queue (Kafka/SQS), containerize and run on Kubernetes.

10. **How do you log errors?**
    `logging` with `RotatingFileHandler` (2 MB × 5 files) plus stream handler — every I/O boundary uses `try/except` with `log.exception`.

11. **How do you schedule the pipeline?**
    The `schedule` library inside `scripts/scheduler.py`; in production use cron or Windows Task Scheduler invoking `python run_pipeline.py`.

12. **Where is sentiment computed?**
    `TextBlob.sentiment.polarity` on the cleaned body. Spam score is a simple ratio of spam-token hits.

13. **How do you write to Google Sheets?**
    `gspread` + service-account JSON; full sheet refresh on each run.

14. **What tests would you add?**
    Unit tests for each regex, a fixture-based test for `clean.clean()`, a smoke test that runs the pipeline against a tiny fixture CSV.

15. **What would you improve next?**
    Replace rule-based categorization with a fine-tuned transformer, add real-time ingestion via Microsoft Graph webhooks, push alerts to Slack/Teams.

## SQL Q&A

- **Find the top 5 senders this month** → `GROUP BY sender_email` + `WHERE strftime('%Y-%m', date) = strftime('%Y-%m','now')` + `LIMIT 5`.
- **Difference between WHERE and HAVING?** WHERE filters rows pre-aggregation; HAVING filters groups post-aggregation.
- **Window function example** → `ROW_NUMBER() OVER (PARTITION BY sender_email ORDER BY date DESC)` to get the latest email per sender.
- **Index strategy** → composite index on `(sender_email, date)` for the top-senders-over-time query.

## Python / Pandas Q&A

- **Difference between `apply`, `map`, `applymap`?** `map` per Series-element, `apply` per row/col, `applymap` deprecated (per-DataFrame-element).
- **How to merge two DataFrames?** `pd.merge(left, right, on="key", how="left|right|inner|outer")`.
- **Memory-efficient reading** → `pd.read_csv(..., chunksize=50_000)` or `dtype` overrides + `usecols`.
- **Vectorization vs `apply`** → vectorized ops in NumPy/Pandas are 10–100× faster than `.apply` with Python callables.
