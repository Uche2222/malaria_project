import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Cholera Surveillance", layout="wide")
st.title("Cholera Surveillance: Africa")

df = pd.read_csv("data/processed/cholera.csv")
latest = int(df["year"].max())
first = latest - 9   # start of the 10-year window

rows, alerts = [], []
for name, g in df.groupby("country"):
    g = g.sort_values("year")
    past = g["cases"].shift(1).expanding(min_periods=5)
    g = g.assign(threshold=past.mean() + 2 * past.std())
    flagged = g[(g["cases"] > g["threshold"]) & (g["cases"] >= 100)]
    alerts.append(flagged)

    reported = int(g["year"].between(first, latest).sum())
    confidence = "High" if reported >= 8 else "Medium" if reported >= 5 else "Low"
    last = g.iloc[-1]
    rows.append({"country": name, "last report": int(last["year"]),
                 "cases": int(last["cases"]), "years reported (of 10)": reported,
                 "data confidence": confidence,
                 "alert": "Yes" if last["year"] in set(flagged["year"]) else "No"})

table = pd.DataFrame(rows)
alerts = pd.concat(alerts)

current = table[table["last report"] == latest]
st.info(f"**In plain words:** {len(current)} of {len(table)} countries in this data "
        f"have a report for {latest}. {(current['alert'] == 'Yes').sum()} of them are "
        f"unusually high. {(table['data confidence'] == 'Low').sum()} countries have "
        "low data confidence. A missing report does not mean there was no cholera.")

country = st.selectbox("Choose a country", table["country"])
row = table[table["country"] == country].iloc[0]

c1, c2, c3 = st.columns(3)
c1.metric(f"Cases in {row['last report']}", f"{row['cases']:,}")
c2.metric("Data confidence", row["data confidence"])
c3.metric("Alert on latest report", row["alert"])

if row["data confidence"] == "Low":
    st.warning("Few reports in the last 10 years. Do not rely on the trend or "
               "on the absence of an alert.")

series = df[df["country"] == country].set_index("year")["cases"]
series = series.reindex(range(2000, latest + 1))
fig = px.bar(x=series.index, y=series.values,
             labels={"x": "Year", "y": "Reported cases"})
marks = alerts[alerts["country"] == country]
fig.add_scatter(x=marks["year"], y=marks["cases"], mode="markers",
                name="Alert year", marker=dict(size=11, color="#F43F5E"))
st.plotly_chart(fig)
st.caption("Gaps mean no data, not zero cases.")

st.subheader("All countries")
st.dataframe(table.sort_values("cases", ascending=False), hide_index=True)
st.caption(f"Data confidence counts reports from {first} to {latest}: High 8 to 10, "
           "Medium 5 to 7, Low under 5. It measures completeness, not accuracy.")