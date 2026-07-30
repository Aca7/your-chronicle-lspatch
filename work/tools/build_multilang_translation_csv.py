#!/usr/bin/env python3
"""Build one-row-per-field multilingual translation workbooks.

The extracted game tables use several column naming conventions for languages.
This script keeps the source row identity and context while normalizing aligned
language columns to en/ja/zh/ko.
"""

from __future__ import annotations

import csv
import json
import os
import re
from collections import defaultdict
from pathlib import Path


WORKSPACE = Path(__file__).resolve().parents[2]
INPUT_ROOT = Path(
    os.environ.get(
        "YC_MULTILANG_INPUT_ROOT",
        WORKSPACE / "work/game-text-extracted-final",
    )
)
OUTPUT_ROOT = Path(
    os.environ.get(
        "YC_MULTILANG_OUTPUT_ROOT",
        WORKSPACE / "work/game-text-multilang",
    )
)

LANGUAGE_CODES = {"us": "en", "en": "en", "jp": "ja", "ja": "ja", "cn": "zh", "zh": "zh"}
LANGUAGE_SUFFIX = re.compile(r"^(?P<base>.+?)(?:[_ .-]?)(?P<lang>US|EN|JP|JA|CN|ZH)$", re.IGNORECASE)
LANGUAGE_PREFIX = re.compile(r"^(?P<lang>US|EN|JP|JA|CN|ZH)[ _.-]+(?P<base>.+)$", re.IGNORECASE)


def clean_header(value: str) -> str:
    return value.lstrip("\ufeff").strip()


def language_column(value: str) -> tuple[str, str] | None:
    """Return (language, base field) for a localized column, if recognizable."""

    header = clean_header(value)
    prefix = LANGUAGE_PREFIX.match(header)
    if prefix:
        return LANGUAGE_CODES[prefix.group("lang").lower()], prefix.group("base").strip()

    suffix = LANGUAGE_SUFFIX.match(header)
    if suffix:
        base = suffix.group("base").strip(" _.-")
        # Bare fields such as CN or EN are identifiers, not translations.
        if not base:
            return None
        return LANGUAGE_CODES[suffix.group("lang").lower()], base

    return None


def infer_english_base(headers: list[str]) -> dict[str, str]:
    """Map a bare English field to its normalized base when localized siblings exist."""

    localized_bases = defaultdict(set)
    for header in headers:
        parsed = language_column(header)
        if parsed:
            language, base = parsed
            localized_bases[base.lower()].add(language)

    result = {}
    for header in headers:
        clean = clean_header(header)
        if clean.lower() in {base.lower() for base in localized_bases}:
            result[clean] = clean
    return result


def language_groups(headers: list[str]) -> tuple[dict[str, dict[str, str]], set[str]]:
    """Return base -> language -> original header, plus headers used as languages."""

    groups: dict[str, dict[str, str]] = defaultdict(dict)
    used: set[str] = set()
    clean_headers = [clean_header(header) for header in headers]

    for original, header in zip(headers, clean_headers):
        parsed = language_column(header)
        if not parsed:
            continue
        language, base = parsed
        groups[base][language] = original
        used.add(original)

    # Title / Title_ja / Title_cn and similar tables use a bare English column.
    bare_by_lower = {header.lower(): header for header in clean_headers}
    for base, group in groups.items():
        if "en" not in group and base.lower() in bare_by_lower:
            original = next(
                original
                for original in headers
                if clean_header(original).lower() == base.lower()
            )
            group["en"] = original
            used.add(original)

    # A group is useful only when at least two language columns are present.
    groups = {
        base: group
        for base, group in groups.items()
        if len(group) >= 2 and any(language in group for language in ("en", "ja", "zh"))
    }
    return groups, used


