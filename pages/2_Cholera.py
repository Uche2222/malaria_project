import pandas as pd
import streamlit as st
import plotly.express as px

MIN_HISTORY = 5   # earlier reported years needed before flagging
MIN_CASES = 100   # ignore very small numbers

st.title("Cholera Surveillance: Africa")

df = pd.read_csv("data/processed/cholera.csv")

# Alerts: compare each year only with earlier reported years
alerts = []
for name, g in df.groupby("country"):
    g = g.sort_values("year")
    past = g["cases"].shift(1).expanding(min_periods=MIN_HISTORY)
    g = g.assign(threshold=past.mean() + 2 * past.std())
    alerts.append(g[(g["cases"] > g["threshold"]) & (g["cases"] >= MIN_CASES)])
alerts = pd.concat(alerts)[["country", "year", "cases", "threshold"]].round(0)

country = st.sidebar.selectbox("Country", sorted(df["country"].unique()))
subset = df[df["country"] == country]

# Missing years stay empty; they are not treated as zero
yearly = subset.set_index("year")["cases"].reindex(range(2000, 2025))
fig = px.bar(x=yearly.index, y=yearly.values,
             labels={"x": "Year", "y": "Reported cases"},
             title=f"Reported cholera cases: {country}")
st.plotly_chart(fig)
st.caption(f"{yearly.notna().sum()} of 25 years have a report. "
           "A gap means no data, not zero cases.")

st.subheader("Alerts for this country")
mine = alerts[alerts["country"] == country]
if mine.empty:
    st.write("No alerts flagged. This may reflect limited data.")
else:
    st.dataframe(mine, hide_index=True)

st.subheader("Most recent alerts across Africa")
st.dataframe(alerts.sort_values("year", ascending=False).head(10), hide_index=True)