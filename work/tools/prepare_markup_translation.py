#!/usr/bin/env python3
"""Prepare a small machine-output translation set for rows with Unity tags."""

from __future__ import annotations

import csv
from pathlib import Path

import translate_csv_keyrouter as translator


WORKSPACE = Path(__file__).resolve().parents[2]
SOURCE = WORKSPACE / "work/game-text-multilang/translation_workbook.csv"
OUTPUT = WORKSPACE / "work/translation/markup-translation-input.csv"


def main() -> None:
    with SOURCE.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        headers = list(reader.fieldnames or [])

    selected = [
        {**row, "ko": ""}
        for row in rows
        if any(translator.MARKUP_PATTERN.search(row.get(language, "")) for language in ("en", "ja", "zh"))
    ]
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(selected)
    print(f"markup_rows={len(selected)} output={OUTPUT}")


if __name__ == "__main__":
    main()
