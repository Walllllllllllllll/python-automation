#!/usr/bin/env python3
"""Reconcile two JSON feeds by ID and report conflicts.

Stdlib only. Run:
    python3 samples/api_sync.py
"""

import json
from pathlib import Path


def load_feed(path):
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, list):
        raise ValueError(f"{path} must contain a JSON list")
    feed = {}
    for item in data:
        if "id" not in item:
            raise ValueError(f"{path}: every record needs an id")
        key = str(item["id"])
        if key in feed:
            raise ValueError(f"{path}: duplicate id {key}")
        feed[key] = item
    return feed


def sync(left, right):
    left_ids = set(left)
    right_ids = set(right)
    conflicts = []
    for key in sorted(left_ids & right_ids):
        if left[key] != right[key]:
            conflicts.append({"id": key, "left": left[key], "right": right[key]})
    return {
        "only_left": sorted(left_ids - right_ids),
        "only_right": sorted(right_ids - left_ids),
        "conflicts": conflicts,
    }


def main():
    base = Path(__file__).resolve().parent
    left = load_feed(base / "data" / "feed_a.json")
    right = load_feed(base / "data" / "feed_b.json")
    report = sync(left, right)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    output_path = base / "data" / "sync-report.json"
    output_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
