# ETL Pipeline

The Capital Crashpad ETL transforms quarterly Inside Airbnb snapshots into a PostgreSQL database and exports the data files used by the public dashboard.

Run commands from this directory (`src/`).

## Pipeline overview

```text
Inside Airbnb quarterly snapshots
        │
        ▼
extract_quarterly_files.py
        │
        ▼
┌─────────────────────────────────────┐
│           run_pipeline.py           │
│             Orchestrator            │
│                                     │
│  1. build_database.py               │
│       ├── schema_capital_crashpad.sql
│       ├── views_capital_crashpad.sql
│       └── PostgreSQL refresh        │
│                                     │
│  2. export_dashboard.py             │
│       └── price_anomalies.py        │
└──────────────────┬──────────────────┘
                   │
                   ▼
          docs/static/resources/
```

`run_pipeline.py` orchestrates the database build and dashboard export.

## Scripts

| Script | Responsibility |
|---|---|
| `extract_quarterly_files.py` | Decompresses the standard Inside Airbnb `.csv.gz` files into CSVs within a quarterly snapshot directory. |
| `build_database.py` | Loads and transforms quarterly source data, initializes database tables and indexes, validates staged data, and refreshes production tables transactionally. Loads the SQL views after the base schema. |
| `export_dashboard.py` | Queries PostgreSQL, applies current price-anomaly handling, calculates dashboard metrics, and exports CSV and GeoJSON files. |
| `price_anomalies.py` | Defines the active price threshold, listing-specific corrections, and exclusions. Generates a report of flagged listings during dashboard export. |
| `anomaly_log.py` | Documents historical anomaly discoveries and decisions. It does not apply filtering rules or affect pipeline execution. |
| `run_pipeline.py` | Runs `build_database.py`, followed by `export_dashboard.py`. |

## Updating the data

### 1. Extract a quarterly snapshot

Inside Airbnb distributes quarterly data as compressed files. Each quarter's directory should contain:

```text
YYYY_mon/
├── calendar.csv.gz
├── listings.csv.gz
└── reviews.csv.gz
```

Run the extraction script against the relevant directory:

```bash
python extract_quarterly_files.py ../data/raw_data/2026_sep
```

The script extracts:

| Compressed source | Extracted file |
|---|---|
| `calendar.csv.gz` | `calendar.csv` |
| `listings.csv.gz` | `listings_detailed.csv` |
| `reviews.csv.gz` | `reviews_detailed.csv` |

The script reports missing or failed files and returns a nonzero exit status if extraction is incomplete. It operates on one quarterly directory at a time.

### 2. Review price anomalies

Before exporting the dashboard, inspect the active rules in `price_anomalies.py`.

The file controls:

- The price threshold used to flag suspicious listings in the latest quarter
- Listing-specific price corrections
- Listings to exclude from dashboard exports

The current default threshold is $6,500.

The database retains original source prices. Corrections and exclusions are applied only when preparing dashboard exports, not when building the database.

### 3. Run the pipeline

```bash
python run_pipeline.py
```

This runs:

1. `build_database.py`
2. `export_dashboard.py`

The database builder assembles the quarterly source data, creates staging tables, validates the staged data, and replaces the production table contents in one transaction. If the refresh fails, the transaction rolls back rather than leaving the database partially updated.

The builder also initializes the table schema and analytical views:

- `../sql/schema_capital_crashpad.sql`
- `../sql/views_capital_crashpad.sql`

The table schema must be applied before the views because the views depend on the underlying tables.

### 4. Inspect the anomaly report

Dashboard export generates:

```text
../data/cleaned_data/price_anomaly_report.csv
```

Review the flagged listings, including their identifying details and listing URLs. If a listing needs a correction or exclusion rule, edit `price_anomalies.py` and rerun the dashboard export.

### 5. Regenerate dashboard exports without rebuilding the database

If the database is already current and only the anomaly rules or dashboard exports need to change:

```bash
python export_dashboard.py
```

This avoids reloading the quarterly source data.

## Database design

The database separates source observations from dashboard-specific treatment.

### Tables

| Table | Contents |
|---|---|
| `listings_long` | Listing-level observations across quarterly snapshots, including derived classification fields. |
| `calendar_summary` | Quarterly availability summaries for each listing. |
| `reviews_summary` | Quarterly review counts and review activity for each listing. |
| `neighborhood_population` | 2020 Census neighborhood population and housing-unit totals. |

### Views

The views in `views_capital_crashpad.sql` provide reusable analytical queries:

| View | Purpose |
|---|---|
| `listing_persistence` | Tracks how consistently listings appear across quarterly snapshots. |
| `quarterly_market_summary` | Summarizes market size, prices, licensing, and commercial share by quarter. |
| `neighborhood_trends` | Tracks listing counts and market characteristics by neighborhood and quarter. |
| `host_structure_trends` | Compares single-listing and multi-listing host groups over time. |
| `neighborhood_map_stats` | Provides neighborhood-level metrics for mapping and analysis. |

The SQL files are designed to be rerun without dropping existing production tables or views.

## Data locations

| Path | Contents |
|---|---|
| `../data/raw_data/` | Original quarterly Inside Airbnb snapshots. |
| `../data/cleaned_data/` | Generated anomaly reports and supporting metadata. |
| `../data/2020_census_reporter/` | Census Reporter source data. |
| `../sql/` | Database table schema and analytical view definitions. |
| `../docs/static/resources/` | CSV and GeoJSON files consumed by the dashboard. |

## Important implementation notes

- **Database refreshes are transactional.** Staged data is validated before production tables are replaced.
- **Source prices are preserved.** Anomaly corrections and exclusions affect dashboard exports, not the underlying database observations.
- **The anomaly log is historical documentation.** Active rules belong in `price_anomalies.py`.
- **Dashboard exports are reproducible from the database.** If no new source data has been added, `export_dashboard.py` can be run independently.
- **The case study is separate.** Its notebook and publication workflow are not part of this dashboard ETL pipeline.