"""Quarter-specific price anomaly review and dashboard filtering.

Edit this file when reviewing a new quarterly scrape. The database retains
original prices; corrections and exclusions are applied only to dashboard
exports. The historical anomaly log is maintained separately in anomaly_log.py.
"""
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = PROJECT_ROOT / "data" / "cleaned_data" / "price_anomaly_report.csv"

# Preserve the notebook's current rule: flag prices >= $6,500 in the latest
# quarter only. Change this threshold after reviewing the generated report.
PRICE_CUTOFF = 6500

# Optional, explicit corrections. Keys are (quarter, listing_id); values are
# replacement prices. Leave empty until a correction has been verified.
PRICE_CORRECTIONS = {
    # ("2026_Q3", 123456789): 70.0,
}


def review_price_anomalies(
    listings: pd.DataFrame,
    report_path: Path = REPORT_PATH,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return dashboard-ready listings and a report of every flagged record."""
    if listings.empty:
        report = pd.DataFrame(
            columns=[
                "quarter", "id", "price", "name", "host_name",
                "neighbourhood", "url", "reason", "action", "corrected_price",
            ]
        )
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report.to_csv(report_path, index=False)
        return listings.copy(), report

    df = listings.copy()
    latest_index = df["quarter_index"].max()
    latest_mask = df["quarter_index"].eq(latest_index)

    # Rules are deliberately limited to the latest quarter, matching the
    # notebook's existing treatment.
    flagged_mask = latest_mask & pd.to_numeric(df["price"], errors="coerce").ge(PRICE_CUTOFF)
    flagged = df.loc[flagged_mask].copy()

    report_rows = []
    corrected_prices = {}

    for idx, row in flagged.iterrows():
        key = (str(row["quarter"]), int(row["listing_id"]))
        correction = PRICE_CORRECTIONS.get(key)
        original_price = row["price"]

        if correction is not None:
            corrected_prices[idx] = float(correction)
            action = "correct"
            reason = "Explicit quarter/listing correction in price_anomalies.py"
            corrected_price = float(correction)
        else:
            action = "exclude"
            reason = f"Latest-quarter price at or above configured cutoff (${PRICE_CUTOFF:,.0f})"
            corrected_price = None

        report_rows.append(
            {
                "quarter": row["quarter"],
                "id": row["listing_id"],
                "price": original_price,
                "name": row.get("hover_description"),
                "host_name": row.get("host_name"),
                "neighbourhood": row.get("neighborhood"),
                "url": row.get("listing_url"),
                "reason": reason,
                "action": action,
                "corrected_price": corrected_price,
            }
        )

    report = pd.DataFrame(report_rows)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(report_path, index=False)

    # Apply verified corrections first. Corrected records remain unless the
    # corrected value still meets/exceeds the cutoff.
    if corrected_prices:
        for idx, value in corrected_prices.items():
            df.loc[idx, "price"] = value

    corrected_exclusions = set()
    for idx, value in corrected_prices.items():
        if value >= PRICE_CUTOFF:
            corrected_exclusions.add(idx)

    exclude_indices = [
        idx for idx in flagged.index
        if idx not in corrected_prices or idx in corrected_exclusions
    ]
    dashboard_df = df.drop(index=exclude_indices).copy()

    print(f"Latest-quarter listings flagged: {len(flagged):,}")
    print(f"Corrected: {len(corrected_prices):,}")
    print(f"Excluded from dashboard: {len(exclude_indices):,}")
    print(f"Anomaly report: {report_path}")

    return dashboard_df, report


if __name__ == "__main__":
    print(
        "This module is called by export_dashboard.py. "
        "Edit PRICE_CUTOFF / PRICE_CORRECTIONS, then rerun the export."
    )
