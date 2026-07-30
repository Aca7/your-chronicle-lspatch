#!/usr/bin/env python3
"""Slightly enlarge short Hangul glyphs and align their visual center."""

from __future__ import annotations

import copy
import shutil
import sys
import tempfile
from pathlib import Path

import UnityPy
from PIL import Image
from TypeTreeGeneratorAPI import TypeTreeGenerator
from UnityPy.helpers.TypeTreeNode import TypeTreeNode


WORKSPACE = Path(__file__).resolve().parents[2]
IL2CPP_PATH = WORKSPACE / "work/your-chronicle-apk/split-extracted/lib/arm64-v8a/libil2cpp.so"
METADATA_PATH = WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data/Managed/Metadata/global-metadata.dat"
SCALE_Y = 1.10
CENTER_LINE = 13.5


def make_node(generator: TypeTreeGenerator) -> TypeTreeNode:
    nodes = generator.get_nodes("Unity.TextMeshPro", "TMPro.TMP_FontAsset")
    return TypeTreeNode.from_list(
        [{**node.__dict__, "m_ByteSize": 0, "m_Version": 0} for node in nodes]
    )


def rect_top(image_height: int, rect: dict) -> tuple[int, int, int, int]:
    left = int(rect["m_X"])
    top = image_height - int(rect["m_Y"]) - int(rect["m_Height"])
    return left, top, left + int(rect["m_Width"]), top + int(rect["m_Height"])


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: patch_hangul_short_size.py INPUT_SHAREDASSETS0 OUTPUT_SHAREDASSETS0")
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
    font_reader = next(obj for obj in environment.objects if obj.path_id == 477)
    atlas_reader = next(obj for obj in environment.objects if obj.path_id == 18)
    font = font_reader.parse_as_dict(node=node, check_read=False)
    atlas = atlas_reader.read()
    image = atlas.image
    alpha = image.getchannel("A")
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
        old_height = float(metrics["m_Height"])
        if old_height > 33:
            continue

        rect = glyph["m_GlyphRect"]
        left, top, right, bottom = rect_top(image.height, rect)
        crop = alpha.crop((left, top, right, bottom))
        source_height = max(1, round(crop.height / SCALE_Y))
        resized = crop.resize((crop.width, source_height), Image.Resampling.LANCZOS)
        canvas = Image.new("L", crop.size, 0)
        paste_top = (crop.height - source_height) // 2
        canvas.paste(resized, (0, paste_top))
        alpha.paste(canvas, (left, top))
        metrics["m_Height"] = round(old_height * SCALE_Y, 3)
        metrics["m_HorizontalBearingY"] = round(
            metrics["m_Height"] / 2.0 + CENTER_LINE, 3
        )
        changed.append((chr(codepoint), old_height, metrics["m_Height"]))

    if not changed:
        raise SystemExit("no short Hangul glyphs needed adjustment")

    font_reader.save_typetree(font, nodes=node)
    blank = Image.new("L", image.size, 0)
    atlas.image = Image.merge("RGBA", (blank, blank, blank, alpha))
    atlas_reader.save_typetree(atlas)

    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="hangul-size-", dir=destination.parent) as temp_dir:
        environment.save(out_path=temp_dir)
        generated = Path(temp_dir) / next(iter(environment.files)).split("/")[-1]
        if not generated.exists():
            raise SystemExit(f"UnityPy did not create expected asset: {generated}")
        shutil.move(str(generated), str(destination))

    print(f"output: {destination}")
    print(f"short Hangul glyphs enlarged: {len(changed)} scale_y={SCALE_Y}")
    print("examples:", ", ".join(f"{ch}:{old:g}->{new:g}" for ch, old, new in changed[:12]))


if __name__ == "__main__":
    main()
