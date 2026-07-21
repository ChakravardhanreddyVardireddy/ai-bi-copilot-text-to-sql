# Data Source & Methodology

## Source

**BTS T-100 Segment Summary by Carrier (AFF)** (public, no key required)
Dataset ID: `q4tb-tbff`
Endpoint: `https://data.bts.gov/resource/q4tb-tbff.csv`

Published by the U.S. Bureau of Transportation Statistics (BTS), this
dataset reports monthly, carrier-level scheduled-service traffic: departures
performed, passengers carried, seats available, and load factor, split out
by domestic and international service.

## Why this dataset (and not flight-level delay data)

The original goal for this project was flight-level on-time-performance /
delay-minutes data. Several BTS/DOT sources were evaluated and ruled out:

- `56fa-sf82` (U.S. Marketing Air Carriers On-time Performance) is a
  Socrata "measure" type with no queryable columns via the API - visualization
  only.
- Other T-100 variants (`bu82-4pwz`, `r495-tyji`) provide only
  industry-wide or origin-airport capacity totals with no carrier breakdown.
- BTS's true flight-level on-time performance microdata (the classic
  "Airline On-Time Performance" dataset used in many analyses) is only
  distributed as large monthly zip files via a non-API web form
  (transtats.bts.gov), not a live queryable API - inconsistent with this
  portfolio's live-API-sourcing approach used across all five projects.

`q4tb-tbff` was confirmed (via direct API sampling) to have genuine
carrier-level monthly data with a working `carrier` field, live-queryable via
Socrata's standard `$select`/`$where`/`$group` API - consistent with the
other four projects in this portfolio. The trade-off: it reports capacity
and traffic (departures, passengers, seats, load factor), not delay minutes.
The project is scoped accordingly, around capacity utilization and traffic
recovery rather than on-time performance.

## Sampling approach

- Queried via the Socrata API for the 10 largest U.S. mainline passenger
  carriers by 2023-2025 traffic (`scripts/01_clean_data.py`), one carrier at
  a time due to API URL-length limits.
- Regional/feeder carriers that fly under partner brands (SkyWest,
  Republic, Envoy, PSA, Endeavor, Mesa, Horizon) were excluded to keep the
  analysis focused on the airlines travelers actually book with.
- Filtered to `year >= 2019`, giving pre-pandemic, pandemic, and recovery-era
  coverage through the most recent available month.
- Result: 876 monthly carrier-records, January 2019 through April 2026.

## Fields kept

| Field | Description |
|---|---|
| `carrier` / `carrier_short` | Carrier legal name / short display name |
| `year`, `reporting_month` | Calendar year and month of the record |
| `total_departures` | Scheduled departures performed |
| `total_passengers` | Passengers carried |
| `total_seats` | Seats available |
| `total_load_factor` | Passengers / seats, as a % (BTS-reported) |
| `domestic_*` | Same metrics, domestic service only |
| `intl_departures`, `intl_passengers`, `intl_seats` | Derived as total minus domestic (see note below) |

**Note on international fields:** BTS also publishes `outbound_international`
and `inbound_international` fields, but these represent segment direction
(each international route leg counted once per direction) rather than a
clean international subset - summing them would double-count. Deriving
international volume as `total - domestic` avoids that issue.

## Reproducing

```bash
python scripts/01_clean_data.py   # re-fetches live data, rebuilds data/airline.db
python scripts/02_analysis.py     # prints descriptive analysis
```

## Disclosure

This is a self-directed portfolio project built entirely on public BTS
aviation data for job-search purposes. It does not use, reference, or
represent any employer's proprietary data, models, or analysis.
