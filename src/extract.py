"""
Extract airline statistics from DGCA monthly domestic traffic reports.

Reads every PDF in data/raw/ (named YYYY-MM.pdf) and writes clean CSVs to data/clean/:
  - market_share.csv   passengers (lakhs) and market share (%) by airline and month
  - load_factor.csv    passenger load factor (%) by airline and month
  - complaints.csv     complaints by airline for the report month
  - cancellations.csv  cancellation rate (%) by airline for the report month
  - otp.csv            on-time performance (%) by airline for the report month

Run from the project folder:  python src/extract.py
"""

import re
from pathlib import Path

import pandas as pd
import pdfplumber

RAW_DIR = Path("data/raw")
CLEAN_DIR = Path("data/clean")

# Some reports print a label and its number at slightly different heights.
# A tolerance of 5 points lets pdfplumber treat them as one line (needed for April 2026).
LINE_TOLERANCE = 5

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# DGCA spells some airline names differently across tables, so map them to one name.
AIRLINE_NAMES = {
    "spice jet": "SpiceJet",
    "spicejet": "SpiceJet",
    "indigo": "IndiGo",
    "indiaone air": "IndiaOne Air",
    "air india group": "Air India Group",
    "alliance air": "Alliance Air",
    "akasa air": "Akasa Air",
    "fly91": "Fly91",
    "star air": "Star Air",
}


def clean_airline(name):
    """Return one standard spelling for an airline name."""
    key = " ".join(name.split()).lower()
    return AIRLINE_NAMES.get(key, " ".join(name.split()))


def to_number(text):
    """Turn '12.34' into 12.34. Return None for blanks or non-numbers."""
    try:
        return float(str(text).replace(",", "").strip())
    except ValueError:
        return None


def find_page(pdf, keyword):
    """Return the first page whose text contains the keyword (pages move between months)."""
    for page in pdf.pages:
        text = page.extract_text() or ""
        if keyword.lower() in text.lower():
            return page
    return None


def header_airlines(table, first_row, last_row):
    """Join header rows column by column, e.g. 'Air India' + 'Group' -> 'Air India Group'."""
    names = []
    n_cols = len(table[first_row])
    for col in range(n_cols):
        parts = [table[r][col] for r in range(first_row, last_row + 1)
                 if table[r][col] not in (None, "")]
        if parts:
            names.append(clean_airline(" ".join(parts)))
    return names


def numbers_in(row):
    """All numeric cells in a table row, left to right."""
    values = []
    for cell in row:
        if cell in (None, ""):
            continue
        num = to_number(cell)
        if num is not None:
            values.append(num)
    return values


# ---------- Table readers ----------

def read_market_share(pdf, year):
    page = find_page(pdf, "MARKET SHARE OF SCHEDULED DOMESTIC AIRLINES")
    table = page.extract_tables()[0]
    airlines = header_airlines(table, 1, 2)

    rows = []
    label = None
    for row in table[3:]:
        cells = [c for c in row if c not in (None, "")]
        if not cells:
            continue
        # A month or quarter label sits in the first filled cell of the 'Pax Carried' row
        first = cells[0].split()[0]
        if first in MONTHS or "Qtr" in first or first == "TOTAL":
            label = first
        values = numbers_in(row)
        if label not in MONTHS or len(values) != len(airlines):
            continue  # skip quarters, totals and months not reported yet
        kind = "pax_lakhs" if any("Pax" in str(c) for c in row) else "market_share_pct"
        for airline, value in zip(airlines, values):
            rows.append({"year": year, "month": MONTHS.index(label) + 1,
                         "airline": airline, kind: value})

    df = pd.DataFrame(rows)
    # Each month appears twice (pax row and share row); merge them into one row
    return df.groupby(["year", "month", "airline"], as_index=False).first()


def read_load_factor(pdf, year):
    page = find_page(pdf, "SEAT FACTOR")
    table = page.extract_tables()[0]
    # Find the header rows: everything before the first month row
    first_data = next(i for i, r in enumerate(table)
                      if r[0] and r[0].strip() in MONTHS)
    airlines = header_airlines(table, 0, first_data - 1)
    airlines = [a for a in airlines if a.lower() != "month"]

    rows = []
    for row in table[first_data:]:
        month = (row[0] or "").strip()
        values = numbers_in(row[1:])
        if month in MONTHS and len(values) == len(airlines):
            for airline, value in zip(airlines, values):
                rows.append({"year": year, "month": MONTHS.index(month) + 1,
                             "airline": airline, "load_factor_pct": value})
    return pd.DataFrame(rows)


