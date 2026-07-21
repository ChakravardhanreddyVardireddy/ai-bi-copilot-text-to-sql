"""
02_analysis.py

Descriptive analysis of U.S. airline capacity, traffic, and load-factor
trends (2019-2026) across the 10 largest mainline U.S. passenger carriers,
using BTS T-100 Segment Summary data (see scripts/01_clean_data.py and
data/DATA_SOURCE.md).

Run:  python scripts/02_analysis.py
"""
import pandas as pd

DATA_PATH = "data/airline_capacity_sample.csv"
FULL_YEARS = [2019, 2020, 2021, 2022, 2023, 2024, 2025]  # 2026 is partial (through April)


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df["reporting_month"] = pd.to_datetime(df["reporting_month"])
    df["month"] = df["reporting_month"].dt.month
    return df


def overview(df: pd.DataFrame):
    print("=" * 70)
    print("OVERVIEW")
    print("=" * 70)
    print(f"Carriers analyzed: {df['carrier_short'].nunique()}")
    print(f"Monthly carrier-records: {len(df)}")
    print(f"Date range: {df['reporting_month'].min().date()} to {df['reporting_month'].max().date()}")


def industry_recovery(df: pd.DataFrame):
    print("\n" + "=" * 70)
    print("INDUSTRY-WIDE RECOVERY: DEPARTURES & LOAD FACTOR BY YEAR")
    print("=" * 70)
    yearly = df[df["year"].isin(FULL_YEARS)].groupby("year").agg(
        total_departures=("total_departures", "sum"),
        total_passengers=("total_passengers", "sum"),
        avg_load_factor=("total_load_factor", "mean"),
    ).round(1)
    print(yearly.to_string())

    pre = yearly.loc[2019, "total_departures"]
    latest = yearly.loc[2025, "total_departures"]
    pct = (latest - pre) / pre * 100
    print(f"\n2025 departures vs. pre-pandemic 2019: {pct:+.1f}%")
    print(f"2019 avg load factor: {yearly.loc[2019,'avg_load_factor']}%  "
          f"vs. 2025: {yearly.loc[2025,'avg_load_factor']}% "
          f"({yearly.loc[2025,'avg_load_factor'] - yearly.loc[2019,'avg_load_factor']:+.1f} pts)")


def by_carrier(df: pd.DataFrame, year: int = 2025):
    print("\n" + "=" * 70)
    print(f"CARRIER RANKINGS - FULL YEAR {year}")
    print("=" * 70)
    y = df[df["year"] == year].groupby("carrier_short").agg(
        departures=("total_departures", "sum"),
        passengers=("total_passengers", "sum"),
        avg_load_factor=("total_load_factor", "mean"),
    ).round(1).sort_values("passengers", ascending=False)
    print(y.to_string())
    return y


def international_mix(df: pd.DataFrame, year: int = 2025):
    print("\n" + "=" * 70)
    print(f"INTERNATIONAL PASSENGER SHARE BY CARRIER - {year}")
    print("=" * 70)
    y = df[df["year"] == year].groupby("carrier_short").agg(
        total_pax=("total_passengers", "sum"),
        intl_pax=("intl_passengers", "sum"),
    )
    y["intl_pct"] = (y["intl_pax"] / y["total_pax"] * 100).round(1)
    y = y.sort_values("intl_pct", ascending=False)
    print(y.to_string())
    return y


def seasonality(df: pd.DataFrame):
    print("\n" + "=" * 70)
    print("SEASONALITY: AVG LOAD FACTOR BY CALENDAR MONTH (ALL YEARS, ALL CARRIERS)")
    print("=" * 70)
    s = df.groupby("month")["total_load_factor"].mean().round(1)
    print(s.to_string())
    peak_month = s.idxmax()
    low_month = s.idxmin()
    print(f"\nPeak month: {peak_month} ({s[peak_month]}%)  |  Lowest month: {low_month} ({s[low_month]}%)")


def load_factor_gap(df: pd.DataFrame, year: int = 2025):
    print("\n" + "=" * 70)
    print(f"LOAD FACTOR SPREAD ACROSS MAJOR CARRIERS - {year}")
    print("=" * 70)
    y = df[df["year"] == year].groupby("carrier_short")["total_load_factor"].mean().round(1)
    y = y.sort_values(ascending=False)
    print(y.to_string())
    print(f"\nSpread between highest and lowest: {y.max() - y.min():.1f} percentage points "
          f"({y.idxmax()} at {y.max()}% vs. {y.idxmin()} at {y.min()}%)")


if __name__ == "__main__":
    df = load_data()
    overview(df)
    industry_recovery(df)
    by_carrier(df)
    international_mix(df)
    seasonality(df)
    load_factor_gap(df)
