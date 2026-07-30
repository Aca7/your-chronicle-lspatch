#!/usr/bin/env python3
"""Apply the first Korean UI layout pass to action buttons and top tabs."""

from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path

import UnityPy
from TypeTreeGeneratorAPI import TypeTreeGenerator
from UnityPy.helpers.TypeTreeNode import TypeTreeNode


TOOLS = Path(__file__).resolve().parent
WORKSPACE = TOOLS.parents[1]
IL2CPP_PATH = WORKSPACE / "work/your-chronicle-apk/split-extracted/lib/arm64-v8a/libil2cpp.so"
METADATA_PATH = WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data/Managed/Metadata/global-metadata.dat"

SHARED1_SOURCE = Path(os.environ.get(
    "YC_BUTTON_SHARED1_SOURCE",
    str(WORKSPACE / "work/translation/full-textassets-patched-data-final-latest/data/sharedassets1.assets"),
))
SHARED1_OUTPUT = Path(os.environ.get(
    "YC_BUTTON_SHARED1_OUTPUT",
    str(WORKSPACE / "work/translation/sharedassets1-button-layout-latest/sharedassets1.assets"),
))
LEVEL1_SOURCE = Path(os.environ.get(
    "YC_BUTTON_LEVEL1_SOURCE",
    str(WORKSPACE / "work/translation/full-build-latest/staging/assets/bin/Data/level1.split0"),
))
LEVEL1_OUTPUT_ROOT = Path(os.environ.get(
    "YC_BUTTON_LEVEL1_OUTPUT_ROOT",
    str(WORKSPACE / "work/translation/level-scene-button-layout-latest/data"),
))

# These are the shared action-button templates used by the runtime-created
# action, loop-action, and upgrade-action buttons.
BUTTON_TEXT_COMPONENTS = (20591, 20593, 20594)

# These are the visible top tabs in level1. They are separate scene objects,
# so changing the prefab alone does not affect their alignment.
TOP_TAB_COMPONENTS = (9159, 9160, 9161, 9162, 9163)

# Static menu headings use the same TMP component, but live in different
# screens. Keep them centered together so the Korean UI does not drift between
# the main, area, party, routine, and popup menus.
MENU_COMPONENT_TEXT = {
    9048: "메인 메뉴",
    9165: "지역",
    9173: "분노 메뉴",
    9195: "그림 메뉴",
    9319: "오만 메뉴",
    9414: "상점 메뉴",
    9602: "상점 메뉴",
    9798: "스토리 메뉴",
    9852: "파티 메뉴",
    9860: "일과 메뉴",
}

BUTTON_FONT_SCALE = 0.965


def make_tmp_node() -> TypeTreeNode:
    generator = TypeTreeGenerator("6000.0.58f2", generator="AssetsTools")
    generator.load_il2cpp(IL2CPP_PATH.read_bytes(), METADATA_PATH.read_bytes())
    nodes = generator.get_nodes("Unity.TextMeshPro", "TMPro.TextMeshProUGUI")
    return TypeTreeNode.from_list(
        [{**item.__dict__, "m_ByteSize": 0, "m_Version": 0} for item in nodes]
    )


def save_single_asset(environment, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="button-layout-", dir=output.parent) as temp_dir:
        environment.save(out_path=temp_dir)
        generated = list(Path(temp_dir).iterdir())
        if len(generated) != 1:
            raise RuntimeError(f"expected one generated asset, found {generated}")
        shutil.move(str(generated[0]), str(output))


