#!/usr/bin/env python3
"""Build a single-APK Korean release that can coexist with the official app.

The input artifacts are pinned to the latest tracked v1.003 release.  The
base APK's ARM64 native libraries are supplied by its ABI split, so this tool
merges those libraries into the base APK, removes split-only manifest entries,
renames the application package, aligns the result, and signs it with the
project's local release key.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path


WORKSPACE = Path(__file__).resolve().parents[2]
SOURCE_RELEASE = WORKSPACE / "work/translation/releases/yc-2.7.13-ko-v1.003"
BASE_APK = SOURCE_RELEASE / "your-chronicle-2.7.13-full-ko-signed.apk"
ABI_APK = SOURCE_RELEASE / "split_config.arm64_v8a-ko-signed.apk"
OUTPUT_RELEASE = WORKSPACE / "work/translation/releases/yc-2.7.13-ko-v1.003-ko-universal"
OUTPUT_APK = OUTPUT_RELEASE / "your-chronicle-2.7.13-ko-universal-signed.apk"
ZIPALIGN = Path("/opt/homebrew/share/android-commandlinetools/build-tools/35.0.1/zipalign")
SIGNER = WORKSPACE / "work/tools/sign_apk_with_keychain.py"

OLD_PACKAGE = "com.SamuraiGames.YourChronicle"
NEW_PACKAGE = "com.SamuraiGames.YourChronicle.ko"
EXPECTED_SHA256 = {
    BASE_APK: "8bcc1eab3eebe689c6637a2ce7a1cada62a68f89a8f809589b0f633aaf86a534",
    ABI_APK: "a2c9ef4d0090ab29aff3c0f1880253243b0cb25ae88ce189314a51c0680573df",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def run(command: list[str], *, env: dict[str, str] | None = None) -> None:
    print("$", " ".join(str(part) for part in command))
    subprocess.run(command, check=True, env=env)


def decode_utf16_string(data: bytes, start: int) -> tuple[str, int]:
    length = struct.unpack_from("<H", data, start)[0]
    cursor = start + 2
    if length & 0x8000:
        length = ((length & 0x7FFF) << 16) | struct.unpack_from("<H", data, cursor)[0]
        cursor += 2
    raw = data[cursor : cursor + length * 2]
    end = cursor + length * 2 + 2
    return raw.decode("utf-16le"), end


def encode_utf16_string(value: str) -> bytes:
    encoded = value.encode("utf-16le")
    units = len(encoded) // 2
    if units <= 0x7FFF:
        prefix = struct.pack("<H", units)
    else:
        prefix = struct.pack("<HH", 0x8000 | (units >> 16), units & 0xFFFF)
    return prefix + encoded + b"\x00\x00"


def patch_string_pool(xml: bytes) -> tuple[bytes, list[str]]:
    """Replace package-prefixed strings while retaining string indices."""
    chunk_type, header_size, chunk_size = struct.unpack_from("<HHI", xml, 0)
    if chunk_type != 0x0003:
        raise ValueError("not an Android binary XML document")

    pool_pos = 8
    pool_type, pool_header_size, pool_size = struct.unpack_from("<HHI", xml, pool_pos)
    if pool_type != 0x0001:
        raise ValueError("manifest does not start with a string pool")
    count, style_count, flags, strings_start, styles_start = struct.unpack_from(
        "<IIIII", xml, pool_pos + 8
    )
    offsets = struct.unpack_from("<" + "I" * count, xml, pool_pos + pool_header_size)
    absolute_strings_start = pool_pos + strings_start
    strings: list[str] = []
    for offset in offsets:
        value, _ = decode_utf16_string(xml, absolute_strings_start + offset)
        strings.append(value)

    replaced = [value.replace(OLD_PACKAGE, NEW_PACKAGE) for value in strings]
    if replaced == strings:
        raise ValueError("package string was not found in manifest")

    string_data = b"".join(encode_utf16_string(value) for value in replaced)
    string_data += b"\x00" * ((-len(string_data)) % 4)
    style_offsets = xml[pool_pos + pool_header_size + count * 4 : absolute_strings_start]
    style_data = b""
    if style_count:
        absolute_styles_start = pool_pos + styles_start
        style_data = xml[absolute_styles_start : pool_pos + pool_size]
    new_strings_start = pool_header_size + count * 4 + style_count * 4
    new_styles_start = new_strings_start + len(string_data) if style_count else 0
    new_pool_size = new_strings_start + len(string_data) + len(style_data)
    new_pool = bytearray(
        struct.pack("<HHI", 0x0001, pool_header_size, new_pool_size)
        + struct.pack("<IIIII", count, style_count, flags, new_strings_start, new_styles_start)
        + style_offsets
    )
    new_offsets: list[int] = []
    cursor = 0
    for value in replaced:
        new_offsets.append(cursor)
        cursor += len(encode_utf16_string(value))
    offset_bytes_start = pool_pos + pool_header_size
    offset_bytes = struct.pack("<" + "I" * count, *new_offsets)
    new_pool[offset_bytes_start - pool_pos : offset_bytes_start - pool_pos] = offset_bytes
    new_pool.extend(string_data)
    new_pool.extend(style_data)

    old_pool_end = pool_pos + pool_size
    rebuilt = xml[:pool_pos] + bytes(new_pool) + xml[old_pool_end:]
    return rebuilt, replaced


def _attribute_strings(chunk: bytes, strings: list[str]) -> list[tuple[int, int, int, int, int]]:
    _, _, _, _, attr_start, attr_size, attr_count, _, _, _ = struct.unpack_from(
        "<IIIIHHHHHH", chunk, 8
    )
    attributes = []
    for index in range(attr_count):
        offset = 16 + attr_start + index * attr_size
        namespace, name, raw_value = struct.unpack_from("<III", chunk, offset)
        _, _, value_type, value_data = struct.unpack_from("<HBBI", chunk, offset + 12)
        attributes.append((namespace, name, raw_value, value_type, value_data))
    return attributes


def patch_manifest(xml: bytes, *, remove_split_requirements: bool) -> bytes:
    xml, strings = patch_string_pool(xml)
    chunks: list[bytes] = []
    position = 8
    skip_depth = 0
    while position < len(xml):
        chunk_type, header_size, size = struct.unpack_from("<HHI", xml, position)
        chunk = bytearray(xml[position : position + size])
        if chunk_type == 0x0102:  # RES_XML_START_ELEMENT_TYPE
            _, _, _, name, attr_start, attr_size, attr_count, _, _, _ = struct.unpack_from(
                "<IIIIHHHHHH", chunk, 8
            )
            element_name = strings[name]
            attributes = _attribute_strings(chunk, strings)
            attr_names = [strings[item[1]] for item in attributes]
            metadata_name = None
            for item, attr_name in zip(attributes, attr_names):
                _, _, raw_value, value_type, value_data = item
                if attr_name == "name":
                    value_index = raw_value if raw_value < len(strings) else value_data
                    if value_type == 0x03 and value_index < len(strings):
                        metadata_name = strings[value_index]
            if (
                remove_split_requirements
                and element_name == "meta-data"
                and metadata_name == "com.android.vending.splits.required"
            ):
                skip_depth = 1
                position += size
                continue
            if skip_depth:
                skip_depth += 1
                position += size
                continue
            if remove_split_requirements and element_name == "manifest":
                kept = [
                    item
                    for item, attr_name in zip(attributes, attr_names)
                    if attr_name not in {"requiredSplitTypes", "splitTypes"}
                ]
                if len(kept) != attr_count:
                    attributes_start = 16 + attr_start
                    prefix = bytes(chunk[:attributes_start])
                    suffix = bytes(chunk[attributes_start + attr_count * attr_size :])
                    attribute_bytes = b"".join(
                        bytes(chunk[attributes_start + index * attr_size : attributes_start + (index + 1) * attr_size])
                        for index, item in enumerate(attributes)
                        if item in kept
                    )
                    chunk = bytearray(prefix + attribute_bytes + suffix)
                    struct.pack_into("<H", chunk, 28, len(kept))
                    struct.pack_into("<I", chunk, 4, len(chunk))
        elif chunk_type == 0x0103:  # RES_XML_END_ELEMENT_TYPE
            if skip_depth:
                skip_depth -= 1
                position += size
                continue
        if skip_depth:
            position += size
            continue
        chunks.append(bytes(chunk))
        position += size

    result = struct.pack("<HHI", 0x0003, 8, 8 + sum(map(len, chunks))) + b"".join(chunks)
    return result


def patch_manifest_package(xml: bytes, *, remove_split_requirements: bool) -> bytes:
    return patch_manifest(xml, remove_split_requirements=remove_split_requirements)


def patch_resources_package(data: bytes) -> bytes:
    """Rename the fixed-width package name stored in resources.arsc."""
    old = OLD_PACKAGE.encode("utf-16le")
    matches = []
    cursor = 0
    while True:
        index = data.find(old, cursor)
        if index < 0:
            break
        field = data[index : index + 256]
        if len(field) == 256 and field.decode("utf-16le").rstrip("\x00") == OLD_PACKAGE:
            matches.append(index)
        cursor = index + len(old)
    if len(matches) != 1:
        raise ValueError(f"expected one resources.arsc package name, found {len(matches)}")
    replacement = NEW_PACKAGE.encode("utf-16le")
    replacement += b"\x00" * (256 - len(replacement))
    start = matches[0]
    return data[:start] + replacement + data[start + 256 :]


def zip_info_for(source: zipfile.ZipInfo, *, stored: bool) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(source.filename, date_time=source.date_time)
    info.comment = source.comment
    info.extra = source.extra
    info.external_attr = source.external_attr
    info.create_system = source.create_system
    info.compress_type = zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED
    return info


def build_unsigned(output: Path) -> None:
    with zipfile.ZipFile(BASE_APK) as base, zipfile.ZipFile(ABI_APK) as abi, zipfile.ZipFile(output, "w") as target:
        names = set()
        for source in (base,):
            for source_info in source.infolist():
                if source_info.is_dir() or source_info.filename.startswith("META-INF/"):
                    continue
                data = source.read(source_info)
                if source_info.filename == "AndroidManifest.xml":
                    data = patch_manifest_package(data, remove_split_requirements=True)
                elif source_info.filename == "resources.arsc":
                    data = patch_resources_package(data)
                stored = source_info.filename == "resources.arsc"
                target.writestr(zip_info_for(source_info, stored=stored), data)
                names.add(source_info.filename)
        for source_info in abi.infolist():
            if source_info.is_dir() or not source_info.filename.startswith("lib/"):
                continue
            if source_info.filename in names:
                raise ValueError(f"duplicate merged entry: {source_info.filename}")
            target.writestr(zip_info_for(source_info, stored=True), abi.read(source_info))


def main() -> None:
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+", NEW_PACKAGE):
        raise SystemExit(f"invalid package name: {NEW_PACKAGE}")
    if OUTPUT_RELEASE.exists():
        raise SystemExit(f"output directory already exists: {OUTPUT_RELEASE}")
    for path, expected in EXPECTED_SHA256.items():
        if not path.exists():
            raise SystemExit(f"missing pinned input: {path}")
        actual = sha256(path)
        if actual != expected:
            raise SystemExit(f"input hash mismatch for {path}: {actual}")
    if not ZIPALIGN.exists():
        raise SystemExit(f"missing zipalign: {ZIPALIGN}")

    OUTPUT_RELEASE.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix="yc-ko-universal-") as temp:
        unsigned = Path(temp) / "unsigned.apk"
        aligned = Path(temp) / "aligned.apk"
        build_unsigned(unsigned)
        run([str(ZIPALIGN), "-f", "-p", "4", str(unsigned), str(aligned)])
        run(["python3", str(SIGNER), str(aligned), str(OUTPUT_APK)])
        idsig = Path(str(OUTPUT_APK) + ".idsig")
        if idsig.exists():
            idsig.unlink()
    print(f"created: {OUTPUT_APK}")


if __name__ == "__main__":
    main()
