import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Disease Surveillance: Africa", layout="wide")

df = pd.read_csv("data/processed/malaria.csv")
alerts = pd.read_csv("data/processed/alerts.csv")

latest = int(df["year"].max())
now = df[df["year"] == latest].copy()
before = df[df["year"] == latest - 1]
now_alerts = alerts[alerts["year"] == latest]

st.title("Disease Surveillance System: Africa")
st.write("Where is the burden highest, how is it changing, and what needs attention?")

total = now["deaths"].sum()
change = total - before["deaths"].sum()
top = now.loc[now["deaths"].idxmax()]

c1, c2, c3 = st.columns(3)
c1.metric(f"Estimated malaria deaths, {latest}", f"{total:,.0f}",
          f"{change:+,.0f} vs {latest - 1}", delta_color="inverse")
c2.metric("Highest burden", top["country"])
c3.metric(f"Countries with an alert, {latest}", len(now_alerts))

# Log scale, so that one large country does not hide all the others
now["shade"] = np.log10(now["deaths"] + 1)
fig = px.choropleth(
    now, locations="iso_code", color="shade", scope="africa",
    hover_name="country",
    hover_data={"deaths": ":,.0f", "shade": False, "iso_code": False},
    color_continuous_scale="Reds",
    title=f"Estimated malaria deaths by country, {latest}")
fig.update_layout(height=600, margin=dict(l=0, r=0, t=40, b=0))
fig.update_coloraxes(colorbar=dict(
    title="Deaths", tickvals=[0, 1, 2, 3, 4, 5],
    ticktext=["0", "10", "100", "1k", "10k", "100k"]))
st.plotly_chart(fig)

st.subheader(f"Malaria alerts in {latest}")
if now_alerts.empty:
    st.write("No alerts.")
else:
    st.dataframe(now_alerts[["country", "deaths", "threshold"]], hide_index=True)

st.caption("Estimates from WHO data via Our World in Data. Yearly figures. "
           "Alerts are signals to investigate, not confirmed outbreaks. "
           "Blank areas on the map have no data.")