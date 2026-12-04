"""Build the longitudinal Capital Crashpad PostgreSQL database.

All source observations are loaded without dashboard price exclusions or
corrections. Data is staged and validated before all four production tables
are replaced together in one transaction.
"""
from __future__ import annotations

import re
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

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw_data"
CENSUS_FILE = DATA_DIR / "2020_census_reporter" / "2020_census_reporter_block_assignments.csv"
SCHEMA_FILE = PROJECT_ROOT / "sql" / "schema_capital_crashpad.sql"
VIEWS_FILE = PROJECT_ROOT / "sql" / "views_capital_crashpad.sql"

NEIGHBORHOODS = {
    "Historic Anacostia": "SE Historic Anacostia",
    "Edgewood, Bloomingdale, Truxton Circle, Eckington": "NE/NW Edgewood, Bloomingdale, Truxton Circle, Eckington",
    "Capitol Hill, Lincoln Park": "SE Capitol Hill, Lincoln Park",
    "Eastland Gardens, Kenilworth": "NE Eastland Gardens, Kenilworth",
    "Kalorama Heights, Adams Morgan, Lanier Heights": "NW-mid Kalorama Heights, Adams Morgan, Lanier Heights",
    "Brightwood Park, Crestwood, Petworth": "NW-mid Brightwood Park, Crestwood, Petworth",
    "Spring Valley, Palisades, Wesley Heights, Foxhall Crescent, Foxhall Village, Georgetown Reservoir": "NW-far Spring Valley, Palisades, Wesley Heights, Foxhall Crescent, Foxhall Village, Georgetown Reservoir",
    "Cathedral Heights, McLean Gardens, Glover Park": "NW-far Cathedral Heights, McLean Gardens, Glover Park",
    "Lamont Riggs, Queens Chapel, Fort Totten, Pleasant Hill": "NE/NW Lamont Riggs, Queens Chapel, Fort Totten, Pleasant Hill",
    "Shaw, Logan Circle": "NW-mid Shaw, Logan Circle",
    "Howard University, Le Droit Park, Cardozo/Shaw": "NW-mid Howard University, Le Droit Park, Cardozo/Shaw",
    "Takoma, Brightwood, Manor Park": "NW-mid Takoma, Brightwood, Manor Park",
    "Colonial Village, Shepherd Park, North Portal Estates": "NW-mid Colonial Village, Shepherd Park, North Portal Estates",
    "Dupont Circle, Connecticut Avenue/K Street": "NW-mid Dupont Circle, Connecticut Avenue/K Street",
    "Capitol View, Marshall Heights, Benning Heights": "SE Capitol View, Marshall Heights, Benning Heights",
    "Downtown, Chinatown, Penn Quarters, Mount Vernon Square, North Capitol Street": "NW-mid Downtown, Chinatown, Penn Quarters, Mount Vernon Square, North Capitol Street",
    "Union Station, Stanton Park, Kingman Park": "NE Union Station, Stanton Park, Kingman Park",
    "Georgetown, Burleith/Hillandale": "NW-far Georgetown, Burleith/Hillandale",
    "Columbia Heights, Mt. Pleasant, Pleasant Plains, Park View": "NW-mid Columbia Heights, Mt. Pleasant, Pleasant Plains, Park View",
    "Douglas, Shipley Terrace": "SE Douglas, Shipley Terrace",
    "Cleveland Park, Woodley Park, Massachusetts Avenue Heights, Woodland-Normanstone Terrace": "NW-far Cleveland Park, Woodley Park, Massachusetts Avenue Heights, Woodland-Normanstone Terrace",
    "River Terrace, Benning, Greenway, Dupont Park": "NE/SE River Terrace, Benning, Greenway, Dupont Park",
    "Friendship Heights, American University Park, Tenleytown": "NW-far Friendship Heights, American University Park, Tenleytown",
    "West End, Foggy Bottom, GWU": "NW-mid West End, Foggy Bottom, GWU",
    "Southwest Employment Area, Southwest/Waterfront, Fort McNair, Buzzard Point": "SW Southwest Employment Area, Southwest/Waterfront, Fort McNair, Buzzard Point",
    "Hawthorne, Barnaby Woods, Chevy Chase": "NW-far Hawthorne, Barnaby Woods, Chevy Chase",
    "North Michigan Park, Michigan Park, University Heights": "NE North Michigan Park, Michigan Park, University Heights",
    "North Cleveland Park, Forest Hills, Van Ness": "NW-far North Cleveland Park, Forest Hills, Van Ness",
    "Brookland, Brentwood, Langdon": "NE Brookland, Brentwood, Langdon",
    "Twining, Fairlawn, Randle Highlands, Penn Branch, Fort Davis Park, Fort Dupont": "SE Twining, Fairlawn, Randle Highlands, Penn Branch, Fort Davis Park, Fort Dupont",
    "Mayfair, Hillbrook, Mahaning Heights": "NE Mayfair, Hillbrook, Mahaning Heights",
    "Ivy City, Arboretum, Trinidad, Carver Langston": "NE Ivy City, Arboretum, Trinidad, Carver Langston",
    "Fairfax Village, Naylor Gardens, Hillcrest, Summit Park": "SE Fairfax Village, Naylor Gardens, Hillcrest, Summit Park",
    "Near Southeast, Navy Yard": "SE Near Southeast, Navy Yard",
    "Congress Heights, Bellevue, Washington Highlands": "SE Congress Heights, Bellevue, Washington Highlands",
    "Sheridan, Barry Farm, Buena Vista": "SE Sheridan, Barry Farm, Buena Vista",
    "Woodridge, Fort Lincoln, Gateway": "NE Woodridge, Fort Lincoln, Gateway",
    "Woodland/Fort Stanton, Garfield Heights, Knox Hill": "SE Woodland/Fort Stanton, Garfield Heights, Knox Hill",
    "Deanwood, Burrville, Grant Park, Lincoln Heights, Fairmont Heights": "NE Deanwood, Burrville, Grant Park, Lincoln Heights, Fairmont Heights",
}

