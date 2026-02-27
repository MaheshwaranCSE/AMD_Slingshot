import streamlit as st
import pandas as pd
import requests
import plotly.express as px
from datetime import datetime
import time

# Set page config
st.set_page_config(
    page_title="HR Dashboard | Integrity Shield",
    page_icon="🛡️",
    layout="wide"
)

# API Endpoint
API_URL = "http://127.0.0.1:8000/api/dashboard/data"

def fetch_data():
    try:
        response = requests.get(API_URL)
        if response.status_code == 200:
            return response.json()
    except requests.exceptions.ConnectionError:
        pass
    return []

# --- Header ---
st.title("🛡️ AI-Powered Interview Integrity Shield")
st.markdown("Real-time behavioral anomalies and cheating tool detection metric visualization.")

# Refresh data button
col1, col2 = st.columns([8, 1])
with col2:
    if st.button("🔄 Refresh Data"):
        st.rerun()

# --- Load Data ---
raw_data = fetch_data()

if not raw_data:
    st.warning("No data available. Ensure the backend is running and the extension has sent data.")
    st.stop()

# Convert to DataFrame
df = pd.DataFrame(raw_data)
df['received_at'] = pd.to_datetime(df['received_at'])
df = df.sort_values(by='received_at', ascending=False)

# --- Summary Metrics ---
latest_data = df.groupby('candidate_id').first().reset_index()

st.subheader("📊 Candidate Overview")
cols = st.columns(len(latest_data) if len(latest_data) > 0 else 1)

for idx, row in latest_data.iterrows():
    with cols[idx % len(cols)]:
        # Integrity score is 100 - risk_score
        integrity_score = 100 - row['risk_score']
        
        # Color coding based on risk
        color = "normal"
        if row['risk_score'] > 75:
            color = "inverse"
            st.error(f"High risk detected for {row['candidate_id']}")
            
        st.metric(
            label=f"Candidate: {row['candidate_id']}",
            value=f"{integrity_score:.1f}% Integrity",
            delta=f"Risk Score: {row['risk_score']}%",
            delta_color=color
        )

# --- Detailed View ---
st.divider()
st.subheader("🔍 Suspicious Activity Log & Timeline")

selected_candidate = st.selectbox("Select Candidate", df['candidate_id'].unique())
candidate_df = df[df['candidate_id'] == selected_candidate]

col_chart, col_log = st.columns([2, 1])

with col_chart:
    st.markdown("**Risk Timeline Graph**")
    if len(candidate_df) > 1:
        fig = px.line(
            candidate_df, 
            x='received_at', 
            y='risk_score',
            markers=True,
            title="Risk Score Over Time",
            labels={'received_at': 'Time', 'risk_score': 'Risk Score (%)'},
            line_shape='spline'
        )
        fig.update_yaxes(range=[0, 100])
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Not enough data points over time to plot a timeline graph yet.")
        
with col_log:
    st.markdown("**Detailed Activity Log**")
    
    # Format data for nice display
    display_df = candidate_df[[
        'received_at', 'tabSwitches', 'copyPasteEvents', 
        'windowBlurs', 'overlaysDetected', 'risk_score'
    ]].copy()
    
    display_df['received_at'] = display_df['received_at'].dt.strftime('%H:%M:%S')
    display_df.rename(columns={
        'received_at': 'Time',
        'tabSwitches': 'Tab Switches',
        'copyPasteEvents': 'Copy/Paste',
        'windowBlurs': 'Window Blurs',
        'overlaysDetected': 'Suspicious Overlays',
        'risk_score': 'Risk Score'
    }, inplace=True)
    
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )
