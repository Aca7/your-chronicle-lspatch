#!/usr/bin/env python3
"""Apply the verified current PC party header positions to level1."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

import UnityPy


TOOLS = Path(__file__).resolve().parent
ASSET_TOOL = TOOLS / "pc_scene_labels_assets_tools" / "pc_scene_labels_assets_tools.csproj"

# These RectTransform path IDs are from the current PC level1 structure. The
# target values are calculated from the current PC row template: its row
# parents begin 20 units to the right of the static header parents.
TARGET_POSITIONS = {
    7763: -100.0,  # Name: preserve the final-release PC column order
    8860: 20.0,    # Level
    8364: 100.0,   # HP
    9024: 140.0,   # PATK / 물·공
    7064: 180.0,   # PDEF / 물·방
    8615: 220.0,   # MATK / 마·공
    8778: 260.0,   # MDEF / 마·방
    6170: -100.0,  # Skill-screen Name
    8832: 20.0,    # Default Skill: row SkillText x=38
    6293: 161.0,   # Preferred Skill: row SkillText x=38 + 141
}


def create_manifest(source: Path, manifest: Path) -> int:
    environment = UnityPy.load(str(source))
    objects = {reader.path_id: reader for reader in environment.objects}
    lines = []
    for path_id, new_value in TARGET_POSITIONS.items():
        reader = objects.get(path_id)
        if reader is None or reader.type.name != "RectTransform":
            raise RuntimeError(f"level1 RectTransform not found: {path_id}")
        old_value = float(reader.read().m_AnchoredPosition.x)
        lines.append(f"{path_id}\t{old_value:.9g}\t{new_value:.9g}")
    manifest.write_text("\n".join(lines) + "\n", encoding="ascii")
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

    with tempfile.NamedTemporaryFile(prefix="pc-layout-", suffix=".tsv", mode="w", delete=False) as handle:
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
                "rect-manifest",
                str(manifest),
            ],
            check=True,
        )
        print(f"restored PC layout positions: {changed}")
    finally:
        manifest.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
