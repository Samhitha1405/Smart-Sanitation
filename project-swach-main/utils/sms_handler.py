# utils/sms_handler.py
import os
import re
from datetime import datetime
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

def parse_sms_body(body: str):
    """
    Parse SMS like:
    "BIN OVERFLOW near Gandhi School, Dharavi"
    Returns: (issue_type, location_desc, area_name)
    """
    body = body.strip().upper()
    
    # Map keywords to issue types
    issue_map = {
        'BIN': 'Overflowing bin',
        'DRAIN': 'Clogged drain',
        'DUMP': 'Open dumping',
        'SMELL': 'Foul smell',
        'BROKEN': 'Broken bin'
    }
    
    issue_type = "Other"
    for keyword, label in issue_map.items():
        if keyword in body:
            issue_type = label
            break

    # Try to extract area name (assume last word or known slum names)
    known_areas = ["DHARAVI", "MALAD", "GOVANDI", "KURLA", "WORLI"]
    area_name = "Unknown"
    for area in known_areas:
        if area in body:
            area_name = area.title()
            break

    return issue_type, body, area_name

def save_sms_report(issue_type: str, description: str, from_number: str):
    """Save parsed SMS report to CSV"""
    df_path = "data/reports.csv"
    
    # Load or create DataFrame
    if os.path.exists(df_path):
        try:
            df = pd.read_csv(df_path)
            if df.empty or 'id' not in df.columns:
                next_id = 1
            else:
                next_id = int(df["id"].max() + 1) if df["id"].notna().any() else 1
        except Exception:
            df = pd.DataFrame()
            next_id = 1
    else:
        df = pd.DataFrame()
        next_id = 1

    # Define all required columns
    required_columns = [
        "id", "latitude", "longitude", "area_name", "issue_type",
        "severity", "status", "reported_by", "priority", "description",
        "date", "time", "population_density", "temperature", "rainfall"
    ]
    
    # Ensure all columns exist
    for col in required_columns:
        if col not in df.columns:
            if col == 'id':
                df[col] = range(1, len(df) + 1) if len(df) > 0 else []
            elif col in ['status', 'reported_by', 'priority', 'description']:
                df[col] = '' if col == 'description' else ('Pending' if col == 'status' else ('Unknown' if col == 'reported_by' else 'Medium'))
            elif col == 'date':
                df[col] = datetime.now().strftime("%Y-%m-%d")
            elif col == 'time':
                df[col] = datetime.now().strftime("%H:%M")
            else:
                df[col] = 0

    # Use approximate coordinates based on area (expand later with geocoding)
    area_coords = {
        "Dharavi": (19.0760, 72.8777),
        "Malad": (19.1850, 72.8400),
        "Govandi": (19.0330, 72.9000),
        "Kurla": (19.0600, 72.8750),
        "Worli": (19.0090, 72.8160),
    }
    
    # Try to extract area from description
    area_guess = "Dharavi"  # default
    description_upper = description.upper()
    for area in area_coords.keys():
        if area.upper() in description_upper:
            area_guess = area
            break
    
    lat, lon = area_coords.get(area_guess, (19.0760, 72.8777))

    # Simulate severity (High if urgent keywords)
    severity = "High" if any(kw in description_upper for kw in ["URGENT", "FULL", "OVERFLOW", "BLOCKED"]) else "Medium"

    new_row = {
        "id": next_id,
        "latitude": lat,
        "longitude": lon,
        "area_name": area_guess,
        "issue_type": issue_type,
        "severity": severity,
        "status": "Pending",
        "reported_by": f"SMS:{from_number}" if from_number else "SMS:Unknown",
        "priority": "Medium",
        "description": description,
        "date": str(datetime.now().date()),
        "time": str(datetime.now().strftime("%H:%M")),
        "population_density": 8000,
        "temperature": 32,
        "rainfall": 0
    }

    # Create new row as DataFrame and concatenate
    new_df = pd.DataFrame([new_row])
    df = pd.concat([df, new_df], ignore_index=True)
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(df_path), exist_ok=True)
    
    # Save to CSV
    df.to_csv(df_path, index=False)
    return next_id

def generate_reply(report_id: int):
    return f"Thank you! Your report #{report_id} has been logged. Municipal team will act soon. 🙏 - Swachh Basti"
