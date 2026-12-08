from prophet import Prophet
import pandas as pd

def get_waste_forecast():
    try:
        df = pd.read_csv("data/reports.csv")
        
        # Filter out rows where date column might have non-date values
        if 'date' not in df.columns:
            raise ValueError("Date column not found")
        
        # Convert to datetime with error handling, setting invalid dates to NaT
        df['ds'] = pd.to_datetime(df['date'], errors='coerce')
        
        # Drop rows with invalid dates
        df = df.dropna(subset=['ds'])
        
        if df.empty:
            raise ValueError("No valid date data found")
        
        # Group by date and count
        daily = df.groupby('ds').size().reset_index(name='y')
        
        if len(daily) < 2:
            raise ValueError("Insufficient data for forecasting (need at least 2 data points)")
        
        # Create and fit model
        model = Prophet(daily_seasonality=True, yearly_seasonality=True)
        model.fit(daily)
        
        # Make future predictions
        future = model.make_future_dataframe(periods=7)
        forecast = model.predict(future)
        
        return model, forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]
    except Exception as e:
        raise ValueError(f"Forecast error: {str(e)}")