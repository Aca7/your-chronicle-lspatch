#!/usr/bin/env python3
"""Assemble the full Korean translation and existing scene/font patches into an APK."""

from __future__ import annotations

import shutil
import subprocess
import os
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
WORKSPACE = TOOLS.parents[1]
BASE = WORKSPACE / "work/your-chronicle-apk/base-extracted"
DATA = BASE / "assets/bin/Data"
FULL_DATA = Path(os.environ.get(
    "YC_FULL_DATA_ROOT",
    str(WORKSPACE / "work/translation/full-textassets-patched-data/data"),
))
SHARED1_SOURCE = Path(os.environ.get(
    "YC_SHARED1_SOURCE",
    str(FULL_DATA / "sharedassets1.assets"),
))
SCENE_DATA = Path(os.environ.get(
    "YC_SCENE_DATA_ROOT",
    str(WORKSPACE / "work/translation/level-scene-patched/data"),
))
BUILD = Path(os.environ.get(
    "YC_BUILD_ROOT",
    str(WORKSPACE / "work/translation/full-build-r2"),
))
STAGE = BUILD / "staging"
UNSIGNED = BUILD / "your-chronicle-2.7.13-full-ko-unsigned.apk"
ALIGNED = BUILD / "your-chronicle-2.7.13-full-ko-aligned.apk"
ZIPALIGN = Path("/opt/homebrew/share/android-commandlinetools/build-tools/35.0.1/zipalign")


def split_asset(source: Path, target_dir: Path, stem: str, chunk_size: int = 1024 * 1024) -> list[Path]:
    outputs = []
    with source.open("rb") as handle:
        index = 0
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            target = target_dir / f"{stem}.split{index}"
            target.write_bytes(chunk)
            outputs.append(target)
            index += 1
    return outputs


def run(command: list[str], cwd: Path | None = None) -> None:
    print("$", " ".join(str(part) for part in command))
    subprocess.run(command, check=True, cwd=str(cwd) if cwd else None)


def main() -> None:
    required = [BASE, FULL_DATA, SCENE_DATA, ZIPALIGN]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise SystemExit("missing build input: " + ", ".join(missing))
    if BUILD.exists():
        raise SystemExit(f"build directory already exists: {BUILD}")

    BUILD.mkdir(parents=True)
    shutil.copytree(BASE, STAGE)
    stage_data = STAGE / "assets/bin/Data"

    # Replace all hashed data files produced by the TextAsset patcher.
    copied = 0
    for source in FULL_DATA.iterdir():
        if source.name.startswith("sharedassets"):
            continue
        shutil.copy2(source, stage_data / source.name)
        copied += 1

    # Keep the already-tested title/level text and Hangul glyph asset.
    for name in ("level0", "level1.split0", "level1.split1", "level1.split2"):
        shutil.copy2(SCENE_DATA / name, stage_data / name)

    # sharedassets0 contains both the Hangul font and the scene patches.
    for old in stage_data.glob("sharedassets0.assets.split*"):
        old.unlink()
    shared0 = split_asset(FULL_DATA / "sharedassets0.assets", stage_data, "sharedassets0.assets")

    # Use the same form as the known-good POC: retain split files and add the
    # merged sharedassets1 file for Unity versions that prefer the unsplit path.
    for old in stage_data.glob("sharedassets1.assets.split*"):
        old.unlink()
    shared1 = split_asset(SHARED1_SOURCE, stage_data, "sharedassets1.assets")
    shutil.copy2(SHARED1_SOURCE, stage_data / "sharedassets1.assets")

    # Android requires resources.arsc to be stored (not deflated) and then
    # aligned for targetSdkVersion 30+.  zip's suffix exclusion keeps the
    # remainder compressed while leaving that resource uncompressed.
    run(["/usr/bin/zip", "-r", "-X", "-n", ".arsc", str(UNSIGNED), "."], cwd=STAGE)
    run([str(ZIPALIGN), "-p", "4", str(UNSIGNED), str(ALIGNED)])
    print(f"copied hashed data files: {copied}")
    print(f"sharedassets0 splits: {len(shared0)}")
    print(f"sharedassets1 splits: {len(shared1)} plus merged file")
    print(f"unsigned: {UNSIGNED}")
    print(f"aligned: {ALIGNED}")


if __name__ == "__main__":
    main()
