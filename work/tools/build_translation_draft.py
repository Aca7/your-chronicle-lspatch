#!/usr/bin/env python3
"""Apply a reviewed Korean draft mapping to the multilingual workbook."""

from __future__ import annotations

import csv
import json
from pathlib import Path


WORKSPACE = Path(__file__).resolve().parents[2]
WORKBOOK = WORKSPACE / "work/game-text-multilang/translation_workbook.csv"
MAPPING = WORKSPACE / "work/translation/start_sample_ko.json"
OUTPUT = WORKSPACE / "work/translation/start_sample_ko.csv"


def main() -> None:
    mapping = json.loads(MAPPING.read_text(encoding="utf-8"))
    with WORKBOOK.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    selected = []
    for row in rows:
        lookup = "|".join((row["source_file"], row["key"], row["field"]))
        korean = mapping.get(lookup)
        if korean is None:
            continue
        row["ko"] = korean
        selected.append(row)

    headers = list(rows[0]) if rows else []
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(selected)
    print(f"wrote {len(selected)} translated fields to {OUTPUT}")


if __name__ == "__main__":
    main()
