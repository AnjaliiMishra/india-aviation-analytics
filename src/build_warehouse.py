"""
Build the SQLite data warehouse from the clean CSVs, then export tables for Tableau.

Steps:
  1. Create the star schema (sql/schema.sql): dim_airline, dim_month, fact_monthly_performance
  2. Load the clean CSVs into those tables
  3. Export the views to dashboards/ as CSV files (Tableau Public reads files, not SQLite)

Run from the project folder:  python src/build_warehouse.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

CLEAN_DIR = Path("data/clean")
DB_PATH = Path("data/aviation.db")
SCHEMA = Path("sql/schema.sql")
EXPORT_DIR = Path("dashboards")

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def load_clean_data():
    """Join the five clean tables into one row per airline per month."""
    keys = ["year", "month", "airline"]
    market = pd.read_csv(CLEAN_DIR / "market_share.csv")
    load_factor = pd.read_csv(CLEAN_DIR / "load_factor.csv")
    complaints = pd.read_csv(CLEAN_DIR / "complaints.csv")[
        keys + ["complaints", "complaints_per_10k_calc"]]
    cancellations = pd.read_csv(CLEAN_DIR / "cancellations.csv")
    otp = pd.read_csv(CLEAN_DIR / "otp.csv")

    # Market share is the base: every airline-month we know passengers for.
    df = (market.merge(load_factor, on=keys, how="left")
                .merge(complaints, on=keys, how="left")
                .merge(cancellations, on=keys, how="left")
                .merge(otp, on=keys, how="left"))
    return df.rename(columns={"complaints_per_10k_calc": "complaints_per_10k"})


def build_dimensions(df):
    # Airlines: 'Major' if average market share is at least 5%, otherwise 'Regional'
    avg_share = df.groupby("airline")["market_share_pct"].mean()
    dim_airline = pd.DataFrame({
        "airline_name": avg_share.index,
        "airline_size": ["Major" if s >= 5 else "Regional" for s in avg_share.values],
    }).sort_values("airline_name").reset_index(drop=True)
    dim_airline.insert(0, "airline_id", range(1, len(dim_airline) + 1))

    months = df[["year", "month"]].drop_duplicates().sort_values(["year", "month"])
    dim_month = pd.DataFrame({
        "month_id": months["year"] * 100 + months["month"],
        "year": months["year"],
        "month": months["month"],
        "month_name": [MONTH_NAMES[m - 1] for m in months["month"]],
        "quarter": ["Q" + str((m - 1) // 3 + 1) for m in months["month"]],
        "month_start": [f"{y}-{m:02d}-01" for y, m in zip(months["year"], months["month"])],
    })
    return dim_airline, dim_month


def build_fact(df, dim_airline):
    fact = df.merge(dim_airline[["airline_id", "airline_name"]],
                    left_on="airline", right_on="airline_name")
    fact["month_id"] = fact["year"] * 100 + fact["month"]
    columns = ["month_id", "airline_id", "pax_lakhs", "market_share_pct", "load_factor_pct",
               "complaints", "complaints_per_10k", "cancellation_rate_pct", "otp_pct"]
    return fact[columns]


def main():
    df = load_clean_data()
    dim_airline, dim_month = build_dimensions(df)
    fact = build_fact(df, dim_airline)

    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA.read_text())
        # append (not replace) so the column types and keys from schema.sql are kept
        dim_airline.to_sql("dim_airline", conn, if_exists="append", index=False)
        dim_month.to_sql("dim_month", conn, if_exists="append", index=False)
        fact.to_sql("fact_monthly_performance", conn, if_exists="append", index=False)

        print(f"Built {DB_PATH}")
        for table in ["dim_airline", "dim_month", "fact_monthly_performance"]:
            n = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"  {table}: {n} rows")

        EXPORT_DIR.mkdir(exist_ok=True)
        for view in ["v_monthly_airline", "v_market_summary"]:
            out = EXPORT_DIR / f"{view.removeprefix('v_')}.csv"
            pd.read_sql(f"SELECT * FROM {view}", conn).to_csv(out, index=False)
            print(f"  exported {out}")


if __name__ == "__main__":
    main()
