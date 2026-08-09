#!/usr/bin/env python3
"""Build and validate a 2.7.14 Mac patch from the official v1.006 release."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import shutil
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

import UnityPy

TOOLS = Path(__file__).resolve().parent
WORKSPACE = TOOLS.parents[1]
SOURCE_MANIFEST = WORKSPACE / "work/translation/mac_2.7.14_source.json"
OVERRIDES = WORKSPACE / "work/translation/mac_2.7.14_overrides.csv"
EXPECTED_FILES = (
    "resources.assets",
    "resources.assets.resS",
    "sharedassets0.assets",
    "sharedassets0.assets.resS",
    "sharedassets1.assets",
    "sharedassets1.assets.resS",
    "level0",
    "level1",
)
PATCHED_ASSETS = ("resources.assets", "sharedassets0.assets", "sharedassets1.assets", "level0", "level1")

import sys

sys.path.insert(0, str(TOOLS))
from patch_pc_scene_static_text import (  # noqa: E402
    ASSET_FILES,
    ASSET_TOOL,
    current_m_text,
    game_object_path_id,
    load_fixed_labels,
    manifest_for,
)
from patch_pc_header_alignment import (  # noqa: E402
    TARGET_IDS as CENTERED_HEADER_IDS,
    alignment_field,
    create_manifest as create_alignment_manifest,
)
from patch_party_layout import apply_party_layout, validate_party_layout  # noqa: E402
from patch_pc_textassets import (  # noqa: E402
    ATLAS_NAME,
    FONT_NAME,
    MONOBEHAVIOUR_HEADER_SIZE,
    identity_header,
    language_groups,
    load_overrides,
    load_tables,
    port_assets,
    row_value,
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_inputs(release_zip: Path, current_root: Path, manifest: dict) -> None:
    if sha256(release_zip) != manifest["v1.006_zip_sha256"]:
        raise RuntimeError("official v1.006 ZIP hash mismatch")
    for name, expected in manifest["clean_files"].items():
        path = current_root / name
        if not path.is_file() or sha256(path) != expected:
            raise RuntimeError(f"clean Steam source mismatch: {name}")


def patch_static_assets(input_root: Path, output_root: Path) -> dict[str, int]:
    output_root.mkdir()
    for name in ("resources.assets", "resources.assets.resS"):
        shutil.copy2(input_root / name, output_root / name)
    labels = load_fixed_labels()
    counts: dict[str, int] = {}
    with tempfile.TemporaryDirectory(prefix="yc-static-manifests-") as temp:
        temp = Path(temp)
        for asset_name in ASSET_FILES:
            source = input_root / asset_name
            destination = output_root / asset_name
            patch_manifest = temp / f"{asset_name}.tsv"
            changed = manifest_for(source, labels, patch_manifest)
            counts[asset_name] = changed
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
                        str(destination),
                        "manifest",
                        str(patch_manifest),
                    ],
                    check=True,
                    stdout=subprocess.DEVNULL,
                )
            else:
                shutil.copy2(source, destination)
            sidecar = input_root / f"{asset_name}.resS"
            if sidecar.is_file():
                shutil.copy2(sidecar, output_root / sidecar.name)
        alignment_manifest = temp / "level1-alignment.tsv"
        aligned_level1 = temp / "level1-aligned"
        counts["level1_alignment"] = create_alignment_manifest(output_root / "level1", alignment_manifest)
        subprocess.run(
            [
                "dotnet",
                "run",
                "--project",
                str(ASSET_TOOL),
                "--configuration",
                "Release",
                "--",
                str(output_root / "level1"),
                str(aligned_level1),
                "int-manifest",
                str(alignment_manifest),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        aligned_level1.replace(output_root / "level1")
        for name, count in apply_party_layout(output_root).items():
            counts[f"party_layout_{name}"] = count
    return counts


def fixed_label_values() -> list[str]:
    source = (TOOLS / "patch_level_scene_text.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "KO" for target in node.targets
        ):
            return list(ast.literal_eval(node.value).values())
    raise RuntimeError("KO static-label map not found")


def validate_overrides(output_root: Path) -> None:
    overrides = load_overrides(OVERRIDES)
    tables, _ = load_tables(output_root)
    for (name, identity, field), expected in overrides.items():
        table = tables[name]
        headers = table.rows[0]
        groups, _ = language_groups(headers)
        key_header = identity_header(headers)
        rows = [row for row in table.rows[1:] if row_value(row, headers, key_header) == identity]
        if not rows:
            raise RuntimeError(f"override row missing from output: {name}:{identity}")
        target_header = groups[field]["zh"]
        if any(row_value(row, headers, target_header) != expected for row in rows):
            raise RuntimeError(f"override validation failed: {name}:{identity}:{field}")

    backers = tables["backers"]
    if int(backers.rows[0][0]) < 25:
        raise RuntimeError("backers local version guard was not applied")
    headers = backers.rows[0]
    groups, _ = language_groups(headers)
    for row in backers.rows[1:]:
        for field in ("UpgradeName", "UpgradeDescription"):
            if row_value(row, headers, groups[field]["en"]) != row_value(row, headers, groups[field]["zh"]):
                raise RuntimeError(f"backers runtime-language mirror failed: {row_value(row, headers, 'id')}:{field}")

    cjk_findings = []
    for name, table in tables.items():
        headers = table.rows[0]
        groups, _ = language_groups(headers)
        key_header = identity_header(headers)
        for index, row in enumerate(table.rows[1:], 2):
            identity = row_value(row, headers, key_header) if key_header else str(index)
            for field, group in groups.items():
                value = row_value(row, headers, group.get("zh"))
                if re.search(r"[\u4e00-\u9fff]", value) and not (
                    name == "yc_version_list" and identity == "2.3.2" and field == "name"
                ):
                    cjk_findings.append(f"{name}:{identity}:{field}")
    if cjk_findings:
        raise RuntimeError(f"untranslated CJK remains in Korean columns: {cjk_findings[:10]}")


def visible_labels(path: Path) -> set[tuple[str, str]]:
    environment = UnityPy.load(str(path))
    game_objects = {
        reader.path_id: str(reader.peek_name())
        for reader in environment.objects
        if reader.type.name == "GameObject"
    }
    result = set()
    for reader in environment.objects:
        if reader.type.name != "MonoBehaviour":
            continue
        value = current_m_text(reader)
        if value is not None:
            result.add((game_objects.get(game_object_path_id(reader), ""), value))
    return result


def validate_static_labels(output_root: Path) -> None:
    expected = {
        "level1": {
            ("[Text]Def(TMP)", "물·방"),
            ("[Text]Matk(TMP)", "마·공"),
            ("[Text]Atk(TMP)", "물·공"),
            ("[Text]Mdef(TMP)", "마·방"),
            ("[Text (TMP)]PrivacyPolicy", "개인정보 처리방침"),
        },
        "sharedassets0.assets": {
            ("Text (TMP)", "한국어"),
            ("Label", "개인정보 처리방침을 읽었으며 이에 동의합니다"),
            ("[Text]OpenPrivacyPolicy", "개인정보 처리방침 보기"),
            ("Text (TMP)", "로그아웃"),
        },
        "sharedassets1.assets": {
            ("[Text]Def(TMP)", "물·방"),
            ("[Text]Matk(TMP)", "마·공"),
            ("[Text]Atk(TMP)", "물·공"),
            ("[Text]Mdef(TMP)", "마·방"),
            ("[Text (TMP)]PrivacyPolicy", "개인정보 처리방침"),
        },
    }
    forbidden = {"中文", "Privacy Policy", "I have read and agreed to the Privacy Policy", "View Privacy Policy", "Logout"}
    for name, required in expected.items():
        labels = visible_labels(output_root / name)
        missing = required - labels
        if missing:
            raise RuntimeError(f"static labels missing from {name}: {sorted(missing)}")
        leftovers = sorted(value for _, value in labels if value in forbidden)
        if leftovers:
            raise RuntimeError(f"untranslated static labels remain in {name}: {leftovers}")


def validate_header_alignment(output_root: Path) -> None:
    environment = UnityPy.load(str(output_root / "level1"))
    objects = {reader.path_id: reader for reader in environment.objects}
    wrong = {}
    for path_id in CENTERED_HEADER_IDS:
        reader = objects.get(path_id)
        value = None if reader is None else alignment_field(reader)[1]
        if value != 2:
            wrong[path_id] = value
    if wrong:
        raise RuntimeError(f"PC headers are not centered: {wrong}")


def validate_font(source_root: Path, output_root: Path) -> dict[str, int]:
    source = UnityPy.load(str(source_root / "sharedassets0.assets"))
    output = UnityPy.load(str(output_root / "sharedassets0.assets"))
    source_font = next(
        reader for reader in source.objects if reader.type.name == "MonoBehaviour" and str(reader.peek_name()) == FONT_NAME
    )
    output_font = next(
        reader for reader in output.objects if reader.type.name == "MonoBehaviour" and str(reader.peek_name()) == FONT_NAME
    )
    source_raw = source_font.get_raw_data()
    output_raw = output_font.get_raw_data()
    if source_raw[MONOBEHAVIOUR_HEADER_SIZE:] != output_raw[MONOBEHAVIOUR_HEADER_SIZE:]:
        raise RuntimeError("ported font payload differs from official v1.006")
    current_font = next(
        reader
        for reader in output.objects
        if reader.type.name == "MonoBehaviour" and str(reader.peek_name()) == "LiberationSans SDF"
    )
    if output_raw[:MONOBEHAVIOUR_HEADER_SIZE] != current_font.get_raw_data()[:MONOBEHAVIOUR_HEADER_SIZE]:
        raise RuntimeError("ported font kept the stale v1.006 MonoBehaviour script reference")
    if source_font.path_id == output_font.path_id:
        raise RuntimeError("current font object ID was not preserved")
    atlas = next(
        reader.read()
        for reader in output.objects
        if reader.type.name == "Texture2D" and str(reader.peek_name()) == ATLAS_NAME
    )
    if atlas.m_StreamData.path:
        raise RuntimeError("ported atlas still points at the clean Chinese atlas stream")

    texts = list(load_overrides(OVERRIDES).values()) + fixed_label_values()
    raw = output_raw
    missing = sorted(
        {character for value in texts for character in value if "가" <= character <= "힣"}
        - {character for value in texts for character in value if struct.pack("<I", ord(character)) in raw}
    )
    if missing:
        raise RuntimeError(f"font is missing Korean characters: {''.join(missing)}")
    return {"source_path_id": source_font.path_id, "output_path_id": output_font.path_id, "atlas_path_id": 18}


def validate_output(source_root: Path, output_root: Path) -> dict:
    missing = [name for name in EXPECTED_FILES if not (output_root / name).is_file()]
    if missing:
        raise RuntimeError(f"output files missing: {missing}")
    for name in PATCHED_ASSETS:
        UnityPy.load(str(output_root / name))
        if sha256(source_root / name) == sha256(output_root / name):
            raise RuntimeError(f"whole v1.006 asset was copied: {name}")
    validate_overrides(output_root)
    validate_static_labels(output_root)
    validate_header_alignment(output_root)
    validate_party_layout(output_root / "level1", output_root / "sharedassets1.assets")
    return {"font": validate_font(source_root, output_root)}


def build(release_zip: Path, current_root: Path, output_root: Path) -> dict:
    if output_root.exists():
        raise RuntimeError(f"refusing to overwrite output: {output_root}")
    manifest = json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8"))
    verify_inputs(release_zip, current_root, manifest)
    with tempfile.TemporaryDirectory(prefix="yc-mac-v1006-port-") as temp:
        temp = Path(temp)
        with zipfile.ZipFile(release_zip) as archive:
            archive.extractall(temp / "release")
        source_root = temp / "release/YourChronicle.app/Contents/Resources/Data"
        if not source_root.is_dir():
            raise RuntimeError("official v1.006 Data directory not found in ZIP")
        intermediate = temp / "intermediate"
        asset_stats = port_assets(source_root, current_root, intermediate, OVERRIDES)
        for name in ("level0", "level1"):
            shutil.copy2(current_root / name, intermediate / name)
        static_counts = patch_static_assets(intermediate, output_root)
        validation = validate_output(source_root, output_root)

    result = {
        "source": manifest,
        "asset_stats": asset_stats,
        "static_labels": static_counts,
        "validation": validation,
        "output_sha256": {name: sha256(output_root / name) for name in EXPECTED_FILES},
    }
    (output_root / "build-manifest.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release_zip", type=Path)
    parser.add_argument("current_data", type=Path)
    parser.add_argument("output", type=Path)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = build(args.release_zip, args.current_data, args.output)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
