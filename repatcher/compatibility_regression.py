"""Simulate older/newer clients without changing the installed game.

Version labels are synthetic, not copies of unreleased/absent Steam builds.
The future fixture changes script/object/file IDs, both script hashes, component
names and UnityEvents, and adds unknown TMP suffix fields.
"""
import copy
import csv
import hashlib
import io
import re
import shutil
import struct
import subprocess
import sys
import uuid
from pathlib import Path

import UnityPy
from TypeTreeGeneratorAPI import TypeTreeGenerator
from UnityPy.helpers.TypeTreeNode import TypeTreeNode
from UnityPy.helpers import TypeTreeHelper
from UnityPy.streams import EndianBinaryReader
from patch_pc_textassets import decode_text_asset, encode_text_asset, text
from unity_io import close_environment

root = Path(__file__).resolve().parent
game = Path(sys.argv[1]).resolve()
exe = root / 'dist/한국어패치기.exe'
test = root / ('test-compat-' + uuid.uuid4().hex)
names = ('resources.assets', 'sharedassets0.assets', 'sharedassets1.assets', 'level0', 'level1', 'globalgamemanagers.assets')
original_hashes = {name: hashlib.sha256((game / name).read_bytes()).hexdigest() for name in names}

def string(value):
    b = value.encode('utf8')
    return struct.pack('<I', len(b)) + b + b'\0' * (-len(b) % 4)

def string_end(raw, at):
    return (at + 4 + struct.unpack_from('<I', raw, at)[0] + 3) & ~3

def save(env, path):
    data = next(iter(env.files.values())).save()
    close_environment(env)
    path.write_bytes(data)

def run(source, label, expected=0, repeated=False):
    output = test / label
    report = test / (label + '.txt')
    p = subprocess.run([str(exe), '--stage', str(source), str(output), '--report', str(report)])
    message = report.read_text(encoding='utf-8-sig')
    assert p.returncode == expected, message
    if expected:
        assert not output.exists(), 'Rejected input created output'
    else:
        if repeated:
            assert 'UI 복원 0개 / 폰트 객체 0개' in message, message
        else:
            assert int(re.search(r'UI 복원 (\d+)개', message)[1]) > 0, message
        assert '건너뜀 0개' in message, message
        if repeated:
            assert '교체할 파일 0개' in message, message
        # Stage emits changed files only. Supply unchanged fixture files for
        # the independent object comparison, without changing the report.
        for name in names:
            if not (output / name).exists():
                shutil.copyfile(source / name, output / name)
    print(label + ': ' + message.splitlines()[2])
    return output

def fixture(label):
    folder = test / label
    folder.mkdir(parents=True)
    for name in names:
        shutil.copyfile(game / name, folder / name)
    # Always exercise an actual, known translation even when the user's
    # installed client has already been patched. This is an isolated fixture.
    env = UnityPy.load(str(folder / 'sharedassets0.assets'))
    obj = next(o for o in env.objects if o.path_id == 569)
    raw = obj.get_raw_data()
    obj.set_raw_data(raw[:88] + string('OK') + raw[string_end(raw, 88):])
    save(env, folder / 'sharedassets0.assets')
    return folder

# Independently use current IL2CPP type trees to relocate ALL affected PPtrs.
# Production uses neither this generator nor a raw search/replace of references.
generator = TypeTreeGenerator('6000.0.85f2', generator='AssetsTools')
generator.load_il2cpp((game.parent / 'GameAssembly.dll').read_bytes(), (game / 'il2cpp_data/Metadata/global-metadata.dat').read_bytes())
global_env = UnityPy.load(str(game / 'globalgamemanagers.assets'))
scripts = {o.path_id: o.read_typetree() for o in global_env.objects if o.type.name == 'MonoScript'}
close_environment(global_env)
font_script = next(i for i, d in scripts.items() if d['m_ClassName'] == 'TMP_FontAsset' and d['m_Namespace'] == 'TMPro')
ui_script = next(i for i, d in scripts.items() if d['m_ClassName'] == 'TextMeshProUGUI' and d['m_Namespace'] == 'TMPro')
nodes = {}

def node_for(obj):
    if obj.type.name != 'MonoBehaviour':
        return obj._get_typetree_node()
    raw = obj.get_raw_data()
    file_id, path_id = struct.unpack_from('<iq', raw, 16)
    assert file_id > 0 and obj.assets_file.externals[file_id - 1].path == 'globalgamemanagers.assets'
    script = scripts[path_id]
    key = (script['m_AssemblyName'], (script['m_Namespace'] + '.' if script['m_Namespace'] else '') + script['m_ClassName'])
    if key not in nodes:
        ns = generator.get_nodes(*key)
        nodes[key] = TypeTreeNode.from_list([{**n.__dict__, 'm_ByteSize': 0, 'm_Version': 0} for n in ns])
    return nodes[key]

