#!/usr/bin/env python3
"""Shorten mobile party status headers without changing their positions."""

from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path

import UnityPy
from TypeTreeGeneratorAPI import TypeTreeGenerator
from UnityPy.helpers.TypeTreeNode import TypeTreeNode


WORKSPACE = Path(__file__).resolve().parents[2]
SOURCE = Path(os.environ.get(
    "YC_LEVEL1_SOURCE",
    str(WORKSPACE / "work/translation/level1-source/level1.assets"),
))
OUTPUT = Path(os.environ.get(
    "YC_LEVEL1_OUTPUT",
    str(WORKSPACE / "work/translation/level1-mobile-status-short-labels/level1.assets"),
))
IL2CPP_PATH = Path(os.environ.get(
    "YC_IL2CPP_PATH",
    str(WORKSPACE / "work/your-chronicle-apk/split-extracted/lib/arm64-v8a/libil2cpp.so"),
))
METADATA_PATH = Path(os.environ.get(
    "YC_METADATA_PATH",
    str(WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data/Managed/Metadata/global-metadata.dat"),
))


HEADER_TARGETS = {
    2827: ("물리\n공격", "물공"),
    2570: ("물리\n방어", "물방"),
    2630: ("마법\n공격", "마공"),
    2916: ("마법\n방어", "마방"),
}


def main() -> None:
    for path in (SOURCE, IL2CPP_PATH, METADATA_PATH):
        if not path.exists():
            raise SystemExit(f"missing input: {path}")

    generator = TypeTreeGenerator("6000.0.58f2", generator="AssetsTools")
    generator.load_il2cpp(IL2CPP_PATH.read_bytes(), METADATA_PATH.read_bytes())
    nodes = generator.get_nodes("Unity.TextMeshPro", "TMPro.TextMeshProUGUI")
    node = TypeTreeNode.from_list(
        [{**item.__dict__, "m_ByteSize": 0, "m_Version": 0} for item in nodes]
    )

    environment = UnityPy.load(str(SOURCE))
    objects = {reader.path_id: reader for reader in environment.objects}
    name_game_object = objects[1745].read()
    name_component = None
    for pair in name_game_object.m_Component:
        component = objects.get(pair.component.path_id)
        if component is None or component.type.name != "MonoBehaviour":
            continue
        try:
            candidate = component.parse_as_dict(node=node, check_read=False)
        except Exception:
            continue
        if candidate.get("m_text") == "이름":
            name_component = candidate
            break
    if name_component is None:
        raise RuntimeError("could not locate mobile Name header TMP component")
    name_size = name_component["m_fontSize"]
    name_base_size = name_component["m_fontSizeBase"]
    name_line_spacing = name_component["m_lineSpacing"]

    changed = 0
    for game_object_id, (expected, replacement) in HEADER_TARGETS.items():
        game_object = objects[game_object_id].read()
        found = False
        for pair in game_object.m_Component:
            component = objects.get(pair.component.path_id)
            if component is None or component.type.name != "MonoBehaviour":
                continue
            try:
                data = component.parse_as_dict(node=node, check_read=False)
            except Exception:
                continue
            if data.get("m_text") != expected:
                continue
            data["m_text"] = replacement
            data["m_fontSize"] = name_size
            data["m_fontSizeBase"] = name_base_size
            data["m_lineSpacing"] = name_line_spacing
            data["m_enableAutoSizing"] = 0
            component.save_typetree(data, nodes=node)
            print(f"header {expected!r} -> {replacement!r}, font={name_size}")
            changed += 1
            found = True
            break
        if not found:
            raise RuntimeError(f"header target not found: {game_object_id} {expected!r}")

    if changed != len(HEADER_TARGETS):
        raise RuntimeError(f"expected {len(HEADER_TARGETS)} headers, changed {changed}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="level1-header-", dir=OUTPUT.parent) as temp_dir:
        environment.save(out_path=temp_dir)
        generated = Path(temp_dir) / next(iter(environment.files)).split("/")[-1]
        if not generated.exists():
            raise RuntimeError(f"UnityPy did not create expected output: {generated}")
        shutil.move(str(generated), str(OUTPUT))
    print(f"patched mobile status headers: {changed}")
    print(f"header positions untouched; output: {OUTPUT}")


if __name__ == "__main__":
    main()
