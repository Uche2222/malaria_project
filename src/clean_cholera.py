import pandas as pd

AFRICA_ISO = """DZA AGO BEN BWA BFA BDI CPV CMR CAF TCD COM COG COD CIV DJI EGY
GNQ ERI SWZ ETH GAB GMB GHA GIN GNB KEN LSO LBR LBY MDG MWI MLI MRT MUS MAR MOZ
NAM NER NGA RWA STP SEN SYC SLE SOM ZAF SSD SDN TZA TGO TUN UGA ZMB ZWE""".split()

df = pd.read_csv("data/raw/cholera_raw.csv")
df = df.rename(columns={
    "Entity": "country", "Code": "iso_code",
    "Year": "year", "Reported cholera cases": "cases",
})

df = df[df["iso_code"].isin(AFRICA_ISO) & (df["year"] >= 2000)]
df = df.dropna(subset=["cases"]).drop_duplicates(subset=["country", "year"])
df = df[df["cases"] >= 0].sort_values(["country", "year"])
df.to_csv("data/processed/cholera.csv", index=False)

counts = df.groupby("country").size()
print(f"Saved {len(df)} rows for {len(counts)} countries")
print(f"Countries with all 25 years: {(counts == 25).sum()}")
print(f"Countries with 15 or more years: {(counts >= 15).sum()}")
print(f"Rows with zero cases: {(df['cases'] == 0).sum()}")