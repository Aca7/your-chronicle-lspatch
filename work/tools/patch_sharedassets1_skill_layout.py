#!/usr/bin/env python3
"""Patch party and reserve skill columns in sharedassets1."""

from __future__ import annotations

import os
from pathlib import Path

import UnityPy
from TypeTreeGeneratorAPI import TypeTreeGenerator
from UnityPy.helpers.TypeTreeNode import TypeTreeNode


WORKSPACE = Path(__file__).resolve().parents[2]
SOURCE = Path(os.environ.get(
    "YC_SHARED1_SOURCE",
    str(WORKSPACE / "work/translation/full-textassets-patched-data-nanum-repacked-fixed-language-ko/data/sharedassets1.assets"),
))
OUTPUT = Path(os.environ.get(
    "YC_SHARED1_OUTPUT",
    str(WORKSPACE / "work/translation/sharedassets1-skill-centered/sharedassets1.assets"),
))
IL2CPP_PATH = Path(os.environ.get(
    "YC_IL2CPP_PATH",
    str(WORKSPACE / "work/your-chronicle-apk/split-extracted/lib/arm64-v8a/libil2cpp.so"),
))
METADATA_PATH = Path(os.environ.get(
    "YC_METADATA_PATH",
    str(WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data/Managed/Metadata/global-metadata.dat"),
))


def main() -> None:
    generator = TypeTreeGenerator("6000.0.58f2", generator="AssetsTools")
    generator.load_il2cpp(IL2CPP_PATH.read_bytes(), METADATA_PATH.read_bytes())
    nodes = generator.get_nodes("Unity.TextMeshPro", "TMPro.TextMeshProUGUI")
    node = TypeTreeNode.from_list(
        [{**item.__dict__, "m_ByteSize": 0, "m_Version": 0} for item in nodes]
    )

    environment = UnityPy.load(str(SOURCE))
    # Both the desktop and mobile party prefabs are present. Patch both because
    # Unity selects between them at runtime depending on the device layout.
    # These four component IDs were identified from the two AllyParty prefabs;
    # addressing them directly avoids parsing every MonoBehaviour in the file.
    target_components = [
        16252, 16253, 19357, 19358,  # AllyParty, mobile and regular
        16254, 16255, 19359, 19360,  # AllyReserve, regular and mobile
    ]
    changed = 0
    for path_id in target_components:
        reader = next(item for item in environment.objects if item.path_id == path_id)
        data = reader.parse_as_dict(node=node, check_read=False)
        data["m_HorizontalAlignment"] = 2  # TMP HorizontalAlignmentOptions.Center
        # Reserve templates retain the legacy TextAlignmentOptions field as
        # well; its original value is Left and overrides the modern field at
        # runtime.  Use the same serialized legacy value as AllyParty.
        if path_id in {16254, 16255, 19359, 19360}:
            data["m_textAlignment"] = 65535
            data["m_VerticalAlignment"] = 512  # TMP VerticalAlignmentOptions.Middle
        reader.save_typetree(data, nodes=node)
        changed += 1

    # AllyReserve keeps these TMP style/layout cache fields at their prefab
    # defaults while the matching AllyParty components have populated values.
    # Copy only the reserve-side fields; do not change text, font references,
    # or any AllyParty object.
    reserve_style_pairs = {
        16254: 16253,  # regular DefaultSkill
        16255: 16252,  # mobile DefaultSkill
        19359: 19358,  # regular PreferredSkill
        19360: 19357,  # mobile PreferredSkill
    }
    style_fields_changed = 0
    for reserve_id, party_id in reserve_style_pairs.items():
        reserve_reader = next(item for item in environment.objects if item.path_id == reserve_id)
        party_reader = next(item for item in environment.objects if item.path_id == party_id)
        reserve = reserve_reader.parse_as_dict(node=node, check_read=False)
        party = party_reader.parse_as_dict(node=node, check_read=False)
        # This second save must preserve the alignment patch made above;
        # parse_as_dict reads the original object again.
        reserve["m_HorizontalAlignment"] = 2
        reserve["m_VerticalAlignment"] = 512
        reserve["m_textAlignment"] = 65535
        for field in ("m_TextStyleHashCode", "m_TextWrappingMode", "m_ActiveFontFeatures"):
            reserve[field] = party[field]
        reserve_reader.save_typetree(reserve, nodes=node)
        style_fields_changed += 1

    # The General skill tab is instantiated from this shared template.  The
    # translation table already contains "일반", but this template's default
    # TMP text was still the placeholder "Tab" and the runtime exposed it as
    # General on the party skill screen.
    general_label_reader = next(item for item in environment.objects if item.path_id == 18723)
    general_label = general_label_reader.parse_as_dict(node=node, check_read=True)
    if general_label.get("m_text") not in {"Tab", "General", "일반"}:
        raise RuntimeError(f"unexpected General label template text: {general_label.get('m_text')!r}")
    general_label["m_text"] = "일반"
    general_label_reader.save_typetree(general_label, nodes=node)

    objects = {reader.path_id: reader for reader in environment.objects}
    # AllyReserve's mobile text hierarchy has a compressed vertical box.  Copy
    # only the vertical RectTransform fields from the matching AllyParty
    # objects; all horizontal coordinates and pivots remain reserve-specific.
    reserve_vertical_pairs = {
        8754: 8751,   # reserve SkillText parent <- party SkillText parent
        12961: 12958, # reserve DefaultSkill <- party DefaultSkill
        8806: 8803,   # reserve PreferredSkill <- party PreferredSkill
    }
    vertical_rects_changed = 0
    for reserve_id, party_id in reserve_vertical_pairs.items():
        reserve = objects[reserve_id].read()
        party = objects[party_id].read()
        reserve.m_AnchoredPosition.y = party.m_AnchoredPosition.y
        reserve.m_SizeDelta.y = party.m_SizeDelta.y
        reserve.m_AnchorMin.y = party.m_AnchorMin.y
        reserve.m_AnchorMax.y = party.m_AnchorMax.y
        reserve.m_Pivot.y = party.m_Pivot.y
        objects[reserve_id].save_typetree(reserve)
        vertical_rects_changed += 1

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    environment.save(out_path=str(OUTPUT.parent))
    generated = OUTPUT.parent / next(iter(environment.files)).split("/")[-1]
    if generated != OUTPUT and generated.exists():
        generated.replace(OUTPUT)
    print(f"centered skill text components: {changed}")
    print(f"matched reserve TMP style fields: {style_fields_changed}")
    print("patched General skill tab text: 일반")
    print(f"matched reserve vertical rects: {vertical_rects_changed}")
    print(f"output: {OUTPUT}")


if __name__ == "__main__":
    main()
