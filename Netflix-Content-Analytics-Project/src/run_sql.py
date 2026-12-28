#!/usr/bin/env python3
"""Load the processed CSV into in-memory SQLite and print the analysis queries."""

from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "data" / "processed" / "netflix_catalog_clean.csv"
DEFAULT_SQL = ROOT / "sql" / "analysis.sql"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--sql", type=Path, default=DEFAULT_SQL)
    args = parser.parse_args()

    connection = sqlite3.connect(":memory:")
    try:
        with args.data.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            fields = reader.fieldnames or []
            if not fields:
                raise ValueError("Processed CSV has no header row. Run src/prepare_data.py first.")
            quoted_fields = ", ".join('"' + field.replace('"', '""') + '" TEXT' for field in fields)
            connection.execute(f"CREATE TABLE netflix_catalog ({quoted_fields})")
            placeholders = ", ".join("?" for _ in fields)
            connection.executemany(
                f"INSERT INTO netflix_catalog VALUES ({placeholders})",
                ([row.get(field, "") for field in fields] for row in reader),
            )

        statements = [statement.strip() for statement in args.sql.read_text(encoding="utf-8").split(";") if statement.strip()]
        for index, statement in enumerate(statements, start=1):
            cursor = connection.execute(statement)
            headers = [description[0] for description in cursor.description or []]
            print(f"\nQuery {index}")
            if not headers:
                print("(no result set)")
                continue
            print(" | ".join(headers))
            for row in cursor.fetchall():
                print(" | ".join("" if value is None else str(value) for value in row))
    finally:
        connection.close()


if __name__ == "__main__":
    main()
