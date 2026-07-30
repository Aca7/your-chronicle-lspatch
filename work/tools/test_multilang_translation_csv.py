#!/usr/bin/env python3
"""Regression checks for the multilingual translation workbook."""

from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2] / "work/game-text-multilang"


def main() -> None:
    summary = json.loads((ROOT / "summary.json").read_text(encoding="utf-8"))
    assert summary["source_files_with_language_pairs"] >= 70
    assert summary["workbook_rows"] >= 15000

    workbook_path = ROOT / "translation_workbook.csv"
    with workbook_path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        expected = {
            "source_file",
            "source_category",
            "row_number",
            "key",
            "field",
            "en",
            "ja",
            "zh",
            "ko",
            "context_json",
        }
        assert set(reader.fieldnames or []) == expected
        rows = list(reader)

    assert len(rows) == summary["workbook_rows"]
    assert all(row["source_file"] and row["row_number"] and row["field"] for row in rows)
    assert all(row["ko"] == "" for row in rows)
    for row in rows:
        json.loads(row["context_json"])

    target = [
        row
        for row in rows
        if row["source_file"] == "translation/Translation_Upgrade_Action_Name.csv"
        and row["key"] == "talk_fatherB"
        and row["field"] == "description"
    ]
    assert len(target) == 1
    assert "Demon King" in target[0]["en"]
    assert "魔王" in target[0]["ja"]
    assert "魔王" in target[0]["zh"]

    unique = [row for row in rows if row["source_file"] == "other/UniqueEquipmentNameList.csv"]
    assert unique and unique[0]["key"] != "row_2"
    print(f"passed: {len(rows)} workbook rows, {len(unique)} unique-equipment rows")


if __name__ == "__main__":
    main()
