#!/usr/bin/env python3
"""Rebuild all Korean glyphs into common square TMP atlas cells."""

from __future__ import annotations

import copy
import csv
import os
import shutil
import sys
import tempfile
from pathlib import Path

import UnityPy
from PIL import Image, ImageFont
from TypeTreeGeneratorAPI import TypeTreeGenerator
from UnityPy.helpers.TypeTreeNode import TypeTreeNode


WORKSPACE = Path(__file__).resolve().parents[2]
IL2CPP_PATH = WORKSPACE / "work/your-chronicle-apk/split-extracted/lib/arm64-v8a/libil2cpp.so"
METADATA_PATH = WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data/Managed/Metadata/global-metadata.dat"
FONT_PATH = WORKSPACE / "work/fonts/naver/nanum-barun-gothic/files/NanumBarunGothic.ttf"
CELL_SIZE = 41
METRIC_WIDTH = 40.0
METRIC_HEIGHT = 40.0
METRIC_BEARING_X = 0.5
METRIC_BEARING_Y = 33.0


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


def load_workbook_chars(workbook: Path) -> tuple[list[str], set[int]]:
    korean: list[str] = []
    japanese_kanji: set[int] = set()
    with workbook.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            korean.extend(character for character in row.get("ko", "") if "가" <= character <= "힣")
            japanese_kanji.update(
                ord(character)
                for character in row.get("ja", "")
                if 0x4E00 <= ord(character) <= 0x9FFF
            )
    return list(dict.fromkeys(korean)), japanese_kanji


