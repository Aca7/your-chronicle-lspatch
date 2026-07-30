#!/usr/bin/env python3
"""Apply explicit QA overrides to an agent review result without touching the workbook."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
RESULT = ROOT / "work/translation/review-batches/batch-002.result.csv"
LOG = ROOT / "work/translation/review-batches/batch-002.overrides.csv"

# These rows were flagged because ja/zh disagreed with en. The Korean value
# agrees with the English source, so they are valid Korean translations.
OVERRIDES = {
    ("66", "Halberd of Limbo"): "영문 원문과 한국어가 일치하며, 불일치는 중문/일문 쪽에만 있음",
    ("68", "Helm of Brawn"): "영문 원문과 한국어가 일치하며, 불일치는 중문/일문 쪽에만 있음",
    ("71", "Greaves of Skills"): "영문 원문과 한국어가 일치하며, 불일치는 중문/일문 쪽에만 있음",
    ("78", "Bow of Pessimism"): "영문 원문과 한국어가 일치하며, 불일치는 중문/일문 쪽에만 있음",
}


def main() -> None:
    with RESULT.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = reader.fieldnames
        rows = list(reader)
    if not fieldnames:
        raise SystemExit("review result has no header")

    changed: list[dict[str, str]] = []
    for row in rows:
        key = (row["row_number"], row["en"])
        if key not in OVERRIDES:
            continue
        before = row.copy()
        row["verdict"] = "valid"
        row["confidence"] = "0.99"
        row["corrected_ko"] = ""
        row["rationale"] = OVERRIDES[key]
        changed.append({"row_number": row["row_number"], "en": row["en"], "before_verdict": before["verdict"], "after_verdict": row["verdict"], "rationale": row["rationale"]})

    if len(changed) != len(OVERRIDES):
        raise SystemExit(f"override count mismatch: expected {len(OVERRIDES)}, applied {len(changed)}")

    with RESULT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    with LOG.open("w", encoding="utf-8", newline="") as handle:
        fields = ["row_number", "en", "before_verdict", "after_verdict", "rationale"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(changed)
    print(f"overrides={len(changed)} result={RESULT}")


if __name__ == "__main__":
    main()
