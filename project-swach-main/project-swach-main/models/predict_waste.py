import pandas as pd
from datetime import datetime, timedelta

def get_waste_forecast():
    # Load historical data from CSV
    df = pd.read_csv("data/reports.csv")
    
    # Ensure the date column is in datetime format
    df['date'] = pd.to_datetime(df['date'])
    
    # Group by date and count the number of reports
    daily_reports = df.groupby('date').size().reset_index(name='count')
    
    # Create a date range for the forecast
    last_date = daily_reports['date'].max()
    future_dates = pd.date_range(start=last_date + timedelta(days=1), periods=7)
    
    # Simple forecasting using the mean of past reports
    mean_count = daily_reports['count'].mean()
    
    # Create a forecast DataFrame
    forecast = pd.DataFrame({
        'ds': future_dates,
        'yhat': [mean_count] * len(future_dates)
    })
    
    return daily_reports, forecast