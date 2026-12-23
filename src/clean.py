import pandas as pd

# ISO codes for the 54 African countries
AFRICA_ISO = [
    "DZA", "AGO", "BEN", "BWA", "BFA", "BDI", "CPV", "CMR", "CAF", "TCD",
    "COM", "COG", "COD", "CIV", "DJI", "EGY", "GNQ", "ERI", "SWZ", "ETH",
    "GAB", "GMB", "GHA", "GIN", "GNB", "KEN", "LSO", "LBR", "LBY", "MDG",
    "MWI", "MLI", "MRT", "MUS", "MAR", "MOZ", "NAM", "NER", "NGA", "RWA",
    "STP", "SEN", "SYC", "SLE", "SOM", "ZAF", "SSD", "SDN", "TZA", "TGO",
    "TUN", "UGA", "ZMB", "ZWE",
]

# Read the raw file (we never edit this file)
df = pd.read_csv("data/raw/malaria_raw.csv")

# Shorter, consistent column names
df = df.rename(columns={
    "Entity": "country",
    "Code": "iso_code",
    "Year": "year",
    "Total deaths from malaria among both sexes": "deaths",
})

# Keep only real countries: drop rows with no code,
# and regional totals, which have codes starting with "OWID_"
df = df.dropna(subset=["iso_code"])
df = df[~df["iso_code"].str.startswith("OWID_")]

# Keep only African countries
df = df[df["iso_code"].isin(AFRICA_ISO)]

# Remove duplicates and missing or impossible values
df = df.drop_duplicates(subset=["country", "year"])
df = df.dropna(subset=["deaths"])
df = df[df["deaths"] >= 0]

# Tidy types and order
df["year"] = df["year"].astype(int)
df = df.sort_values(["country", "year"])

# Save the cleaned file
df.to_csv("data/processed/malaria.csv", index=False)
print(f"Saved {len(df)} rows for {df['country'].nunique()} countries")