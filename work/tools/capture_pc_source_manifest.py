#!/usr/bin/env python3
"""Record hashes for a clean macOS or Windows Steam Data directory."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from build_mac_v1006_port import EXPECTED_FILES, sha256


def create_manifest(platform: str, game_version: str, current_data: Path, release_zip: Path) -> dict:
    if platform not in {"macos", "windows"}:
        raise RuntimeError(f"unsupported desktop platform: {platform}")
    missing = [name for name in EXPECTED_FILES if not (current_data / name).is_file()]
    if missing:
        raise RuntimeError(f"clean client files missing: {missing}")
    if not release_zip.is_file():
        raise RuntimeError(f"translation donor ZIP missing: {release_zip}")
    return {
        "platform": platform,
        "game_version": game_version,
        "v1.006_zip_sha256": sha256(release_zip),
        "clean_files": {name: sha256(current_data / name) for name in EXPECTED_FILES},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=("macos", "windows"))
    parser.add_argument("game_version")
    parser.add_argument("current_data", type=Path)
    parser.add_argument("release_zip", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit(f"refusing to overwrite output: {args.output}")
    manifest = create_manifest(args.platform, args.game_version, args.current_data, args.release_zip)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
