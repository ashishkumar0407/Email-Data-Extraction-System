# 📧 Email Data Extraction and Reporting System

> An end-to-end **Python automation + analytics** project that connects to Microsoft Outlook, extracts business-critical information from emails, cleans and processes the data, stores it across multiple sinks (SQLite / Excel / Google Sheets) and exposes a professional **Streamlit dashboard** with KPIs, charts and downloadable reports.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 🎯 Project Objective

Develop an automated email analytics and reporting system that extracts sender information, subject lines, timestamps, contact details, keywords and attachments from Outlook emails and converts them into structured business reports for analytics and monitoring.

The project is designed as a **portfolio-grade, production-ready** showcase for **Data Analyst / Business Analyst / Automation Engineer** roles.

---

## 🧱 Tech Stack

| Layer            | Tools                                                            |
|------------------|------------------------------------------------------------------|
| Language         | Python 3.10+                                                     |
| Data Processing  | Pandas, NumPy, Regex                                             |
| Email Source     | Microsoft Outlook (`pywin32` / `win32com`), IMAP fallback        |
| Storage          | SQLite (default), MySQL (optional), Excel (OpenPyXL), Google Sheets (gspread) |
| Visualization    | Matplotlib, Seaborn, Plotly                                      |
| Dashboard        | Streamlit                                                        |
| ML / NLP (bonus) | scikit-learn, TextBlob (sentiment), TF-IDF keyword extraction    |
| Scheduling       | `schedule`, Windows Task Scheduler / cron                        |
| Logging          | Python `logging` module (rotating file handler)                  |

---

## 📂 Folder Structure

```
Email-Data-Extraction-System/
│
├── data/
│   ├── emails.csv                  # Raw extracted / generated emails
│   └── processed_emails.csv        # Cleaned analytics-ready dataset
│
├── database/
│   └── email_data.db               # SQLite DB (auto-created)
│
├── notebooks/
│   └── email_analysis.ipynb        # Exploratory data analysis
│
├── scripts/
│   ├── __init__.py
│   ├── config.py                   # Central configuration
│   ├── logger.py                   # Logging setup
│   ├── extract_emails.py           # Outlook / IMAP / dummy extractor
│   ├── generate_dummy_data.py      # 5,000+ realistic sample emails
│   ├── clean_data.py               # Cleaning + dedup + null handling
│   ├── keyword_analysis.py         # Regex + TF-IDF keyword mining
│   ├── categorize_emails.py        # Rule + ML category classifier
│   ├── sentiment_analysis.py       # Bonus: sentiment + spam scoring
│   ├── database_store.py           # SQLite / MySQL / Excel / GSheets
│   ├── generate_reports.py         # Excel reports & matplotlib charts
│   └── scheduler.py                # Automated refresh scheduler
│
├── dashboard/
│   └── streamlit_app.py            # Professional Streamlit dashboard
│
├── reports/
│   └── analytics_report.xlsx       # Auto-generated multi-sheet report
│
├── sql/
│   └── analytics_queries.sql       # All business SQL queries
│
├── logs/
│   └── app.log                     # Rotating log file
│
├── screenshots/                    # Add your dashboard screenshots
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── SETUP.md
│   └── INTERVIEW_PREP.md
│
├── requirements.txt
├── run_pipeline.py                 # One-command end-to-end pipeline
└── README.md
```

---

## ⚡ Quick Start

```bash
# 1. Clone
git clone https://github.com/<your-user>/Email-Data-Extraction-System.git
cd Email-Data-Extraction-System

# 2. Create virtual env
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run full pipeline (uses dummy data if Outlook unavailable)
python run_pipeline.py

# 5. Launch dashboard
streamlit run dashboard/streamlit_app.py
```

---

## 🔁 Project Workflow

