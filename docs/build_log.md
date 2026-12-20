
# Build log

How this project was built, step by step, and the decisions made along the way.

## Day 1 – Scope

- Wrote the business question and 5 questions to answer (`docs/requirements.md`).
- Defined the KPIs: market share, load factor, OTP, cancellation rate, complaints per 10k passengers.

## Day 2 – Data extraction

- Downloaded DGCA monthly Air Traffic PDFs (Jan–Oct 2026).
- Built `src/extract.py` with pdfplumber to pull 5 tables into clean CSVs.
- Fixed the April layout issue (labels and numbers at different heights).
- Found that DGCA's April complaints-per-10k column is wrong, so I calculate it myself.

## Day 3 – Validation

- Built `src/validate.py` with 29 checks: completeness, duplicates, ranges,
  market share summing to ~100%, closed + open = total complaints.
- Result: 28 passed, 1 warning (the DGCA April error), 0 failed.

## Day 4 – SQL warehouse

- Star schema in SQLite: `dim_airline`, `dim_month`, `fact_monthly_performance`.
- 10 analysis queries using window functions (RANK, LAG, rolling averages) and CTEs.
- Quarterly totals match DGCA's own quarter figures.

## Day 5 – Analysis

- Correlations: higher load factor goes with fewer complaints; lower OTP goes with more cancellations.
- Volatility: SpiceJet's monthly passengers vary the most (CV 58.9%), IndiGo's the least (8.4%).
- 6-month passenger forecast with Holt's damped trend (no seasonality: fewer than 24 months of data).

## Day 6 – Tableau: Market Overview dashboard

- Market share trend chart with labels on the 4 main airlines only.
- 4 KPI cards that update automatically to the latest month (LOD expressions).
- Load factor is weighted by passengers, so small airlines don't skew it.
- Arrow colours follow meaning: green = good, red = bad
  (a drop in complaints is green, a drop in load factor is red).
- Each KPI was verified against the SQL output.
