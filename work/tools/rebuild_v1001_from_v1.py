#!/usr/bin/env python3
"""Freshly rebuild from the latest tracked release using the current code tree."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path


TOOLS = Path(__file__).resolve().parent
WORKSPACE = TOOLS.parents[1]
BASE_APK = Path(os.environ.get(
    "YC_CURRENT_BASE_APK",
    str(WORKSPACE / "work/translation/releases/yc-2.7.13-ko-v1.001/your-chronicle-2.7.13-full-ko-signed.apk"),
))
SPLIT_APK = Path(os.environ.get(
    "YC_CURRENT_SPLIT_APK",
    str(WORKSPACE / "work/translation/releases/yc-2.7.13-ko-v1.001/split_config.arm64_v8a-ko-signed.apk"),
))
REBUILD_ROOT = Path(os.environ.get("YC_CURRENT_REBUILD_ROOT", "/private/tmp/your-chronicle-current-fresh"))
BUILD_ROOT = REBUILD_ROOT / "build"


def run(command: list[str], env: dict[str, str] | None = None) -> None:
    print("$", " ".join(str(part) for part in command))
    subprocess.run(command, check=True, env=env)


def merge_parts(data_root: Path, stem: str, output: Path) -> None:
    parts = sorted(
        data_root.glob(f"{stem}.split*"),
        key=lambda path: int(path.name.rsplit("split", 1)[1]),
    )
    if not parts:
        raise RuntimeError(f"no split files found for {stem}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as target:
        for part in parts:
            with part.open("rb") as source:
                shutil.copyfileobj(source, target)


def main() -> None:
    for path in (BASE_APK, SPLIT_APK):
        if not path.exists():
            raise SystemExit(f"missing current release artifact: {path}")
    if REBUILD_ROOT.exists():
        raise SystemExit(f"rebuild directory already exists: {REBUILD_ROOT}")

    base_root = REBUILD_ROOT / "base"
    split_root = REBUILD_ROOT / "split"
    data_root = base_root / "assets/bin/Data"
    analysis_root = REBUILD_ROOT / "analysis"
    text_output = REBUILD_ROOT / "textassets-patched"
    scene_output = REBUILD_ROOT / "scene-patched/data"
    REBUILD_ROOT.mkdir(parents=True)
    run(["/usr/bin/unzip", "-q", str(BASE_APK), "-d", str(base_root)])
    run(["/usr/bin/unzip", "-q", str(SPLIT_APK), "-d", str(split_root)])

    shared0_source = REBUILD_ROOT / "sharedassets0.assets"
    merge_parts(data_root, "sharedassets0.assets", shared0_source)
    shared1_source = data_root / "sharedassets1.assets"
    level1_source = analysis_root / "level1.assets"
    merge_parts(data_root, "level1", level1_source)

    patch_env = os.environ.copy()
    patch_env.update({
        "YC_DATA_ROOT": str(data_root),
        "YC_TRANSLATION_INPUT_ROOT": str(WORKSPACE / "work/game-text-extracted-final"),
        "YC_TRANSLATION_DRAFT": str(WORKSPACE / "work/translation/translation_workbook.final.csv"),
        "YC_FULL_TEXTASSETS_OUTPUT_ROOT": str(text_output),
    })
    python = os.environ.get("PYTHON", sys.executable)
    run([python, str(TOOLS / "patch_full_translation_textassets.py")], env=patch_env)
    patched_data = text_output / "data"
    if not patched_data.is_dir():
        raise RuntimeError(f"patched TextAsset data directory is missing: {patched_data}")
    patched_textassets = list(patched_data.iterdir())
    if not patched_textassets:
        raise RuntimeError(f"no patched TextAsset containers found in {patched_data}")
    for patched in patched_textassets:
        shutil.copy2(patched, data_root / patched.name)

    patch_env.update({
        "YC_ANALYSIS_ROOT": str(analysis_root),
        "YC_LEVEL_SCENE_OUTPUT_ROOT": str(scene_output),
        "YC_IL2CPP_PATH": str(split_root / "lib/arm64-v8a/libil2cpp.so"),
        "YC_METADATA_PATH": str(data_root / "Managed/Metadata/global-metadata.dat"),
    })
    run([python, str(TOOLS / "patch_level_scene_text.py")], env=patch_env)

    build_env = os.environ.copy()
    build_env.update({
        "YC_BASE_ROOT": str(base_root),
        "YC_FULL_DATA_ROOT": str(data_root),
        "YC_SHARED0_SOURCE": str(shared0_source),
        "YC_SHARED1_SOURCE": str(shared1_source),
        "YC_SCENE_DATA_ROOT": str(scene_output),
        "YC_BUILD_ROOT": str(BUILD_ROOT),
        "YC_IL2CPP_PATH": str(split_root / "lib/arm64-v8a/libil2cpp.so"),
        "YC_METADATA_PATH": str(data_root / "Managed/Metadata/global-metadata.dat"),
    })
    run([python, str(TOOLS / "build_full_translation_apk.py")], env=build_env)
    print(f"fresh current-source build root: {BUILD_ROOT}")


if __name__ == "__main__":
    main()
