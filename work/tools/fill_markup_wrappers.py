#!/usr/bin/env python3
"""Fill missing markup translations when tags wrap the entire source string."""

from __future__ import annotations

import csv
from pathlib import Path

import translate_csv_keyrouter as translator


WORKSPACE = Path(__file__).resolve().parents[2]
BASE = WORKSPACE / "work/translation/translation_workbook.draft-ko.repaired.csv"
INPUT = WORKSPACE / "work/translation/markup-translation-input.csv"
MACHINE = WORKSPACE / "work/translation/markup-translation-machine.csv"


def identity(row: dict[str, str]) -> str:
    return "|".join((row.get("source_file", ""), row.get("row_number", ""), row.get("key", ""), row.get("field", "")))


def whole_string_wrapper(source: str) -> tuple[str, str] | None:
    tokens = translator.MARKUP_PATTERN.findall(source)
    if not tokens:
        return None
    plain = translator.MARKUP_PATTERN.sub("", source)
    prefix = ""
    suffix = ""
    remaining = source
    consumed = 0
    for token in tokens:
        if remaining.startswith(token):
            prefix += token
            remaining = remaining[len(token):]
            consumed += 1
        else:
            break
    if not prefix:
        return None
    for token in reversed(tokens[consumed:]):
        if remaining.endswith(token):
            suffix = token + suffix
            remaining = remaining[: -len(token)]
        else:
            break
    if remaining != plain:
        # A tag occurs inside the body; this is not a safe whole-string wrapper.
        return None
    return prefix, suffix


def main() -> None:
    with BASE.open(encoding="utf-8-sig", newline="") as handle:
        base_rows = list(csv.DictReader(handle))
    with INPUT.open(encoding="utf-8-sig", newline="") as handle:
        input_rows = list(csv.DictReader(handle))
    with MACHINE.open(encoding="utf-8-sig", newline="") as handle:
        machine_reader = csv.DictReader(handle)
        machine_rows = list(machine_reader)
        headers = list(machine_reader.fieldnames or [])

    base_by_id = {identity(row): row for row in base_rows}
    filled = 0
    for row in machine_rows:
        if row.get("ko", "").strip():
            continue
        source = translator.reference_value({c: row.get(c, "") for c in ("en", "ja", "zh") if row.get(c, "").strip()})
        wrapper = whole_string_wrapper(source)
        base = base_by_id.get(identity(row), {})
        if wrapper and base.get("ko", "").strip():
            prefix, suffix = wrapper
            row["ko"] = f"{prefix}{base['ko']}{suffix}"
            filled += 1

    with MACHINE.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(machine_rows)
    print(f"filled_whole_string_wrappers={filled} output={MACHINE}")


if __name__ == "__main__":
    main()
