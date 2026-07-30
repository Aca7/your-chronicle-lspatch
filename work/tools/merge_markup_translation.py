#!/usr/bin/env python3
"""Merge markup-preserving Korean translations into the repaired workbook."""

from __future__ import annotations

import csv
from pathlib import Path


WORKSPACE = Path(__file__).resolve().parents[2]
BASE = WORKSPACE / "work/translation/translation_workbook.draft-ko.repaired.csv"
MARKUP = WORKSPACE / "work/translation/markup-translation-machine.csv"
OUTPUT = WORKSPACE / "work/translation/translation_workbook.apply-ko.csv"


def identity(row: dict[str, str]) -> str:
    return "|".join((row.get("source_file", ""), row.get("row_number", ""), row.get("key", ""), row.get("field", "")))


def main() -> None:
    with BASE.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        headers = list(reader.fieldnames or [])
    with MARKUP.open(encoding="utf-8-sig", newline="") as handle:
        markup_rows = list(csv.DictReader(handle))

    translations = {identity(row): row.get("ko", "") for row in markup_rows if row.get("ko", "").strip()}
    changed = 0
    for row in rows:
        value = translations.get(identity(row))
        if value is not None:
            row["ko"] = value
            changed += 1
    if changed != len(translations):
        raise SystemExit(f"merged {changed} rows but received {len(translations)} translations")

    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)
    print(f"merged_markup_rows={changed} output={OUTPUT}")


if __name__ == "__main__":
    main()
