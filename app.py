import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="EpiWatch Africa", page_icon="🛰️", layout="wide")

COLORS = {"Alert": "#F43F5E", "Rising": "#F59E0B", "Stable": "#38BDF8",
          "Falling": "#2DD4BF", "Low": "#64748B"}

# ---------- Data ----------
df = pd.read_csv("data/processed/malaria.csv")
alerts = pd.read_csv("data/processed/alerts.csv")
latest = int(df["year"].max())
wide = df.pivot(index="country", columns="year", values="deaths")
codes = df.drop_duplicates("country").set_index("country")["iso_code"]
flagged = set(alerts[alerts["year"] == latest]["country"])

rows = []
for country, r in wide.iterrows():
    now, past = r[latest], r[latest - 5]
    if pd.isna(now) or pd.isna(past):
        continue
    change = (now - past) / past * 100 if past > 0 else None
    if country in flagged:
        status = "Alert"
    elif now < 10:
        status = "Low"
    elif change is not None and change > 10:
        status = "Rising"
    elif change is not None and change < -10:
        status = "Falling"
    else:
        status = "Stable"
    rows.append({"country": country, "iso_code": codes[country],
                 "status": status, "deaths": now, "change": change,
                 "trend": r.loc[latest - 9:latest].dropna().tolist()})
watch = pd.DataFrame(rows)

# ---------- Header and summary ----------
st.title("🛰️ EpiWatch Africa")
st.caption(f"Disease trend and surveillance system · Malaria data to {latest}")

up = int((watch["status"] == "Rising").sum())
down = int((watch["status"] == "Falling").sum())
worst = watch.loc[watch["deaths"].idxmax()]
share = worst["deaths"] / watch["deaths"].sum() * 100
st.info(f"**In plain words ({latest}):** {worst['country']} accounts for "
        f"{share:.0f}% of the estimated malaria deaths shown here. Compared with "
        f"5 years earlier, {up} countries are labelled Rising and {down} Falling. "
        "Countries with an Alert are counted separately.")

with st.expander("How to read this dashboard"):
    st.markdown("""
- 🔴 **Alert:** unusually high compared with the country's own past. Look first.
- 🟠 **Rising:** more than 10% higher than 5 years ago.
- 🔵 **Stable:** little change.
- 🟢 **Falling:** more than 10% lower than 5 years ago.
- ⚪ **Low:** fewer than 10 estimated deaths.

Hover over the map for details, then scroll down for a country briefing.
""")

cols = st.columns(4)
cols[0].metric("Estimated deaths", f"{watch['deaths'].sum():,.0f}", border=True)
for col, name in zip(cols[1:], ["Alert", "Rising", "Falling"]):
    col.metric(f"{name} countries", int((watch["status"] == name).sum()), border=True)

# ---------- Map ----------
fig = px.choropleth(
    watch, locations="iso_code", color="status", scope="africa",
    color_discrete_map=COLORS, category_orders={"status": list(COLORS)},
    hover_name="country",
    hover_data={"deaths": ":,.0f", "change": ":+.1f", "iso_code": False})
fig.update_geos(bgcolor="rgba(0,0,0,0)", showframe=False)
fig.update_layout(height=600, paper_bgcolor="rgba(0,0,0,0)",
                  margin=dict(l=0, r=0, t=0, b=0))
st.plotly_chart(fig, theme=None)

# ---------- Watchlist ----------
st.subheader("Country watchlist")
chosen = st.multiselect("Show status", list(COLORS), default=["Alert", "Rising"])
view = watch[watch["status"].isin(chosen)].sort_values("deaths", ascending=False)
st.dataframe(
    view[["country", "status", "deaths", "change", "trend"]], hide_index=True,
    column_config={
        "country": "Country", "status": "Status",
        "deaths": st.column_config.NumberColumn(f"Deaths {latest}", format="%d"),
        "change": st.column_config.NumberColumn("5-year change", format="%.1f%%"),
        "trend": st.column_config.LineChartColumn("10-year trend"),
    })
st.caption("Signals from yearly estimates, not confirmed outbreaks.")

# ---------- Country briefing ----------
st.divider()
st.subheader("Country briefing")
pick = st.selectbox("Choose a country", sorted(watch["country"]))
row = watch[watch["country"] == pick].iloc[0]
series = wide.loc[pick].dropna()
rank = int((watch["deaths"] > row["deaths"]).sum()) + 1

text = (f"**{pick}** had an estimated **{row['deaths']:,.0f}** malaria deaths in "
        f"{latest}, ranking {rank} of {len(watch)} countries (1 is highest). ")
if pd.notna(row["change"]):
    word = "higher" if row["change"] > 0 else "lower"
    text += f"That is {abs(row['change']):.0f}% {word} than 5 years earlier. "
text += f"Status: **{row['status']}**."
st.markdown(text)

advice = {
    "Alert": "Check the data and investigate possible causes.",
    "Rising": "Review prevention and treatment coverage.",
    "Stable": "Continue routine monitoring.",
    "Falling": "Keep current efforts in place and watch for reversals.",
    "Low": "Continue watching for imported or returning cases.",
}
st.success(f"**Suggested next step:** {advice[row['status']]}")

chart = px.area(x=series.index, y=series.values, template="plotly_dark",
                labels={"x": "Year", "y": "Estimated deaths"})
chart.update_traces(line_color=COLORS[row["status"]])
marks = alerts[alerts["country"] == pick]
chart.add_scatter(x=marks["year"], y=marks["deaths"], mode="markers",
                  name="Alert year", marker=dict(size=11, color="#F43F5E"))
st.plotly_chart(chart, theme=None)
st.caption(f"Simple outlook: our most accurate method assumes next year stays near "
           f"{row['deaths']:,.0f}. It cannot foresee sudden outbreaks.")