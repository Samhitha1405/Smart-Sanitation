from langchain.agents import initialize_agent, Tool
from langchain_community.llms import HuggingFaceHub
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from dotenv import load_dotenv
import os
import pandas as pd

# ✅ Load environment variables from .env file
load_dotenv()

# agents/swachh_agent.py
import pandas as pd
from datetime import datetime
import os

def summarize_reports():
    try:
        data_path = os.path.join(os.path.dirname(__file__), "..", "data", "reports.csv")
        if not os.path.exists(data_path):
            return "No reports found."
        
        df = pd.read_csv(data_path)
        
        # Check if dataframe is empty
        if df.empty:
            return "No reports found in the database."
        
        # Handle date parsing with error handling
        if 'date' not in df.columns:
            return "Date column not found in reports data."
        
        # Convert to datetime with error handling
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        
        # Filter out invalid dates
        df = df[df['date'].notna()]
        
        if df.empty:
            return "No reports with valid dates found."
        
        # Convert to date for comparison
        df['date'] = df['date'].dt.date
        today = datetime.today().date()
        todays_reports = df[df['date'] == today]

        total = len(todays_reports)
        
        # Handle severity counts safely
        if 'severity' in todays_reports.columns:
            high_sev = len(todays_reports[todays_reports['severity'] == 'High']) if not todays_reports.empty else 0
            medium_sev = len(todays_reports[todays_reports['severity'] == 'Medium']) if not todays_reports.empty else 0
            low_sev = len(todays_reports[todays_reports['severity'] == 'Low']) if not todays_reports.empty else 0
        else:
            high_sev = medium_sev = low_sev = 0

        summary = f"Today ({today}), there are {total} sanitation reports:\n"
        summary += f"- 🔴 High: {high_sev}\n"
        summary += f"- 🟠 Medium: {medium_sev}\n"
        summary += f"- 🔵 Low: {low_sev}\n"
        
        if high_sev > 2:
            summary += "\n⚠️ Alert: High-severity issues exceed threshold. Recommend immediate action in hotspot zones."
        elif total == 0:
            summary += "\n✅ All clear today! No new reports."
        else:
            summary += "\n📊 Situation under control. Monitor clusters."

        return summary
    except Exception as e:
        return f"Error generating summary: {str(e)}"

# Mock "agent" interface for compatibility
class MockSwachhAgent:
    def run(self, prompt: str) -> str:
        return summarize_reports()

# Export as `agent`
agent = MockSwachhAgent()