def read_complaints(pdf, year, month):
    page = find_page(pdf, "Complaints Redressal Status")
    rows = []
    # Lines look like: 'Air India Group 1224 3.8 1221 3'
    pattern = re.compile(r"^([A-Za-z][A-Za-z0-9 ]+?)\s+(\d+)\s+([\d.]+)\s+(\d+)\s+(\d+)$")
    for line in page.extract_text(y_tolerance=LINE_TOLERANCE).splitlines():
        match = pattern.match(line.strip())
        if match and match.group(1).strip().lower() != "total":
            rows.append({"year": year, "month": month,
                         "airline": clean_airline(match.group(1)),
                         "complaints": int(match.group(2)),
                         "complaints_per_10k_reported": float(match.group(3)),
                         "closed": int(match.group(4)),
                         "open": int(match.group(5))})
    return pd.DataFrame(rows)


def read_chart_values(pdf, keyword, start_marker, value_name, year, month):
    """Read 'Airline 12.3' lines from a bar chart's labels, between a marker and the axis."""
    page = find_page(pdf, keyword)
    lines = page.extract_text(y_tolerance=LINE_TOLERANCE).splitlines()
    start = next(i for i, l in enumerate(lines) if start_marker.lower() in l.lower())
    rows = []
    pattern = re.compile(r"^([A-Za-z][A-Za-z0-9 ]+?)\s+([\d.]+)$")
    for line in lines[start + 1:]:
        if line.strip().startswith("0 ") or line.strip().startswith("0.00"):
            break  # reached the chart's axis
        match = pattern.match(line.strip())
        if match:
            rows.append({"year": year, "month": month,
                         "airline": clean_airline(match.group(1)),
                         value_name: float(match.group(2))})
    return pd.DataFrame(rows)


# ---------- Main ----------

def main():
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    tables = {"market_share": [], "load_factor": [], "complaints": [],
              "cancellations": [], "otp": []}

    pdf_files = sorted(RAW_DIR.glob("*.pdf"))
    if not pdf_files:
        print("No PDFs found in data/raw. Add reports named like 2026-10.pdf")
        return

    for path in pdf_files:
        year, month = (int(x) for x in path.stem.split("-"))
        print(f"Reading {path.name} ...")
        with pdfplumber.open(path) as pdf:
            ms = read_market_share(pdf, year)
            ms["source_report"] = path.stem
            tables["market_share"].append(ms)

            lf = read_load_factor(pdf, year)
            lf["source_report"] = path.stem
            tables["load_factor"].append(lf)

            tables["complaints"].append(read_complaints(pdf, year, month))
            tables["cancellations"].append(read_chart_values(
                pdf, "Cancellation Rate", "Airline-wise details of cancellations",
                "cancellation_rate_pct", year, month))
            tables["otp"].append(read_chart_values(
                pdf, "OTP at Ten Major Airports", "OTP at Ten Major Airports",
                "otp_pct", year, month))

    results = {}
    for name, frames in tables.items():
        df = pd.concat(frames, ignore_index=True)
        if "source_report" in df.columns:
            # Year-to-date tables repeat in every report. Keep the newest report's figures,
            # since DGCA sometimes revises earlier months.
            df = (df.sort_values("source_report")
                    .drop_duplicates(["year", "month", "airline"], keep="last")
                    .drop(columns="source_report"))
        results[name] = df.sort_values(["year", "month", "airline"]).reset_index(drop=True)

    # DGCA's own 'per 10,000 passengers' column is sometimes wrong (April 2026 shows
    # passengers in lakhs instead). So we also calculate it ourselves from raw numbers:
    # complaints / passengers x 10,000, where passengers = pax_lakhs x 100,000.
    pax = results["market_share"][["year", "month", "airline", "pax_lakhs"]]
    comp = results["complaints"].merge(pax, on=["year", "month", "airline"], how="left")
    comp["complaints_per_10k_calc"] = (comp["complaints"] / (comp["pax_lakhs"] * 10)).round(2)
    results["complaints"] = comp.drop(columns="pax_lakhs")

    for name, df in results.items():
        out = CLEAN_DIR / f"{name}.csv"
        df.to_csv(out, index=False)
        print(f"  saved {out}  ({len(df)} rows)")


if __name__ == "__main__":
    main()
