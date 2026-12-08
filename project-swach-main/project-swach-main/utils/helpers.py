import pandas as pd

def load_reports(file_path="data/reports.csv"):
    if os.path.exists(file_path):
        return pd.read_csv(file_path)
    return pd.DataFrame(columns=[
        "id", "latitude", "longitude", "area_name", "issue_type",
        "severity", "date", "time", "population_density", "temperature", "rainfall"
    ])

def generate_next_id(df):
    return df["id"].max() + 1 if len(df) > 0 else 1

def format_issue_report(report):
    return f"**Issue Type:** {report['issue_type']}<br>" \
           f"**Area:** {report['area_name']}<br>" \
           f"**Severity:** {report['severity']}<br>" \
           f"**Date:** {report['date']}<br>" \
           f"**Time:** {report['time']}<br>" \
           f"**Population Density:** {report['population_density']}<br>" \
           f"**Temperature:** {report['temperature']}°C<br>" \
           f"**Rainfall:** {report['rainfall']}mm"