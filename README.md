# Capital Crashpad: Platform Governance and Airbnb in Washington, DC

![GitHub last commit](https://img.shields.io/github/last-commit/johbry17/Capital-Crashpad)

*When platforms change the rules, markets respond. This project examines how Washington, D.C.'s Airbnb market changed following Airbnb's 2024 verification expansion — in size, composition, and revenue distribution.*

🔗 [Data Story & Dashboard](https://johbry17.github.io/Capital-Crashpad/)  
🔗 [Case Study](https://johbry17.github.io/Capital-Crashpad/case_study.html)
<!-- 🔗 [Tableau Dashboard](https://public.tableau.com/app/profile/bryan.johns6699/viz/DC-Airbnb/DCAirbnbMobile)   -->

> ℹ️ **Status:** The dashboard is updated as new quarterly data becomes available. The accompanying case study is intentionally frozen at 2025 Q3 to preserve a consistent before-and-after analysis of Airbnb's 2024 verification expansion. Legacy full-stack versions (Flask and Django) are archived in the `/archive` folder.

## Table of Contents

- [Project Overview](#project-overview)
- [Key Findings](#key-findings)
- [Research Design](#research-design)
- [Data & Methodology](#data--methodology)
- [Interpretation & Limitations](#interpretation--limitations)
- [Dashboard & Case Study](#dashboard--case-study)
- [Repository Structure](#repository-structure)
- [Technical Implementation](#technical-implementation)
- [Gallery](#gallery)
- [References](#references)
- [License](#license)
- [Acknowledgements](#acknowledgements)
- [Author](#author)

## Project Overview

Capital Crashpad analyzes a structural break in Washington, D.C.'s Airbnb market.

In Q2 2024, after Airbnb expanded listing verification requirements and quality standards, roughly 1,800 listings disappeared from the platform in a single quarter. This project investigates what changed — not just how many listings left, but which ones, and what the market looked like afterward.

The analysis combines:

- An interactive public-facing dashboard (GitHub Pages)
- A structured narrative case study (nbconverted HTML)
- A PostgreSQL-backed ETL pipeline
- Multi-quarter panel analysis in Python

Key questions explored:

- Did the market simply shrink — or reorganize?
- Were unlicensed listings disproportionately removed?
- What happened to extended-stay (31+ minimum night) rentals?
- Did revenue per listing decline because low-performers exited — or high earners?
- Did enforcement reduce concentration among top hosts?

The findings suggest the contraction was not random. Listings configured with 31+ night minimum stays — above D.C.'s 30-night regulatory threshold — declined sharply, accounting for roughly two-thirds of the total loss. The platform became smaller, more licensed, and more oriented toward short-term stays. Revenue concentration, however, remained unchanged.

This project sits at the intersection of housing policy, platform governance, and data storytelling.

## Key Findings

All findings are based on Inside Airbnb quarterly scrape data and reflect observable (publicly listed) Airbnb activity in Washington, D.C.

- **Sharp contraction in Q2 2024.** Active D.C. listings dropped from approximately 6,700 in Q1 2024 to roughly 4,900 in Q2 2024 — a decline of about 1,800 listings (~26%) in a single quarter. The timing aligns with Airbnb's platform-wide verification and quality enforcement, which the company reported removed over 200,000 listings nationally.

- **Extended-stay listings declined disproportionately.** About 1,200 of the ~1,800-listing decline involved listings with 31+ night minimum stays. This segment — which sits above D.C.'s 30-night regulatory threshold for short-term rentals — fell from roughly one-third of all listings to a substantially smaller share.

- **The market became more licensed.** After the contraction, the share of listings with a D.C. short-term rental license increased, as unlicensed listings declined at higher rates than licensed ones.

- **Revenue per listing declined, most sharply for extended-stay.** Projected annual revenue per listing — a proxy calculated as `nightly price × (365 − availability_365)` — fell after Q2 2024. The drop was most pronounced for 31+ night listings, whose estimated revenue had previously been comparable to shorter-term listings.

- **Revenue concentration was unchanged.** Earnings remained highly concentrated among the largest hosts before and after the contraction. The market became smaller and more licensed, but the distribution of estimated revenue did not flatten.

- **The contraction was geographically broad.** Nearly every D.C. neighborhood lost active listings in Q2 2024, with no single area absorbing a disproportionate share of the decline.

## Research Design

**Unit of analysis:** Individual listings, observed in quarterly cross-sectional snapshots from Inside Airbnb. Each scrape captures listings active on the platform at the time of collection.

**Study period:** The case study covers Q2 2023 through Q3 2025, spanning ten quarters and bracketing the Q2 2024 contraction. The interactive dashboard is updated as new quarterly data becomes available. The case study is intentionally frozen to preserve a coherent before-and-after window.

**Treatment event:** Q2 2024, when the listing count dropped sharply. This quarter aligns with Airbnb's rollout of identity verification, listing quality enforcement, and hosting standards updates announced in its 2024 Spring Update and Q1/Q2 2024 Shareholder Letters.

**Comparison structure:** The analysis compares market structure — size, license composition, revenue distribution, minimum-night configuration — before and after Q2 2024, using the full time series to distinguish the contraction from seasonal variation.

**Observational design:** This is a longitudinal observational study, not a controlled experiment. The analysis identifies associations and structural changes in the observable market. The design cannot establish causation.

## Data & Methodology

**Primary dataset:** Inside Airbnb quarterly scrape data for Washington, D.C. The pipeline maintains a growing quarterly dataset of Inside Airbnb snapshots, spanning the period before and after the Q2 2024 contraction.

**License classification:** Each listing's license field is grouped into three categories:
- **Licensed** — listings holding a D.C.-issued hosted or unhosted short-term rental license
- **Exempt** — listings marked exempt (e.g., hotels)
- **No License** — listings with a blank or unrecognized license field

**Revenue proxy:** Estimated annualized revenue is calculated as `nightly price × (365 − availability_365)`. This is an upper-bound proxy for potential annual booking value — it assumes every unavailable day results in a paid booking at the listed nightly rate. Results should be interpreted structurally (comparing trends and relative differences across groups) rather than as financial totals.

**"Likely commercial" classification:** A listing is flagged as likely commercial if it is an entire home or apartment, the host has two or more listings, and the listing shows more than 180 days of annual availability. This is a heuristic, not a definitive determination.

**Listing persistence:** A listing is defined as persistent if it appears in at least four quarterly snapshots (approximately one year). Absence from a snapshot does not confirm permanent removal.

**Price anomaly handling:** Extreme nightly prices in the most recent quarter are flagged for review and excluded from dashboard exports unless explicitly corrected. The underlying database retains original source prices.

**Neighborhood population data:** 2020 Census Reporter data provides population and housing unit counts for per-1,000-resident density metrics.

**Database:** A PostgreSQL database stores the full longitudinal dataset. SQL views provide reusable aggregations for quarterly market summaries, neighborhood trends, host structure, and listing persistence.

## Interpretation & Limitations

**Timing is not causation.** The Q2 2024 contraction aligns closely with Airbnb's platform-wide enforcement actions, which the company publicly reported. The analysis identifies a structural break at that quarter; it does not establish that the policy caused the contraction. Other factors — seasonal effects, regulatory enforcement, or market dynamics — may also have contributed.

**"Disappeared" means absent from the scrape.** A listing not appearing in a quarterly snapshot may have been removed by the platform, voluntarily delisted, temporarily blocked, or missed due to scraping timing. The analysis cannot distinguish among these causes.

**Revenue proxy is an upper bound.** The estimated revenue metric overstates actual booking revenue. It is useful for comparing relative revenue levels and trends across groups — not for estimating total economic activity in dollar terms.

**The 31+ night threshold is suggestive, not conclusive.** The concentration of losses in listings with 31+ night minimums is consistent with regulatory arbitrage — these listings sat above D.C.'s licensing threshold for short-term rentals. The data cannot confirm why hosts configured minimum nights at that level; other explanations (medium-term rental operators, corporate housing) are also possible.

**Inside Airbnb data is scraped, not authoritative.** It captures the publicly visible market at a point in time. Listings not shown to scrapers (e.g., due to blocked calendars) may not appear in the data, and the scrape may not capture all active listings.

## Dashboard & Case Study

**Interactive Dashboard** ([Live →](https://johbry17.github.io/Capital-Crashpad/))

- Guided data-storytelling tour (Shepherd.js)
- Multi-metric neighborhood comparison with dynamic analytical questions
- Revenue concentration analysis (Lorenz and Pareto plots)
- Density vs. scale visualizations (listings per 1,000 residents)
- Choropleth maps with neighborhood-level filtering

**Case Study** ([Read →](https://johbry17.github.io/Capital-Crashpad/case_study.html))

A structured narrative frozen at Q3 2025 for archival consistency:

- Before/after structural comparison anchored to the Q2 2024 event
- Revenue segmentation by minimum-night category (< 31 nights vs. 31+ nights)
- License composition over time
- Revenue concentration (Lorenz curve), before and after
- Neighborhood-level impact with policy context

## Repository Structure:

```text
capital-crashpad/
├── README.md
├── LICENSE.md
├── LICENSE-CODE.md
├── config.py
├── resources/
│   └── images/
│
├── archive/            # Legacy applications and exploratory work
│
├── data/
│   ├── raw_data/
│   │   └── YYYY_mon/
│   ├── cleaned_data/
│   └── 2020_census_reporter/
│
├── docs/               # Published interactive dashboard
├── notebooks/          # Case study and exploratory analysis
│
├── sql/
│   ├── schema_capital_crashpad.sql
│   └── views_capital_crashpad.sql
└── src/
    ├── extract_quarterly_files.py
    ├── build_database.py
    ├── export_dashboard.py
    ├── price_anomalies.py
    ├── anomaly_log.py
    ├── run_pipeline.py
    └── README.md
```

## Technical Implementation

The project separates source data, database construction, analytical views, and dashboard exports.

**Quarterly data preparation**

Inside Airbnb distributes quarterly snapshots as compressed `.csv.gz` files. Before building the database, extract the standard files into the appropriate quarter directory:

- `calendar.csv.gz` → `calendar.csv`
- `listings.csv.gz` → `listings_detailed.csv`
- `reviews.csv.gz` → `reviews_detailed.csv`

The extraction script is safe to run for an individual quarterly directory. It reports missing or failed files rather than silently treating an incomplete extraction as successful.

**Pipeline workflow**

The ETL is implemented as standalone Python scripts in `src/`:

1. `extract_quarterly_files.py` decompresses the quarterly source files when needed.
2. `build_database.py` loads and transforms the quarterly data, initializes the database tables and indexes, and refreshes the production tables from validated staging tables in a single transaction.
3. `views_capital_crashpad.sql` defines the reusable analytical views. The database builder loads the schema and view definitions in dependency order.
4. `export_dashboard.py` queries the database, applies the current price-anomaly rules, and exports the dashboard CSVs and neighborhood GeoJSON to `docs/static/resources/`.
5. `run_pipeline.py` orchestrates the database build and dashboard export.

The database refresh is designed to be all-or-nothing: data is loaded and validated in staging tables before the production tables are replaced. If the refresh fails, the transaction rolls back rather than leaving a partially refreshed database.

The database retains original listing prices. `price_anomalies.py` controls the current review threshold, listing-specific corrections, and exclusions applied to dashboard exports. The generated anomaly report is saved under `data/cleaned_data/`. Historical anomaly decisions can be documented separately in `anomaly_log.py`.

**Updating the dashboard**

Run commands from the `src/` directory:

```bash
# Extract a new quarterly snapshot (replace the directory with the actual quarter)
python extract_quarterly_files.py ../data/raw_data/2026_sep

# Build/refresh the database and export dashboard data
python run_pipeline.py
```

If the quarterly files have already been extracted and no new source data needs loading, the dashboard can be regenerated without rebuilding the database:

```bash
python export_dashboard.py
```

Before each update, inspect the latest quarter's flagged prices and adjust the rules in `price_anomalies.py` as appropriate. Review the resulting anomaly report before treating the dashboard exports as final.

**Case study publication**

The case study is static — its SQL queries are scoped to Q2 2023–Q3 2025 and will not update automatically. A case study update requires adjusting those time bounds, regenerating the charts, and re-exporting the notebook to HTML.

**Tools**

- **Data pipeline:** Python (Pandas, NumPy), PostgreSQL, SQLAlchemy
- **Analysis:** Python, Matplotlib, Seaborn
- **Dashboard:** JavaScript, Chart.js, Plotly (concentration curves), Leaflet (maps), HTML/CSS, Bootstrap, GitHub Pages
- **Publication:** Jupyter Notebook, nbconvert

**Legacy archive:** Flask and Django full-stack implementations, earlier exploratory notebooks, and a Tableau version are preserved in `/archive`.

## Gallery

Below are key visualizations from the dashboard and case study:

**Case Study:**
![Line chart showing drop and rebound in Airbnb listings after verification expansion](./resources/images/case_study_listing_drop.png)  
_Sharp decline and partial rebound in Airbnb listings following Airbnb's expanded verification and quality removals._  

![Line chart showing increase in licensed Airbnb listings](./resources/images/case_study_license_change.png)  
_Increase in the share of licensed Airbnb listings following the Q2 2024 contraction._  

![Line chart showing revenue drop in extended-stay Airbnb listings](./resources/images/case_study_revenue_drop.png)  
_Projected revenue per listing declined most sharply among extended-stay listings after the Q2 2024 contraction._  

![Bar chart showing decline in unlicensed extended-stay Airbnb listings](./resources/images/case_study_license_minimum_nights.png)  
_Unlicensed listings requiring 31+ night stays declined disproportionately during the Q2 2024 contraction._  

![Lorenz curve of Airbnb host revenue concentration before and after verification, showing no change](./resources/images/case_study_lorenz.png)  
_Revenue concentration remained highly skewed toward the largest hosts before and after the Q2 2024 contraction._  

![Bubble chart showing neighborhoods with higher licensing and availability](./resources/images/case_study_bubble_neighborhoods.png)  
_The Q2 2024 contraction was broad, with nearly every D.C. neighborhood losing active listings._  

**Dashboard:**
![Violin plot of nightly prices and availability for the upcoming year, with median annotated](./resources/images/price_violin_plot.png)  
_Distribution of nightly prices and availability for Airbnb listings, highlighting the median value._  

![Bar plot of minimum nights required for Airbnb listings, colored by license status](./resources/images/minimum_nights_plot.png)  
_Minimum nights required for Airbnb listings, segmented by license status._  

**Interactive Map:**
![Choropleth map of license compliance percentage per neighborhood](./resources/images/map_license.png)  
_Percentage of licensed Airbnb listings in each neighborhood._  

![Choropleth map of Airbnb median price per neighborhood, relative to the citywide median](./resources/images/map_median_price.png)  
_Median Airbnb price per neighborhood, relative to the citywide median._  

![Choropleth map showing total Airbnb listings by neighborhood in Washington, D.C., relative to the average](./resources/images/map_total_listings.png)  
_Total Airbnb listings by neighborhood, compared to the citywide average._  

![Map showing license status of Airbnb listings in a neighborhood](./resources/images/map_neighborhood_license.png)  
_License status of Airbnb listings within a selected neighborhood._  

![Map showing Airbnb property types in neighborhood](./resources/images/map_neighborhood_property.png)  
_Distribution of Airbnb property types in a highlighted neighborhood._  

## References

Dataset provided by [Inside AirBnB](http://insideairbnb.com/about/).

Neighborhood population and housing unit data from [Census Reporter](https://censusreporter.org/).

Airbnb platform policy context:
- [Airbnb 2024 Spring Update](https://news.airbnb.com/airbnb-2024-spring-update/)
- [Airbnb Q1 2024 Shareholder Letter](https://s26.q4cdn.com/656283129/files/doc_financials/2024/q1/Airbnb_Q1-2024-Shareholder-Letter_Final-1.pdf)
- [Airbnb Q2 2024 Shareholder Letter](https://s26.q4cdn.com/656283129/files/doc_financials/2024/q2/Airbnb_Q2-2024-Shareholder-Letter_Final.pdf)

## License

Original written content, documentation, and visualizations are licensed under [CC BY 4.0](LICENSE.md). Source code is licensed separately under the [MIT License](LICENSE-CODE).

Third-party data and materials are subject to their respective licenses and terms of use.

## Acknowledgements

- Thanks to Imen Najar for early insights and support.
- Thanks to Geronimo Perez for feedback and assistance during development.

## Author

Bryan Johns, February 2026  
[bryan.johns@informedwanderer.com](mailto:bryan.johns@informedwanderer.com) | [LinkedIn](https://www.linkedin.com/in/b-johns/) | [GitHub](https://github.com/johbry17) | [Portfolio](https://informedwanderer.com)  
— Fluent in Data. Fluent in Human.