def remap(value, file_id, mapping):
    changed = False
    if isinstance(value, dict):
        if set(value) == {'m_FileID', 'm_PathID'}:
            if value['m_FileID'] == file_id and value['m_PathID'] in mapping:
                value['m_PathID'] = mapping[value['m_PathID']]
                return True
        for child in value.values():
            changed = remap(child, file_id, mapping) or changed
    elif isinstance(value, (list, tuple)):
        for child in value:
            changed = remap(child, file_id, mapping) or changed
    return changed

def relocate_fonts(folder):
    mapping = {2: 900010, 18: 900011, 568: 900012, 20: 900013}
    for name in names[:-1]:
        env = UnityPy.load(str(folder / name))
        f = next(iter(env.files.values()))
        external = next((i + 1 for i, x in enumerate(f.externals) if x.path == 'sharedassets0.assets'), None)
        owner_id = 0 if name == 'sharedassets0.assets' else external
        if owner_id is not None:
            patterns = [struct.pack('<iq', owner_id, old) for old in mapping]
            for obj in list(f.objects.values()):
                raw = obj.get_raw_data()
                if not any(p in raw for p in patterns):
                    continue
                node = node_for(obj)
                data = obj.read_typetree(node)
                if remap(data, owner_id, mapping):
                    obj.save_typetree(data, node)
        if name == 'sharedassets0.assets':
            for old, new in mapping.items():
                obj = f.objects.pop(old)
                obj.path_id = new
                f.objects[new] = obj
        save(env, folder / name)

def set_version(folder, version):
    env = UnityPy.load(str(folder / 'sharedassets0.assets'))
    obj = next(o for o in env.objects if o.type.name == 'TextAsset' and str(o.peek_name()) == 'yc_version_list')
    raw = obj.get_raw_data()
    plain, key = decode_text_asset('yc_version_list', text(obj.read().m_Script))
    rows = list(csv.reader(io.StringIO(plain)))
    rows[1][0] = version
    out = io.StringIO(newline='')
    csv.writer(out, lineterminator='\n').writerows(rows)
    at = string_end(raw, 0)
    obj.set_raw_data(raw[:at] + string(encode_text_asset(out.getvalue(), key)) + raw[string_end(raw, at):])
    save(env, folder / 'sharedassets0.assets')

def mutate_scripts(folder, future):
    mapping = {font_script: 900001 if future else 800001, ui_script: 900002 if future else 800002}
    ui_hash = bytes.fromhex('b196e7ad14c6455cab73dc98ef032681' if future else 'cf62aad97f6c2dd5d482e2509c6c9528')
    env = UnityPy.load(str(folder / 'globalgamemanagers.assets'))
    f = next(iter(env.files.values()))
    for old, new in mapping.items():
        assert new == old or new not in f.objects or f.objects[new].type.name == 'MonoScript'
        obj = f.objects.pop(old)
        if new in f.objects:
            # Preserve displaced scripts at a spare ID and their existing users.
            raise AssertionError('Choose an unused simulated script ID')
        if old == ui_script:
            raw = bytearray(obj.get_raw_data())
            at = string_end(raw, 0) + 4
            raw[at:at + 16] = ui_hash
            obj.set_raw_data(raw)
        obj.path_id = new
        f.objects[new] = obj
    save(env, folder / 'globalgamemanagers.assets')
    for name in names[:-1]:
        env = UnityPy.load(str(folder / name))
        f = next(iter(env.files.values()))
        old_file = next(i + 1 for i, x in enumerate(f.externals) if x.path == 'globalgamemanagers.assets')
        f.externals.append(copy.copy(f.externals[old_file - 1]))
        new_file = len(f.externals)
        for obj in f.objects.values():
            if obj.type.name != 'MonoBehaviour':
                continue
            raw = bytearray(obj.get_raw_data())
            file_id, path_id = struct.unpack_from('<iq', raw, 16)
            if file_id != old_file or path_id not in mapping:
                continue
            struct.pack_into('<iq', raw, 16, new_file, mapping[path_id])
            obj.serialized_type.script_id = bytes.fromhex('1234567890abcdef1234567890abcdef')
            if path_id == ui_script:
                obj.serialized_type.old_type_hash = ui_hash
                if future:
                    raw.extend(b'FUTURE_TMP_FIELDS\0\x13\x37')
                    if name == 'sharedassets0.assets' and obj.path_id == 569:
                        # A name and a real persistent event move m_text away from 88.
                        at = string_end(raw, 28)
                        raw = raw[:28] + string('Future UI component') + raw[at:]
                        at = string_end(raw, 28) + 12 + 16 + 4 + 16 + 4
                        callback = b'\0' * 12 + string('') + string('FutureCallback') + struct.pack('<i', 0)
                        callback += b'\0' * 12 + string('') + b'\0' * 8 + string('future argument') + struct.pack('<ii', 1, 2)
                        raw = raw[:at] + struct.pack('<i', 1) + callback + raw[at + 4:]
            obj.set_raw_data(raw)
        save(env, folder / name)

