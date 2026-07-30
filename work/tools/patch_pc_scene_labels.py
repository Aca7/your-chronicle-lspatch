#!/usr/bin/env python3
"""Patch the current PC build's fixed title and party labels in Unity scenes."""

from __future__ import annotations

import argparse
import struct
from pathlib import Path

import UnityPy


LABELS_BY_SCENE: dict[str, dict[str, str]] = {
    "level0": {
        "Your Chronicle PC": "Your Chronicle",
        "유어 크로니클": "Your Chronicle",
    },
    "level1": {
        "Name": "이름",
        "Level": "레벨",
        "Default Skill": "기본 스킬",
        "Preferred Skill": "장착 스킬",
        "General": "일반",
        "PATK": "물·공",
        "PDEF": "물·방",
        "MATK": "마·공",
        "MDEF": "마·방",
    },
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_root", type=Path, help="current PC *_Data directory")
    parser.add_argument("output_root", type=Path, help="fresh output directory")
    return parser.parse_args()


def patch_m_name(raw: bytes, replacement: str) -> bytes:
    if len(raw) < 92:
        raise ValueError("MonoBehaviour data is too short for m_Name")
    length = struct.unpack_from("<I", raw, 88)[0]
    end = 92 + length
    if end > len(raw):
        raise ValueError("MonoBehaviour m_Name exceeds raw data")
    encoded = replacement.encode("utf-8")
    return raw[:88] + struct.pack("<I", len(encoded)) + encoded + raw[end:]


def patch_scene(source: Path, output: Path, labels: dict[str, str]) -> int:
    environment = UnityPy.load(str(source))
    changed = 0
    for reader in environment.objects:
        if reader.type.name != "MonoBehaviour":
            continue
        raw = reader.get_raw_data()
        if len(raw) < 92:
            continue
        length = struct.unpack_from("<I", raw, 88)[0]
        end = 92 + length
        if length > 4096 or end > len(raw):
            continue
        try:
            current = raw[92:end].decode("utf-8")
        except UnicodeDecodeError:
            continue
        replacement = labels.get(current)
        if replacement is None or replacement == current:
            continue
        reader.set_raw_data(patch_m_name(raw, replacement))
        changed += 1

    output.parent.mkdir(parents=True, exist_ok=True)
    environment.save(out_path=str(output.parent))
    generated = output.parent / next(iter(environment.files)).split("/")[-1]
    if generated != output and generated.exists():
        generated.replace(output)
    return changed


def main() -> None:
    args = parse_args()
    if not args.input_root.is_dir():
        raise SystemExit(f"PC data directory not found: {args.input_root}")
    if args.output_root.exists():
        raise SystemExit(f"refusing to overwrite output: {args.output_root}")

    args.output_root.mkdir(parents=True)
    for scene_name, labels in LABELS_BY_SCENE.items():
        source = args.input_root / scene_name
        if not source.is_file():
            raise SystemExit(f"required PC scene not found: {source}")
        count = patch_scene(source, args.output_root / scene_name, labels)
        print(f"patched {scene_name} m_Name fields: {count}")
    print(f"output: {args.output_root}")


if __name__ == "__main__":
    main()
