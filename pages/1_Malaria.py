import pandas as pd
import streamlit as st
import plotly.graph_objects as go

st.title("Malaria Trend Dashboard: Africa")

@st.cache_data
def load_data():
    df = pd.read_csv("data/processed/malaria.csv")
    fc = pd.read_csv("data/processed/forecasts.csv")
    metrics = pd.read_csv("data/processed/forecast_metrics.csv")
    return df, fc, metrics

df, fc, metrics = load_data()

country = st.sidebar.selectbox("Country", sorted(df["country"].unique()))
subset = df[df["country"] == country].sort_values("year")
holt = fc[fc["country"] == country].sort_values("year")
acc = metrics[metrics["country"] == country]

# Baseline forecast: repeat the last actual value for the next 3 years
last_year = int(subset["year"].iloc[-1])
last_value = float(subset["deaths"].iloc[-1])
baseline = pd.DataFrame({
    "year": range(last_year + 1, last_year + 4),
    "forecast": [last_value] * 3,
})

fig = go.Figure()
fig.add_trace(go.Scatter(
    x=subset["year"], y=subset["deaths"],
    mode="lines+markers", name="Actual deaths"))
fig.add_trace(go.Scatter(
    x=baseline["year"], y=baseline["forecast"],
    mode="lines+markers", name="Baseline forecast",
    line=dict(dash="dot")))
if not holt.empty:
    # start the Holt line from the last actual point so the lines connect
    holt_line = pd.concat([
        pd.DataFrame({"year": [last_year], "forecast": [last_value]}),
        holt[["year", "forecast"]],
    ])
    fig.add_trace(go.Scatter(
        x=holt_line["year"], y=holt_line["forecast"],
        mode="lines+markers", name="Holt forecast",
        line=dict(dash="dash")))
    ml_fc = pd.read_csv("data/processed/ml_forecasts.csv")
ml_fc = ml_fc[ml_fc["country"] == country]
if not ml_fc.empty:
    fig.add_trace(go.Scatter(
        x=[last_year] + list(ml_fc["year"]),
        y=[last_value] + list(ml_fc["forecast"]),
        mode="lines+markers", name="Random Forest forecast"))
fig.update_layout(title=f"Malaria deaths: {country}",
                  xaxis_title="Year", yaxis_title="Deaths")
st.plotly_chart(fig)

st.metric(f"Deaths in {last_year}", f"{last_value:,.0f}")

if not acc.empty:
    st.subheader("Forecast accuracy on the last 5 years")
    col1, col2 = st.columns(2)
    col1.metric("Baseline error (MAPE)", f"{acc['naive_MAPE'].iloc[0]:.1f}%")
    col2.metric("Holt error (MAPE)", f"{acc['holt_MAPE'].iloc[0]:.1f}%")
    st.caption("Lower is better. Forecasts are estimates, not confirmed figures.")
    st.subheader("Random Forest accuracy (2020-2024)")
ml_acc = pd.read_csv("data/processed/ml_metrics.csv")
ml_acc = ml_acc[ml_acc["country"] == country]
if ml_acc.empty:
    st.write("Not available for this country.")
else:
    st.metric("Random Forest error (MAPE)", f"{ml_acc['ml_MAPE'].iloc[0]:.1f}%")