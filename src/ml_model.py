import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

TEST_YEARS = 5

df = pd.read_csv("data/processed/malaria.csv").sort_values(["country", "year"])
cutoff = df["year"].max() - TEST_YEARS  # last year used for training

def features(h):
    # last level, and the two most recent changes (log scale)
    return [h[-1], h[-1] - h[-2], h[-2] - h[-3]]

groups = {c: g for c, g in df.groupby("country") if len(g) >= 10}

X, y = [], []
for g in groups.values():
    lg = np.log1p(g["deaths"].values)
    years = g["year"].values
    for t in range(3, len(g)):
        if years[t] <= cutoff:
            X.append(features(lg[:t]))
            y.append(lg[t] - lg[t - 1])

model = RandomForestRegressor(n_estimators=300, min_samples_leaf=5, random_state=42)
model.fit(X, y)

rows = []
for country, g in groups.items():
    actual = g["deaths"].values[-TEST_YEARS:]
    history = list(np.log1p(g["deaths"].values[:-TEST_YEARS]))
    for _ in range(TEST_YEARS):
        history.append(history[-1] + model.predict([features(history)])[0])
    pred = np.expm1(history[-TEST_YEARS:])
    mask = actual > 0
    if mask.any():
        error = np.mean(np.abs(actual[mask] - pred[mask]) / actual[mask]) * 100
        rows.append({"country": country, "ml_MAPE": error})

ml = pd.DataFrame(rows)
both = ml.merge(pd.read_csv("data/processed/forecast_metrics.csv"), on="country")
both.to_csv("data/processed/ml_metrics.csv", index=False)

for name, col in [("Baseline", "naive_MAPE"), ("Holt", "holt_MAPE"), ("Random Forest", "ml_MAPE")]:
    print(f"Median MAPE, {name}: {both[col].median():.1f}%")
wins = (both["ml_MAPE"] < both["naive_MAPE"]).sum()
print(f"Random Forest beat the baseline in {wins} of {len(both)} countries")
# Retrain on all years, then forecast 3 years ahead
X, y = [], []
for g in groups.values():
    lg = np.log1p(g["deaths"].values)
    for t in range(3, len(g)):
        X.append(features(lg[:t]))
        y.append(lg[t] - lg[t - 1])
model.fit(X, y)

future = []
for country, g in groups.items():
    history = list(np.log1p(g["deaths"].values))
    last_year = int(g["year"].iloc[-1])
    for i in range(1, 4):
        history.append(history[-1] + model.predict([features(history)])[0])
        future.append({"country": country, "year": last_year + i,
                       "forecast": np.expm1(history[-1])})
pd.DataFrame(future).to_csv("data/processed/ml_forecasts.csv", index=False)