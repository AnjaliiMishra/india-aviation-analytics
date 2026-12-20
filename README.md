# India Aviation Analytics

**Status:** In progress

## Business question

Indian domestic aviation is growing fast, but growth and service quality do not always move together.
This project answers: **Which airlines are winning domestic passengers, is their service quality keeping up, and what does demand look like for the next 6 months?**

## What this project will include

- Automated pipeline that downloads and extracts DGCA monthly traffic reports (PDF to CSV)
- Data validation checks on every refresh, with a log
- SQL warehouse (star schema) with business queries
- Statistical analysis and a 6-month passenger forecast
- Interactive Tableau dashboards: Market, Operations, Outlook
- Requirements document: users, business questions and KPI definitions (`docs/requirements.md`)
- Data dictionary for every table and column (`docs/data_dictionary.md`)
- Key findings with business recommendations



## Dashboards

**Live (interactive):** [India Domestic Aviation on Tableau Public](https://public.tableau.com/app/profile/anjali.mishra2889/viz/india_aviation/MarketOverview)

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
In October, SpiceJet's on-time performance was 19.3% and 18% of its flights were cancelled.



**Alliance Air draws far more complaints than anyone else.**
In October it had 110 complaints per 10,000 passengers, 17 times SpiceJet (6.4). The figure matches DGCA's own published rate.

**Traffic is forecast to ease over the next six months.**
A damped-trend forecast puts monthly passengers at about 110–120 lakh until April 2027, with a wide range (69–151 lakh by April).
This is a trend-only model on 10 months of data, so it can't capture seasonal peaks yet.



## Data quality notes

- DGCA's April 2026 report shows passenger lakhs in the "complaints per 10,000" column
  (e.g. IndiGo 89.8 instead of ~1.4). I calculate the rate myself from complaints and passengers.
- The April PDF has a different layout, so table labels and numbers sit at different heights.
  The extractor uses a line tolerance to read it correctly.
- Every KPI on the dashboard was cross-checked against the SQL warehouse (`sql/analysis.sql`).
- 

## How it was built

See the step-by-step [build log](docs/build_log.md) for the pipeline, checks and design decisions.

## Author

**Anjali Mishra**
B.Tech CSE (Data Science), UPES, 2026

- GitHub: [AnjaliiMishra](https://github.com/AnjaliiMishra)
- LinkedIn: [your-linkedin](https://www.linkedin.com/in/your-linkedin-id)
- Email: anj121704@gmail.com

Open to Data Analyst / BI Analyst roles.
