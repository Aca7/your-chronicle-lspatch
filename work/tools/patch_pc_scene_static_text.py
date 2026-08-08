#!/usr/bin/env python3
"""Safely apply the existing Korean fixed-label map to PC scene TextMeshPro text."""

from __future__ import annotations

import ast
import base64
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

import UnityPy


TOOLS = Path(__file__).resolve().parent
WORKSPACE = TOOLS.parents[1]
ASSET_TOOL = TOOLS / "pc_scene_labels_assets_tools" / "pc_scene_labels_assets_tools.csproj"
ASSET_FILES = ("level0", "level1", "sharedassets0.assets", "sharedassets1.assets")

# Keep the abbreviated stat labels limited to PC header components. The shared
# scene translation map intentionally keeps the full Korean names elsewhere.
PC_HEADER_LABELS = {
    "level1": {
        9216: ({"PDEF", "물리 방어", "물·방"}, "물·방"),
        9221: ({"MATK", "마법 공격", "마·공"}, "마·공"),
        9249: ({"PATK", "물리 공격", "물·공"}, "물·공"),
        9723: ({"MDEF", "마법 방어", "마·방"}, "마·방"),
    },
    "sharedassets0.assets": {
        490: ({"中文", "한국어"}, "한국어"),
    },
    "sharedassets1.assets": {
        15049: ({"PDEF", "물리 방어", "물·방"}, "물·방"),
        15104: ({"MATK", "마법 공격", "마·공"}, "마·공"),
        15347: ({"PATK", "물리 공격", "물·공"}, "물·공"),
        20033: ({"MDEF", "마법 방어", "마·방"}, "마·방"),
    },
}


def load_fixed_labels() -> dict[str, str]:
    source = (TOOLS / "patch_level_scene_text.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "KO" for target in node.targets
        ):
            return ast.literal_eval(node.value)
    raise RuntimeError("KO mapping not found")


def current_m_text(reader) -> str | None:
    raw = reader.get_raw_data()
    if len(raw) < 92:
        return None
    length = struct.unpack_from("<I", raw, 88)[0]
    end = 92 + length
    if length <= 0 or length > 4096 or end > len(raw):
        return None
    try:
        return raw[92:end].decode("utf-8")
    except UnicodeDecodeError:
        return None


def manifest_for(source: Path, labels: dict[str, str], destination: Path) -> int:
    environment = UnityPy.load(str(source))
    changes: list[str] = []
    for reader in environment.objects:
        if reader.type.name != "MonoBehaviour":
            continue
        current = current_m_text(reader)
        header_rule = PC_HEADER_LABELS.get(source.name, {}).get(reader.path_id)
        # Mac and PC use different scene path IDs. A Mac object can reuse a
        # PC header path ID for an unrelated component, so only apply the
        # abbreviated PC rule when its expected text is actually present.
        if header_rule is not None and current not in header_rule[0]:
            header_rule = None
        replacement = (
            header_rule[1]
            if header_rule is not None and current is not None
            else labels.get(current)
            if current is not None
            else None
        )
        if replacement is None or replacement == current:
            continue
        encode = lambda value: base64.b64encode(value.encode("utf-8")).decode("ascii")
        changes.append(f"{reader.path_id}\t{encode(current)}\t{encode(replacement)}")
    destination.write_text("\n".join(changes) + ("\n" if changes else ""), encoding="ascii")
    return len(changes)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("input_root", type=Path)
    parser.add_argument("output_root", type=Path)
    args = parser.parse_args()
    if not args.input_root.is_dir():
        raise SystemExit(f"PC data directory not found: {args.input_root}")
    if args.output_root.exists():
        raise SystemExit(f"refusing to overwrite output: {args.output_root}")
    args.output_root.mkdir(parents=True)

    labels = load_fixed_labels()
    with tempfile.TemporaryDirectory(prefix="pc-static-labels-") as manifest_root:
        manifest_root = Path(manifest_root)
        for asset_name in ASSET_FILES:
            source = args.input_root / asset_name
            output = args.output_root / asset_name
            manifest = manifest_root / f"{asset_name}.tsv"
            changed = manifest_for(source, labels, manifest)
            if changed:
                subprocess.run(
                    [
                        "dotnet",
                        "run",
                        "--project",
                        str(ASSET_TOOL),
                        "--configuration",
                        "Release",
                        "--",
                        str(source),
                        str(output),
                        "manifest",
                        str(manifest),
                    ],
                    check=True,
                )
            else:
                shutil.copy2(source, output)
            for sidecar in args.input_root.glob(f"{asset_name}.resS"):
                shutil.copy2(sidecar, args.output_root / sidecar.name)
            print(f"patched {asset_name}: {changed} fixed labels")


if __name__ == "__main__":
    main()
