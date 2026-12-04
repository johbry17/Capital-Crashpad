#!/usr/bin/env python3
"""Extract the three standard Inside Airbnb files from a quarterly snapshot."""

import argparse
import gzip
import shutil
from pathlib import Path


FILES = {
    "calendar.csv.gz": "calendar.csv",
    "listings.csv.gz": "listings_detailed.csv",
    "reviews.csv.gz": "reviews_detailed.csv",
}


def extract_files(directory: Path) -> int:
    if not directory.is_dir():
        print(f"ERROR: Directory does not exist: {directory}")
        return 1

    failures = 0

    for source_name, output_name in FILES.items():
        source = directory / source_name
        destination = directory / output_name

        if not source.is_file():
            print(f"WARNING: Missing {source_name}; skipped.")
            failures += 1
            continue

        try:
            with gzip.open(source, "rb") as compressed, destination.open("wb") as output:
                shutil.copyfileobj(compressed, output)
            print(f"SUCCESS: {source_name} -> {output_name}")
        except (OSError, EOFError) as exc:
            print(f"WARNING: Could not extract {source_name}: {exc}")
            failures += 1
            if destination.exists():
                destination.unlink()

    if failures:
        print(f"\nFinished with {failures} warning(s).")
        return 1

    print("\nAll three files extracted successfully.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract calendar, listings, and reviews CSVs from a quarterly .gz directory."
    )
    parser.add_argument(
        "directory",
        type=Path,
        help="Directory containing calendar.csv.gz, listings.csv.gz, and reviews.csv.gz",
    )
    args = parser.parse_args()
    return extract_files(args.directory)


if __name__ == "__main__":
    raise SystemExit(main())
