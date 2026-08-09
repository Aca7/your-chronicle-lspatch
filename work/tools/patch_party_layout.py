#!/usr/bin/env python3
"""Align the shared party headers and skill values in current Mac assets."""

from __future__ import annotations

import argparse
import base64
import math
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

import UnityPy


TOOLS = Path(__file__).resolve().parent
ASSET_TOOL = TOOLS / "pc_scene_labels_assets_tools" / "pc_scene_labels_assets_tools.csproj"
PARTY_ROOTS = (
    "[Template]AllyParty",
    "[Template]AllyReserve",
    "[MobileTemplate]AllyParty",
    "[MobileTemplate]AllyReserve",
)
MOBILE_ROOTS = ("[MobileTemplate]AllyParty", "[MobileTemplate]AllyReserve")


def horizontal_bounds(
    parent_left: float,
    parent_width: float,
    anchored_x: float,
    size_delta_x: float,
    anchor_min_x: float,
    anchor_max_x: float,
    pivot_x: float,
) -> tuple[float, float]:
    width = parent_width * (anchor_max_x - anchor_min_x) + size_delta_x
    anchor = parent_left + parent_width * (
        anchor_min_x + (anchor_max_x - anchor_min_x) * pivot_x
    )
    return anchor + anchored_x - pivot_x * width, width


def tmp_alignment_offsets(raw: bytes | bytearray) -> tuple[int, int, int]:
    if len(raw) < 92:
        raise RuntimeError("TMP component is too short")
    text_length = struct.unpack_from("<I", raw, 88)[0]
    horizontal = ((312 + text_length + 3) // 4) * 4
    if horizontal + 12 > len(raw):
        raise RuntimeError("TMP alignment fields are out of bounds")
    return horizontal, horizontal + 4, horizontal + 8


class AssetGraph:
    def __init__(self, path: Path):
        self.environment = UnityPy.load(str(path))
        self.objects = {reader.path_id: reader for reader in self.environment.objects}
        self.game_objects = {}
        self.rect_by_game_object = {}
        self.game_object_by_rect = {}
        self.children_by_rect = {}
        for reader in self.environment.objects:
            if reader.type.name != "GameObject":
                continue
            data = reader.read()
            self.game_objects[reader.path_id] = data
            for component in data.m_Component:
                component_reader = self.objects[component.component.path_id]
                if component_reader.type.name == "RectTransform":
                    self.rect_by_game_object[reader.path_id] = component_reader.path_id
                    self.game_object_by_rect[component_reader.path_id] = reader.path_id
                    break
        for rect_id, game_object_id in self.game_object_by_rect.items():
            father = self.objects[rect_id].read().m_Father.path_id
            self.children_by_rect.setdefault(father, []).append(game_object_id)

    def root(self, name: str) -> int:
        matches = [
            game_object_id
            for game_object_id, data in self.game_objects.items()
            if data.m_Name == name
        ]
        if len(matches) != 1:
            raise RuntimeError(f"expected one root named {name!r}, found {matches}")
        return matches[0]

    def child(self, parent: int, name: str) -> int:
        matches = [
            game_object_id
            for game_object_id in self.children_by_rect.get(self.rect_by_game_object[parent], [])
            if self.game_objects[game_object_id].m_Name == name
        ]
        if len(matches) != 1:
            parent_name = self.game_objects[parent].m_Name
            raise RuntimeError(f"expected one child {name!r} under {parent_name!r}, found {matches}")
        return matches[0]

    def maybe_child(self, parent: int, name: str) -> int | None:
        matches = [
            game_object_id
            for game_object_id in self.children_by_rect.get(self.rect_by_game_object[parent], [])
            if self.game_objects[game_object_id].m_Name == name
        ]
        if len(matches) > 1:
            raise RuntimeError(f"ambiguous child {name!r} under {self.game_objects[parent].m_Name!r}")
        return matches[0] if matches else None

    def rect(self, game_object: int):
        return self.objects[self.rect_by_game_object[game_object]]

    def tmp(self, game_object: int):
        matches = [
            self.objects[component.component.path_id]
            for component in self.game_objects[game_object].m_Component
            if self.objects[component.component.path_id].type.name == "MonoBehaviour"
        ]
        if len(matches) != 1:
            raise RuntimeError(f"expected one TMP component on {self.game_objects[game_object].m_Name!r}")
        return matches[0]

    def bounds(self, game_object: int, root: int) -> tuple[float, float]:
        root_rect = self.rect_by_game_object[root]

        def visit(rect_id: int) -> tuple[float, float]:
            data = self.objects[rect_id].read()
            if rect_id == root_rect:
                return 0.0, float(data.m_SizeDelta.x)
            parent_left, parent_width = visit(data.m_Father.path_id)
            return horizontal_bounds(
                parent_left,
                parent_width,
                float(data.m_AnchoredPosition.x),
                float(data.m_SizeDelta.x),
                float(data.m_AnchorMin.x),
                float(data.m_AnchorMax.x),
                float(data.m_Pivot.x),
            )

        return visit(self.rect_by_game_object[game_object])


def patch_rect(
    graph: AssetGraph,
    game_object: int,
    raw: dict[int, bytes],
    *,
    x: float,
    width: float | None = None,
) -> None:
    reader = graph.rect(game_object)
    data = reader.read()
    changed = not math.isclose(float(data.m_AnchoredPosition.x), x, abs_tol=0.0001)
    data.m_AnchoredPosition.x = x
    if width is not None:
        changed |= not math.isclose(float(data.m_SizeDelta.x), width, abs_tol=0.0001)
        data.m_SizeDelta.x = width
    if changed:
        raw[reader.path_id] = reader.save_typetree(data)


def patch_tmp_center(graph: AssetGraph, game_object: int, raw_objects: dict[int, bytes]) -> None:
    reader = graph.tmp(game_object)
    raw = bytearray(reader.get_raw_data())
    offsets = tmp_alignment_offsets(raw)
    changed = False
    for offset, expected in zip(offsets, (2, 512, 65535)):
        current = struct.unpack_from("<i", raw, offset)[0]
        if current != expected:
            struct.pack_into("<i", raw, offset, expected)
            changed = True
    if changed:
        raw_objects[reader.path_id] = bytes(raw)


def write_manifest(path: Path, objects: dict[int, bytes]) -> None:
    lines = [
        f"{path_id}\t{base64.b64encode(raw).decode('ascii')}"
        for path_id, raw in sorted(objects.items())
    ]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="ascii")


