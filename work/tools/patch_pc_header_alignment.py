#!/usr/bin/env python3
"""Center the established PC section/header components in Mac 2.7.14 level1."""

from __future__ import annotations

import subprocess
import struct
import tempfile
from pathlib import Path

import UnityPy


TOOLS = Path(__file__).resolve().parent
ASSET_TOOL = TOOLS / "pc_scene_labels_assets_tools" / "pc_scene_labels_assets_tools.csproj"

# Section/menu header components in the clean Mac 2.7.14 level1. These
# are intentionally explicit: ordinary buttons, dialogue text, and numeric
# labels are not part of this alignment pass.
TARGET_IDS = {
    9222,  # Main Menu
    9237,  # Statistics
    9337,  # Upgrade Action
    9339,  # Loop Action
    9338,  # Next Action
    9333,  # Dungeon
    9336,  # Instant Action
    9335,  # Area
    9347,  # Wrath Menu
    9364,  # Picture Menu
    9496,  # Pride Menu
    9589,  # Shop Menu
    9703,  # Skill List
    9692,  # Status Name
    9762,  # Skill
    9782,  # Shop Menu
    9784,  # Skill Filter
    9814,  # Inventory
    9830,  # Title
    9829,  # Title List
    9981,  # Story Menu
    9992,  # Skill Name
    10022,  # Party Menu
    10045,  # Routine Menu
    9511,  # Status Level
    9386,  # HP
    9424,  # PATK / 물·공
    9390,  # PDEF / 물·방
    9395,  # MATK / 마·공
    9904,  # MDEF / 마·방
    9521,  # Default Skill
    9826,  # Preferred Skill
}


def alignment_field(reader) -> tuple[int, int]:
    raw = reader.get_raw_data()
    if len(raw) < 92:
        raise RuntimeError(f"header component is too short: {reader.path_id}")
    text_length = struct.unpack_from("<I", raw, 88)[0]
    offset = ((312 + text_length + 3) // 4) * 4
    if offset + 4 > len(raw):
        raise RuntimeError(f"alignment field is out of bounds: {reader.path_id}")
    return offset, struct.unpack_from("<i", raw, offset)[0]


def create_manifest(source: Path, manifest: Path) -> int:
    environment = UnityPy.load(str(source))
    objects = {reader.path_id: reader for reader in environment.objects}
    lines = []
    for path_id in sorted(TARGET_IDS):
        reader = objects.get(path_id)
        if reader is None or reader.type.name != "MonoBehaviour":
            raise RuntimeError(f"final-release header component not found: {path_id}")
        alignment_offset, old_value = alignment_field(reader)
        lines.append(f"{path_id}\t{alignment_offset}\t{old_value}\t2\n")
    manifest.write_text("".join(lines), encoding="ascii")
    return len(lines)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("input_level1", type=Path)
    parser.add_argument("output_level1", type=Path)
    args = parser.parse_args()
    if not args.input_level1.is_file():
        raise SystemExit(f"level1 not found: {args.input_level1}")
    if args.output_level1.exists():
        raise SystemExit(f"refusing to overwrite output: {args.output_level1}")

    with tempfile.NamedTemporaryFile(prefix="pc-header-alignment-", suffix=".tsv", delete=False) as handle:
        manifest = Path(handle.name)
    try:
        changed = create_manifest(args.input_level1, manifest)
        subprocess.run(
            [
                "dotnet",
                "run",
                "--project",
                str(ASSET_TOOL),
                "--configuration",
                "Release",
                "--",
                str(args.input_level1),
                str(args.output_level1),
                "int-manifest",
                str(manifest),
            ],
            check=True,
        )
        print(f"centered PC header components: {changed}")
    finally:
        manifest.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
