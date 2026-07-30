#!/usr/bin/env python3
"""Lower short Hangul syllables slightly to remove the floating appearance."""

from __future__ import annotations

import copy
import shutil
import sys
import tempfile
from pathlib import Path

import UnityPy
from TypeTreeGeneratorAPI import TypeTreeGenerator
from UnityPy.helpers.TypeTreeNode import TypeTreeNode


WORKSPACE = Path(__file__).resolve().parents[2]
IL2CPP_PATH = WORKSPACE / "work/your-chronicle-apk/split-extracted/lib/arm64-v8a/libil2cpp.so"
METADATA_PATH = WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data/Managed/Metadata/global-metadata.dat"


def make_node(generator: TypeTreeGenerator) -> TypeTreeNode:
    nodes = generator.get_nodes("Unity.TextMeshPro", "TMPro.TMP_FontAsset")
    return TypeTreeNode.from_list(
        [{**node.__dict__, "m_ByteSize": 0, "m_Version": 0} for node in nodes]
    )


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: patch_hangul_short_metrics.py INPUT_SHAREDASSETS0 OUTPUT_SHAREDASSETS0")
    source = Path(sys.argv[1])
    destination = Path(sys.argv[2])
    if not source.is_file():
        raise SystemExit(f"source not found: {source}")
    if destination.exists():
        raise SystemExit(f"refusing to overwrite existing output: {destination}")

    generator = TypeTreeGenerator("6000.0.58f2", generator="AssetsTools")
    generator.load_il2cpp(IL2CPP_PATH.read_bytes(), METADATA_PATH.read_bytes())
    node = make_node(generator)
    environment = UnityPy.load(str(source))
    reader = next(obj for obj in environment.objects if obj.path_id == 477)
    font = reader.parse_as_dict(node=node, check_read=False)

    glyphs = {entry["m_Index"]: entry for entry in font["m_GlyphTable"]}
    changed = []
    for character in font["m_CharacterTable"]:
        codepoint = int(character["m_Unicode"])
        if not 0xAC00 <= codepoint <= 0xD7A3:
            continue
        if (codepoint - 0xAC00) % 28 != 0:
            continue
        glyph = glyphs[character["m_GlyphIndex"]]
        metrics = glyph["m_Metrics"]
        height = float(metrics["m_Height"])
        if height > 33:
            continue
        old = float(metrics["m_HorizontalBearingY"])
        # Keep the same relative center for short syllables, but lower it by
        # about 1-2 px.  Their widths, advances, atlas pixels and all final
        # consonant glyphs remain unchanged.
        new = round(height / 2.0 + 13.0, 3)
        if new == old:
            continue
        metrics["m_HorizontalBearingY"] = new
        changed.append((chr(codepoint), old, new))

    if not changed:
        raise SystemExit("no short Hangul metrics needed adjustment")
    reader.save_typetree(font, nodes=node)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="hangul-metrics-", dir=destination.parent) as temp_dir:
        environment.save(out_path=temp_dir)
        generated = Path(temp_dir) / next(iter(environment.files)).split("/")[-1]
        if not generated.exists():
            raise SystemExit(f"UnityPy did not create expected asset: {generated}")
        shutil.move(str(generated), str(destination))

    print(f"output: {destination}")
    print(f"short Hangul metrics adjusted: {len(changed)}")
    print("examples:", ", ".join(f"{ch}:{old:g}->{new:g}" for ch, old, new in changed[:12]))


if __name__ == "__main__":
    main()
