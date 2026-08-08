#!/usr/bin/env python3
"""Patch a version-log row by version key without relying on stale row numbers."""

from __future__ import annotations

import argparse
import csv
import shutil
from io import StringIO
from pathlib import Path

import UnityPy


WORKSPACE = Path(__file__).resolve().parents[2]
DEFAULT_WORKBOOK = WORKSPACE / "work/translation/translation_workbook.final.csv"
ASSET_NAME = "sharedassets0.assets"
TEXT_ASSET_NAME = "yc_version_list"


def text(value: object) -> str:
    if isinstance(value, str):
        return value
    return bytes(value).decode("utf-8", "replace")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_root", type=Path)
    parser.add_argument("output_root", type=Path)
    parser.add_argument("--version", default="2.7.14")
    parser.add_argument("--workbook", type=Path, default=DEFAULT_WORKBOOK)
    return parser.parse_args()


def korean_version_note(workbook: Path, version: str) -> str:
    with workbook.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if (
                row["source_file"] == "other/yc_version_list.csv"
                and row["key"] == version
                and row["field"] == "name"
            ):
                return row["ko"]
    raise RuntimeError(f"Korean version note not found: {version}")


def main() -> None:
    args = parse_args()
    source = args.input_root / ASSET_NAME
    if not source.is_file():
        raise SystemExit(f"asset not found: {source}")
    if args.output_root.exists():
        raise SystemExit(f"refusing to overwrite output: {args.output_root}")

    translated = korean_version_note(args.workbook, args.version)
    environment = UnityPy.load(str(source))
    target = None
    for reader in environment.objects:
        if reader.type.name == "TextAsset" and str(reader.peek_name()) == TEXT_ASSET_NAME:
            target = reader
            break
    if target is None:
        raise RuntimeError(f"TextAsset not found: {TEXT_ASSET_NAME}")

    asset = target.read()
    table = list(csv.reader(StringIO(text(asset.m_Script).lstrip("\ufeff"))))
    headers = table[0]
    version_index = headers.index("version")
    korean_index = headers.index("CN name")
    matches = [row for row in table[1:] if row[version_index] == args.version]
    if len(matches) != 1:
        raise RuntimeError(f"expected one version row for {args.version}, found {len(matches)}")
    row = matches[0]
    while len(row) <= korean_index:
        row.append("")
    row[korean_index] = translated

    output = StringIO()
    csv.writer(output, lineterminator="\n").writerows(table)
    asset.m_Script = output.getvalue()
    asset.save()

    args.output_root.mkdir(parents=True)
    for child in args.input_root.iterdir():
        if child.is_file():
            shutil.copy2(child, args.output_root / child.name)
    environment.save(out_path=str(args.output_root))
    generated = args.output_root / ASSET_NAME
    if not generated.is_file():
        raise RuntimeError(f"patched asset was not written: {generated}")
    print(f"patched {TEXT_ASSET_NAME}: {args.version}")
    print(f"output: {args.output_root}")


if __name__ == "__main__":
    main()