def create_manifests(data_root: Path, level1_manifest: Path, shared_manifest: Path) -> dict[str, int]:
    level1 = AssetGraph(data_root / "level1")
    level1_raw: dict[int, bytes] = {}
    label_root = level1.root("PartyLabelCanvas")
    skill_header = level1.child(label_root, "[Canvas]SkillCanavas")
    for name, x in (("[Text]Name(TMP)", -100.0), ("[Text]FirstLabel(TMP)", 20.0), ("[Text]SecondLabel(TMP)", 161.0)):
        patch_rect(level1, level1.child(skill_header, name), level1_raw, x=x)
    write_manifest(level1_manifest, level1_raw)

    shared = AssetGraph(data_root / "sharedassets1.assets")
    shared_raw: dict[int, bytes] = {}
    for root_name in PARTY_ROOTS:
        root = shared.root(root_name)
        skill = shared.child(root, "[Canvas]SkillText")
        patch_tmp_center(shared, shared.child(skill, "[Text]DefaultSkill(TMP)"), shared_raw)
        patch_tmp_center(shared, shared.child(skill, "[Text]PreferredSkill(TMP)"), shared_raw)

    for root_name in MOBILE_ROOTS:
        root = shared.root(root_name)
        patch_rect(shared, shared.child(root, "[Text]Name(TMP)"), shared_raw, x=82.0, width=120.0)
        patch_rect(shared, shared.child(root, "[Text]Level(TMP)"), shared_raw, x=-328.0, width=80.0)

        status = shared.child(root, "[Canvas]StatusText")
        patch_rect(shared, status, shared_raw, x=-126.0, width=282.0)
        for name, x, width in (
            ("[Text]HP(TMP)", -162.0, 40.0),
            ("[Text]Atk(TMP)", -122.0, 40.0),
            ("[Text]Def(TMP)", -82.0, 40.0),
            ("[Text]Matk(TMP)", -42.0, 40.0),
            ("[Text]Mdef(TMP)", -2.0, 40.0),
            ("[Text]Int(TMP)", 40.0, 42.0),
        ):
            patch_rect(shared, shared.child(status, name), shared_raw, x=x, width=width)
        background_names = (
            ("BackImage3", "BackImage4", "BackImage5")
            if root_name.endswith("AllyParty")
            else ("BackImage1", "BackImage3", "BackImage5")
        )
        for name, x in zip(background_names, (-162.0, -82.0, -2.0)):
            patch_rect(shared, shared.child(status, name), shared_raw, x=x, width=40.0)

        skill = shared.child(root, "[Canvas]SkillText")
        patch_rect(shared, skill, shared_raw, x=-126.0, width=282.0)
        patch_rect(shared, shared.child(skill, "BackImage6"), shared_raw, x=0.0, width=141.0)
        if root_name.endswith("AllyParty"):
            skill_positions = (("[Text]DefaultSkill(TMP)", -282.0), ("[Text]PreferredSkill(TMP)", -141.0))
        else:
            skill_positions = (("[Text]DefaultSkill(TMP)", -141.0), ("[Text]PreferredSkill(TMP)", 0.0))
        for name, x in skill_positions:
            patch_rect(shared, shared.child(skill, name), shared_raw, x=x, width=141.0)

    write_manifest(shared_manifest, shared_raw)
    return {"level1": len(level1_raw), "sharedassets1.assets": len(shared_raw)}


