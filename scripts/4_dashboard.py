import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import sqlite3

@st.cache_data
def load_data(query):
    conn = sqlite3.connect("auth_cloud.db")
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


st.set_page_config(page_title="UIDAI Auth Analytics", layout="wide")
st.title("UIDAI Identity Authentication & Anomaly Dashboard")

# Connect to MySQL
engine = create_engine('mysql+mysqlconnector://root:2s3k4m5s@localhost:3306/uidai_warehouse')

@st.cache_data
def load_data(query):
    return pd.read_sql(query, engine)

# --- Top KPI Metrics ---
kpi_df = load_data("""
    SELECT 
        COUNT(*) AS total_txns,
        SUM(CASE WHEN status = 'Failure' THEN 1 ELSE 0 END) AS total_failures
    FROM fact_auth_logs
""")
total = int(kpi_df['total_txns'][0])
failures = int(kpi_df['total_failures'][0])
success_rate = round(100 * (total - failures) / total, 2)

col1, col2, col3 = st.columns(3)
col1.metric("Total Clean Transactions", f"{total:,}")
col2.metric("Total Failed Attempts", f"{failures:,}")
col3.metric("Overall Success Rate", f"{success_rate}%")

st.divider()

# --- Charts Row ---
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Failures by Authentication Mode")
    mode_df = load_data("""
        SELECT auth_mode, COUNT(*) AS failures
        FROM fact_auth_logs
        WHERE status = 'Failure'
        GROUP BY auth_mode
    """)
    st.bar_chart(mode_df.set_index('auth_mode'))

with right_col:
    st.subheader("Transactions by State")
    state_df = load_data("""
        SELECT state_name, COUNT(*) AS total_requests
        FROM fact_auth_logs
        GROUP BY state_name
    """)
    st.bar_chart(state_df.set_index('state_name'))

# --- Anomaly Table ---
st.subheader("Top 10 High-Failure Devices (Potential Spoofing / Hardware Fault)")
anomaly_df = load_data("""
    SELECT 
        device_id,
        state_name,
        COUNT(*) AS total_requests,
        SUM(CASE WHEN status = 'Failure' THEN 1 ELSE 0 END) AS failed_requests,
        ROUND(100.0 * SUM(CASE WHEN status = 'Failure' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate_pct
    FROM fact_auth_logs
    WHERE device_id != 'UNKNOWN_DEVICE'
    GROUP BY device_id, state_name
    HAVING COUNT(*) > 50
    ORDER BY failure_rate_pct DESC
    LIMIT 10
""")
st.dataframe(anomaly_df, use_container_width=True)
