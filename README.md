# India Aviation Analytics

End-to-end analysis of India's domestic airline market using DGCA's monthly traffic reports (Jan–Oct 2026):
a Python data pipeline, a SQL warehouse, statistical analysis and three Tableau dashboards.

**Full report (PDF):** [India Aviation Analytics Report](reports/India_Aviation_Analytics_Report.pdf)

**Live dashboards:** [India Domestic Aviation on Tableau Public](https://public.tableau.com/app/profile/anjali.mishra2889/viz/india_aviation/MarketOverview)

## Business question

How is India's domestic airline market changing in 2026, which airlines are winning or losing, and how reliably do they operate?

The five business questions, the users and the KPI definitions are in [`docs/requirements.md`](docs/requirements.md).

## What's in this project

- Python pipeline that extracts 5 tables from DGCA monthly traffic reports (PDF to CSV)
- 29 data validation checks with a log
- SQL warehouse (star schema) with 10 business queries
- Statistical analysis and a 6-month passenger forecast
- Three Tableau dashboards: Market, Operations, Outlook
- Requirements document with users, business questions and KPI definitions
- Key findings, recommendations and data quality notes

## Dashboards

### Market Overview

![Market Overview dashboard](docs/images/market_overview.png)

### Operations

![Operations dashboard](docs/images/operations.png)

### Outlook

![Outlook dashboard](docs/images/outlook.png)

## Key findings (Jan–Oct 2026)

**The market is consolidating around IndiGo.**
IndiGo's share rose from 63.6% in January to 66.2% in October (+2.6 pts).
Akasa Air gained 1.9 pts. SpiceJet fell from 3.9% to 1.0%, and Air India Group lost 2.0 pts.

**Traffic dipped mid-year and recovered.**
Passengers fell 12.5% in June and 10.9% in July, then grew 12.5% in October to 133 lakh.

**Planes are fairly full, but slightly less so in October.**
The passenger-weighted load factor was 80.2% in October, down 0.8 pts from September.
Akasa Air had the highest load factor (90.8%).

**Complaints dropped sharply after Q1.**
Complaints per 10,000 passengers fell from 6.01 in January to about 2 from May onwards (2.04 in October).

**SpiceJet's operations are the weakest.**
In October, SpiceJet ran on time only 19.3% of the time and cancelled 18% of its flights.
IndiGo, Akasa Air and Air India Group all kept cancellations under 1%.

**Alliance Air draws far more complaints than anyone else.**
In October it had 110 complaints per 10,000 passengers, 17 times SpiceJet (6.4).
The figure matches DGCA's own published rate.

**Traffic is forecast to ease over the next six months.**
A damped-trend forecast puts monthly passengers at about 110–120 lakh until April 2027, with a wide range (69–151 lakh by April).
This is a trend-only model on 10 months of data, so it can't capture seasonal peaks yet.

**Faster-growing airlines have better, not worse, service.**
IndiGo and Akasa Air gained share while running on time about 86% of the time with under 1% cancellations.
SpiceJet lost the most share and had the worst reliability (19% on time, 18% cancelled).
With only five airlines reporting OTP, this is a pattern, not proof of cause.

## Recommendations

- **Treat SpiceJet's reliability as the main risk to its remaining share.** With OTP at 19% and cancellations at 18%,
  passengers have strong reasons to switch. Track its OTP and cancellation rate monthly.
- **Investigate Alliance Air's complaint drivers.** A rate 17× the next airline points to a specific service problem
  (delays, refunds or baggage) rather than general dissatisfaction. DGCA's complaint categories are the next place to look.
- **Watch market concentration.** IndiGo and Air India Group together carry about 91% of passengers.
  Capacity or pricing decisions by either one now move the whole market.
- **Re-run the forecast once 24 months of data are available.** That allows a seasonal model, which should narrow the forecast range.

## Data quality notes

- DGCA's April 2026 report shows passenger lakhs in the "complaints per 10,000" column
  (e.g. IndiGo 89.8 instead of ~1.4). I calculate the rate myself from complaints and passengers.
- The April PDF has a different layout, so table labels and numbers sit at different heights.
  The extractor uses a line tolerance to read it correctly.
- Every KPI on the dashboards was cross-checked against the SQL warehouse (`sql/analysis.sql`).

## Project structure

```
india-aviation-analytics/
├── data/
│   ├── raw/                 # DGCA monthly PDFs (not tracked in Git)
│   ├── clean/               # extracted CSVs
│   └── validation_log.txt   # output of the validation checks
├── src/
│   ├── extract.py           # PDF tables -> clean CSVs
│   ├── validate.py          # 29 data quality checks
│   ├── build_warehouse.py   # builds the SQLite star schema
│   ├── run_sql.py           # runs the analysis queries
│   └── analysis.py          # correlations, volatility, forecast
├── sql/
│   ├── schema.sql           # tables and views
│   └── analysis.sql         # 10 business queries
├── dashboards/
├── reports/                 # full analysis report (PDF)# Tableau workbook + CSVs it uses
└── docs/
    ├── requirements.md      # business questions and KPI definitions
    ├── build_log.md         # how the project was built, step by step
    └── images/              # dashboard screenshots
```

## How to run it

```bash
python -m venv .venv
.venv\Scripts\activate          # on Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt

# 1. Download the DGCA monthly Air Traffic PDFs and save them as data/raw/YYYY-MM.pdf
# 2. Run the pipeline
python src/extract.py
python src/validate.py
python src/build_warehouse.py
python src/run_sql.py
python src/analysis.py
```

Then open `dashboards/india_aviation.twb` in Tableau.

## Tools

Python (pandas, pdfplumber, statsmodels), SQL (SQLite), Tableau, Git

## How it was built

See the step-by-step [build log](docs/build_log.md) for the pipeline, checks and design decisions.


## Author

**Anjali Mishra**
B.Tech CSE (Data Science), UPES, 2026

- GitHub: [AnjaliiMishra](https://github.com/AnjaliiMishra)
- Email: anj121704@gmail.com
- LinkedIn: [Anjali Mishra](https://www.linkedin.com/in/your-full-id/)
