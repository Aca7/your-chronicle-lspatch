#!/usr/bin/env python3

import base64
import csv
import os
import re
from pathlib import Path

import UnityPy


WORKSPACE = Path(__file__).resolve().parents[2]
DATA_ROOT = WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data"
SHARED_ASSETS = [
    WORKSPACE / "work/your-chronicle-analysis/sharedassets0.assets",
    WORKSPACE / "work/your-chronicle-analysis/sharedassets1.assets",
]
OUTPUT_ROOT = Path(os.environ.get("YC_TEXT_OUTPUT_ROOT", WORKSPACE / "work/game-text-extracted"))
XOR_KEY = os.environ.get("YC_EXTRACT_XOR_KEY", "").encode("utf-8")


def safe_name(value: str) -> str:
    value = re.sub(r"[^0-9A-Za-z가-힣._-]+", "_", value).strip("._")
    return value or "unnamed"


def text_score(value: str) -> float:
    if not value:
        return 0.0
    allowed = sum(ch in "\n\r\t" or 32 <= ord(ch) <= 0x10FFFF for ch in value)
    score = allowed / len(value)
    if "\n" in value:
        score += 0.05
    if "," in value:
        score += 0.05
    return score


def decode_text(script: str):
    candidates = [(script, "plain")]
    try:
        decoded = base64.b64decode(script.encode("ascii"), validate=True)
    except Exception:
        decoded = None
    if decoded is not None:
        try:
            candidates.append((decoded.decode("utf-8"), "base64"))
        except UnicodeDecodeError:
            pass
        if XOR_KEY:
            xored = bytes(byte ^ XOR_KEY[index % len(XOR_KEY)] for index, byte in enumerate(decoded))
            try:
                candidates.append((xored.decode("utf-8"), "xor-base64"))
            except UnicodeDecodeError:
                pass
    text, mode = max(candidates, key=lambda item: text_score(item[0]))
    return text, mode


def category(name: str) -> str:
    if name.startswith("[Translation]"):
        return "translation"
    if name.startswith("[Setting]"):
        return "setting"
    if name in {"TranslationPath", "MasterDataPath", "Config"}:
        return "system"
    return "other"


def collect_paths():
    paths = sorted(path for path in DATA_ROOT.iterdir() if path.is_file() and len(path.name) == 32)
    return [(path, "data") for path in paths] + [(path, "shared") for path in SHARED_ASSETS if path.exists()]


def main():
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    rows = []
    used_names = set()
    for source, source_kind in collect_paths():
        try:
            environment = UnityPy.load(str(source))
        except Exception as error:
            print(f"skip {source.name}: {error}")
            continue
        for reader in environment.objects:
            if reader.type.name != "TextAsset":
                continue
            try:
                asset = reader.read()
                name = str(asset.m_Name or f"path_{reader.path_id}")
                text, mode = decode_text(str(asset.m_Script))
            except Exception as error:
                print(f"skip {source.name}:{reader.path_id}: {error}")
                continue
            base = safe_name(name)
            unique = base
            suffix = 2
            while unique in used_names:
                unique = f"{base}_{suffix}"
                suffix += 1
            used_names.add(unique)
            stripped = text.lstrip()
            if stripped.startswith("{") or stripped.startswith("["):
                extension = ".json"
            elif "\n" in text and "," in text:
                extension = ".csv"
            else:
                extension = ".txt"
            target_dir = OUTPUT_ROOT / category(name)
            target_dir.mkdir(parents=True, exist_ok=True)
            target = target_dir / f"{unique}{extension}"
            target.write_text(text, encoding="utf-8", newline="")
            rows.append({
                "source_kind": source_kind,
                "source_file": source.name,
                "path_id": reader.path_id,
                "asset_name": name,
                "category": category(name),
                "decode_mode": mode,
                "output": str(target.relative_to(OUTPUT_ROOT)),
                "bytes": len(text.encode("utf-8")),
                "lines": text.count("\n") + (1 if text else 0),
            })

    manifest = OUTPUT_ROOT / "manifest.csv"
    with manifest.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else ["asset_name"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"extracted {len(rows)} TextAssets to {OUTPUT_ROOT}")
    for group in ("translation", "setting", "system", "other"):
        print(group, sum(row["category"] == group for row in rows))


if __name__ == "__main__":
    main()
