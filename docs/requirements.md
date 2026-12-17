
# Requirements: India Aviation Analytics Dashboard

## 1. Purpose

Give an airline strategy team one place to track the Indian domestic market: who is winning passengers, whether service quality is keeping up, and what demand looks like next.

## 2. Users

| User                                     | What they need                                               |
| ---------------------------------------- | ------------------------------------------------------------ |
| Airline strategy / network planning team | Market share trends, competitor growth, demand forecast      |
| Operations / customer experience team    | On-time performance, cancellations and complaints by airline |
| Leadership                               | A one-page summary of the market and key risks               |

## 3. Business questions

1. Which airlines are gaining or losing domestic market share, and how fast?
2. How full are flights (seat load factor), and which airlines run fullest?
3. Is service quality (on-time performance, cancellations, complaints) improving or getting worse?
4. Do airlines that grow faster have worse service quality?
5. How many domestic passengers should we expect over the next 6 months?

## 4. KPI definitions

| KPI                              | Definition                                                             |
| -------------------------------- | ---------------------------------------------------------------------- |
| Domestic passengers              | Passengers carried by each airline in the month, as reported by DGCA   |
| Market share (%)                 | Airline passengers ÷ total domestic passengers × 100                 |
| Month-on-month growth (%)        | (This month − last month) ÷ last month × 100                        |
| Seat load factor (%)             | Share of seats filled with paying passengers, as reported by DGCA      |
| On-time performance (%)          | Share of flights on time at the airports DGCA measures                 |
| Cancellation rate (%)            | Cancelled flights as a share of scheduled flights, as reported by DGCA |
| Complaints per 10,000 passengers | Complaints received ÷ passengers × 10,000                            |

## 5. Scope

- **In scope:** DGCA monthly domestic traffic reports, last 24 months, scheduled domestic airlines.
- **Out of scope:** international traffic, fares, airport-level data.

## 6. Success criteria

- Dashboard refreshes with one command and all data checks pass.
- Each business question above is answered by at least one chart.
- Forecast shows a range (low and high), not just one number.
