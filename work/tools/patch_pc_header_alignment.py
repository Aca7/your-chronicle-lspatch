#!/usr/bin/env python3
"""Center all PC party/status header text components in final-release level1."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path


TOOLS = Path(__file__).resolve().parent
ASSET_TOOL = TOOLS / "pc_scene_labels_assets_tools" / "pc_scene_labels_assets_tools.csproj"

# Current final-release level1 TextMeshProUGUI components. The offsets are
# derived from the current serialized m_text lengths in that same input file.
TARGETS = {
    9528: (320, 1, 2),  # Name
    9336: (320, 1, 2),  # Level
    9212: (316, 4, 2),  # HP
    9249: (320, 4, 2),  # PATK / 물·공
    9216: (320, 4, 2),  # PDEF / 물·방
    9221: (320, 4, 2),  # MATK / 마·공
    9723: (320, 4, 2),  # MDEF / 마·방
    9346: (328, 1, 2),  # Default Skill
    9645: (328, 1, 2),  # Preferred Skill
}


def create_manifest(manifest: Path) -> int:
    manifest.write_text(
        "".join(f"{path_id}\t{offset}\t{old}\t{new}\n" for path_id, (offset, old, new) in TARGETS.items()),
        encoding="ascii",
    )
    return len(TARGETS)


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
        changed = create_manifest(manifest)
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
