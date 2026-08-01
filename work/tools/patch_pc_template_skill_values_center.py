#!/usr/bin/env python3
"""Center the actual PC party skill-value TextMeshPro components."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path


TOOLS = Path(__file__).resolve().parent
ASSET_TOOL = TOOLS / "pc_scene_labels_assets_tools" / "pc_scene_labels_assets_tools.csproj"

# PC uses Template, not MobileTemplate. One int-manifest invocation is used per
# field because the existing AssetsTools helper keys its manifest by path ID.
FIELDS = (
    (16253, 312, 1, 2, "party DefaultSkill horizontal"),
    (19358, 312, 1, 2, "party PreferredSkill horizontal"),
    (16254, 312, 1, 2, "reserve DefaultSkill horizontal"),
    (16254, 316, 256, 512, "reserve DefaultSkill vertical"),
    (16254, 320, 513, 65535, "reserve DefaultSkill legacy"),
    (19359, 312, 1, 2, "reserve PreferredSkill horizontal"),
    (19359, 316, 256, 512, "reserve PreferredSkill vertical"),
    (19359, 320, 513, 65535, "reserve PreferredSkill legacy"),
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_sharedassets1", type=Path)
    parser.add_argument("output_sharedassets1", type=Path)
    args = parser.parse_args()

    if not args.input_sharedassets1.is_file():
        raise SystemExit(f"input sharedassets1.assets not found: {args.input_sharedassets1}")
    if args.output_sharedassets1.exists():
        raise SystemExit(f"refusing to overwrite output: {args.output_sharedassets1}")
    if not ASSET_TOOL.is_file():
        raise SystemExit(f"AssetsTools helper not found: {ASSET_TOOL}")

    with tempfile.TemporaryDirectory(prefix="pc-template-skill-center-") as temp:
        temp_root = Path(temp)
        current = args.input_sharedassets1
        for index, (path_id, offset, old, new, label) in enumerate(FIELDS):
            manifest = temp_root / f"{index}.tsv"
            output = temp_root / f"{index}.assets"
            manifest.write_text(f"{path_id}\t{offset}\t{old}\t{new}\n", encoding="ascii")
            print(f"Applying {label}...")
            subprocess.run(
                [
                    "dotnet",
                    "run",
                    "--project",
                    str(ASSET_TOOL),
                    "--configuration",
                    "Release",
                    "--",
                    str(current),
                    str(output),
                    "int-manifest",
                    str(manifest),
                ],
                check=True,
            )
            current = output

        args.output_sharedassets1.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(current, args.output_sharedassets1)

    print(f"output: {args.output_sharedassets1}")


if __name__ == "__main__":
    main()
