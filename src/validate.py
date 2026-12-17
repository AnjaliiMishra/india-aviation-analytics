"""
Check the clean data before anyone uses it.

Runs a list of data-quality checks on the CSVs in data/clean/ and prints PASS, WARN or FAIL
for each one. The results are also saved to data/validation_log.txt.

  PASS  the check is fine
  WARN  something looks odd but the data can still be used (worth a look)
  FAIL  the data is wrong or incomplete and must be fixed first

Run from the project folder:  python src/validate.py
"""

import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

CLEAN_DIR = Path("data/clean")
RAW_DIR = Path("data/raw")
LOG_FILE = Path("data/validation_log.txt")

results = []  # each item: (status, check name, details)


def record(status, name, details=""):
    results.append((status, name, details))


def check(condition, name, details_if_failed, level="FAIL"):
    """Record PASS if the condition is true, otherwise FAIL (or WARN)."""
    if condition:
        record("PASS", name)
    else:
        record(level, name, details_if_failed)


def load(name):
    return pd.read_csv(CLEAN_DIR / f"{name}.csv")


def main():
    market = load("market_share")
    load_factor = load("load_factor")
    complaints = load("complaints")
    cancellations = load("cancellations")
    otp = load("otp")

    # Months we have a PDF for, e.g. {(2026, 1), (2026, 2), ...}
    reports = {tuple(int(x) for x in p.stem.split("-")) for p in RAW_DIR.glob("*.pdf")}

    # ---------- 1. Completeness ----------
    for name, df in [("complaints", complaints), ("cancellations", cancellations), ("otp", otp)]:
        found = set(zip(df["year"], df["month"]))
        missing = sorted(reports - found)
        check(not missing, f"{name}: every downloaded month is present",
              f"missing months: {missing}")

    airlines = set(market["airline"])
    for name, df in [("market_share", market), ("load_factor", load_factor),
                     ("complaints", complaints), ("cancellations", cancellations)]:
        counts = df.groupby(["year", "month"])["airline"].nunique()
        short = counts[counts < len(airlines)]
        check(short.empty, f"{name}: all {len(airlines)} airlines present in every month",
              f"months with fewer airlines: {short.to_dict()}")

    # ---------- 2. No duplicates or blanks ----------
    for name, df in [("market_share", market), ("load_factor", load_factor),
                     ("complaints", complaints), ("cancellations", cancellations), ("otp", otp)]:
        dups = df.duplicated(["year", "month", "airline"]).sum()
        check(dups == 0, f"{name}: no duplicate airline-month rows", f"{dups} duplicates")
        blanks = df.isna().sum().sum()
        check(blanks == 0, f"{name}: no blank values", f"{blanks} blank cells")

    # ---------- 3. Values in a sensible range ----------
    for name, df, col in [("market_share", market, "market_share_pct"),
                          ("load_factor", load_factor, "load_factor_pct"),
                          ("cancellations", cancellations, "cancellation_rate_pct"),
                          ("otp", otp, "otp_pct")]:
        bad = df[(df[col] < 0) | (df[col] > 100)]
        check(bad.empty, f"{name}: {col} is between 0 and 100", f"{len(bad)} rows out of range")

    for col in ["pax_lakhs"]:
        check((market[col] >= 0).all(), f"market_share: {col} is not negative", "negative values")
    for col in ["complaints", "closed", "open"]:
        check((complaints[col] >= 0).all(), f"complaints: {col} is not negative", "negative values")

    # ---------- 4. Numbers that must agree with each other ----------
    totals = market.groupby(["year", "month"])["market_share_pct"].sum()
    off = totals[(totals < 99) | (totals > 101)]
    check(off.empty, "market_share: shares add up to about 100% each month",
          f"months not adding to 100: {off.round(1).to_dict()}")

    wrong = complaints[complaints["closed"] + complaints["open"] != complaints["complaints"]]
    check(wrong.empty, "complaints: closed + open = total complaints",
          f"{len(wrong)} rows don't add up")

    # DGCA's printed rate vs our own calculation. A big gap means DGCA's column is wrong
    # for that month, so we should use our calculated column instead.
    # Small gaps come from rounding (DGCA prints passengers to 2 decimals), so only flag
    # gaps that are both over 1 point and over 20% of our value.
    gap = (complaints["complaints_per_10k_reported"] - complaints["complaints_per_10k_calc"]).abs()
    relative = gap / complaints["complaints_per_10k_calc"].where(complaints["complaints_per_10k_calc"] > 0)
    bad_rate = complaints[(gap > 1) & (relative > 0.2)]
    months = sorted(set(zip(bad_rate["year"], bad_rate["month"])))
    check(bad_rate.empty, "complaints: DGCA's per-10k rate matches our calculation",
          f"DGCA's printed rate is wrong in {months}; use complaints_per_10k_calc", level="WARN")

    # ---------- 5. Unusual jumps (worth a human look) ----------
    m = market.sort_values(["airline", "year", "month"]).copy()
    m["change"] = m.groupby("airline")["market_share_pct"].diff().abs()
    jumps = m[m["change"] > 5]
    check(jumps.empty, "market_share: no airline moves more than 5 points in a month",
          "; ".join(f"{r.airline} {r.year}-{r.month:02d} ({r.change:+.1f})"
                    for r in jumps.itertuples()), level="WARN")

    # ---------- Report ----------
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [f"Validation run: {stamp}", f"Reports checked: {len(reports)}", ""]
    for status, name, details in results:
        line = f"[{status}] {name}"
        if details:
            line += f"  ->  {details}"
        lines.append(line)

    n_fail = sum(1 for r in results if r[0] == "FAIL")
    n_warn = sum(1 for r in results if r[0] == "WARN")
    n_pass = sum(1 for r in results if r[0] == "PASS")
    lines += ["", f"Summary: {n_pass} passed, {n_warn} warnings, {n_fail} failed"]

    report = "\n".join(lines)
    print(report)
    LOG_FILE.write_text(report + "\n")
    print(f"\nSaved to {LOG_FILE}")

    # Exit with an error code if anything failed, so automation (GitHub Actions) can stop.
    sys.exit(1 if n_fail else 0)


if __name__ == "__main__":
    main()