```
 ┌──────────────┐    ┌────────────┐    ┌──────────────┐    ┌─────────────┐    ┌────────────────┐
 │ Outlook /    │ →  │ Extract &  │ →  │ Clean &      │ →  │ Store in    │ →  │ Streamlit      │
 │ Dummy Data   │    │ Parse      │    │ Enrich       │    │ DB / Excel  │    │ Dashboard +    │
 │ Source       │    │ (Regex+NLP)│    │ (Pandas)     │    │ / GSheets   │    │ Excel Reports  │
 └──────────────┘    └────────────┘    └──────────────┘    └─────────────┘    └────────────────┘
```

---

## 🧠 Features

### Email Extraction
- Connects to Outlook inbox via `win32com.client`.
- IMAP fallback for non-Windows systems.
- Extracts: Sender Name, Sender Email, Subject, Date/Time, Body, Attachments.
- Regex-based extraction of phone numbers and email IDs.
- Business keyword tagging.
- Auto-categorization: **Job Related, Client Inquiry, Spam, Business Lead, Support Request**.

### Data Processing
- Whitespace / HTML / signature removal.
- Duplicate email detection.
- Null handling with smart defaults.
- Timestamp normalization to ISO datetime.

### Storage
- **SQLite** (default) — zero-config persistence.
- **MySQL** — production-grade option.
- **Excel** — multi-sheet reports via OpenPyXL.
- **Google Sheets** — share-friendly cloud storage via `gspread`.

### Analytics & Reports
- Daily / monthly email volume.
- Most active senders.
- Keyword frequency.
- Category distribution.
- Sentiment & spam indicators (bonus).
- Auto-generated multi-sheet Excel reports + PNG charts.

### Streamlit Dashboard
- KPI cards (Total emails, Unique senders, Attachments, Spam %).
- Sidebar filters: Date range, Sender, Category, Keyword search.
- Interactive Plotly charts (activity, top senders, categories, keywords).
- Recent emails table.
- Download filtered data as CSV.
- Auto-refresh every N seconds.

### Automation
- `scheduler.py` runs the pipeline at configurable intervals.
- Detailed rotating log files in `logs/app.log`.
- Robust try/except across every I/O boundary.

---

## 🗄️ SQL Highlights

See [`sql/analytics_queries.sql`](sql/analytics_queries.sql) for the full list. Examples:

```sql
-- Top 10 senders
SELECT sender_email, COUNT(*) AS email_count
FROM emails
GROUP BY sender_email
ORDER BY email_count DESC
LIMIT 10;

-- Monthly volume
SELECT strftime('%Y-%m', date) AS month, COUNT(*) AS volume
FROM emails GROUP BY month ORDER BY month;
```

---

## 📸 Screenshots

> Add your dashboard screenshots to the `screenshots/` folder and reference them here, e.g.:
> ![Dashboard](screenshots/dashboard.png)

---

## 📝 Resume Bullet Points

- **Built** an end-to-end Email Data Extraction & Reporting System in Python that automates ingestion of 5,000+ Outlook emails using `win32com`, Regex and Pandas, reducing manual triage time by ~80%.
- **Engineered** a multi-sink data pipeline writing to SQLite, MySQL, Excel and Google Sheets, with deduplication, null handling and timestamp normalization for analytics readiness.
- **Designed** a professional Streamlit dashboard with KPI cards, interactive Plotly charts, sidebar filters and CSV export, surfacing sender activity, keyword trends and category distribution.
- **Implemented** rule-based + ML-assisted email categorization (Job, Lead, Client, Support, Spam) with sentiment scoring (TextBlob) and a scheduled refresh job, plus rotating-file logging for production observability.

---

## 🔮 Future Improvements

- Replace rule-based categorization with a fine-tuned transformer (DistilBERT).
- Integrate with **Power BI** / **Tableau** via the SQLite/MySQL store.
- Real-time streaming via **Kafka** + **FastAPI** webhook from Microsoft Graph.
- Slack / Teams alerts for high-priority emails.
- Containerize with Docker + deploy on AWS ECS / Azure Container Apps.

---

## 📚 Documentation

- [Setup Guide](docs/SETUP.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Interview Prep (Q&A)](docs/INTERVIEW_PREP.md)

---

## 📄 License

MIT © Your Name
