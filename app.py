import pandas as pd
import streamlit as st
import plotly.express as px

st.title("Malaria Trend Dashboard: Africa")

@st.cache_data
def load_data():
    return pd.read_csv("data/processed/malaria.csv")

df = load_data()

# Let the user pick a country from the sidebar
country = st.sidebar.selectbox("Country", sorted(df["country"].unique()))
subset = df[df["country"] == country]

# Line chart of deaths over time
fig = px.line(subset, x="year", y="deaths",
              title=f"Malaria deaths over time: {country}")
st.plotly_chart(fig)

# Headline number: the most recent year in the data
latest = subset.sort_values("year").iloc[-1]
st.metric(f"Deaths in {int(latest['year'])}", f"{latest['deaths']:,.0f}")