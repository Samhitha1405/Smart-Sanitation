import streamlit as st
import pandas as pd
from models.predict_waste import get_waste_forecast
from models.cluster_zones import find_high_risk_clusters

def test_load_data():
    df = load_data()
    assert isinstance(df, pd.DataFrame), "Data should be a DataFrame"
    assert "id" in df.columns, "DataFrame should contain 'id' column"
    assert "latitude" in df.columns, "DataFrame should contain 'latitude' column"
    assert "longitude" in df.columns, "DataFrame should contain 'longitude' column"

def test_get_waste_forecast():
    _, forecast = get_waste_forecast()
    assert isinstance(forecast, pd.DataFrame), "Forecast should be a DataFrame"
    assert "ds" in forecast.columns, "Forecast DataFrame should contain 'ds' column"
    assert "yhat" in forecast.columns, "Forecast DataFrame should contain 'yhat' column"

def test_find_high_risk_clusters():
    hotspot = find_high_risk_clusters()
    assert isinstance(hotspot, dict), "Hotspot should be a dictionary"
    assert "area" in hotspot, "Hotspot should contain 'area' key"
    assert "count" in hotspot, "Hotspot should contain 'count' key"