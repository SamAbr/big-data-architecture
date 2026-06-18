import streamlit as st
import pandas as pd
import os
import subprocess
import time
import threading
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# Page Configuration
st.set_page_config(
    page_title="🌍 Real-Time Air Quality Dashboard",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for Premium Design
st.markdown("""
<style>
    .reportview-container {
        background: #0F172A;
    }
    .metric-card {
        background-color: #1E293B;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
        border: 1px solid #334155;
        text-align: center;
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: bold;
        margin-top: 10px;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
</style>
""", unsafe_allow_html=True)

# Auto-refresh every 5 seconds to get latest streaming data
st_autorefresh(interval=5000, key="data_refresh_trigger")

# Target location details (Providence Academy, Nairobi, Kenya)
LATITUDE = -1.230255
LONGITUDE = 36.881388

LOCAL_SYNC_PATH = "/home/ambsh/BigDataProject/output"
DATA_PATH = os.path.join(LOCAL_SYNC_PATH, "parquet")

# Initialize session state for tracking last sync time
if 'last_sync_time' not in st.session_state:
    st.session_state.last_sync_time = 0

def sync_from_hdfs():
    """Copy the latest parquet data from HDFS in a background thread to prevent UI blocking."""
    now = time.time()
    # Rate limit: Only sync at most once every 15 seconds to avoid JVM overhead
    if now - st.session_state.last_sync_time < 15:
        return
        
    # Check if a sync thread is already running
    for t in threading.enumerate():
        if t.name == "hdfs_sync_thread":
            return
            
    # Define worker function for background execution
    def run_sync():
        try:
            os.makedirs(LOCAL_SYNC_PATH, exist_ok=True)
            # Sourcing ~/.bashrc ensures JAVA_HOME and HADOOP_HOME are correctly configured for HDFS CLI
            cmd = "source ~/.bashrc && /opt/hadoop/bin/hdfs dfs -copyToLocal -f /openaq/parquet /home/ambsh/BigDataProject/output/"
            # Execute HDFS copy with a generous timeout of 20 seconds
            subprocess.run(cmd, shell=True, executable="/bin/bash", capture_output=True, text=True, timeout=20)
            st.session_state.last_sync_time = time.time()
        except Exception as e:
            print(f"Background HDFS sync error: {e}")

    # Start sync thread
    thread = threading.Thread(target=run_sync, name="hdfs_sync_thread")
    thread.daemon = True
    thread.start()

@st.cache_data(ttl=3)
def load_data():
    """Sync from HDFS asynchronously and read parquet files into a DataFrame."""
    # Trigger background sync (non-blocking)
    sync_from_hdfs()
    
    if not os.path.exists(DATA_PATH) or not os.listdir(DATA_PATH):
        return pd.DataFrame()
        
    try:
        df = pd.read_parquet(DATA_PATH)
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.sort_values('timestamp')
        return df
    except Exception as e:
        st.sidebar.error(f"Error loading parquet files: {e}")
        return pd.DataFrame()

# Main Dashboard Title
st.title("🌍 Real-Time Air Quality Monitoring Dashboard")
st.markdown("### Location: **Providence Academy, Nairobi, Kenya**")
st.markdown("---")

df = load_data()

if df.empty:
    st.info("🔄 Syncing data from HDFS... The dashboard will load shortly. Please make sure the producer and spark_stream are running.")
    st.stop()

# Helper function to get latest value of a parameter
def get_latest_metric(df, param_name):
    filtered = df[df['parameter'] == param_name]
    if not filtered.empty:
        latest = filtered.iloc[-1]
        return latest['value'], latest['unit']
    return None, None

# Get latest metrics
pm25_val, pm25_unit = get_latest_metric(df, "pm25")
temp_val, temp_unit = get_latest_metric(df, "temperature")
humidity_val, humidity_unit = get_latest_metric(df, "relativehumidity")
pm1_val, pm1_unit = get_latest_metric(df, "pm1")

# 1. KPI Metric Cards
cols = st.columns(4)

with cols[0]:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    if pm25_val is not None:
        status_color = "#22C55E" # Good
        status_text = "Good"
        if pm25_val > 35.4:
            status_color = "#EF4444" # Unhealthy
            status_text = "Unhealthy"
        elif pm25_val > 12.0:
            status_color = "#EAB308" # Moderate
            status_text = "Moderate"
            
        st.markdown(f'<div class="metric-label">PM2.5 Concentration</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="metric-value" style="color: {status_color};">{pm25_val:.1f} {pm25_unit}</div>', unsafe_allow_html=True)
        st.markdown(f'<div style="color: {status_color}; font-size: 0.85rem; font-weight: bold; margin-top: 5px;">● {status_text}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="metric-label">PM2.5</div><div class="metric-value">N/A</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with cols[1]:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    if temp_val is not None:
        st.markdown(f'<div class="metric-label">Ambient Temperature</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="metric-value" style="color: #F97316;">{temp_val:.1f}°{temp_unit.upper()}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="metric-label">Temperature</div><div class="metric-value">N/A</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with cols[2]:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    if humidity_val is not None:
        st.markdown(f'<div class="metric-label">Relative Humidity</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="metric-value" style="color: #3B82F6;">{humidity_val:.1f} {humidity_unit}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="metric-label">Humidity</div><div class="metric-value">N/A</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with cols[3]:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    if pm1_val is not None:
        st.markdown(f'<div class="metric-label">PM1 Concentration</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="metric-value" style="color: #10B981;">{pm1_val:.1f} {pm1_unit}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="metric-label">PM1</div><div class="metric-value">N/A</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# 2. Charts Layout (Time-Series & Averages Comparison)
chart_cols = st.columns([2, 1])

with chart_cols[0]:
    st.subheader("📈 Real-Time Parameter Trends")
    # Pivot dataframe for line charting
    pivoted = df.pivot_table(index='timestamp', columns='parameter', values='value', aggfunc='mean')
    
    # We forward fill and backward fill to make sure charts don't have gaps
    pivoted = pivoted.ffill().bfill()
    
    # Selection box to view different trends
    selected_metrics = st.multiselect(
        "Select parameters to view trends:",
        options=list(pivoted.columns),
        default=[p for p in ['pm25', 'temperature', 'relativehumidity'] if p in pivoted.columns]
    )
    
    if selected_metrics:
        # Render a beautiful line chart
        st.line_chart(pivoted[selected_metrics])
    else:
        st.warning("Please select at least one parameter to display trends.")

with chart_cols[1]:
    st.subheader("📊 Average Parameter Values")
    # Group by parameter and calculate average values
    avg_df = df.groupby('parameter')['value'].mean().reset_index()
    
    # Display simple bar chart
    st.bar_chart(data=avg_df.set_index('parameter')['value'])

st.markdown("---")

# 3. Bottom Layout: Map Coordinates & Recent Raw Stream
bottom_cols = st.columns([1, 2])

with bottom_cols[0]:
    st.subheader("📍 Coordinates & Location Details")
    # Coordinates mapping
    map_data = pd.DataFrame({
        'lat': [LATITUDE],
        'lon': [LONGITUDE]
    })
    st.map(map_data, zoom=13)
    st.markdown(f"**Latitude:** `{LATITUDE}` | **Longitude:** `{LONGITUDE}`")
    st.markdown("**Country:** Kenya (KE) | **Timezone:** Africa/Nairobi")
    st.markdown("**Provider:** AirGradient")

with bottom_cols[1]:
    st.subheader("📝 Live Processed Data Stream (Latest 15 Records)")
    display_df = df.sort_values(by='timestamp', ascending=False).head(15)
    
    # Format table for cleaner display
    display_df['timestamp'] = display_df['timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
    st.dataframe(
        display_df[['timestamp', 'parameter', 'value', 'unit', 'sensorsId']],
        use_container_width=True,
        hide_index=True
    )
