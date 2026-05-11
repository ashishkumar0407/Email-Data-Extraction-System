# Architecture

```
+---------------------+        +------------------+
| Outlook (win32com)  |        |  Dummy Generator |
+----------+----------+        +---------+--------+
           |                              |
           +--------------+---------------+
                          v
                  +---------------+
                  |  extract.py   |  → data/emails.csv
                  +-------+-------+
                          v
                  +---------------+
                  |  clean.py     |  Regex extract, dedup, normalize
                  +-------+-------+
                          v
                  +---------------+
                  | sentiment +   |  TextBlob, spam scoring
                  | categorize    |
                  +-------+-------+
                          v
        +-----------------+-----------------+
        v                 v                 v
   +---------+      +-----------+      +-----------+
   | SQLite  |      |  Excel    |      | GSheets   |
   +----+----+      +-----+-----+      +-----+-----+
        \________________ | ______________/
                          v
            +-----------------------------+
            |  Streamlit Dashboard +      |
            |  Matplotlib PNG reports     |
            +-----------------------------+
```

## Layers

| Layer        | Responsibility                                     |
|--------------|----------------------------------------------------|
| Extraction   | Pull raw messages from Outlook / generate dummy    |
| Processing   | Clean text, regex enrich, deduplicate, normalize   |
| Enrichment   | Categorize, keyword tag, sentiment, spam score     |
| Storage      | SQLite (default), MySQL, Excel, Google Sheets      |
| Presentation | Streamlit dashboard, Excel report, PNG charts      |
| Ops          | Logger (rotating), Scheduler (`schedule`)          |