def validate_party_layout(level1_path: Path, shared_path: Path) -> dict[str, int]:
    expected_status = {
        "[Text]Name(TMP)": (82.0, 120.0),
        "[Text]Level(TMP)": (202.0, 80.0),
        "[Text]HP(TMP)": (282.0, 40.0),
        "[Text]Atk(TMP)": (322.0, 40.0),
        "[Text]Def(TMP)": (362.0, 40.0),
        "[Text]Matk(TMP)": (402.0, 40.0),
        "[Text]Mdef(TMP)": (442.0, 40.0),
    }
    expected_skill = {
        "[Text]Name(TMP)": (82.0, 120.0),
        "[Text]DefaultSkill(TMP)": (202.0, 141.0),
        "[Text]PreferredSkill(TMP)": (343.0, 141.0),
    }
    wrong = []

    def check(label: str, actual: tuple[float, float], expected: tuple[float, float]) -> None:
        if not all(math.isclose(a, b, abs_tol=0.001) for a, b in zip(actual, expected)):
            wrong.append(f"{label}: {actual} != {expected}")

    level1 = AssetGraph(level1_path)
    label_root = level1.root("PartyLabelCanvas")
    status_header = level1.child(label_root, "[Canvas]StatusText")
    for name, expected in expected_status.items():
        check(f"header/status/{name}", level1.bounds(level1.child(status_header, name), label_root), expected)
    skill_header = level1.child(label_root, "[Canvas]SkillCanavas")
    for name, expected in (
        ("[Text]Name(TMP)", expected_skill["[Text]Name(TMP)"]),
        ("[Text]FirstLabel(TMP)", expected_skill["[Text]DefaultSkill(TMP)"]),
        ("[Text]SecondLabel(TMP)", expected_skill["[Text]PreferredSkill(TMP)"]),
    ):
        check(f"header/skill/{name}", level1.bounds(level1.child(skill_header, name), label_root), expected)

    shared = AssetGraph(shared_path)
    centered = 0
    for root_name in PARTY_ROOTS:
        root = shared.root(root_name)
        status = shared.child(root, "[Canvas]StatusText")
        skill = shared.child(root, "[Canvas]SkillText")
        for name, expected in expected_status.items():
            if name == "[Text]Name(TMP)":
                game_object = shared.child(root, name)
            elif name == "[Text]Level(TMP)":
                game_object = shared.maybe_child(root, name) or shared.child(status, name)
            else:
                game_object = shared.child(status, name)
            check(f"{root_name}/status/{name}", shared.bounds(game_object, root), expected)
        for name, expected in expected_skill.items():
            game_object = shared.child(root, name) if name == "[Text]Name(TMP)" else shared.child(skill, name)
            check(f"{root_name}/skill/{name}", shared.bounds(game_object, root), expected)
        for name in ("[Text]DefaultSkill(TMP)", "[Text]PreferredSkill(TMP)"):
            reader = shared.tmp(shared.child(skill, name))
            raw = reader.get_raw_data()
            values = tuple(struct.unpack_from("<i", raw, offset)[0] for offset in tmp_alignment_offsets(raw))
            if values != (2, 512, 65535):
                wrong.append(f"{root_name}/{name} alignment={values}")
            centered += 1
    if wrong:
        raise RuntimeError("party layout validation failed: " + "; ".join(wrong))
    return {
        "headers": len(expected_status) + len(expected_skill),
        "rows": len(PARTY_ROOTS),
        "centered_skill_values": centered,
    }


def apply_party_layout(data_root: Path) -> dict[str, int]:
    if not (data_root / "level1").is_file() or not (data_root / "sharedassets1.assets").is_file():
        raise RuntimeError(f"Mac Data assets not found: {data_root}")
    with tempfile.TemporaryDirectory(prefix="yc-party-layout-") as temp_value:
        temp = Path(temp_value)
        level1_manifest = temp / "level1.tsv"
        shared_manifest = temp / "sharedassets1.tsv"
        counts = create_manifests(data_root, level1_manifest, shared_manifest)
        outputs = {}
        for name, manifest in (("level1", level1_manifest), ("sharedassets1.assets", shared_manifest)):
            output = temp / name
            if counts[name]:
                subprocess.run(
                    [
                        "dotnet",
                        "run",
                        "--project",
                        str(ASSET_TOOL),
                        "--configuration",
                        "Release",
                        "--",
                        str(data_root / name),
                        str(output),
                        "raw-manifest",
                        str(manifest),
                    ],
                    check=True,
                    stdout=subprocess.DEVNULL,
                )
            else:
                shutil.copy2(data_root / name, output)
            outputs[name] = output
        validation = validate_party_layout(outputs["level1"], outputs["sharedassets1.assets"])
        for name, output in outputs.items():
            output.replace(data_root / name)
    return {**counts, **validation}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_root", type=Path)
    args = parser.parse_args()
    print(apply_party_layout(args.data_root))


if __name__ == "__main__":
    main()