def patch_shared1(node: TypeTreeNode) -> None:
    if not SHARED1_SOURCE.is_file():
        raise SystemExit(f"sharedassets1 source not found: {SHARED1_SOURCE}")
    if SHARED1_OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite: {SHARED1_OUTPUT}")

    environment = UnityPy.load(str(SHARED1_SOURCE))
    objects = {reader.path_id: reader for reader in environment.objects}
    changed = 0
    for path_id in BUTTON_TEXT_COMPONENTS:
        reader = objects.get(path_id)
        if reader is None:
            raise RuntimeError(f"missing button TMP component: {path_id}")
        data = reader.parse_as_dict(node=node, check_read=False)
        if data.get("m_text") != "Action":
            raise RuntimeError(f"unexpected button template {path_id}: {data.get('m_text')!r}")
        data["m_fontSize"] = round(float(data["m_fontSize"]) * BUTTON_FONT_SCALE, 3)
        data["m_fontSizeBase"] = round(float(data["m_fontSizeBase"]) * BUTTON_FONT_SCALE, 3)
        if data.get("m_enableAutoSizing"):
            data["m_fontSizeMax"] = data["m_fontSize"]
        reader.save_typetree(data, nodes=node)
        changed += 1

    save_single_asset(environment, SHARED1_OUTPUT)
    print(f"button templates resized: {changed} scale={BUTTON_FONT_SCALE}")
    print(f"sharedassets1 output: {SHARED1_OUTPUT}")


def patch_level1(node: TypeTreeNode) -> None:
    if not LEVEL1_SOURCE.is_file():
        raise SystemExit(f"level1 source not found: {LEVEL1_SOURCE}")
    if LEVEL1_OUTPUT_ROOT.exists():
        raise SystemExit(f"refusing to overwrite: {LEVEL1_OUTPUT_ROOT}")

    environment = UnityPy.load(str(LEVEL1_SOURCE))
    objects = {reader.path_id: reader for reader in environment.objects}
    changed = 0
    for path_id in TOP_TAB_COMPONENTS:
        reader = objects.get(path_id)
        if reader is None:
            raise RuntimeError(f"missing top-tab TMP component: {path_id}")
        data = reader.parse_as_dict(node=node, check_read=False)
        if not isinstance(data.get("m_text"), str):
            raise RuntimeError(f"unexpected top-tab component {path_id}")
        data["m_HorizontalAlignment"] = 2  # TMP HorizontalAlignmentOptions.Center
        reader.save_typetree(data, nodes=node)
        changed += 1

    menu_changed = 0
    for path_id, expected_text in MENU_COMPONENT_TEXT.items():
        reader = objects.get(path_id)
        if reader is None:
            raise RuntimeError(f"missing menu TMP component: {path_id}")
        data = reader.parse_as_dict(node=node, check_read=False)
        current_text = data.get("m_text")
        if path_id == 9860:
            if current_text not in {"루틴 메뉴", "일과 메뉴"}:
                raise RuntimeError(f"unexpected routine menu text: {current_text!r}")
            data["m_text"] = expected_text
        elif current_text != expected_text:
            raise RuntimeError(
                f"unexpected menu component {path_id}: {current_text!r} != {expected_text!r}"
            )
        data["m_HorizontalAlignment"] = 2
        reader.save_typetree(data, nodes=node)
        menu_changed += 1

    LEVEL1_OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="level1-button-layout-", dir=LEVEL1_OUTPUT_ROOT.parent) as temp_dir:
        environment.save(out_path=temp_dir)
        generated = list(Path(temp_dir).iterdir())
        if len(generated) != 1:
            raise RuntimeError(f"expected one generated level1 asset, found {generated}")
        level1_full = Path(temp_dir) / "level1"
        generated[0].rename(level1_full)
        original_sizes = [
            LEVEL1_SOURCE.stat().st_size,
            LEVEL1_SOURCE.with_name("level1.split1").stat().st_size,
        ]
        data = level1_full.read_bytes()
        start = 0
        for index, size in enumerate(original_sizes):
            (LEVEL1_OUTPUT_ROOT / f"level1.split{index}").write_bytes(data[start : start + size])
            start += size
        (LEVEL1_OUTPUT_ROOT / "level1.split2").write_bytes(data[start:])

    print(f"top tabs centered: {changed}")
    print(f"menu headings centered: {menu_changed}")
    print(f"level1 output: {LEVEL1_OUTPUT_ROOT}")


def main() -> None:
    node = make_tmp_node()
    patch_shared1(node)
    patch_level1(node)


if __name__ == "__main__":
    main()
