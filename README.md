# Disease Trend Analysis and Surveillance System (Africa)

Malaria trends, forecasts and alerts, plus cholera trends and alerts.

## Setup
    python -m pip install -r requirements.txt

## Run the data scripts, in this order
    python src/clean.py
    python src/forecast.py
    python src/alerts.py
    python src/ml_model.py
    python src/backtest.py
    python src/clean_cholera.py

## Start the dashboard
    python -m streamlit run app.py

## Data
WHO data downloaded from Our World in Data: estimated malaria deaths
and reported cholera cases, up to 2024.

## Limitations
Yearly data only. Alerts are statistical signals, not confirmed outbreaks.