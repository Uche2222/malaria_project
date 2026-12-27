import warnings
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from statsmodels.tsa.holtwinters import ExponentialSmoothing

warnings.filterwarnings("ignore")
HORIZON = 3

df = pd.read_csv("data/processed/malaria.csv").sort_values(["country", "year"])
groups = {c: g for c, g in df.groupby("country") if len(g) >= 10}

def features(h):
    return [h[-1], h[-1] - h[-2], h[-2] - h[-3]]

rows = []
for cutoff in range(2015, 2022):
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

    for country, g in groups.items():
        train = g[g["year"] <= cutoff]["deaths"].values
        actual = g[(g["year"] > cutoff) & (g["year"] <= cutoff + HORIZON)]["deaths"].values

        history = list(np.log1p(train))
        for _ in range(HORIZON):
            history.append(history[-1] + model.predict([features(history)])[0])

        preds = {
            "Baseline": np.repeat(train[-1], HORIZON),
            "Holt": np.clip(ExponentialSmoothing(train, trend="add").fit().forecast(HORIZON), 0, None),
            "Random Forest": np.expm1(history[-HORIZON:]),
        }
        for name, pred in preds.items():
            for a, p in zip(actual, pred):
                if a > 0:
                    rows.append({"country": country, "model": name,
                                 "error": abs(a - p) / a * 100})

res = pd.DataFrame(rows)
res.to_csv("data/processed/backtest.csv", index=False)
per_country = res.groupby(["model", "country"])["error"].mean()
print(per_country.groupby("model").median().round(1))