def text_parts(raw):
    # Derive the string boundary independently from the current generated schema.
    key = ('Unity.TextMeshPro', 'TMPro.TextMeshProUGUI')
    if key not in nodes:
        ns = generator.get_nodes(*key)
        nodes[key] = TypeTreeNode.from_list([{**n.__dict__, 'm_ByteSize': 0, 'm_Version': 0} for n in ns])
    reader = EndianBinaryReader(raw, endian='<')
    for child in nodes[key].m_Children:
        at = reader.Position
        value = TypeTreeHelper.read_value(child, reader, TypeTreeHelper.TypeTreeConfig(True))
        if child.m_Name == 'm_text':
            return raw[:at], value, raw[reader.Position:]
    raise AssertionError('m_text missing')

for version, future in [('2.8.3', False), ('2.8.5', True)]:
    source = fixture('simulated-' + version)
    if future:
        relocate_fonts(source)
    set_version(source, version)
    mutate_scripts(source, future)
    output = run(source, 'result-' + version)
    changed_ui = 0
    for name in names[:-1]:
        a = UnityPy.load(str(source / name))
        b = UnityPy.load(str(output / name))
        left = {o.path_id: o for o in a.objects}
        right = {o.path_id: o for o in b.objects}
        assert left.keys() == right.keys()
        for path, obj in left.items():
            ar, br = obj.get_raw_data(), right[path].get_raw_data()
            if ar == br or obj.type.name != 'MonoBehaviour':
                continue
            if struct.unpack_from('<q', ar, 20)[0] != (900002 if future else 800002):
                continue
            prefix, old_text, suffix = text_parts(ar)
            new_prefix, new_text, new_suffix = text_parts(br)
            assert prefix == new_prefix and suffix == new_suffix, (name, path, 'non-text fields changed')
            changed_ui += 1
        close_environment(a)
        close_environment(b)
    report = (test / ('result-' + version + '.txt')).read_text(encoding='utf-8-sig')
    assert changed_ui == int(re.search(r'UI 복원 (\d+)개', report)[1]) and changed_ui > 0, changed_ui
    verified = UnityPy.load(str(output / 'sharedassets0.assets'))
    fixed = next(o for o in verified.objects if o.path_id == 569)
    assert text_parts(fixed.get_raw_data())[1] == '확인'
    close_environment(verified)
    # Unknown suffix fields survive, and the relocated font graph is valid.
    if future:
        a = UnityPy.load(str(source / 'sharedassets0.assets'))
        b = UnityPy.load(str(output / 'sharedassets0.assets'))
        left = {o.path_id: o for o in a.objects}
        right = {o.path_id: o for o in b.objects}
        assert left.keys() == right.keys()
        assert right[569].get_raw_data().endswith(b'FUTURE_TMP_FIELDS\0\x13\x37')
        assert b'FutureCallback' in right[569].get_raw_data()
        font = right[900012].get_raw_data()
        assert struct.unpack_from('<iq', font, 172) == (0, 900010)
        assert struct.unpack_from('<iq', font, 96568) == (0, 900011)
        material = right[900010].read_typetree()
        assert material['m_Shader']['m_PathID'] == 900013
        assert left[900012].get_raw_data()[:28] == font[:28]
        close_environment(a)
        close_environment(b)
    for name in names[:-1]:
        shutil.copyfile(output / name, source / name)
    hashes = {name: hashlib.sha256((source / name).read_bytes()).hexdigest() for name in names}
    run(source, 'repeat-' + version, repeated=True)
    assert hashes == {name: hashlib.sha256((source / name).read_bytes()).hexdigest() for name in names}
    if future:
        # An actual class mismatch must still reject before creating any output.
        env = UnityPy.load(str(source / 'sharedassets0.assets'))
        obj = next(o for o in env.objects if o.path_id == 900012)
        raw = bytearray(obj.get_raw_data())
        struct.pack_into('<q', raw, 20, 900002)
        obj.set_raw_data(raw)
        save(env, source / 'sharedassets0.assets')
        run(source, 'wrong-class-rejected', 1)

assert original_hashes == {name: hashlib.sha256((game / name).read_bytes()).hexdigest() for name in names}
print('PASS: simulated older/newer versions; relocated script, font, shader and external IDs; unknown UI hashes/suffix fields; variable name/event text offset; wrong class rejected; installed game unchanged')
print('Fixtures:', test)
