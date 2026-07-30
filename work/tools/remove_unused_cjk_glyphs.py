#!/usr/bin/env python3
"""Remove unused CJK glyphs while preserving Japanese kanji and current Hangul."""

from __future__ import annotations

import copy
import csv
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


def make_node(generator: TypeTreeGenerator) -> TypeTreeNode:
    nodes = generator.get_nodes("Unity.TextMeshPro", "TMPro.TMP_FontAsset")
    return TypeTreeNode.from_list(
        [{**node.__dict__, "m_ByteSize": 0, "m_Version": 0} for node in nodes]
    )


def rect_top(image_height: int, rect: dict) -> tuple[int, int, int, int]:
    left = int(rect["m_X"])
    top = image_height - int(rect["m_Y"]) - int(rect["m_Height"])
    return left, top, left + int(rect["m_Width"]), top + int(rect["m_Height"])


def overlaps(first: tuple[int, int, int, int], second: tuple[int, int, int, int]) -> bool:
    return not (
        first[2] <= second[0]
        or second[2] <= first[0]
        or first[3] <= second[1]
        or second[3] <= first[1]
    )


def load_preserved_cjk(workbook: Path) -> set[int]:
    preserved: set[int] = set()
    with workbook.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            preserved.update(
                ord(character)
                for character in row.get("ja", "")
                if 0x4E00 <= ord(character) <= 0x9FFF
            )
    return preserved


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit(
            "usage: remove_unused_cjk_glyphs.py INPUT_SHAREDASSETS0 WORKBOOK OUTPUT_SHAREDASSETS0"
        )

    source = Path(sys.argv[1])
    workbook = Path(sys.argv[2])
    destination = Path(sys.argv[3])
    if not source.is_file():
        raise SystemExit(f"source not found: {source}")
    if not workbook.is_file():
        raise SystemExit(f"workbook not found: {workbook}")
    if destination.exists():
        raise SystemExit(f"refusing to overwrite existing output: {destination}")

    generator = TypeTreeGenerator("6000.0.58f2", generator="AssetsTools")
    generator.load_il2cpp(IL2CPP_PATH.read_bytes(), METADATA_PATH.read_bytes())
    font_node = make_node(generator)
    environment = UnityPy.load(str(source))
    font_reader = next(obj for obj in environment.objects if obj.path_id == 477)
    atlas_reader = next(obj for obj in environment.objects if obj.path_id == 18)
    font = font_reader.parse_as_dict(node=font_node, check_read=False)
    atlas = atlas_reader.read()
    image = atlas.image
    alpha = image.getchannel("A")

    preserved_cjk = load_preserved_cjk(workbook)
    all_characters = font["m_CharacterTable"]
    all_glyphs = {entry["m_Index"]: entry for entry in font["m_GlyphTable"]}

    kept_characters = []
    for entry in all_characters:
        codepoint = int(entry["m_Unicode"])
        is_cjk = 0x4E00 <= codepoint <= 0x9FFF
        if not is_cjk or codepoint in preserved_cjk:
            kept_characters.append(copy.deepcopy(entry))

    kept_glyph_indices = {entry["m_GlyphIndex"] for entry in kept_characters}
    kept_rects = [
        rect_top(image.height, all_glyphs[index]["m_GlyphRect"])
        for index in kept_glyph_indices
        if index in all_glyphs
    ]

    cleared = 0
    for glyph in all_glyphs.values():
        if glyph["m_Index"] in kept_glyph_indices:
            continue
        rect = rect_top(image.height, glyph["m_GlyphRect"])
        if any(overlaps(rect, kept_rect) for kept_rect in kept_rects):
            continue
        alpha.paste(0, rect)
        cleared += 1

    font["m_CharacterTable"] = sorted(
        kept_characters,
        key=lambda entry: (entry["m_Unicode"], entry["m_GlyphIndex"]),
    )
    font["m_GlyphTable"] = [
        copy.deepcopy(glyph)
        for glyph in font["m_GlyphTable"]
        if glyph["m_Index"] in kept_glyph_indices
    ]
    font["m_UsedGlyphRects"] = [
        copy.deepcopy(glyph["m_GlyphRect"]) for glyph in font["m_GlyphTable"]
    ]

    font_reader.save_typetree(font, nodes=font_node)
    blank = Image.new("L", image.size, 0)
    atlas.image = Image.merge("RGBA", (blank, blank, blank, alpha))
    atlas_reader.save_typetree(atlas)

    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cjk-clean-", dir=destination.parent) as temp_dir:
        environment.save(out_path=temp_dir)
        generated = Path(temp_dir) / next(iter(environment.files)).split("/")[-1]
        if not generated.exists():
            raise SystemExit(f"UnityPy did not create expected asset: {generated}")
        shutil.move(str(generated), str(destination))

    removed_cjk = sum(
        0x4E00 <= int(entry["m_Unicode"]) <= 0x9FFF
        and int(entry["m_Unicode"]) not in preserved_cjk
        for entry in all_characters
    )
    print(f"clean output: {destination}")
    print(f"preserved Japanese kanji: {len(preserved_cjk)}")
    print(f"removed CJK characters: {removed_cjk}")
    print(f"cleared atlas glyphs: {cleared}")
    print(f"final characters: {len(font['m_CharacterTable'])}")
    print(f"final glyphs: {len(font['m_GlyphTable'])}")


if __name__ == "__main__":
    main()