def make_sdf(character: str, width: int, height: int, font: ImageFont.FreeTypeFont):
    # Reuse the established SDF generator with a common square cell.  The
    # bitmap is centered in the cell; TMP receives one common metric below.
    os.environ["YC_HANGUL_UNIFORM_CELL"] = "1"
    os.environ["YC_HANGUL_CELL_SIZE"] = str(CELL_SIZE)
    from patch_tmp_font_hangul import make_sdf as generate_sdf

    sdf, _ = generate_sdf(character, width, height, font)
    return sdf


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit(
            "usage: rebuild_hangul_uniform.py INPUT_SHAREDASSETS0 WORKBOOK OUTPUT_SHAREDASSETS0"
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

    korean, japanese_kanji = load_workbook_chars(workbook)
    font = ImageFont.truetype(str(FONT_PATH), 40)
    generator = TypeTreeGenerator("6000.0.58f2", generator="AssetsTools")
    generator.load_il2cpp(IL2CPP_PATH.read_bytes(), METADATA_PATH.read_bytes())
    font_node = make_node(generator)
    environment = UnityPy.load(str(source))
    font_reader = next(obj for obj in environment.objects if obj.path_id == 477)
    atlas_reader = next(obj for obj in environment.objects if obj.path_id == 18)
    font_data = font_reader.parse_as_dict(node=font_node, check_read=False)
    atlas = atlas_reader.read()
    image = atlas.image
    alpha = image.getchannel("A")

    all_characters = font_data["m_CharacterTable"]
    all_glyphs = {entry["m_Index"]: entry for entry in font_data["m_GlyphTable"]}
    glyph_refs: dict[int, list[dict]] = {}
    for entry in all_characters:
        glyph_refs.setdefault(entry["m_GlyphIndex"], []).append(entry)

    kept_characters = [
        copy.deepcopy(entry)
        for entry in all_characters
        if not (0x4E00 <= int(entry["m_Unicode"]) <= 0x9FFF)
        or int(entry["m_Unicode"]) in japanese_kanji
    ]
    kept_glyph_indices = {entry["m_GlyphIndex"] for entry in kept_characters}
    kept_rects = [
        rect_top(image.height, all_glyphs[index]["m_GlyphRect"])
        for index in kept_glyph_indices
        if index in all_glyphs
    ]

    candidates = []
    for entry in all_characters:
        codepoint = int(entry["m_Unicode"])
        if not 0x4E00 <= codepoint <= 0x9FFF:
            continue
        if codepoint in japanese_kanji:
            continue
        if entry["m_GlyphIndex"] in kept_glyph_indices:
            continue
        if len(glyph_refs[entry["m_GlyphIndex"]]) != 1:
            continue
        rect = all_glyphs[entry["m_GlyphIndex"]]["m_GlyphRect"]
        if int(rect["m_Width"]) < CELL_SIZE or int(rect["m_Height"]) < CELL_SIZE:
            continue
        candidates.append((int(rect["m_Width"]) * int(rect["m_Height"]), entry))
    if len(candidates) < len(korean):
        raise SystemExit(f"not enough square CJK slots: need {len(korean)}, have {len(candidates)}")

    selected = [entry for _, entry in sorted(candidates, key=lambda item: (item[0], item[1]["m_Unicode"]))[: len(korean)]]
    new_characters = []
    new_glyph_indices = set()
    for character, source_entry in zip(korean, selected):
        glyph_index = source_entry["m_GlyphIndex"]
        new_glyph_indices.add(glyph_index)
        entry = copy.deepcopy(source_entry)
        entry["m_Unicode"] = ord(character)
        entry["m_Scale"] = 1.0
        new_characters.append(entry)
        glyph = all_glyphs[glyph_index]
        rect = glyph["m_GlyphRect"]
        width = int(rect["m_Width"])
        height = int(rect["m_Height"])
        sdf = make_sdf(character, width, height, font)
        left, top, _, _ = rect_top(image.height, rect)
        alpha.paste(sdf, (left, top))
        glyph["m_Metrics"] = {
            "m_Width": METRIC_WIDTH,
            "m_Height": METRIC_HEIGHT,
            "m_HorizontalBearingX": METRIC_BEARING_X,
            "m_HorizontalBearingY": METRIC_BEARING_Y,
            "m_HorizontalAdvance": float(font.getlength(character)),
        }

    for glyph in all_glyphs.values():
        if glyph["m_Index"] in kept_glyph_indices or glyph["m_Index"] in new_glyph_indices:
            continue
        rect = rect_top(image.height, glyph["m_GlyphRect"])
        if any(overlaps(rect, kept) for kept in kept_rects):
            continue
        alpha.paste(0, rect)

    final_glyph_indices = kept_glyph_indices | new_glyph_indices
    font_data["m_CharacterTable"] = sorted(
        kept_characters + new_characters,
        key=lambda entry: (entry["m_Unicode"], entry["m_GlyphIndex"]),
    )
    font_data["m_GlyphTable"] = [
        copy.deepcopy(glyph)
        for glyph in font_data["m_GlyphTable"]
        if glyph["m_Index"] in final_glyph_indices
    ]
    font_data["m_UsedGlyphRects"] = [
        copy.deepcopy(glyph["m_GlyphRect"]) for glyph in font_data["m_GlyphTable"]
    ]
    font_reader.save_typetree(font_data, nodes=font_node)
    blank = Image.new("L", image.size, 0)
    atlas.image = Image.merge("RGBA", (blank, blank, blank, alpha))
    atlas_reader.save_typetree(atlas)

    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="hangul-uniform-", dir=destination.parent) as temp_dir:
        environment.save(out_path=temp_dir)
        generated = Path(temp_dir) / next(iter(environment.files)).split("/")[-1]
        if not generated.exists():
            raise SystemExit(f"UnityPy did not create expected asset: {generated}")
        shutil.move(str(generated), str(destination))

    print(f"output: {destination}")
    print(f"Korean characters: {len(korean)}")
    print(f"preserved Japanese kanji: {len(japanese_kanji)}")
    print(f"common cell: {CELL_SIZE}x{CELL_SIZE}")
    print(f"common metrics: width={METRIC_WIDTH:g} height={METRIC_HEIGHT:g} bearingY={METRIC_BEARING_Y:g}")
    print(f"final characters: {len(font_data['m_CharacterTable'])}")
    print(f"final glyphs: {len(font_data['m_GlyphTable'])}")


if __name__ == "__main__":
    main()
