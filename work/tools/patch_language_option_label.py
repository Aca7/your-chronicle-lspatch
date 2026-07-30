#!/usr/bin/env python3
"""Change the language selector's Chinese-slot label to Korean."""

from __future__ import annotations

import struct
import shutil
import tempfile
from pathlib import Path

import UnityPy


WORKSPACE = Path(__file__).resolve().parents[2]
SOURCE = Path(
    __import__("os").environ.get(
        "YC_LANGUAGE_LABEL_SOURCE",
        str(
            WORKSPACE
            / "work/translation/level-scene-patched/"
            "sharedassets0.assets-font-nanum-repacked-fixed"
        ),
    )
)
OUTPUT = Path(
    __import__("os").environ.get(
        "YC_LANGUAGE_LABEL_OUTPUT",
        str(
            WORKSPACE
            / "work/translation/level-scene-patched/"
            "sharedassets0.assets-font-nanum-repacked-fixed-language-ko"
        ),
    )
)


def replace_m_name(raw: bytes, old: str, new: str) -> tuple[bytes, bool]:
    """Replace the common MonoBehaviour m_Name field in this Unity build."""

    if len(raw) < 92:
        return raw, False
    length = struct.unpack_from("<I", raw, 88)[0]
    end = 92 + length
    if length > 4096 or end > len(raw):
        return raw, False
    try:
        current = raw[92:end].decode("utf-8")
    except UnicodeDecodeError:
        return raw, False
    if current != old:
        return raw, False

    encoded = new.encode("utf-8")
    padding = b"\0" * ((-len(encoded)) % 4)
    patched = (
        raw[:88]
        + struct.pack("<I", len(encoded))
        + encoded
        + padding
        + raw[(end + 3) & ~3 :]
    )
    return patched, True


def main() -> None:
    if not SOURCE.is_file():
        raise SystemExit(f"source not found: {SOURCE}")
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite existing output: {OUTPUT}")

    environment = UnityPy.load(str(SOURCE))
    changed = 0
    labels: list[tuple[int, str]] = []
    for assets_file in environment.files.values():
        for reader in assets_file.objects.values():
            if reader.type.name != "MonoBehaviour":
                continue
            raw = reader.get_raw_data()
            patched, did_change = replace_m_name(raw, "中文", "한국어")
            if did_change:
                reader.set_raw_data(patched)
                changed += 1
                labels.append((reader.path_id, "中文 -> 한국어"))

    if changed != 1:
        raise SystemExit(f"expected exactly one Chinese language label, found {changed}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    # UnityPy preserves the source asset filename. Save in a temporary
    # directory so an output next to the source cannot move/overwrite it.
    with tempfile.TemporaryDirectory(prefix="language-label-", dir=OUTPUT.parent) as temp_dir:
        environment.save(out_path=temp_dir)
        generated = Path(temp_dir) / next(iter(environment.files)).split("/")[-1]
        if not generated.exists():
            raise SystemExit(f"UnityPy did not create the expected asset: {generated}")
        shutil.move(str(generated), str(OUTPUT))
    print(f"patched {SOURCE.name} -> {OUTPUT.name}: {labels}")


if __name__ == "__main__":
    main()
