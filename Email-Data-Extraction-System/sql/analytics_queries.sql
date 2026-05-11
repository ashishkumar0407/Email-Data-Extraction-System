-- =======================================================================
-- Email Data Extraction System — Analytics SQL Queries (SQLite / MySQL)
-- =======================================================================

-- 1. Top 10 senders by volume
SELECT sender_email, COUNT(*) AS email_count
FROM emails
GROUP BY sender_email
ORDER BY email_count DESC
LIMIT 10;

-- 2. Monthly email volume
SELECT strftime('%Y-%m', date) AS month, COUNT(*) AS volume
FROM emails
GROUP BY month
ORDER BY month;

-- 3. Category distribution
SELECT category, COUNT(*) AS cnt,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM emails), 2) AS pct
FROM emails
GROUP BY category
ORDER BY cnt DESC;

-- 4. Keyword frequency (one row per keyword token)
WITH RECURSIVE split(kw, rest, id) AS (
    SELECT '', keywords || ';', id FROM emails WHERE keywords IS NOT NULL AND keywords <> ''
    UNION ALL
    SELECT substr(rest, 1, instr(rest, ';') - 1),
           substr(rest, instr(rest, ';') + 1), id
    FROM split WHERE rest <> ''
)
SELECT kw AS keyword, COUNT(*) AS frequency
FROM split WHERE kw <> ''
GROUP BY kw
ORDER BY frequency DESC
LIMIT 25;

-- 5. Most active business leads (last 30 days)
SELECT sender_email, sender_name, COUNT(*) AS touches
FROM emails
WHERE category = 'Business Lead'
  AND date >= date('now', '-30 day')
GROUP BY sender_email, sender_name
ORDER BY touches DESC
LIMIT 20;

-- 6. Daily activity (last 14 days)
SELECT date(date) AS day, COUNT(*) AS emails
FROM emails
WHERE date >= date('now','-14 day')
GROUP BY day ORDER BY day;

-- 7. Attachment ratio per category
SELECT category,
       COUNT(*) AS total,
       SUM(CASE WHEN has_attachment THEN 1 ELSE 0 END) AS with_attachment,
       ROUND(100.0 * SUM(CASE WHEN has_attachment THEN 1 ELSE 0 END) / COUNT(*), 2) AS pct
FROM emails GROUP BY category;

-- 8. Hourly distribution (when do emails arrive?)
SELECT hour, COUNT(*) AS emails
FROM emails
GROUP BY hour ORDER BY hour;
