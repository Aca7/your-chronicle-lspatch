#!/usr/bin/env python3
"""Apply current text corrections to a freshly extracted latest release."""

from __future__ import annotations

import base64
import csv
import io
import os
from pathlib import Path

import UnityPy


WORKSPACE = Path(__file__).resolve().parents[2]
DATA_ROOT = Path(os.environ.get(
    "YC_DATA_ROOT",
    str(WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data"),
))
OUTPUT_ROOT = Path(os.environ.get(
    "YC_TEXTASSET_OUTPUT_ROOT",
    str(WORKSPACE / "work/translation/v1001-textasset-patched-data/data"),
))


def decode(asset) -> tuple[str, bytes]:
    encoded = base64.b64decode(str(asset.m_Script).encode("ascii"))
    # The game uses an eight-byte repeating XOR obfuscator. Derive it from the
    # stable v1 CSV header so the key is not stored in the repository or logs.
    header = b"id,US na"
    key = bytes(encoded[index] ^ value for index, value in enumerate(header))
    plain = bytes(byte ^ key[index % len(key)] for index, byte in enumerate(encoded))
    return plain.decode("utf-8"), key


def encode(value: str, key: bytes) -> str:
    raw = value.encode("utf-8")
    xored = bytes(byte ^ key[index % len(key)] for index, byte in enumerate(raw))
    return base64.b64encode(xored).decode("ascii")


def main() -> None:
    candidates = []
    for path in sorted(DATA_ROOT.iterdir()):
        if not path.is_file() or len(path.name) != 32:
            continue
        environment = UnityPy.load(str(path))
        for reader in environment.objects:
            if reader.type.name != "TextAsset":
                continue
            asset = reader.read()
            if str(asset.m_Name) == "[Translation]Other_Name":
                candidates.append((path, environment, asset))
    if len(candidates) != 1:
        raise RuntimeError(f"expected one Other_Name TextAsset, found {len(candidates)}")

    source, environment, asset = candidates[0]
    plain, key = decode(asset)
    table = list(csv.reader(io.StringIO(plain)))
    headers = table[0]
    id_index = headers.index("id")
    target_index = headers.index("CN name")
    matches = [row for row in table[1:] if len(row) > id_index and row[id_index] == "Sneak"]
    if len(matches) != 1:
        raise RuntimeError(f"expected one Sneak row, found {len(matches)}")
    if matches[0][target_index] not in {"은신", "잠입"}:
        raise RuntimeError(f"unexpected current Sneak value: {matches[0][target_index]!r}")
    previous = matches[0][target_index]
    matches[0][target_index] = "잠입"

    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="\n").writerows(table)
    asset.m_Script = encode(buffer.getvalue(), key)
    asset.save()
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    environment.save(out_path=str(OUTPUT_ROOT))
    target = OUTPUT_ROOT / source.name
    if not target.exists():
        saved = OUTPUT_ROOT / f"{source.name}.assets"
        if saved.exists():
            saved.rename(target)
    if not target.exists():
        raise RuntimeError(f"patched asset was not written: {target}")
    print(f"patched Other_Name Sneak: {previous} -> 잠입 ({target})")


if __name__ == "__main__":
    main()
