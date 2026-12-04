-- Capital Crashpad schema
-- Safe to execute repeatedly. No DROP statements: existing data is preserved.
-- Structural changes to existing tables should be handled as explicit migrations.

CREATE TABLE IF NOT EXISTS public.listings_long (
    listing_id BIGINT NOT NULL,
    host_id BIGINT,
    quarter TEXT NOT NULL,
    quarter_index INTEGER NOT NULL,
    neighborhood TEXT,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    price NUMERIC(12, 2),
    room_type TEXT,
    minimum_nights INTEGER,
    availability_365 INTEGER,
    calculated_host_listings_count INTEGER,
    license TEXT,
    is_entire_home BOOLEAN,
    is_multi_listing_host BOOLEAN,
    is_high_availability BOOLEAN,
    likely_commercial BOOLEAN,
    review_scores_rating DOUBLE PRECISION,
    host_name TEXT,
    is_verified_host BOOLEAN,
    is_high_concentration_host BOOLEAN,
    listing_url TEXT,
    hover_description TEXT,
    PRIMARY KEY (listing_id, quarter)
);

CREATE TABLE IF NOT EXISTS public.calendar_summary (
    listing_id BIGINT NOT NULL,
    quarter TEXT NOT NULL,
    quarter_index INTEGER NOT NULL,
    mean_available_days DOUBLE PRECISION,
    pct_days_available DOUBLE PRECISION,
    max_consecutive_available_days INTEGER,
    PRIMARY KEY (listing_id, quarter)
);

CREATE TABLE IF NOT EXISTS public.reviews_summary (
    listing_id BIGINT NOT NULL,
    quarter TEXT NOT NULL,
    quarter_index INTEGER NOT NULL,
    reviews_count INTEGER,
    reviews_count_ltm INTEGER,
    reviews_count_l30d INTEGER,
    reviews_per_month DOUBLE PRECISION,
    first_review DATE,
    last_review DATE,
    PRIMARY KEY (listing_id, quarter)
);

CREATE TABLE IF NOT EXISTS public.neighborhood_population (
    neighborhood TEXT PRIMARY KEY,
    total_population BIGINT,
    total_housing_units BIGINT
);

-- Analytical views are defined separately in views_capital_crashpad.sql.
-- Run that file after this schema has created the base tables.
-- Keeping views separate makes their definitions independently maintainable
-- and allows them to be safely updated without rebuilding the tables.

CREATE INDEX IF NOT EXISTS idx_listings_quarter
    ON public.listings_long (quarter, quarter_index);
CREATE INDEX IF NOT EXISTS idx_listings_neighborhood
    ON public.listings_long (neighborhood);
CREATE INDEX IF NOT EXISTS idx_listings_id
    ON public.listings_long (listing_id);
CREATE INDEX IF NOT EXISTS idx_listings_host
    ON public.listings_long (host_id);
CREATE INDEX IF NOT EXISTS idx_listings_commercial
    ON public.listings_long (likely_commercial);