TABLES = ("listings_long", "calendar_summary", "reviews_summary", "neighborhood_population")
QUARTER_RE = re.compile(r"^(20\d{2})_(mar|jun|sep|dec)$", re.I)
MONTH_TO_Q = {"mar": 1, "jun": 2, "sep": 3, "dec": 4}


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


def quarter_folders():
    found = []
    for path in RAW_DIR.iterdir():
        match = QUARTER_RE.match(path.name)
        if path.is_dir() and match:
            year, month = match.groups()
            found.append((path, int(year), MONTH_TO_Q[month.lower()]))
    return sorted(found, key=lambda x: (x[1], x[2]))


def load_quarterly_csv(filename: str) -> pd.DataFrame:
    quarters = quarter_folders()
    frames = []
    for index, (folder, year, quarter_num) in enumerate(quarters):
        path = folder / filename
        if not path.exists():
            print(f"Missing: {path.relative_to(PROJECT_ROOT)}")
            continue
        frame = pd.read_csv(path)
        if frame.empty:
            print(f"Empty file: {folder.name}/{filename}")
            continue
        frame["quarter"] = f"{year}_Q{quarter_num}"
        frame["quarter_index"] = index
        frames.append(frame)
        print(f"Loaded {folder.name}/{filename}: {len(frame):,} rows")
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def clean_license(series):
    def categorize(value):
        if pd.isna(value) or not str(value).strip():
            return "No License"
        value = str(value).split(":")[0].strip().lower()
        if value in {"hosted license", "unhosted license"}:
            return "Licensed"
        if value == "exempt":
            return "Exempt"
        return "No License"
    return series.apply(categorize)


def build_listings():
    raw = load_quarterly_csv("listings_detailed.csv")
    if raw.empty:
        raise RuntimeError("No listings_detailed.csv files were found.")
    raw["price"] = (
        raw["price"].astype("string").str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False).astype(float)
    )
    raw["neighbourhood_cleansed"] = raw["neighbourhood_cleansed"].replace(NEIGHBORHOODS)
    raw["license"] = clean_license(raw["license"])
    raw["is_entire_home"] = raw["room_type"].eq("Entire home/apt")
    raw["is_multi_listing_host"] = raw["calculated_host_listings_count"].ge(2)
    raw["is_high_availability"] = raw["availability_365"].gt(180)
    raw["likely_commercial"] = (
        raw["is_entire_home"] & raw["is_high_availability"] & raw["is_multi_listing_host"]
    )
    raw["host_name"] = raw["host_name"].fillna("Unknown Host")
    raw["is_verified_host"] = raw["host_identity_verified"].eq("t")
    raw["is_high_concentration_host"] = raw["calculated_host_listings_count"].gt(5)
    raw["hover_description"] = raw["name"].fillna("No description provided")

    columns = [
        "id", "host_id", "quarter", "quarter_index", "neighbourhood_cleansed",
        "latitude", "longitude", "price", "room_type", "minimum_nights",
        "availability_365", "calculated_host_listings_count", "license",
        "is_entire_home", "is_multi_listing_host", "is_high_availability",
        "likely_commercial", "review_scores_rating", "host_name",
        "is_verified_host", "is_high_concentration_host", "listing_url",
        "hover_description",
    ]
    result = raw[columns].rename(
        columns={"id": "listing_id", "neighbourhood_cleansed": "neighborhood"}
    )
    reviews = raw[
        [
            "id", "quarter", "quarter_index", "number_of_reviews",
            "number_of_reviews_ltm", "number_of_reviews_l30d",
            "reviews_per_month", "first_review", "last_review",
        ]
    ].rename(
        columns={
            "id": "listing_id",
            "number_of_reviews": "reviews_count",
            "number_of_reviews_ltm": "reviews_count_ltm",
            "number_of_reviews_l30d": "reviews_count_l30d",
        }
    )
    scrape_date = pd.to_datetime(raw["last_scraped"], errors="coerce").max()
    return result, reviews, scrape_date


