#!/usr/bin/env python3
"""Create a reproducible, lightly normalized Netflix catalog profile.

The raw CSV is never edited. The only analytic normalization added here is a
new `type_normalized` column that groups `TVSeries` and `TV Show` together.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime
import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "raw" / "netflix_catalog_original.csv"
DEFAULT_OUTPUT = ROOT / "data" / "processed"
DEFAULT_DASHBOARD_DATA = ROOT / "dashboard" / "data.js"


def clean_value(value: str | None) -> str:
    return (value or "").strip()


def normalize_date(value: str) -> str:
    if not value:
        return ""
    for date_format in ("%d-%b-%y", "%Y-%m-%d", "%B %d, %Y"):
        try:
            return datetime.strptime(value, date_format).date().isoformat()
        except ValueError:
            pass
    return ""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    with args.input.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("Input CSV has no header row.")
        source_fields = list(reader.fieldnames)
        required = {"show_id", "title", "type"}
        if not required.issubset(source_fields):
            raise ValueError(f"Missing required fields: {sorted(required - set(source_fields))}")
        rows = [{key: clean_value(value) for key, value in row.items()} for row in reader]

    if not rows:
        raise ValueError("Input CSV contains no records.")

    normalized_types = {
        "tvseries": "TV Show",
        "tv show": "TV Show",
        "movie": "Movie",
    }
    for row in rows:
        row["type_normalized"] = normalized_types.get(row["type"].casefold(), row["type"] or "Unknown")
        row["date_added_iso"] = normalize_date(row.get("date_added", ""))

    clean_fields = source_fields + ["type_normalized", "date_added_iso"]
    clean_path = args.output_dir / "netflix_catalog_clean.csv"
    with clean_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=clean_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    missing_counts = {
        field: sum(1 for row in rows if not row.get(field, "").strip())
        for field in source_fields
    }
    nonempty_titles = [row["title"] for row in rows if row["title"]]
    title_counts = Counter(nonempty_titles)
    raw_type_counts = Counter(row["type"] or "Unknown" for row in rows)
    normalized_type_counts = Counter(row["type_normalized"] for row in rows)
    category_counts = Counter(row["content_category"] or "Unknown" for row in rows)
    origin_counts = Counter(row["content_origin"] or "Unknown" for row in rows)
    year_values = [int(row["release_year"]) for row in rows if row.get("release_year", "").isdigit()]
    added_dates = [row["date_added_iso"] for row in rows if row.get("date_added_iso", "")]
    unparsed_dates = sum(1 for row in rows if row.get("date_added", "") and not row.get("date_added_iso", ""))
    show_ids = [row["show_id"] for row in rows if row.get("show_id", "")]
    duplicate_show_ids = len(show_ids) - len(set(show_ids))
    exact_duplicate_rows = len(rows) - len({tuple(row.get(field, "") for field in source_fields) for row in rows})
    repeated_title_rows = sum(count for count in title_counts.values() if count > 1)
    repeated_title_groups = sum(1 for count in title_counts.values() if count > 1)

    profile = {
        "source_file": args.input.name,
        "records": len(rows),
        "source_columns": len(source_fields),
        "processed_columns": len(clean_fields),
        "unique_show_ids": len(set(show_ids)),
        "duplicate_show_id_rows": duplicate_show_ids,
        "exact_duplicate_rows": exact_duplicate_rows,
        "repeated_title_groups": repeated_title_groups,
        "rows_with_repeated_titles": repeated_title_rows,
        "missing_values_by_column": missing_counts,
        "raw_type_counts": dict(raw_type_counts.most_common()),
        "normalized_type_counts": dict(normalized_type_counts.most_common()),
        "content_category_counts": dict(category_counts.most_common()),
        "content_origin_counts": dict(origin_counts.most_common()),
        "indian_title_rows": sum(1 for row in rows if row.get("is_indian_title", "").casefold() == "yes"),
        "release_year_min": min(year_values) if year_values else None,
        "release_year_max": max(year_values) if year_values else None,
        "date_added_min": min(added_dates) if added_dates else None,
        "date_added_max": max(added_dates) if added_dates else None,
        "date_added_unparsed_rows": unparsed_dates,
    }
    (args.output_dir / "quality_report.json").write_text(
        json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    with (args.output_dir / "missingness.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["column", "missing_rows", "total_rows", "missing_percent"])
        for field, count in sorted(missing_counts.items(), key=lambda item: (-item[1], item[0])):
            writer.writerow([field, count, len(rows), round(count * 100 / len(rows), 2)])

    with (args.output_dir / "category_summary.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["content_category", "title_count"])
        writer.writerows(category_counts.most_common())

    with (args.output_dir / "type_summary.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["type_normalized", "title_count"])
        writer.writerows(normalized_type_counts.most_common())

    dashboard_fields = (
        "show_id", "title", "type_normalized", "date_added_iso", "release_year",
        "rating", "content_category", "content_origin", "duration_minutes", "is_indian_title",
    )
    dashboard_rows = []
    for row in rows:
        dashboard_rows.append({
            "id": row["show_id"],
            "title": row["title"],
            "type": row["type_normalized"],
            "added": row["date_added_iso"],
            "year": int(row["release_year"]) if row.get("release_year", "").isdigit() else None,
            "rating": row.get("rating", ""),
            "category": row.get("content_category", ""),
            "origin": row.get("content_origin", ""),
            "minutes": float(row["duration_minutes"]) if row.get("duration_minutes", "").replace(".", "", 1).isdigit() else None,
            "indian": row.get("is_indian_title", "").casefold() == "yes",
        })
    dashboard_data_path = DEFAULT_DASHBOARD_DATA
    dashboard_data_path.parent.mkdir(parents=True, exist_ok=True)
    dashboard_data_path.write_text(
        "window.NETFLIX_TITLES = " + json.dumps(dashboard_rows, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )

    print(f"Prepared {len(rows):,} records from {args.input.name}")
    print(f"Created {clean_path}")
    print(f"Created offline dashboard data: {dashboard_data_path}")
    print(f"Unique IDs: {len(set(show_ids)):,}; exact duplicate rows: {exact_duplicate_rows:,}")
    print(f"Quality outputs: {args.output_dir}")


if __name__ == "__main__":
    main()
