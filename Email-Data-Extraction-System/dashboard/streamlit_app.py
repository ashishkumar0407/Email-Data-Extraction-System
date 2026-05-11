"""Professional Streamlit dashboard for the Email Data Extraction System.

Run:
    streamlit run dashboard/streamlit_app.py
"""
from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scripts.config import PROCESSED_CSV, RAW_CSV  # noqa: E402

st.set_page_config(
    page_title="Email Analytics Dashboard",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS -------------------------------------------------------------
st.markdown("""
<style>
.kpi-card {background:#0f172a;color:#fff;padding:18px;border-radius:14px;box-shadow:0 4px 12px rgba(0,0,0,.08);}
.kpi-label{font-size:.85rem;color:#94a3b8;letter-spacing:.05em;text-transform:uppercase;}
.kpi-value{font-size:2rem;font-weight:700;margin-top:4px;}
section[data-testid="stSidebar"]{background:#f8fafc;}
</style>
""", unsafe_allow_html=True)

# --- Data loader ------------------------------------------------------------
@st.cache_data(ttl=300)
def load_data() -> pd.DataFrame:
    path = PROCESSED_CSV if PROCESSED_CSV.exists() else RAW_CSV
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path)
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df

df = load_data()

st.title("📧 Email Analytics Dashboard")
st.caption("Automated extraction, processing and reporting from Outlook emails")

if df.empty:
    st.warning("No data found. Run `python run_pipeline.py` first to generate the dataset.")
    st.stop()

# --- Sidebar filters --------------------------------------------------------
with st.sidebar:
    st.header("🔎 Filters")
    if st.button("🔄 Refresh data"):
        st.cache_data.clear(); st.rerun()

    min_d, max_d = df["date"].min().date(), df["date"].max().date()
    date_range = st.date_input("Date range", (min_d, max_d), min_value=min_d, max_value=max_d)

    senders = ["(All)"] + sorted(df["sender_email"].dropna().unique().tolist())
    sender = st.selectbox("Sender", senders)

    cats = ["(All)"] + sorted(df["category"].dropna().unique().tolist()) if "category" in df.columns else ["(All)"]
    category = st.selectbox("Category", cats)

    search = st.text_input("Search subject / body", "")

# --- Apply filters ----------------------------------------------------------
mask = pd.Series(True, index=df.index)
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    mask &= df["date"].dt.date.between(date_range[0], date_range[1])
if sender != "(All)":
    mask &= df["sender_email"] == sender
if category != "(All)" and "category" in df.columns:
    mask &= df["category"] == category
if search:
    s = search.lower()
    txt = df.get("subject_clean", df["subject"]).fillna("").str.lower() + " " + \
          df.get("body_clean",    df["body"]).fillna("").str.lower()
    mask &= txt.str.contains(s)

f = df[mask]

# --- KPI cards --------------------------------------------------------------
def kpi(col, label, value):
    col.markdown(f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
                 f'<div class="kpi-value">{value}</div></div>', unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
kpi(c1, "Total Emails", f"{len(f):,}")
kpi(c2, "Unique Senders", f"{f['sender_email'].nunique():,}")
kpi(c3, "With Attachments", f"{int(f.get('has_attachment', pd.Series(dtype=bool)).sum()):,}")
spam_pct = (f["is_spam"].mean() * 100) if "is_spam" in f.columns else 0.0
kpi(c4, "Spam %", f"{spam_pct:.1f}%")

st.divider()

# --- Charts -----------------------------------------------------------------
left, right = st.columns([2, 1])

with left:
    st.subheader("📈 Email Activity Over Time")
    if not f.empty:
        daily = f.groupby(f["date"].dt.date).size().reset_index(name="emails")
        fig = px.area(daily, x="date", y="emails", color_discrete_sequence=["#2563eb"])
        fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=320)
        st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("🗂️ Categories")
    if "category" in f.columns and not f.empty:
        cats = f["category"].value_counts().reset_index()
        cats.columns = ["category", "count"]
        fig = px.pie(cats, names="category", values="count", hole=0.45)
        fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=320)
        st.plotly_chart(fig, use_container_width=True)

c1, c2 = st.columns(2)
with c1:
    st.subheader("👥 Top Senders")
    top = f["sender_email"].value_counts().head(10).reset_index()
    top.columns = ["sender_email", "emails"]
    fig = px.bar(top, x="emails", y="sender_email", orientation="h", color="emails",
                 color_continuous_scale="Blues")
    fig.update_layout(yaxis=dict(autorange="reversed"), height=380, margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.subheader("🔑 Keyword Frequency")
    if "keywords" in f.columns:
        kw = (f["keywords"].fillna("").str.split(";").explode().str.strip())
        kw = kw[kw != ""].value_counts().head(15).reset_index()
        kw.columns = ["keyword", "count"]
        if not kw.empty:
            fig = px.bar(kw, x="count", y="keyword", orientation="h", color="count",
                         color_continuous_scale="Greens")
            fig.update_layout(yaxis=dict(autorange="reversed"), height=380, margin=dict(l=0, r=0, t=10, b=0))
            st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("📥 Recent Emails")
recent_cols = [c for c in ["date","sender_name","sender_email","subject","category","has_attachment"] if c in f.columns]
st.dataframe(f.sort_values("date", ascending=False)[recent_cols].head(50), use_container_width=True)

st.download_button(
    "⬇️ Download filtered data (CSV)",
    data=f.to_csv(index=False).encode("utf-8"),
    file_name="filtered_emails.csv",
    mime="text/csv",
)
