"""
Statistics and a 6-month passenger forecast.

Reads dashboards/monthly_airline.csv and dashboards/market_summary.csv (made by build_warehouse.py)
and answers three questions:

  1. Correlation: do airlines with fuller flights or better punctuality get fewer complaints?
  2. Volatility: whose passenger numbers swing the most month to month? (standard deviation)
  3. Forecast: how many domestic passengers should we expect in the next 6 months?

Results are printed and saved to dashboards/ for Tableau:
  correlations.csv, volatility.csv, forecast.csv

Run from the project folder:  python src/analysis.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

DATA_DIR = Path("dashboards")
FORECAST_MONTHS = 6

pd.set_option("display.width", 120)


def correlations(monthly):
    """Pearson correlation between the service-quality measures.

    Uses airline-months where all four measures exist (OTP is only reported for 5 airlines).
    Values run from -1 to +1: near +1 = rise together, near -1 = one rises as the other falls,
    near 0 = no straight-line relationship.
    """
    cols = ["load_factor_pct", "otp_pct", "cancellation_rate_pct", "complaints_per_10k"]
    data = monthly[cols].dropna()
    corr = data.corr().round(2)
    print(f"\n1. CORRELATION between service measures ({len(data)} airline-months)\n")
    print(corr.to_string())

    # Plain-English reading of the strongest relationships
    pairs = []
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            pairs.append((a, b, corr.loc[a, b]))
    print("\nStrongest relationships:")
    for a, b, r in sorted(pairs, key=lambda p: -abs(p[2]))[:3]:
        direction = "rise together" if r > 0 else "move in opposite directions"
        strength = "strong" if abs(r) >= 0.7 else "moderate" if abs(r) >= 0.4 else "weak"
        print(f"  {a} and {b}: r = {r:+.2f} ({strength}; they {direction})")
    print("  Note: correlation shows a link, not a cause.")

    corr.reset_index(names="measure").to_csv(DATA_DIR / "correlations.csv", index=False)


def volatility(monthly):
    """Standard deviation of monthly passengers per airline.

    The raw standard deviation is bigger for big airlines, so we also divide it by the average
    (coefficient of variation) to compare airlines of different sizes fairly.
    """
    stats = (monthly.groupby("airline_name")["pax_lakhs"]
             .agg(avg_pax_lakhs="mean", std_pax_lakhs="std", months="count"))
    stats["cv_pct"] = (100 * stats["std_pax_lakhs"] / stats["avg_pax_lakhs"]).round(1)
    stats = stats.round(2).sort_values("cv_pct", ascending=False)
    print("\n2. VOLATILITY of monthly passengers (higher cv_pct = less stable)\n")
    print(stats.to_string())
    stats.reset_index().to_csv(DATA_DIR / "volatility.csv", index=False)


def forecast(summary):
    """Forecast total domestic passengers with Holt's exponential smoothing.

    Holt's method follows the level and trend of the series. We do not model seasonality,
    because that needs at least 24 months of history (two full years).
    The range (low/high) is an approximate 95% band from the model's past errors,
    widening for months further ahead.
    """
    series = summary.set_index(pd.to_datetime(summary["month_start"]))["total_pax_lakhs"]
    series = series.asfreq("MS")

    model = ExponentialSmoothing(series, trend="add", damped_trend=True).fit()
    predicted = model.forecast(FORECAST_MONTHS)

    error_sd = np.std(model.resid, ddof=1)
    steps = np.arange(1, FORECAST_MONTHS + 1)
    band = 1.96 * error_sd * np.sqrt(steps)

    actual = pd.DataFrame({"month_start": series.index, "pax_lakhs": series.values,
                           "type": "Actual", "low": np.nan, "high": np.nan})
    future = pd.DataFrame({"month_start": predicted.index, "pax_lakhs": predicted.values.round(2),
                           "type": "Forecast", "low": (predicted.values - band).round(2),
                           "high": (predicted.values + band).round(2)})
    out = pd.concat([actual, future], ignore_index=True)
    out["month_start"] = out["month_start"].dt.strftime("%Y-%m-%d")

    print(f"\n3. FORECAST of total domestic passengers (lakhs), next {FORECAST_MONTHS} months\n")
    print(future.assign(month_start=future["month_start"].dt.strftime("%b %Y"))
                .to_string(index=False))
    print(f"\n  Based on {len(series)} months of history. "
          "Treat the range as a guide: a short history gives wide bands.")
    out.to_csv(DATA_DIR / "forecast.csv", index=False)


def main():
    monthly = pd.read_csv(DATA_DIR / "monthly_airline.csv")
    summary = pd.read_csv(DATA_DIR / "market_summary.csv")

    correlations(monthly)
    volatility(monthly)
    forecast(summary)
    print("\nSaved correlations.csv, volatility.csv and forecast.csv to dashboards/")


if __name__ == "__main__":
    main()
