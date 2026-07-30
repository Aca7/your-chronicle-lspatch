#!/usr/bin/env python3
"""Center only the mobile party skill-value text components."""

from __future__ import annotations

import os
from pathlib import Path

import UnityPy
from TypeTreeGeneratorAPI import TypeTreeGenerator
from UnityPy.helpers.TypeTreeNode import TypeTreeNode


WORKSPACE = Path(__file__).resolve().parents[2]
SOURCE = Path(os.environ.get(
    "YC_SHARED1_SOURCE",
    str(WORKSPACE / "work/translation/sharedassets1-source/sharedassets1.assets"),
))
OUTPUT = Path(os.environ.get(
    "YC_SHARED1_OUTPUT",
    str(WORKSPACE / "work/translation/sharedassets1-party-skill-values-centered/sharedassets1.assets"),
))
IL2CPP_PATH = Path(os.environ.get(
    "YC_IL2CPP_PATH",
    str(WORKSPACE / "work/your-chronicle-apk/split-extracted/lib/arm64-v8a/libil2cpp.so"),
))
METADATA_PATH = Path(os.environ.get(
    "YC_METADATA_PATH",
    str(WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data/Managed/Metadata/global-metadata.dat"),
))


# These are the four runtime value labels below the mobile party skill headers:
# party DefaultSkill/PreferredSkill and the matching reserve values.
TARGETS = {
    16252: "party DefaultSkill",
    19357: "party PreferredSkill",
    16255: "reserve DefaultSkill",
    19360: "reserve PreferredSkill",
}

RESERVE_VERTICAL_PAIRS = {
    8754: 8751,   # reserve SkillText parent <- party SkillText parent
    12961: 12958, # reserve DefaultSkill <- party DefaultSkill
    8806: 8803,   # reserve PreferredSkill <- party PreferredSkill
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
    changed = 0
    for path_id, label in TARGETS.items():
        reader = objects.get(path_id)
        if reader is None:
            raise RuntimeError(f"missing target component {path_id} ({label})")
        data = reader.parse_as_dict(node=node, check_read=False)
        text = str(data.get("m_text", ""))
        if not text:
            raise RuntimeError(f"target component {path_id} ({label}) has empty value text")
        data["m_HorizontalAlignment"] = 2  # TMP HorizontalAlignmentOptions.Center
        # Reserve prefabs retain the legacy field; clear its left alignment so
        # it cannot override the modern TMP alignment at runtime.
        if path_id in {16255, 19360}:
            data["m_textAlignment"] = 65535
            data["m_VerticalAlignment"] = 512  # TMP VerticalAlignmentOptions.Middle
        reader.save_typetree(data, nodes=node)
        changed += 1
        print(f"centered {label}: path_id={path_id}, text={text!r}")

    vertical_changed = 0
    for reserve_id, party_id in RESERVE_VERTICAL_PAIRS.items():
        reserve_reader = objects.get(reserve_id)
        party_reader = objects.get(party_id)
        if reserve_reader is None or party_reader is None:
            raise RuntimeError(f"missing vertical pair {reserve_id} <- {party_id}")
        reserve = reserve_reader.read()
        party = party_reader.read()
        reserve.m_AnchoredPosition.y = party.m_AnchoredPosition.y
        reserve.m_SizeDelta.y = party.m_SizeDelta.y
        reserve.m_AnchorMin.y = party.m_AnchorMin.y
        reserve.m_AnchorMax.y = party.m_AnchorMax.y
        reserve.m_Pivot.y = party.m_Pivot.y
        reserve_reader.save_typetree(reserve)
        vertical_changed += 1

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    environment.save(out_path=str(OUTPUT.parent))
    generated = OUTPUT.parent / next(iter(environment.files)).split("/")[-1]
    if generated != OUTPUT and generated.exists():
        generated.replace(OUTPUT)
    print(f"centered party skill values: {changed}")
    print(f"centered reserve skill value boxes vertically: {vertical_changed}")
    print(f"output: {OUTPUT}")


if __name__ == "__main__":
    main()
