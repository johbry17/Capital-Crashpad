"""Human-maintained historical notes about price-anomaly decisions.

This file documents decisions; it does not apply filtering rules or generate
the current anomaly report. Record a decision after reviewing a quarter's CSV.
"""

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
