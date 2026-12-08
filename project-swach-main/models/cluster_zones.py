# models/cluster_zones.py
from sklearn.cluster import DBSCAN
import pandas as pd
import numpy as np
import os

def find_high_risk_clusters():
    try:
        data_path = "data/reports.csv"
        if not os.path.exists(data_path):
            return None
        
        df = pd.read_csv(data_path)
        
        # Check if dataframe is empty
        if df.empty:
            return None
        
        # Check if required columns exist
        if 'latitude' not in df.columns or 'longitude' not in df.columns:
            return None
        
        # Filter out rows with invalid coordinates
        df = df.dropna(subset=['latitude', 'longitude'])
        
        # Check if we have enough data points
        if len(df) < 2:
            return None
        
        # Validate coordinate ranges
        df = df[
            (df['latitude'] >= -90) & (df['latitude'] <= 90) &
            (df['longitude'] >= -180) & (df['longitude'] <= 180)
        ]
        
        if len(df) < 2:
            return None
        
        # Extract coordinates
        coords = df[['latitude', 'longitude']].values
        
        # Perform clustering
        try:
            db = DBSCAN(eps=0.005, min_samples=2).fit(coords)
            df['cluster'] = db.labels_
        except Exception as e:
            # If clustering fails, return None
            return None

        # Filter clusters (exclude noise points with label -1)
        clusters = df[df['cluster'] != -1]
        
        if len(clusters) == 0:
            return None

        # Find the largest cluster
        cluster_counts = clusters['cluster'].value_counts()
        if len(cluster_counts) == 0:
            return None
        
        top_cluster = cluster_counts.idxmax()
        hotspot = clusters[clusters['cluster'] == top_cluster].iloc[0]
        
        # Safely extract area name
        area_name = hotspot.get('area_name', 'Unknown') if 'area_name' in hotspot else 'Unknown'
        
        return {
            "area": area_name,
            "lat": float(hotspot['latitude']),
            "lon": float(hotspot['longitude']),
            "count": int(cluster_counts.max())
        }
    except Exception as e:
        # Return None on any error
        return None