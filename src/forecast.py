import warnings
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from sklearn.metrics import mean_absolute_error, mean_squared_error

warnings.filterwarnings("ignore")  # hide harmless convergence warnings

TEST_YEARS = 5   # last 5 years are held back to test the forecast
HORIZON = 3      # how many future years to predict


def mape(actual, predicted):
    """Average percentage error. Years with zero deaths are skipped,
    because percentage error is undefined when the actual value is zero."""
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    mask = actual > 0
    if mask.sum() == 0:
        return np.nan
    return np.mean(np.abs(actual[mask] - predicted[mask]) / actual[mask]) * 100


df = pd.read_csv("data/processed/malaria.csv")

metrics = []
forecasts = []

for country, g in df.groupby("country"):
    g = g.sort_values("year")
    if len(g) < TEST_YEARS + 5:  # need enough history to train on
        continue

    years = g["year"].values
    y = g["deaths"].values
    train, test = y[:-TEST_YEARS], y[-TEST_YEARS:]

    # Baseline: repeat the last training value
    naive_pred = np.repeat(train[-1], TEST_YEARS)

    # Holt's trend model, fitted on training data only
    holt_fit = ExponentialSmoothing(train, trend="add").fit()
    holt_pred = holt_fit.forecast(TEST_YEARS)

    metrics.append({
        "country": country,
        "naive_MAE": mean_absolute_error(test, naive_pred),
        "naive_RMSE": np.sqrt(mean_squared_error(test, naive_pred)),
        "naive_MAPE": mape(test, naive_pred),
        "holt_MAE": mean_absolute_error(test, holt_pred),
        "holt_RMSE": np.sqrt(mean_squared_error(test, holt_pred)),
        "holt_MAPE": mape(test, holt_pred),
    })

    # Final forecast: refit on all data and predict future years
    full_fit = ExponentialSmoothing(y, trend="add").fit()
    future = full_fit.forecast(HORIZON)
    last_year = years[-1]
    for i, value in enumerate(future, start=1):
        forecasts.append({
            "country": country,
            "year": int(last_year + i),
            "forecast": max(value, 0),  # deaths cannot be negative
        })

metrics_df = pd.DataFrame(metrics)
metrics_df.to_csv("data/processed/forecast_metrics.csv", index=False)
pd.DataFrame(forecasts).to_csv("data/processed/forecasts.csv", index=False)

# Summary: how often does Holt beat the baseline?
better = (metrics_df["holt_MAE"] < metrics_df["naive_MAE"]).sum()
print(f"Countries forecasted: {len(metrics_df)}")
print(f"Holt beat the baseline (lower MAE) in {better} of {len(metrics_df)} countries")
print(f"Average MAE, baseline: {metrics_df['naive_MAE'].mean():,.1f}")
print(f"Average MAE, Holt:     {metrics_df['holt_MAE'].mean():,.1f}")
print(f"Median MAPE, baseline: {metrics_df['naive_MAPE'].median():,.1f}%")
print(f"Median MAPE, Holt:     {metrics_df['holt_MAPE'].median():,.1f}%")