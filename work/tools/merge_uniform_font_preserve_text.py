#!/usr/bin/env python3
"""Replace only the TMP font/atlas in a translated sharedassets0 asset."""

from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

import UnityPy
from TypeTreeGeneratorAPI import TypeTreeGenerator
from UnityPy.helpers.TypeTreeNode import TypeTreeNode


WORKSPACE = Path(__file__).resolve().parents[2]
IL2CPP_PATH = WORKSPACE / "work/your-chronicle-apk/split-extracted/lib/arm64-v8a/libil2cpp.so"
METADATA_PATH = WORKSPACE / "work/your-chronicle-apk/base-extracted/assets/bin/Data/Managed/Metadata/global-metadata.dat"


def make_node(generator: TypeTreeGenerator) -> TypeTreeNode:
    nodes = generator.get_nodes("Unity.TextMeshPro", "TMPro.TMP_FontAsset")
    return TypeTreeNode.from_list(
        [{**node.__dict__, "m_ByteSize": 0, "m_Version": 0} for node in nodes]
    )


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit(
            "usage: merge_uniform_font_preserve_text.py TRANSLATED_SHAREDASSETS0 UNIFORM_SHAREDASSETS0 OUTPUT_SHAREDASSETS0"
        )
    translated = Path(sys.argv[1])
    uniform = Path(sys.argv[2])
    destination = Path(sys.argv[3])
    if not translated.is_file() or not uniform.is_file():
        raise SystemExit("both input sharedassets0 files must exist")
    if destination.exists():
        raise SystemExit(f"refusing to overwrite existing output: {destination}")

    generator = TypeTreeGenerator("6000.0.58f2", generator="AssetsTools")
    generator.load_il2cpp(IL2CPP_PATH.read_bytes(), METADATA_PATH.read_bytes())
    node = make_node(generator)
    translated_env = UnityPy.load(str(translated))
    uniform_env = UnityPy.load(str(uniform))

    translated_font_reader = next(obj for obj in translated_env.objects if obj.path_id == 477)
    translated_atlas_reader = next(obj for obj in translated_env.objects if obj.path_id == 18)
    uniform_font_reader = next(obj for obj in uniform_env.objects if obj.path_id == 477)
    uniform_atlas_reader = next(obj for obj in uniform_env.objects if obj.path_id == 18)

    translated_font_reader.save_typetree(
        uniform_font_reader.parse_as_dict(node=node, check_read=False),
        nodes=node,
    )
    translated_atlas = translated_atlas_reader.read()
    uniform_atlas = uniform_atlas_reader.read()
    translated_atlas.image = uniform_atlas.image
    translated_atlas_reader.save_typetree(translated_atlas)

    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="uniform-font-merge-", dir=destination.parent) as temp_dir:
        translated_env.save(out_path=temp_dir)
        generated = Path(temp_dir) / next(iter(translated_env.files)).split("/")[-1]
        if not generated.exists():
            raise SystemExit(f"UnityPy did not create expected asset: {generated}")
        shutil.move(str(generated), str(destination))

    print(f"output: {destination}")
    print("replaced objects: TMP font 477, atlas texture 18")
    print("preserved: translated sharedassets0 text and all non-font objects")


if __name__ == "__main__":
    main()
