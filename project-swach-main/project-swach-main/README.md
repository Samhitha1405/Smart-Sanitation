# Swachh Basti: Slum Sanitation Dashboard

## Overview
Swachh Basti is a Streamlit application designed to provide insights into waste management in urban slum areas. The application allows users to report sanitation issues, view live waste hotspot maps, and receive forecasts on waste accumulation. It aims to enhance community engagement and facilitate better waste management practices.

## Features
- **Live Waste Hotspot Map**: Visual representation of reported sanitation issues, color-coded by severity.
- **Waste Accumulation Forecast**: Predictive analytics to forecast future waste accumulation based on historical data.
- **High-Risk Zone Detection**: Identification of critical zones requiring immediate attention based on reported issues.
- **AI Municipal Assistant**: An AI-driven agent that provides daily insights and summaries regarding waste management.
- **User Reporting**: A form for users to report new sanitation issues, contributing to community awareness and action.

## Project Structure
```
project-swach-main
├── app.py                   # Main entry point for the Streamlit application
├── models                   # Contains model definitions for waste prediction and clustering
│   ├── __init__.py
│   ├── predict_waste.py     # Function to generate waste accumulation forecasts
│   └── cluster_zones.py     # Function to identify high-risk zones
├── agents                   # Contains AI agents for generating insights
│   ├── __init__.py
│   └── swachh_agent.py      # AI agent for summarizing waste situations
├── data                     # Directory for data storage
│   └── reports.csv          # CSV file storing user-submitted reports
├── utils                    # Utility functions for data processing
│   ├── __init__.py
│   └── helpers.py           # Helper functions for various tasks
├── notebooks                # Jupyter notebooks for data exploration
│   └── exploration.ipynb
├── tests                    # Unit tests for the application
│   └── test_app.py
├── requirements.txt         # List of dependencies for the project
├── .gitignore               # Files and directories to ignore in Git
└── README.md                # Documentation for the project
```

## Installation
1. Clone the repository:
   ```
   git clone <repository-url>
   cd project-swach-main
   ```
2. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

## Usage
To run the application, execute the following command:
```
streamlit run app.py
```
Open your web browser and navigate to `http://localhost:8501` to access the dashboard.

## Contributing
Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.

## License
This project is licensed under the MIT License. See the LICENSE file for details.