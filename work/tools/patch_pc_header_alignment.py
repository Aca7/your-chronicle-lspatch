#!/usr/bin/env python3
"""Center all PC party/status header text components in final-release level1."""

from __future__ import annotations

import subprocess
import struct
import tempfile
from pathlib import Path

import UnityPy


TOOLS = Path(__file__).resolve().parent
ASSET_TOOL = TOOLS / "pc_scene_labels_assets_tools" / "pc_scene_labels_assets_tools.csproj"

# Section/menu header components in the current final-release level1. These
# are intentionally explicit: ordinary buttons, dialogue text, and numeric
# labels are not part of this alignment pass.
TARGET_IDS = {
    9048,  # Main Menu
    9063,  # Statistics
    9159,  # Upgrade Action
    9160,  # Loop Action
    9161,  # Next Action
    9162,  # Dungeon
    9163,  # Instant Action
    9165,  # Area
    9173,  # Wrath Menu
    9195,  # Picture Menu
    9319,  # Pride Menu
    9414,  # Shop Menu
    # 9518,  # Party — preserve final-release left alignment
    9523,  # Skill List
    # 9524,  # Party (skill screen) — preserve final-release left alignment
    9528,  # Status Name
    9584,  # Skill
    9602,  # Shop Menu
    9605,  # Skill Filter
    9635,  # Inventory
    9648,  # Title
    9649,  # Title List
    9798,  # Story Menu
    9809,  # Skill Name
    9852,  # Party Menu
    9860,  # Routine Menu
    9336,  # Status Level
    9212,  # HP
    9249,  # PATK / 물·공
    9216,  # PDEF / 물·방
    9221,  # MATK / 마·공
    9723,  # MDEF / 마·방
    9346,  # Default Skill
    9645,  # Preferred Skill
}


def create_manifest(source: Path, manifest: Path) -> int:
    environment = UnityPy.load(str(source))
    objects = {reader.path_id: reader for reader in environment.objects}
    lines = []
    for path_id in sorted(TARGET_IDS):
        reader = objects.get(path_id)
        if reader is None or reader.type.name != "MonoBehaviour":
            raise RuntimeError(f"final-release header component not found: {path_id}")
        raw = reader.get_raw_data()
        if len(raw) < 92:
            raise RuntimeError(f"header component is too short: {path_id}")
        text_length = struct.unpack_from("<I", raw, 88)[0]
        alignment_offset = ((312 + text_length + 3) // 4) * 4
        if alignment_offset + 4 > len(raw):
            raise RuntimeError(f"alignment field is out of bounds: {path_id}")
        old_value = struct.unpack_from("<i", raw, alignment_offset)[0]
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
