#!/usr/bin/env python3
"""Clean a sales CSV and write a monthly/region summary.

Stdlib only. Run:
    python3 samples/csv_report.py
"""

from collections import defaultdict
from datetime import datetime
from pathlib import Path
import csv


def parse_date(value):
    """Accept a few common date formats and return a date object."""
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unrecognized date: {value!r}")


def load_rows(path):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"date", "region", "amount"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"CSV must contain columns: {sorted(required)}")
        rows = []
        for line_no, row in enumerate(reader, start=2):
            try:
                amount = float(row["amount"].replace(",", "").strip())
            except ValueError as exc:
                raise ValueError(
                    f"Line {line_no}: invalid amount {row['amount']!r}"
                ) from exc
            rows.append(
                {
                    "date": parse_date(row["date"]),
                    "region": row["region"].strip(),
                    "amount": amount,
                }
            )
    return rows


def summarize(rows):
    totals = defaultdict(float)
    counts = defaultdict(int)
    for row in rows:
        key = (row["date"].strftime("%Y-%m"), row["region"])
        totals[key] += row["amount"]
        counts[key] += 1
    return [
        {
            "month": month,
            "region": region,
            "total": round(total, 2),
            "orders": counts[(month, region)],
        }
        for (month, region), total in sorted(totals.items())
    ]


def write_summary(summary, path):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["month", "region", "total", "orders"]
        )
        writer.writeheader()
        writer.writerows(summary)


def main():
    base = Path(__file__).resolve().parent
    input_path = base / "data" / "sales.csv"
    output_path = base / "data" / "summary.csv"
    summary = summarize(load_rows(input_path))
    write_summary(summary, output_path)
    for row in summary:
        print(
            f"{row['month']}  {row['region']:<8}  "
            f"{row['total']:>9.2f}  ({row['orders']} orders)"
        )
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