def max_consecutive_available(values):
    best = run = 0
    for value in values:
        if value == 1:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


def build_calendar():
    raw = load_quarterly_csv("calendar.csv")
    if raw.empty:
        return pd.DataFrame(
            columns=[
                "listing_id", "quarter", "quarter_index", "mean_available_days",
                "pct_days_available", "max_consecutive_available_days",
            ]
        )
    raw["available"] = (
        raw["available"].map({"t": 1, "f": 0}).fillna(raw["available"]).astype(int)
    )
    raw = raw.sort_values(["listing_id", "quarter", "date"])
    return (
        raw.groupby(["listing_id", "quarter", "quarter_index"])
        .agg(
            mean_available_days=("available", "mean"),
            pct_days_available=("available", lambda x: x.mean() * 100),
            max_consecutive_available_days=(
                "available", lambda x: max_consecutive_available(x.to_numpy())
            ),
        )
        .reset_index()
    )


def build_population():
    census = pd.read_csv(CENSUS_FILE)
    census["name"] = census["name"].replace(NEIGHBORHOODS)
    census = census.rename(columns={"name": "neighborhood"})
    return (
        census.groupby("neighborhood")
        .agg(
            total_population=("pop100", "sum"),
            total_housing_units=("hu100", "sum"),
        )
        .reset_index()
    )


def run_schema(conn, sql_file):
    sql = sql_file.read_text(encoding="utf-8")
    for statement in sql.split(";"):
        if statement.strip():
            conn.exec_driver_sql(statement)


def validate_frame(name, frame):
    if frame.empty and name != "calendar_summary":
        raise ValueError(f"{name} is empty; refusing to replace production data.")
    if name in {"listings_long", "calendar_summary", "reviews_summary"}:
        if frame.duplicated(["listing_id", "quarter"]).any():
            raise ValueError(f"{name} contains duplicate (listing_id, quarter) keys.")
    if name == "neighborhood_population":
        if frame["neighborhood"].duplicated().any():
            raise ValueError("neighborhood_population contains duplicate neighborhoods.")
    if name == "listings_long":
        if frame["listing_id"].isna().any() or frame["quarter"].isna().any():
            raise ValueError("listings_long contains null primary-key values.")
        if frame["price"].lt(0).any():
            raise ValueError("listings_long contains negative prices.")
    print(f"Validated {name}: {len(frame):,} rows")


def refresh_database(frames):
    engine = make_engine()
    with engine.begin() as conn:
        run_schema(conn, SCHEMA_FILE)
        run_schema(conn, VIEWS_FILE)

        # Stage every table in the same connection/transaction.
        stage_names = {}
        for table, frame in frames.items():
            validate_frame(table, frame)
            stage = f"stage_{table}"
            conn.exec_driver_sql(
                f'CREATE TEMP TABLE "{stage}" (LIKE public."{table}" INCLUDING DEFAULTS) ON COMMIT DROP'
            )
            frame.to_sql(stage, conn, if_exists="append", index=False)
            stage_names[table] = stage

        before = {
            table: conn.execute(text(f'SELECT COUNT(*) FROM public."{table}"')).scalar_one()
            for table in TABLES
        }

        conn.exec_driver_sql(
            "TRUNCATE TABLE " + ", ".join(f'public."{table}"' for table in TABLES)
        )
        for table, stage in stage_names.items():
            columns = list(frames[table].columns)
            col_sql = ", ".join(f'"{column}"' for column in columns)
            conn.exec_driver_sql(
                f'INSERT INTO public."{table}" ({col_sql}) SELECT {col_sql} FROM "{stage}"'
            )

        after = {
            table: conn.execute(text(f'SELECT COUNT(*) FROM public."{table}"')).scalar_one()
            for table in TABLES
        }
        print("\nDatabase refresh committed as one transaction.")
        for table in TABLES:
            print(f"{table}: {before[table]:,} -> {after[table]:,}")
    engine.dispose()


def main():
    listings, reviews, scrape_date = build_listings()
    calendar = build_calendar()
    population = build_population()

    frames = {
        "listings_long": listings,
        "calendar_summary": calendar,
        "reviews_summary": reviews,
        "neighborhood_population": population,
    }
    print("\nSource data assembled:")
    for name, frame in frames.items():
        print(f"  {name}: {len(frame):,} rows")
    print(f"Latest scrape date: {scrape_date}")
    refresh_database(frames)

    # Keep the scrape-date metadata used by the dashboard, without writing
    # duplicate cleaned table exports.
    metadata_path = DATA_DIR / "cleaned_data" / "dashboard_metadata_source.csv"
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"last_scraped": [scrape_date]}).to_csv(metadata_path, index=False)


if __name__ == "__main__":
    main()
