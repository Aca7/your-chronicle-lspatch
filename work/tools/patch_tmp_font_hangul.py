#!/usr/bin/env python3

import math
import os
import sys
import csv
from pathlib import Path

import UnityPy
from PIL import Image, ImageDraw, ImageFont
from TypeTreeGeneratorAPI import TypeTreeGenerator
from UnityPy.helpers.TypeTreeNode import TypeTreeNode


def make_node(generator, assembly, fullname):
    raw = generator.get_nodes(assembly, fullname)
    return TypeTreeNode.from_list(
        [{**node.__dict__, "m_ByteSize": 0, "m_Version": 0} for node in raw]
    )


def make_sdf(character, width, height, font):
    bbox = font.getbbox(character)
    mask = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(mask)
    pad = int(os.environ.get("YC_HANGUL_SDF_PAD", "2"))
    if os.environ.get("YC_HANGUL_UNIFORM_CELL") == "1":
        draw_position = (
            (width - (bbox[2] - bbox[0])) // 2 - bbox[0],
            (height - (bbox[3] - bbox[1])) // 2 - bbox[1],
        )
    else:
        draw_position = (pad - bbox[0], pad - bbox[1])
    draw.text(draw_position, character, font=font, fill=255)
    pixels = list(mask.getdata())
    inside = [value >= 128 for value in pixels]
    spread = 4.0

    def distance_to(target_inside):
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
    for i, value in enumerate(inside):
        distance = min(
            inside_distance[i] if value else outside_distance[i],
            spread,
        )
        level = 128 + (distance / spread) * 127 if value else 128 - (distance / spread) * 127
        output.append(max(0, min(255, round(level))))
    result = Image.new("L", (width, height))
    result.putdata(output)
    ascent, _ = font.getmetrics()
    metrics = {
        "m_Width": float(bbox[2] - bbox[0]),
        "m_Height": float(bbox[3] - bbox[1]),
        "m_HorizontalBearingX": float(bbox[0]),
        "m_HorizontalBearingY": float(ascent - bbox[1]),
        "m_HorizontalAdvance": float(font.getlength(character)),
    }
    if os.environ.get("YC_HANGUL_UNIFORM_CELL") == "1":
        metrics["m_Width"] = float(width - 1)
        metrics["m_Height"] = float(height - 1)
        metrics["m_HorizontalBearingX"] = 0.5
        metrics["m_HorizontalBearingY"] = float(
            os.environ.get("YC_HANGUL_CELL_BEARING_Y", "33")
        )
    short_shift = float(os.environ.get("YC_HANGUL_SHORT_BEARING_SHIFT", "0"))
    short_height_max = float(os.environ.get("YC_HANGUL_SHORT_HEIGHT_MAX", "33"))
    is_hangul_without_final = (
        "가" <= character <= "힣" and (ord(character) - 0xAC00) % 28 == 0
    )
    if short_shift and is_hangul_without_final and metrics["m_Height"] <= short_height_max:
        metrics["m_HorizontalBearingY"] += short_shift
    center_line = os.environ.get("YC_HANGUL_CENTER_LINE")
    if center_line and "가" <= character <= "힣":
        metrics["m_HorizontalBearingY"] = (
            float(center_line) + metrics["m_Height"] / 2.0
        )
    return result, metrics


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: patch_tmp_font_hangul.py INPUT_SHAREDASSETS0 OUTPUT_SHAREDASSETS0")
    source, destination = sys.argv[1:]
    il2cpp_path = "work/your-chronicle-apk/split-extracted/lib/arm64-v8a/libil2cpp.so"
    metadata_path = "work/your-chronicle-apk/base-extracted/assets/bin/Data/Managed/Metadata/global-metadata.dat"
    with open(il2cpp_path, "rb") as handle:
        il2cpp = handle.read()
    with open(metadata_path, "rb") as handle:
        metadata = handle.read()

    generator = TypeTreeGenerator("6000.0.58f2", generator="AssetsTools")
    generator.load_il2cpp(il2cpp, metadata)
    font_node = make_node(generator, "Unity.TextMeshPro", "TMPro.TMP_FontAsset")

    environment = UnityPy.load(source)
    font_reader = next(obj for obj in environment.objects if obj.path_id == 477)
    atlas_reader = next(obj for obj in environment.objects if obj.path_id == 18)
    font = font_reader.parse_as_dict(node=font_node, check_read=False)
    atlas = atlas_reader.read()
    image = atlas.image
    alpha = image.getchannel("A")
    font_path = os.environ.get(
        "YC_HANGUL_FONT",
        "/System/Library/Fonts/AppleSDGothicNeo.ttc",
    )
    font_index = int(os.environ.get("YC_HANGUL_FONT_INDEX", "0"))
    font_size = int(os.environ.get("YC_HANGUL_FONT_SIZE", "43"))
    source_font = ImageFont.truetype(font_path, font_size, index=font_index)

    character_table = {entry["m_Unicode"]: entry for entry in font["m_CharacterTable"]}
    glyph_table = {entry["m_Index"]: entry for entry in font["m_GlyphTable"]}
    existing_unicode = set(character_table)
    chars_file = os.environ.get("YC_HANGUL_CHARS_FILE")
    use_existing = os.environ.get("YC_HANGUL_USE_EXISTING") == "1"
    if use_existing:
        characters = [
            chr(codepoint)
            for codepoint in sorted(existing_unicode)
            if "가" <= chr(codepoint) <= "힣"
        ]
    elif chars_file:
        characters = list(dict.fromkeys(Path(chars_file).read_text(encoding="utf-8").strip()))
    elif os.environ.get("YC_HANGUL_CHARS"):
        characters = list(dict.fromkeys(os.environ["YC_HANGUL_CHARS"]))
        characters = [character for character in characters if "가" <= character <= "힣"]
    elif os.environ.get("YC_HANGUL_SOURCE_WORKBOOK"):
        characters = []
        with open(
            os.environ["YC_HANGUL_SOURCE_WORKBOOK"], encoding="utf-8-sig", newline=""
        ) as handle:
            for row in csv.DictReader(handle):
                characters.extend(
                    character
                    for character in row.get("ko", "")
                    if "가" <= character <= "힣"
                )
        characters = list(dict.fromkeys(characters))
    else:
        characters = []
    if use_existing:
        replacements = [(ord(character), character) for character in characters]
    elif chars_file or os.environ.get("YC_HANGUL_CHARS"):
        slot_candidates = [
            codepoint
            for codepoint in range(0x9FBF, 0x9D00, -1)
            if codepoint in character_table
        ]
        if len(characters) > len(slot_candidates):
            raise SystemExit(f"not enough CJK slots for {len(characters)} Hangul glyphs")
        replacements = list(zip(slot_candidates, characters))
    else:
        replacements = [
            (0x9FA0, "새"), (0x9FA1, "게"), (0x9FA2, "임"),
            (0x9FA3, "클"), (0x9FA4, "라"), (0x9FA5, "우"),
            (0x9FA6, "드"), (0x9FA7, "불"), (0x9FA8, "러"),
            (0x9FA9, "오"), (0x9FAA, "기"), (0x9FAB, "저"),
            (0x9FAC, "장"), (0x9FAD, "언"), (0x9FAE, "어"),
            (0x9FAF, "레"), (0x9FB0, "이"), (0x9FB1, "아"),
            (0x9FB2, "웃"),
        ]
    repack = os.environ.get("YC_HANGUL_REPACK") == "1"
    if repack:
        protected_cjk = set()
        protected_workbook = os.environ.get("YC_HANGUL_PROTECTED_WORKBOOK")
        if protected_workbook:
            with open(protected_workbook, encoding="utf-8-sig", newline="") as handle:
                for row in csv.DictReader(handle):
                    for value in row.values():
                        if value:
                            protected_cjk.update(
                                ord(char)
                                for char in value
                                if 0x4E00 <= ord(char) <= 0x9FFF
                            )

        glyph_references = {}
        for entry in font["m_CharacterTable"]:
            glyph_references.setdefault(entry["m_GlyphIndex"], []).append(entry)
        desired = set(ord(character) for character in characters)
        candidates = []
        for entry in font["m_CharacterTable"]:
            codepoint = entry["m_Unicode"]
            if not 0x4E00 <= codepoint <= 0x9FFF:
                continue
            if codepoint in protected_cjk or codepoint in desired:
                continue
            if len(glyph_references[entry["m_GlyphIndex"]]) != 1:
                continue
            glyph = glyph_table[entry["m_GlyphIndex"]]
            rect = glyph["m_GlyphRect"]
            candidates.append((rect["m_Width"] * rect["m_Height"], entry))
        if len(candidates) < len(characters):
            raise SystemExit(
                f"not enough repackable CJK slots for {len(characters)} Hangul glyphs"
            )

        # Clear old Hangul entries first. Otherwise repacking a character into a
        # fresh slot would leave duplicate Unicode entries in the TMP table.
        reserved = set(character_table)
        private_use = 0xE000
        for entry in font["m_CharacterTable"]:
            if 0xAC00 <= entry["m_Unicode"] <= 0xD7A3:
                while private_use in reserved:
                    private_use += 1
                reserved.add(private_use)
                entry["m_Unicode"] = private_use
                private_use += 1

        def required_size(character):
            bbox = source_font.getbbox(character)
            pad = int(os.environ.get("YC_HANGUL_SDF_PAD", "2"))
            return bbox[2] - bbox[0] + pad * 2, bbox[3] - bbox[1] + pad * 2

        uniform_cell = os.environ.get("YC_HANGUL_UNIFORM_CELL") == "1"
        if uniform_cell:
            cell_size = int(os.environ.get("YC_HANGUL_CELL_SIZE", "41"))
            occupied_cells = set()
            for glyph in glyph_table.values():
                rect = glyph["m_GlyphRect"]
                x_start = rect["m_X"] // cell_size
                x_end = (rect["m_X"] + rect["m_Width"] - 1) // cell_size
                y_start = rect["m_Y"] // cell_size
                y_end = (rect["m_Y"] + rect["m_Height"] - 1) // cell_size
                for cell_x in range(x_start, x_end + 1):
                    for cell_y in range(y_start, y_end + 1):
                        occupied_cells.add((cell_x, cell_y))
            free_cells = [
                (cell_x, cell_y)
                for cell_y in range(image.height // cell_size)
                for cell_x in range(image.width // cell_size)
                if (cell_x, cell_y) not in occupied_cells
            ]
            if len(free_cells) < len(characters):
                raise SystemExit(
                    f"not enough empty uniform cells for {len(characters)} Hangul glyphs"
                )
            available = [
                (entry, free_cells[index])
                for index, (_, entry) in enumerate(candidates[: len(characters)])
            ]
        else:
            available = []
            for _, entry in candidates:
                glyph = glyph_table[entry["m_GlyphIndex"]]
                rect = glyph["m_GlyphRect"]
                available.append((entry, rect))
        replacements = []
        for character in characters:
            if uniform_cell:
                entry, (cell_x, cell_y) = available.pop(0)
                glyph_entry = glyph_table[entry["m_GlyphIndex"]]
                glyph_entry["m_GlyphRect"] = {
                    "m_X": cell_x * cell_size,
                    "m_Y": cell_y * cell_size,
                    "m_Width": cell_size,
                    "m_Height": cell_size,
                }
                replacements.append((entry["m_Unicode"], character, entry))
                continue
            needed_width, needed_height = required_size(character)
            fitting = [
                item
                for item in available
                if item[1]["m_Width"] >= needed_width
                and item[1]["m_Height"] >= needed_height
            ]
            if not fitting:
                raise SystemExit(
                    f"no suitable CJK slot for {character!r} "
                    f"({needed_width}x{needed_height})"
                )
            entry, _ = min(
                fitting,
                key=lambda item: (
                    item[1]["m_Width"] * item[1]["m_Height"],
                    item[1]["m_Width"],
                    item[1]["m_Height"],
                ),
            )
            available.remove((entry, _))
            replacements.append((entry["m_Unicode"], character, entry))
    for replacement in replacements:
        if repack:
            old_codepoint, character, character_entry = replacement
        else:
            old_codepoint, character = replacement
            if ord(character) in existing_unicode and not use_existing:
                continue
            character_entry = character_table[ord(character)] if use_existing else character_table[old_codepoint]
        glyph_entry = glyph_table[character_entry["m_GlyphIndex"]]
        rect = glyph_entry["m_GlyphRect"]
        rect_width, rect_height = rect["m_Width"], rect["m_Height"]
        sdf, metrics = make_sdf(character, rect_width, rect_height, source_font)
        top = image.height - rect["m_Y"] - rect_height
        alpha.paste(sdf, (rect["m_X"], top))
        character_entry["m_Unicode"] = ord(character)
        glyph_entry["m_Metrics"] = metrics

    font_reader.save_typetree(font, nodes=font_node)
    blank = Image.new("L", image.size, 0)
    atlas.image = Image.merge("RGBA", (blank, blank, blank, alpha))
    atlas_reader.save_typetree(atlas)
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    with open(destination, "wb") as handle:
        handle.write(environment.file.save())
    patched_characters = [
        replacement[1] for replacement in replacements
    ]
    print(f"patched {destination}: {len(patched_characters)} Hangul glyphs")


if __name__ == "__main__":
    main()