def row_key(headers: list[str], row: dict[str, str], row_number: int) -> str:
    preferred = {"id", "\ufeffid", "key", "name"}
    for header in headers:
        if clean_header(header).lower() in preferred:
            value = row.get(header, "")
            if value:
                return value
    # Some small translation tables have no id column. Use the first
    # non-localized, non-empty column so the row remains identifiable.
    for header in headers:
        if language_column(clean_header(header)):
            continue
        value = row.get(header, "")
        if value:
            return value
    # If every column is localized, prefer the English value as the row key.
    for header in headers:
        parsed = language_column(clean_header(header))
        if parsed and parsed[0] == "en":
            value = row.get(header, "")
            if value:
                return value
    return f"row_{row_number}"


def safe_name(path: Path) -> str:
    value = re.sub(r"[^0-9A-Za-z가-힣._-]+", "_", path.stem).strip("._")
    return value or "unnamed"


def write_csv(path: Path, rows: list[dict[str, str]], headers: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    workbook_headers = [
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
    ]
    unmatched_headers = ["source_file", "source_category", "row_number", "key", "field", "value"]
    workbook: list[dict[str, str]] = []
    unmatched: list[dict[str, str]] = []
    per_source: dict[str, list[dict[str, str]]] = defaultdict(list)
    source_count = 0

    for source in sorted(INPUT_ROOT.rglob("*.csv")):
        if source.name == "manifest.csv":
            continue
        with source.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, restkey="__extra__", restval="")
            headers = reader.fieldnames or []
            groups, language_headers = language_groups(headers)
            if not groups:
                continue
            source_count += 1
            category = source.parent.name
            relative = str(source.relative_to(INPUT_ROOT))

            for row_number, row in enumerate(reader, start=2):
                key = row_key(headers, row, row_number)
                used_headers = set()
                for field, group in groups.items():
                    values = {language: row.get(header, "") for language, header in group.items()}
                    used_headers.update(group.values())
                    context = {
                        clean_header(header): row.get(header, "")
                        for header in headers
                        if header not in used_headers and header not in language_headers
                    }
                    record = {
                        "source_file": relative,
                        "source_category": category,
                        "row_number": str(row_number),
                        "key": key,
                        "field": field,
                        "en": values.get("en", ""),
                        "ja": values.get("ja", ""),
                        "zh": values.get("zh", ""),
                        "ko": "",
                        "context_json": json.dumps(context, ensure_ascii=False, separators=(",", ":")),
                    }
                    workbook.append(record)
                    per_source[relative].append(record)

                # Report non-language textual columns so we know what still needs
                # joining against settings or scene-serialized data.
                for header in headers:
                    clean = clean_header(header)
                    value = row.get(header, "")
                    if not value or header in language_headers or clean.lower() in {"id", "key"}:
                        continue
                    if any(record["key"] == key and record["field"] == clean for record in per_source[relative][-len(groups):]):
                        continue
                    if re.search(r"name|title|description|explanation|sentence|text|label|message|condition|effect", clean, re.IGNORECASE):
                        unmatched.append({
                            "source_file": relative,
                            "source_category": category,
                            "row_number": str(row_number),
                            "key": key,
                            "field": clean,
                            "value": value,
                        })

    write_csv(OUTPUT_ROOT / "translation_workbook.csv", workbook, workbook_headers)
    write_csv(OUTPUT_ROOT / "unmatched_text_fields.csv", unmatched, unmatched_headers)
    for relative, rows in per_source.items():
        target = OUTPUT_ROOT / "by_source" / (safe_name(Path(relative)) + ".multilang.csv")
        write_csv(target, rows, workbook_headers)

    summary = {
        "input_root": str(INPUT_ROOT),
        "output_root": str(OUTPUT_ROOT),
        "source_files_with_language_pairs": source_count,
        "workbook_rows": len(workbook),
        "unmatched_text_fields": len(unmatched),
    }
    (OUTPUT_ROOT / "summary.json").parent.mkdir(parents=True, exist_ok=True)
    (OUTPUT_ROOT / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
