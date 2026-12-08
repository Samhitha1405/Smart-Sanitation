import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
import os
from datetime import datetime
from models.predict_waste import get_waste_forecast
from models.cluster_zones import find_high_risk_clusters
from agents.swachh_agent import agent

# Page config
st.set_page_config(page_title="📍 Swachh Basti", layout="wide")
st.title("🚯 Swachh Basti: Slum Sanitation Dashboard")

# Load data
@st.cache_data
def load_data():
    if os.path.exists("data/reports.csv"):
        return pd.read_csv("data/reports.csv")
    return pd.DataFrame(columns=[
        "id", "latitude", "longitude", "area_name", "issue_type",
        "severity", "date", "time", "population_density", "temperature", "rainfall"
    ])

df = load_data()

# Generate next ID
next_id = df["id"].max() + 1 if len(df) > 0 else 1

# Map Section
st.subheader("🌍 Live Waste Hotspot Map")
m = folium.Map(location=[19.0760, 72.8777], zoom_start=14, tiles="OpenStreetMap")

for _, row in df.iterrows():
    folium.CircleMarker(
        [row['latitude'], row['longitude']],
        radius=8,
        color='red' if row['severity'] == 'High' else 'orange' if row['severity'] == 'Medium' else 'blue',
        fill=True,
        popup=f"<b>{row['issue_type']}</b><br>Area: {row['area_name']}<br>Severity: {row['severity']}<br>Date: {row['date']}<br>Time: {row['time']}"
    ).add_to(m)

st_folium(m, width=1200, height=500)

st.subheader("📈 Waste Accumulation Forecast")
try:
    _, forecast = get_waste_forecast()
    st.line_chart(forecast.set_index('ds')[['yhat']])
except Exception as e:
    st.warning("Not enough data to generate forecast yet.")
    
st.subheader("🚨 High-Risk Zone Detection")
hotspot = find_high_risk_clusters()
if hotspot:
    st.markdown(f"""
    🔴 **Critical Zone Detected!**  
    Area: **{hotspot['area']}**  
    Reports: **{hotspot['count']}**  
    Suggested action: Prioritize waste pickup.
    """)
else:
    st.info("No high-density clusters detected yet.")
    
st.subheader("🤖 AI Municipal Assistant")
if st.button("Generate Daily Insights"):
    try:
        response = agent.run("Summarize today's waste situation.")
        st.write("💡 " + response)
    except Exception as e:
        st.error(f"Agent error: {str(e)}")

# Report Form
st.subheader("📤 Report a New Issue")
with st.form("report_form"):
    area = st.text_input("Area Name", value="Dharavi")
    col1, col2 = st.columns(2)
    lat = col1.number_input("Latitude", -90.0, 90.0, 19.0760, step=0.001)
    lon = col2.number_input("Longitude", -180.0, 180.0, 72.8777, step=0.001)
    
    issue = st.selectbox("Issue Type", [
        "Overflowing bin", "Clogged drain", "Open dumping", "Foul smell", "Broken bin"
    ])
    severity = st.select_slider("Severity", options=["Low", "Medium", "High"])
    
    submit = st.form_submit_button("Submit Report")

if submit:
    new_report = pd.DataFrame([{
        "id": next_id,
        "latitude": lat,
        "longitude": lon,
        "area_name": area,
        "issue_type": issue,
        "severity": severity,
        "date": str(datetime.now().date()),
        "time": str(datetime.now().strftime("%H:%M")),
        "population_density": 8000,  # Simulated
        "temperature": 32,           # Simulated
        "rainfall": 0                # Simulated
    }])

    # Append to CSV
    new_report.to_csv("data/reports.csv", mode='a', header=False, index=False)
    st.success(f"✅ Report #{next_id} submitted successfully!")
    st.balloons()
    st.rerun()