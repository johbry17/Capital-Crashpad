
"""Historical notes on data-quality issues.

Documentation only. Does not modify source data or affect pipeline execution.
"""

DATA_QUALITY_LOG = [
    {
        "id": "DQ-001",
        "detected": "2026-12-04",
        "source": "Inside Airbnb",
        "dataset": "listings_detailed.csv",
        "quarters": ["2025_Q4", "2026_Q1"],
        "field": "price",
        "issue": "100% missing prices in both quarterly files.",
        "impact": "Quarterly median and mean prices unavailable.",
        "notes": (
            "Possibly related to source collection or publication issues. "
            "Cause unknown. Missing values are present in the original CSVs."
        ),
    },
]


ANOMALY_LOG = [
    # Example structure (not a real recorded event):
    # {
    #     "quarter": "2026_Q3",
    #     "listing_id": 123456789,
    #     "original_price": 7000.0,
    #     "decision": "correct",  # "correct" or "exclude"
    #     "corrected_price": 70.0,
    #     "reason": "Verified price appears to be off by a factor of 100.",
    # },
]
