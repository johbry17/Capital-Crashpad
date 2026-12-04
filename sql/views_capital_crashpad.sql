-- Capital Crashpad analytical views
-- Purpose: Define reusable queries for longitudinal market, neighborhood,
--          host structure, listing persistence, and dashboard analysis.
--
-- Dependencies: listings_long, reviews_summary, neighborhood_population.
-- Execution: Run after schema_capital_crashpad.sql has created the base tables.
-- Safe to execute repeatedly. CREATE OR REPLACE VIEW updates existing definitions
-- without dropping the underlying tables or their data.

CREATE OR REPLACE VIEW listing_persistence AS
SELECT
    listing_id,
    MIN(quarter_index) AS first_seen_q,
    MAX(quarter_index) AS last_seen_q,
    COUNT(*) AS quarters_present,
    (COUNT(*) >= 4) AS is_persistent
FROM listings_long
GROUP BY listing_id;

CREATE OR REPLACE VIEW quarterly_market_summary AS
SELECT
    quarter,
    quarter_index,
    COUNT(*) AS listings_count,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY price) AS median_price,
    AVG(price) AS mean_price,
    AVG(CASE WHEN license = 'Licensed' THEN 1 ELSE 0 END) AS license_rate,
    AVG(likely_commercial::int) AS commercial_share
FROM listings_long
GROUP BY quarter, quarter_index
ORDER BY quarter_index;

CREATE OR REPLACE VIEW neighborhood_trends AS
SELECT
    neighborhood,
    quarter,
    quarter_index,
    COUNT(*) AS listings_count,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY price) AS median_price,
    AVG(likely_commercial::int) AS commercial_share,
    AVG(CASE WHEN license = 'Licensed' THEN 1 ELSE 0 END) AS license_rate
FROM listings_long
GROUP BY neighborhood, quarter, quarter_index;

CREATE OR REPLACE VIEW host_structure_trends AS
SELECT
    quarter,
    quarter_index,
    CASE
        WHEN is_multi_listing_host THEN 'Multi-listing'
        ELSE 'Single-listing'
    END AS host_type,
    COUNT(*) AS listings_count,
    AVG(price) AS avg_price,
    AVG(availability_365) AS avg_availability
FROM listings_long
GROUP BY quarter, quarter_index, host_type;

CREATE OR REPLACE VIEW neighborhood_map_stats AS
SELECT
    nl.neighborhood,
    nl.quarter,
    nl.quarter_index,
    COUNT(*) AS listings_count,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY nl.price) AS median_price,
    AVG(CASE WHEN nl.license = 'Licensed' THEN 1 ELSE 0 END) AS license_rate,
    AVG(rs.reviews_count_ltm / 12.0) AS avg_reviews_per_month_recent,
    AVG(nl.is_multi_listing_host::int) AS pct_multi_listing_hosts,
    np.total_population,
    CASE
        WHEN np.total_population > 0 THEN COUNT(*)::float / np.total_population * 1000
        ELSE NULL
    END AS listings_per_1000
FROM listings_long nl
LEFT JOIN reviews_summary rs
    ON nl.listing_id = rs.listing_id AND nl.quarter = rs.quarter
LEFT JOIN neighborhood_population np
    ON nl.neighborhood = np.neighborhood
GROUP BY nl.neighborhood, nl.quarter, nl.quarter_index, np.total_population;
