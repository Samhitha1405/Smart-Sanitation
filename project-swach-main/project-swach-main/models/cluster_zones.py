import pandas as pd

def find_high_risk_clusters(df, threshold=5):
    """
    Identifies high-risk zones based on the number of reported issues.

    Parameters:
    - df: DataFrame containing the reports data.
    - threshold: Minimum number of reports to consider a zone as high-risk.

    Returns:
    - A dictionary with the area name and count of reports if a high-risk zone is found, otherwise None.
    """
    # Group by area and count the number of reports
    high_risk_zones = df.groupby('area_name').size().reset_index(name='count')
    
    # Filter zones that exceed the threshold
    high_risk_zones = high_risk_zones[high_risk_zones['count'] >= threshold]
    
    if not high_risk_zones.empty:
        # Return the first high-risk zone found
        return high_risk_zones.iloc[0].to_dict()
    
    return None

def load_reports_data(file_path="data/reports.csv"):
    """
    Loads the reports data from a CSV file.

    Parameters:
    - file_path: Path to the CSV file.

    Returns:
    - DataFrame containing the reports data.
    """
    if os.path.exists(file_path):
        return pd.read_csv(file_path)
    return pd.DataFrame(columns=[
        "id", "latitude", "longitude", "area_name", "issue_type",
        "severity", "date", "time", "population_density", "temperature", "rainfall"
    ])