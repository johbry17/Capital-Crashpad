"""Export dashboard CSVs and neighborhood GeoJSON from PostgreSQL."""
from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
import config  # noqa: E402
from price_anomalies import review_price_anomalies  # noqa: E402

DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "docs" / "static" / "resources"
GEOJSON_SOURCE = DATA_DIR / "cleaned_data" / "neighbourhoods_cleaned.geojson"


def make_engine():
    url = URL.create(
        "postgresql+psycopg2",
        username="postgres",
        password=config.password,
        host="localhost",
        port=5432,
        database=config.database,
    )
    return create_engine(url, future=True)


def top_host_share(frame):
    counts = frame["host_id"].value_counts()
    if counts.empty or len(frame) == 0:
        return np.nan
    n_top = max(1, int(np.ceil(len(counts) * 0.10)))
    return counts.iloc[:n_top].sum() / len(frame)


def build_neighborhood_stats(listings, population, reviews):
    listings = listings.merge(
        reviews[["listing_id", "quarter", "reviews_per_month"]],
        on=["listing_id", "quarter"],
        how="left",
    )

    citywide = {
        "neighborhood": "Washington, D.C.",
        "total_population": population["total_population"].sum(),
        "total_housing_units": population["total_housing_units"].sum(),
        "license_compliance": (listings["license"] == "Licensed").mean(),
        "median_price": listings["price"].median(),
        "reviews_per_month": listings["reviews_per_month"].mean(),
        "total_listings": len(listings),
        "multi_listing_pct": listings["is_multi_listing_host"].mean(),
        "single_listing_pct": 1 - listings["is_multi_listing_host"].mean(),
        "two_to_four_listing_pct": (
            listings["calculated_host_listings_count"].between(2, 4).mean()
        ),
        "five_plus_listing_pct": listings["calculated_host_listings_count"].ge(5).mean(),
        "listings_per_1000": (
            len(listings) / population["total_population"].sum() * 1000
        ),
        "share_city_pct": 1.0,
        "entire_home_pct": listings["is_entire_home"].mean(),
        "min_31plus_pct": listings["minimum_nights"].ge(31).mean(),
        "median_availability": listings["availability_365"].median(),
        "est_occupancy_pct": 1 - (listings["availability_365"] / 365).mean(),
        "top10_host_share_pct": top_host_share(listings),
    }

    agg = (
        listings.groupby("neighborhood")
        .agg(
            license_compliance=("license", lambda x: (x == "Licensed").mean()),
            median_price=("price", "median"),
            reviews_per_month=("reviews_per_month", "mean"),
            total_listings=("listing_id", "count"),
            multi_listing_pct=("is_multi_listing_host", "mean"),
            single_listing_pct=("is_multi_listing_host", lambda x: 1 - x.mean()),
            two_to_four_listing_pct=(
                "calculated_host_listings_count", lambda x: x.between(2, 4).mean()
            ),
            five_plus_listing_pct=(
                "calculated_host_listings_count", lambda x: x.ge(5).mean()
            ),
            entire_home_pct=("is_entire_home", "mean"),
            min_31plus_pct=("minimum_nights", lambda x: x.ge(31).mean()),
            median_availability=("availability_365", "median"),
            est_occupancy_pct=("availability_365", lambda x: 1 - (x / 365).mean()),
        )
        .reset_index()
    )
    agg = agg.merge(population, on="neighborhood", how="left")
    agg["listings_per_1000"] = (
        agg["total_listings"] / agg["total_population"] * 1000
    )
    agg["share_city_pct"] = agg["total_listings"] / agg["total_listings"].sum()
    host_shares = {
        neighborhood: top_host_share(group)
        for neighborhood, group in listings.groupby("neighborhood")
    }
    agg["top10_host_share_pct"] = agg["neighborhood"].map(host_shares)

    rank_columns = [
        "license_compliance", "median_price", "reviews_per_month",
        "total_listings", "multi_listing_pct", "listings_per_1000",
    ]
    for column in rank_columns:
        agg[f"{column}_rank"] = agg[column].rank(method="min", ascending=False)

    for column in [
        "license_compliance", "median_price", "reviews_per_month",
        "multi_listing_pct", "listings_per_1000",
    ]:
        agg[f"{column}_vs_dc_pct"] = (
            (agg[column] - citywide[column]) / citywide[column] * 100
        )

    avg_neighborhood_listings = agg["total_listings"].mean()
    agg["total_listings_vs_dc_pct"] = (
        (agg["total_listings"] - avg_neighborhood_listings)
        / avg_neighborhood_listings * 100
    )

    citywide_row = dict(citywide)
    for column in rank_columns:
        citywide_row[f"{column}_rank"] = np.nan
        citywide_row[f"{column}_vs_dc_pct"] = np.nan

    final_columns = [
        "neighborhood", "total_population", "total_housing_units",
        "license_compliance", "license_compliance_rank", "license_compliance_vs_dc_pct",
        "median_price", "median_price_rank", "median_price_vs_dc_pct",
        "reviews_per_month", "reviews_per_month_rank", "reviews_per_month_vs_dc_pct",
        "total_listings", "total_listings_rank", "total_listings_vs_dc_pct",
        "multi_listing_pct", "multi_listing_pct_rank", "multi_listing_pct_vs_dc_pct",
        "single_listing_pct", "two_to_four_listing_pct", "five_plus_listing_pct",
        "listings_per_1000", "listings_per_1000_rank", "listings_per_1000_vs_dc_pct",
        "share_city_pct", "entire_home_pct", "min_31plus_pct",
        "est_occupancy_pct", "median_availability", "top10_host_share_pct",
    ]
    result = pd.concat(
        [agg[final_columns], pd.DataFrame([citywide_row])],
        ignore_index=True,
    )
    return result[final_columns]


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    engine = make_engine()
    try:
        listings_all = pd.read_sql("SELECT * FROM listings_long", engine)
        population = pd.read_sql("SELECT * FROM neighborhood_population", engine)
        reviews = pd.read_sql(
            "SELECT listing_id, quarter, reviews_per_month FROM reviews_summary",
            engine,
        )
        latest_index = listings_all["quarter_index"].max()
        latest = listings_all.loc[
            listings_all["quarter_index"].eq(latest_index)
        ].copy()

        # Apply quarter-specific corrections/exclusions only to the dashboard
        # view. The database remains untouched and preserves original prices.
        dashboard_latest, anomaly_report = review_price_anomalies(latest)
        print(f"Anomaly report contains {len(anomaly_report):,} flagged listings.")

        latest_reviews = reviews.loc[reviews["quarter"].eq(dashboard_latest["quarter"].iloc[0])] if not dashboard_latest.empty else reviews.iloc[0:0]

        stats = build_neighborhood_stats(
            dashboard_latest, population, latest_reviews
        )
        stats.to_csv(OUTPUT_DIR / "neighborhood_map_stats.csv", index=False)

        mapping = dashboard_latest[
            [
                "listing_id", "quarter", "latitude", "longitude", "neighborhood", "room_type",
                "price", "review_scores_rating", "license", "minimum_nights",
                "availability_365", "host_id", "host_name",
                "calculated_host_listings_count", "is_verified_host",
                "is_high_concentration_host", "listing_url", "hover_description",
            ]
        ].copy()
        mapping["availability_pct"] = (
            100.0 * mapping["availability_365"] / 365
        ).round(1)
        mapping = mapping.rename(
            columns={"calculated_host_listings_count": "host_listings_count"}
        )
        # Keep the original notebook's dashboard field order.
        mapping = mapping[
            [
                "listing_id", "quarter", "latitude", "longitude", "neighborhood", "room_type",
                "price", "review_scores_rating", "license", "minimum_nights",
                "availability_365", "availability_pct", "host_id", "host_name",
                "host_listings_count", "is_verified_host",
                "is_high_concentration_host", "listing_url", "hover_description",
            ]
        ]
        mapping = mapping.merge(
            latest_reviews[["listing_id", "quarter", "reviews_per_month"]],
            on=["listing_id", "quarter"], how="left"
        )
        mapping = mapping.drop(columns=["quarter"], errors="ignore")
        # Preserve the original dashboard export field order.
        mapping = mapping[
            [
                "listing_id", "latitude", "longitude", "neighborhood", "room_type",
                "price", "review_scores_rating", "license", "minimum_nights",
                "availability_365", "availability_pct", "reviews_per_month",
                "host_id", "host_name", "host_listings_count", "is_verified_host",
                "is_high_concentration_host", "listing_url", "hover_description",
            ]
        ]
        mapping.to_csv(OUTPUT_DIR / "listings_for_mapping.csv", index=False)

        # last_scraped is source metadata rather than a database column. The
        # builder writes the most recent scrape date to a small sidecar file.
        metadata_file = DATA_DIR / "cleaned_data" / "dashboard_metadata_source.csv"
        if metadata_file.exists():
            metadata = pd.read_csv(metadata_file)
            metadata.to_csv(OUTPUT_DIR / "dashboard_metadata.csv", index=False)

        if not GEOJSON_SOURCE.exists():
            raise FileNotFoundError(
                f"Expected neighborhood geometry at {GEOJSON_SOURCE}"
            )
        neighborhoods = gpd.read_file(GEOJSON_SOURCE)
        neighborhoods.to_file(
            OUTPUT_DIR / "neighborhoods_for_mapping.geojson", driver="GeoJSON"
        )

        print("\nDashboard exports written:")
        for path in sorted(OUTPUT_DIR.glob("*")):
            if path.is_file():
                print(f"  {path.name}")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
