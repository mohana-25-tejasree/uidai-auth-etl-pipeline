import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
import sqlite3

@st.cache_data
def load_data(query):
    conn = sqlite3.connect("auth_cloud.db")
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


# Page Config
st.set_page_config(page_title="UIDAI Auth Analytics", page_icon="🛡️", layout="wide")

# Custom CSS for clean metric cards
st.markdown("""
    <style>
    div[data-testid="stMetric"] {
        background-color: #1E2530;
        border: 1px solid #2E3848;
        padding: 15px 20px;
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)
import sqlite3

@st.cache_data
def load_data(query):
    conn = sqlite3.connect("auth_cloud.db")
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


# Database Connection (Replace YOUR_MYSQL_PASSWORD before running)
engine = create_engine('mysql+mysqlconnector://root:2s3k4m5s@localhost:3306/uidai_warehouse')

@st.cache_data
def load_data(query):
    return pd.read_sql(query, engine)

# --- Sidebar Filters ---
st.sidebar.header("🔍 Filter Controls")
states_list = load_data("SELECT DISTINCT state_name FROM fact_auth_logs ORDER BY state_name")['state_name'].tolist()
selected_states = st.sidebar.multiselect("Select States", options=states_list, default=states_list)

if not selected_states:
    st.warning("Please select at least one state from the sidebar.")
    st.stop()

state_filter = "', '".join(selected_states)

# --- Header ---
st.title("🛡️ UIDAI Identity Authentication & Anomaly Monitor")
st.caption("Real-time ETL Warehouse Analytics • 1M+ Processed Biometric & Demographic Logs")

# --- Top KPI Cards ---
kpi_df = load_data(f"""
    SELECT 
        COUNT(*) AS total_txns,
        SUM(CASE WHEN status = 'Failure' THEN 1 ELSE 0 END) AS total_failures,
        COUNT(DISTINCT device_id) AS active_devices
    FROM fact_auth_logs
    WHERE state_name IN ('{state_filter}')
""")

total = int(kpi_df['total_txns'][0])
failures = int(kpi_df['total_failures'][0])
devices = int(kpi_df['active_devices'][0])
success_rate = round(100 * (total - failures) / total, 2)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Clean Logs", f"{total:,}", "Deduplicated")
c2.metric("Overall Success Rate", f"{success_rate}%", "Target > 90%")
c3.metric("Failed Authentications", f"{failures:,}", f"-{round(100-success_rate, 2)}% Fail Rate", delta_color="inverse")
c4.metric("Active Devices Tracked", f"{devices:,}", "Across Selected States")

st.divider()

# --- Row 1: Donut Chart & State Bar Chart ---
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Failures by Authentication Mode")
    mode_df = load_data(f"""
        SELECT auth_mode, COUNT(*) AS failures
        FROM fact_auth_logs
        WHERE status = 'Failure' AND state_name IN ('{state_filter}')
        GROUP BY auth_mode
    """)
    fig_donut = px.pie(
        mode_df, values='failures', names='auth_mode', hole=0.5,
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig_donut.update_traces(textposition='inside', textinfo='percent+label')
    fig_donut.update_layout(margin=dict(t=20, b=20, l=20, r=20), showlegend=False)
    st.plotly_chart(fig_donut, use_container_width=True)

with col_right:
    st.subheader("Authentication Volume & Failure Rate by State")
    state_df = load_data(f"""
        SELECT 
            state_name, 
            COUNT(*) AS total_requests,
            ROUND(100.0 * SUM(CASE WHEN status = 'Failure' THEN 1 ELSE 0 END) / COUNT(*), 2) AS fail_rate
        FROM fact_auth_logs
        WHERE state_name IN ('{state_filter}')
        GROUP BY state_name
        ORDER BY total_requests DESC
    """)
    fig_bar = px.bar(
        state_df, x='state_name', y='total_requests', color='fail_rate',
        color_continuous_scale='Blues', text_auto='.2s',
        labels={'state_name': 'State', 'total_requests': 'Total Requests', 'fail_rate': 'Fail %'}
    )
    fig_bar.update_layout(margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig_bar, use_container_width=True)

# --- Row 2: Daily Failure Trend Line Chart ---
st.subheader("📈 Daily Authentication Failure Trend")
trend_df = load_data(f"""
    SELECT 
        auth_date,
        COUNT(*) AS total_txns,
        SUM(CASE WHEN status = 'Failure' THEN 1 ELSE 0 END) AS failures
    FROM fact_auth_logs
    WHERE state_name IN ('{state_filter}')
    GROUP BY auth_date
    ORDER BY auth_date
""")
fig_line = px.area(
    trend_df, x='auth_date', y='failures', markers=True,
    color_discrete_sequence=['#FF4B4B'],
    labels={'auth_date': 'Date', 'failures': 'Daily Failures'}
)
fig_line.update_layout(margin=dict(t=10, b=20, l=20, r=20), height=300)
st.plotly_chart(fig_line, use_container_width=True)

# --- Row 3: Highlighted Anomaly Table ---
st.subheader("🚨 Top 10 High-Risk Devices (Potential Hardware Fault / Spoofing)")
anomaly_df = load_data(f"""
    SELECT 
        device_id AS `Device ID`,
        state_name AS `State`,
        COUNT(*) AS `Total Requests`,
        SUM(CASE WHEN status = 'Failure' THEN 1 ELSE 0 END) AS `Failed Requests`,
        ROUND(100.0 * SUM(CASE WHEN status = 'Failure' THEN 1 ELSE 0 END) / COUNT(*), 2) AS `Failure Rate (%)`
    FROM fact_auth_logs
    WHERE device_id != 'UNKNOWN_DEVICE' AND state_name IN ('{state_filter}')
    GROUP BY device_id, state_name
    HAVING COUNT(*) > 50
    ORDER BY `Failure Rate (%)` DESC
    LIMIT 10
""")

st.dataframe(
    anomaly_df.style.background_gradient(subset=['Failure Rate (%)'], cmap='Reds'),
    use_container_width=True,
    hide_index=True
)
