# U.S. Airline Capacity & Traffic Performance Analytics

**Self-directed portfolio project** analyzing capacity utilization, traffic
recovery, and network performance across the 10 largest U.S. mainline
passenger carriers, using real, public federal aviation data. Built to
demonstrate SQL and Python analysis skills for business/data analyst and
airline operations roles. Not affiliated with or representative of any
employer's work.

[View the live dashboard](dashboard/index.html)

## Business problem

Airline network planning and revenue management teams track capacity
utilization - how full their flights are relative to how many seats they fly
- as a core efficiency metric, alongside how quickly traffic has recovered
from the pandemic-era collapse. This project asks the questions a capacity
planning or ops analyst would ask of the industry's public performance data:

1. How much has U.S. airline capacity and load factor actually recovered
   since the 2020 pandemic collapse, and has efficiency (not just volume)
   returned to pre-pandemic levels?
2. Which major carriers are the largest by traffic, and which fly their
   planes most efficiently (highest load factor)?
3. Which carriers depend most on international routes, versus domestic
   leisure/business travel?
4. Is there a predictable seasonal cycle in industry-wide capacity
   utilization that scheduling and pricing teams should plan around?

**Note on scope:** this project uses BTS capacity/traffic data (departures,
passengers, seats, load factor), not flight-level delay-minutes data. See
[`data/DATA_SOURCE.md`](data/DATA_SOURCE.md) for why this dataset was chosen
and how that shaped the analysis.

## Dataset

**Source:** [BTS T-100 Segment Summary by Carrier, dataset q4tb-tbff](https://data.bts.gov/d/q4tb-tbff)
(U.S. Bureau of Transportation Statistics, public, no authentication required)

- Monthly, carrier-level scheduled-service data for the 10 largest U.S.
  mainline passenger carriers (Southwest, American, Delta, United, JetBlue,
  Alaska, Spirit, Frontier, Allegiant, Hawaiian).
- 876 monthly carrier-records spanning January 2019 through April 2026,
  pulled live from the Socrata API.
- Key fields: departures, passengers, seats, load factor - reported for
  total, domestic, and (derived) international service.
- See [`data/DATA_SOURCE.md`](data/DATA_SOURCE.md) for full sourcing,
  carrier-selection, and cleaning methodology.

## Methodology

1. **Extract** - `scripts/01_clean_data.py` pulls live monthly carrier data from the BTS Socrata API.
2. **Clean** - filter to the 10 major mainline carriers; parse dates; derive international departures/passengers/seats as total minus domestic; map carrier legal names to short display names.
3. **Analyze** - `scripts/02_analysis.py` (pandas) and `sql/capacity_queries.sql` (7 annotated SQL queries, verified against a local SQLite database) compute industry recovery trends, carrier rankings, international exposure, and seasonality.
4. **Visualize** - `dashboard/index.html`, a self-contained interactive Plotly dashboard (no server required - open directly in a browser).

## Key findings

- **Industry-wide departures in 2025 are 6.5% above pre-pandemic 2019 levels** (6.00M vs. 5.64M), but **average load factor has not fully recovered** - 79.7% in 2025 versus 83.0% in 2019, a 3.3-point gap that represents real revenue-per-flight left on the table industry-wide.
- **2020 was a near-total capacity collapse**: departures fell 43% and load factor cratered to 52.8%, before a multi-year, still-incomplete recovery.
- **Delta and American post the highest 2025 load factors among major carriers (82.9% and 81.8%)**, while **Southwest posts the lowest among the group at 74.3%** - an 8.6-point spread that reflects differences in network density, scheduling strategy, and demand management.
- **JetBlue and United carry the largest international passenger share** (27.6% and 24.8% of 2025 passengers), while **Southwest and Allegiant are almost entirely domestic** (2.4% and 0.2%) - meaning currency, geopolitical, and cross-border demand risk is concentrated very unevenly across the industry.
- **June and July are the peak-utilization months industry-wide (80.4-80.5% load factor)**, while **April is the seasonal trough (71.6%)** - a nearly 9-point swing useful for capacity and staffing planning.

## Recommendations

1. **Investigate the 3.3-point post-pandemic load factor gap** (83.0% in 2019 vs. 79.7% in 2025) to determine how much reflects deliberate capacity growth ahead of demand versus a genuine, unresolved efficiency shortfall.
2. **Study what drives Delta's and American's load factor advantage over Southwest** (8.6-point gap in 2025) - differences in hub-and-spoke vs. point-to-point network design and revenue management practice are the likely levers.
3. **Treat JetBlue and United's international exposure as a distinct risk/opportunity segment** in any network-level forecasting, since their outcomes will move very differently than Southwest's or Allegiant's in response to international demand shocks.
4. **Build seasonal capacity and staffing plans around the April trough and June/July peak** identified in the industry-wide data, rather than a flat year-round assumption.

## Repo structure

```
flight-delay-analytics/
├── README.md
├── LICENSE
├── requirements.txt
├── data/
│   ├── DATA_SOURCE.md
│   └── airline_capacity_sample.csv   # 876-row cleaned sample (static, committed)
├── scripts/
│   ├── 01_clean_data.py              # fetches live from BTS Socrata API
│   └── 02_analysis.py                # pandas descriptive analysis
├── sql/
│   └── capacity_queries.sql          # 7 annotated SQL queries
└── dashboard/
    ├── index.html                    # interactive Plotly dashboard
    └── chart_data.json
```

## Running this project

```bash
pip install -r requirements.txt
python scripts/01_clean_data.py    # optional: re-fetches live data, rebuilds data/airline.db
python scripts/02_analysis.py      # prints the analysis in the terminal
```

Open `dashboard/index.html` directly in a browser - no server needed.

To run the SQL queries, build the database first (`python scripts/01_clean_data.py`), then run `sql/capacity_queries.sql` against `data/airline.db` with any SQLite client.

## Tools

Python (pandas), SQL (SQLite), Plotly (interactive dashboard). Data sourced
live from the BTS public API (Socrata).

---
*This is a self-directed portfolio project built on public BTS aviation data
for job-search purposes. It does not represent any employer's proprietary
work.*
