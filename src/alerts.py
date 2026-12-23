import pandas as pd

THRESHOLD_SD = 2   # flag when deaths exceed mean + 2 standard deviations
MIN_HISTORY = 5    # need at least 5 earlier years before a flag is possible

df = pd.read_csv("data/processed/malaria.csv")

alerts = []

for country, g in df.groupby("country"):
    g = g.sort_values("year").reset_index(drop=True)

    for i in range(MIN_HISTORY, len(g)):
        # Only use years BEFORE this one, so the rule never sees the future
        past = g.loc[:i - 1, "deaths"]
        threshold = past.mean() + THRESHOLD_SD * past.std()
        deaths = g.loc[i, "deaths"]

        if deaths > threshold:
            alerts.append({
                "country": country,
                "year": int(g.loc[i, "year"]),
                "deaths": deaths,
                "threshold": round(threshold, 1),
            })

alerts_df = pd.DataFrame(alerts)
alerts_df.to_csv("data/processed/alerts.csv", index=False)

print(f"Total alerts: {len(alerts_df)}")
print(f"Countries with at least one alert: {alerts_df['country'].nunique()}")
print(alerts_df.sort_values("year", ascending=False).head(5).to_string(index=False))