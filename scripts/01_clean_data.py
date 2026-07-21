"""
01_clean_data.py

Extracts and cleans U.S. airline capacity & traffic data from the BTS
(Bureau of Transportation Statistics) T-100 Segment Summary by Carrier
dataset, published live via Socrata at data.bts.gov.

Dataset: "AFF - T100 Segment Summary By Carrier" (id: q4tb-tbff)
Source:  https://data.bts.gov/resource/q4tb-tbff.csv

This is genuine monthly, carrier-level scheduled-service data covering
departures, passengers, seats, and load factor -- the core capacity and
utilization metrics airline network planning and revenue management teams
track. It does NOT contain flight-level delay-minutes; see
data/DATA_SOURCE.md for why this dataset was chosen and how the project
is scoped around capacity/traffic performance rather than delay minutes.

Re-running this script re-fetches live data and rebuilds data/airline.db.
"""
import sqlite3
import urllib.parse
import urllib.request
from io import StringIO

import pandas as pd

BASE_URL = "https://data.bts.gov/resource/q4tb-tbff.csv"

# The 10 largest U.S. mainline passenger carriers by 2023-2025 traffic
# (regional/feeder carriers operating under partner brands - e.g. SkyWest,
# Republic, Envoy, PSA, Endeavor, Mesa, Horizon - are excluded to keep the
# analysis focused on the airlines travelers actually book with).
CARRIERS = [
    "Southwest Airlines Co.",
    "American Airlines Inc.",
    "Delta Air Lines Inc.",
    "United Air Lines Inc.",
    "JetBlue Airways",
    "Spirit Air Lines",
    "Alaska Airlines Inc.",
    "Frontier Airlines Inc.",
    "Allegiant Air",
    "Hawaiian Airlines Inc.",
]

START_YEAR = "2019"

# Short display names for charts/tables (mapped explicitly rather than via
# regex - BTS's legal-entity carrier names are inconsistent enough that a
# lookup table is more reliable and more readable than pattern-stripping).
SHORT_NAME = {
    "Southwest Airlines Co.": "Southwest",
    "American Airlines Inc.": "American",
    "Delta Air Lines Inc.": "Delta",
    "United Air Lines Inc.": "United",
    "JetBlue Airways": "JetBlue",
    "Spirit Air Lines": "Spirit",
    "Alaska Airlines Inc.": "Alaska",
    "Frontier Airlines Inc.": "Frontier",
    "Allegiant Air": "Allegiant",
    "Hawaiian Airlines Inc.": "Hawaiian",
}

KEEP_COLUMNS = [
    "carrier", "year", "reporting_month",
    "total_departures", "total_passengers", "total_seats", "total_load_factor",
    "domestic_departures", "domestic_passengers", "domestic_seats", "domestic_load_factor",
]


def fetch_carrier(carrier: str) -> pd.DataFrame:
    """Fetch all monthly rows for one carrier from the live Socrata API."""
    where = f"year>='{START_YEAR}' AND carrier='{carrier}'"
    url = f"{BASE_URL}?$where={urllib.parse.quote(where)}&$limit=200"
    with urllib.request.urlopen(url) as resp:
        text = resp.read().decode("utf-8")
    return pd.read_csv(StringIO(text))


def fetch_raw() -> pd.DataFrame:
    frames = [fetch_carrier(c) for c in CARRIERS]
    df = pd.concat(frames, ignore_index=True)
    df.to_csv("data/carriers_raw.csv", index=False)
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df[KEEP_COLUMNS].copy()
    df["reporting_month"] = pd.to_datetime(df["reporting_month"]).dt.strftime("%Y-%m-%d")
    df["year"] = df["year"].astype(int)

    numeric_cols = [
        "total_departures", "total_passengers", "total_seats", "total_load_factor",
        "domestic_departures", "domestic_passengers", "domestic_seats", "domestic_load_factor",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # International = total - domestic (BTS's own outbound/inbound international
    # fields double-count each segment direction, so deriving from the total/
    # domestic difference is the cleaner way to get a true international split).
    df["intl_departures"] = df["total_departures"] - df["domestic_departures"]
    df["intl_passengers"] = df["total_passengers"] - df["domestic_passengers"]
    df["intl_seats"] = df["total_seats"] - df["domestic_seats"]

    df["carrier_short"] = df["carrier"].map(SHORT_NAME)

    df = df.dropna(subset=["total_departures", "total_load_factor"])
    df = df.sort_values(["carrier", "reporting_month"]).reset_index(drop=True)

    df.to_csv("data/airline_capacity_sample.csv", index=False)
    return df


def load_to_sqlite(df: pd.DataFrame, db_path: str = "data/airline.db"):
    conn = sqlite3.connect(db_path)
    df.to_sql("monthly_capacity", conn, if_exists="replace", index=False)
    conn.close()


if __name__ == "__main__":
    print("Fetching live data from data.bts.gov (BTS T-100 Segment Summary by Carrier)...")
    raw = fetch_raw()
    print(f"Fetched {len(raw)} raw monthly carrier rows.")

    cleaned = clean(raw)
    print(f"Cleaned to {len(cleaned)} rows across {cleaned['carrier'].nunique()} carriers, "
          f"{cleaned['reporting_month'].min()} to {cleaned['reporting_month'].max()}.")

    load_to_sqlite(cleaned)
    print("Loaded into data/airline.db (table: monthly_capacity).")
