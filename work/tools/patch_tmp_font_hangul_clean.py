#!/usr/bin/env python3
"""Rebuild the Korean fallback TMP font without stale CJK/Hangul glyphs."""

from __future__ import annotations

import copy
import csv
import math
import os
import shutil
import tempfile
from pathlib import Path

import UnityPy
from PIL import Image, ImageDraw, ImageFont
from TypeTreeGeneratorAPI import TypeTreeGenerator
from UnityPy.helpers.TypeTreeNode import TypeTreeNode


WORKSPACE = Path(__file__).resolve().parents[2]
IL2CPP_PATH = Path(os.environ.get(
    "YC_IL2CPP_PATH",
    str(WORKSPACE / "work/your-chronicle-apk/split-extracted/lib/arm64-v8a/libil2cpp.so"),
))
METADATA_PATH = Path(os.environ.get(
    "YC_METADATA_PATH",
    str(WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data/Managed/Metadata/global-metadata.dat"),
))


def make_node(generator: TypeTreeGenerator) -> TypeTreeNode:
    nodes = generator.get_nodes("Unity.TextMeshPro", "TMPro.TMP_FontAsset")
    return TypeTreeNode.from_list(
        [{**node.__dict__, "m_ByteSize": 0, "m_Version": 0} for node in nodes]
    )


def rect_top(image_height: int, rect: dict) -> tuple[int, int, int, int]:
    left = int(rect["m_X"])
    top = image_height - int(rect["m_Y"]) - int(rect["m_Height"])
    right = left + int(rect["m_Width"])
    bottom = top + int(rect["m_Height"])
    return left, top, right, bottom


def overlaps(first: tuple[int, int, int, int], second: tuple[int, int, int, int]) -> bool:
    return not (
        first[2] <= second[0]
        or second[2] <= first[0]
        or first[3] <= second[1]
        or second[3] <= first[1]
    )


def make_sdf(character: str, width: int, height: int, font: ImageFont.FreeTypeFont):
    bbox = font.getbbox(character)
    mask = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(mask)
    pad = int(os.environ.get("YC_HANGUL_SDF_PAD", "2"))
    draw.text((pad - bbox[0], pad - bbox[1]), character, font=font, fill=255)

    pixels = list(mask.getdata())
    inside = [value >= 128 for value in pixels]
    spread = 4.0

    def distance_to(target_inside: bool):
        infinity = spread + 8.0
        distances = [0.0 if value != target_inside else infinity for value in inside]
        diagonal = math.sqrt(2.0)
        for y in range(height):
            for x in range(width):
                index = y * width + x
                best = distances[index]
                if x:
                    best = min(best, distances[index - 1] + 1.0)
                if y:
                    best = min(best, distances[index - width] + 1.0)
                    if x:
                        best = min(best, distances[index - width - 1] + diagonal)
                    if x + 1 < width:
                        best = min(best, distances[index - width + 1] + diagonal)
                distances[index] = best
        for y in range(height - 1, -1, -1):
            for x in range(width - 1, -1, -1):
                index = y * width + x
                best = distances[index]
                if x + 1 < width:
                    best = min(best, distances[index + 1] + 1.0)
                if y + 1 < height:
                    best = min(best, distances[index + width] + 1.0)
                    if x + 1 < width:
                        best = min(best, distances[index + width + 1] + diagonal)
                    if x:
                        best = min(best, distances[index + width - 1] + diagonal)
                distances[index] = best
        return distances

    inside_distance = distance_to(True)
    outside_distance = distance_to(False)
    output = []
    for index, value in enumerate(inside):
        distance = min(
            inside_distance[index] if value else outside_distance[index],
            spread,
        )
        level = 128 + (distance / spread) * 127 if value else 128 - (distance / spread) * 127
        output.append(max(0, min(255, round(level))))
    sdf = Image.new("L", (width, height))
    sdf.putdata(output)

    ascent, _ = font.getmetrics()
    metrics = {
        "m_Width": float(bbox[2] - bbox[0]),
        "m_Height": float(bbox[3] - bbox[1]),
        "m_HorizontalBearingX": float(bbox[0]),
        "m_HorizontalBearingY": float(ascent - bbox[1]),
        "m_HorizontalAdvance": float(font.getlength(character)),
    }
    # Pillow's bbox height differs between Hangul syllables with/without a
    # final consonant.  Use one common visual bottom so TMP's baseline does
    # not make short syllables such as 효/초/로/크 float upward.
    metrics["m_HorizontalBearingY"] = metrics["m_Height"] - 5.0
    return sdf, metrics


def load_characters(workbook: Path) -> list[str]:
    characters: list[str] = []
    with workbook.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            characters.extend(
                character
                for character in row.get("ko", "")
                if (
                    "가" <= character <= "힣"
                    or 0x3131 <= ord(character) <= 0x3163
                    or 0x1100 <= ord(character) <= 0x11FF
                )
            )
    # Keep standalone compatibility jamo available for labels, placeholders,
    # and user-entered text even when the workbook only uses composed syllables.
    characters.extend(chr(codepoint) for codepoint in range(0x3131, 0x3164))
    return list(dict.fromkeys(characters))


def main() -> None:
    if len(os.sys.argv) != 3:
        raise SystemExit("usage: patch_tmp_font_hangul_clean.py INPUT_SHAREDASSETS0 OUTPUT_SHAREDASSETS0")
    source = Path(os.sys.argv[1])
    destination = Path(os.sys.argv[2])
    workbook = Path(os.environ.get(
        "YC_HANGUL_SOURCE_WORKBOOK",
        str(WORKSPACE / "work/translation/translation_workbook.final.csv"),
    ))
    font_path = os.environ.get("YC_HANGUL_FONT", "/System/Library/Fonts/AppleSDGothicNeo.ttc")
    font_index = int(os.environ.get("YC_HANGUL_FONT_INDEX", "0"))
    # The existing atlas cells are sized for the previously tested 40px
    # rasterization.  43px exceeds the available 41px cells and is clipped.
    font_size = int(os.environ.get("YC_HANGUL_FONT_SIZE", "40"))

    if not source.is_file():
        raise SystemExit(f"source not found: {source}")
    if not workbook.is_file():
        raise SystemExit(f"workbook not found: {workbook}")
    if destination.exists():
        raise SystemExit(f"refusing to overwrite existing output: {destination}")

    characters = load_characters(workbook)
    source_font = ImageFont.truetype(font_path, font_size, index=font_index)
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

    all_characters = font["m_CharacterTable"]
    all_glyphs = {entry["m_Index"]: entry for entry in font["m_GlyphTable"]}
    glyph_references: dict[int, list[dict]] = {}
    for entry in all_characters:
        glyph_references.setdefault(entry["m_GlyphIndex"], []).append(entry)

    desired = set(ord(character) for character in characters)
    # Keep Latin, numbers, punctuation, symbols and any non-CJK fallback chars.
    # Existing Hangul is rebuilt below, and all CJK entries are removed.
    kept_character_entries = [
        copy.deepcopy(entry)
        for entry in all_characters
        if not (0x4E00 <= entry["m_Unicode"] <= 0x9FFF)
        and not (0xAC00 <= entry["m_Unicode"] <= 0xD7A3)
    ]
    kept_glyph_indices = {entry["m_GlyphIndex"] for entry in kept_character_entries}
    preserved_rects = [
        rect_top(image.height, all_glyphs[index]["m_GlyphRect"])
        for index in kept_glyph_indices
        if index in all_glyphs
    ]

    # Remove every old CJK/Hangul bitmap, but never erase a glyph shared by a
    # character we kept (for example punctuation or Latin symbols).
    cleared_rects = 0
    for entry in all_characters:
        codepoint = entry["m_Unicode"]
        if not (0x4E00 <= codepoint <= 0x9FFF or 0xAC00 <= codepoint <= 0xD7A3):
            continue
        glyph = all_glyphs[entry["m_GlyphIndex"]]
        rect = rect_top(image.height, glyph["m_GlyphRect"])
        if entry["m_GlyphIndex"] in kept_glyph_indices:
            continue
        alpha.paste(0, rect)
        cleared_rects += 1

    candidates = []
    for entry in all_characters:
        codepoint = entry["m_Unicode"]
        if not 0x4E00 <= codepoint <= 0x9FFF:
            continue
        glyph_index = entry["m_GlyphIndex"]
        if glyph_index in kept_glyph_indices or len(glyph_references[glyph_index]) != 1:
            continue
        glyph = all_glyphs[glyph_index]
        rect = rect_top(image.height, glyph["m_GlyphRect"])
        if any(overlaps(rect, preserved) for preserved in preserved_rects):
            continue
        candidates.append((glyph["m_GlyphRect"]["m_Width"] * glyph["m_GlyphRect"]["m_Height"], entry))
    if len(candidates) < len(characters):
        raise SystemExit(f"not enough clean CJK slots: need {len(characters)}, have {len(candidates)}")

    available = sorted(candidates, key=lambda item: (item[0], item[1]["m_Unicode"]))
    new_character_entries = []
    new_glyph_indices = set()
    for character in characters:
        bbox = source_font.getbbox(character)
        pad = int(os.environ.get("YC_HANGUL_SDF_PAD", "2"))
        needed_width = bbox[2] - bbox[0] + pad * 2
        needed_height = bbox[3] - bbox[1] + pad * 2
        fitting = [
            item for item in available
            if item[1]["m_GlyphIndex"] not in new_glyph_indices
            and all_glyphs[item[1]["m_GlyphIndex"]]["m_GlyphRect"]["m_Width"] >= needed_width
            and all_glyphs[item[1]["m_GlyphIndex"]]["m_GlyphRect"]["m_Height"] >= needed_height
        ]
        if not fitting:
            raise SystemExit(f"no clean CJK slot for {character!r} ({needed_width}x{needed_height})")
        _, source_entry = min(fitting, key=lambda item: (item[0], item[1]["m_Unicode"]))
        glyph_index = source_entry["m_GlyphIndex"]
        new_glyph_indices.add(glyph_index)
        new_entry = copy.deepcopy(source_entry)
        new_entry["m_Unicode"] = ord(character)
        new_entry["m_Scale"] = 1.0
        new_character_entries.append(new_entry)

        glyph = all_glyphs[glyph_index]
        rect_data = glyph["m_GlyphRect"]
        sdf, metrics = make_sdf(character, rect_data["m_Width"], rect_data["m_Height"], source_font)
        alpha.paste(sdf, (rect_data["m_X"], image.height - rect_data["m_Y"] - rect_data["m_Height"]))
        glyph["m_Metrics"] = metrics

    final_glyph_indices = kept_glyph_indices | new_glyph_indices
    font["m_GlyphTable"] = [
        copy.deepcopy(glyph)
        for glyph in font["m_GlyphTable"]
        if glyph["m_Index"] in final_glyph_indices
    ]
    font["m_CharacterTable"] = sorted(
        kept_character_entries + new_character_entries,
        key=lambda entry: (entry["m_Unicode"], entry["m_GlyphIndex"]),
    )
    font["m_UsedGlyphRects"] = [
        copy.deepcopy(glyph["m_GlyphRect"])
        for glyph in font["m_GlyphTable"]
    ]

    font_reader.save_typetree(font, nodes=font_node)
    blank = Image.new("L", image.size, 0)
    atlas.image = Image.merge("RGBA", (blank, blank, blank, alpha))
    atlas_reader.save_typetree(atlas)

    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="font-clean-", dir=destination.parent) as temp_dir:
        environment.save(out_path=temp_dir)
        generated = Path(temp_dir) / next(iter(environment.files)).split("/")[-1]
        if not generated.exists():
            raise SystemExit(f"UnityPy did not create expected asset: {generated}")
        shutil.move(str(generated), str(destination))

    print(f"clean font output: {destination}")
    print(f"kept non-CJK characters: {len(kept_character_entries)}")
    print(f"rebuilt Hangul characters: {len(new_character_entries)}")
    print(f"removed CJK/Hangul atlas rects: {cleared_rects}")
    print(f"final glyphs: {len(font['m_GlyphTable'])}")


if __name__ == "__main__":
    main()
