"""Apply only explicitly reviewed new 2.8.0 fields to the verified compatibility build."""
import hashlib
import json
import re
import shutil
from collections import Counter
from pathlib import Path
from patch_pc_textassets import load_tables, identity_header, language_groups, row_value, save_table, close_environment
from rebuild_pretendard_tmp_font import make_windows_font_node, rebuild_pretendard_font, FONT_NAME, NORMAL_STYLE
import UnityPy

root = Path(__file__).resolve().parent
source = root / 'output'
out = root / 'output-2.8.0-ko-v2'
if out.exists():
    raise RuntimeError(f'Refusing to overwrite {out}')
manifest = json.loads((source / 'build-manifest.json').read_text(encoding='utf-8'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
out.mkdir()
for name, expected in manifest['output_sha256'].items():
    assert sha(source / name) == expected, name
    shutil.copy2(source / name, out / name)
translations = json.loads((root / 'translations_2.8.0.json').read_text(encoding='utf-8'))
tables, envs = load_tables(out)
changed, allowed = 0, set()
for item in translations:
    t = tables[item['asset']]
    headers = t.rows[0]
    row = t.rows[item['row']]
    groups, _ = language_groups(headers)
    group = groups[item['field']]
    assert row_value(row, headers, identity_header(headers)) == item['id'], item
    assert row_value(row, headers, group.get('en')) == item['en'], item
    ko = item['ko']
    assert re.findall(r'\{[^{}]+\}', item['en']) == re.findall(r'\{[^{}]+\}', ko), item
    assert re.findall(r'<[^>]+>', item['en']) == re.findall(r'<[^>]+>', ko), item
    col = headers.index(group['zh'])
    changed += row[col] != ko
    row[col] = ko
    allowed.add((t.name, item['row'], col))
    if t.name == 'backers' and item['field'] in {'UpgradeName', 'UpgradeDescription'}:
        col = headers.index(group['en'])
        row[col] = ko
        allowed.add((t.name, item['row'], col))
for t in tables.values():
    save_table(t)
serialized = out / 'serialized'
serialized.mkdir()
for e in envs.values():
    e.save(out_path=str(serialized))
    close_environment(e)
for path in serialized.iterdir():
    shutil.move(str(path), out / path.name)
serialized.rmdir()
node = make_windows_font_node(Path('YourChronicle_Data').resolve())
font_path = out / 'font-rebuilt.assets'
font_stats = rebuild_pretendard_font(out / 'sharedassets0.assets', font_path, None, node=node, normal_style=NORMAL_STYLE)
font_path.replace(out / 'sharedassets0.assets')
# Compare every table cell, including old Korean, against the previous build.
before, env_before = load_tables(source)
after, env_after = load_tables(out)
diffs = 0
assert set(before) == set(after)
for name, a in before.items():
    b = after[name]
    assert len(a.rows) == len(b.rows), name
    for i, (ar, br) in enumerate(zip(a.rows, b.rows)):
        assert len(ar) == len(br), (name, i)
        for j, (av, bv) in enumerate(zip(ar, br)):
            if av != bv:
                assert (name, i, j) in allowed, (name, i, j)
                diffs += 1
env = env_after['sharedassets0.assets']
font_reader = next(r for r in env.objects if r.type.name == 'MonoBehaviour' and str(r.peek_name()) == FONT_NAME)
font = font_reader.parse_as_dict(node=node, check_read=False)
coverage = {chr(c['m_Unicode']) for c in font['m_CharacterTable']}
all_ko = []
for t in after.values():
    groups, _ = language_groups(t.rows[0])
    for row in t.rows[1:]:
        all_ko.extend(row_value(row, t.rows[0], g.get('zh')) for g in groups.values())
missing = {c for s in all_ko for c in s if '가' <= c <= '힣'} - coverage
assert not missing, missing
before_font_env = env_before['sharedassets0.assets']
before_font = next(r for r in before_font_env.objects if r.type.name == 'MonoBehaviour' and str(r.peek_name()) == FONT_NAME)
assert before_font.path_id == font_reader.path_id
assert before_font.get_raw_data()[:28] == font_reader.get_raw_data()[:28]
for e in list(env_before.values()) + list(env_after.values()):
    close_environment(e)
manifest['compatible_previous_output_sha256'] = manifest['output_sha256']
manifest['source']['game_version'] = '2.8.1'
manifest['translations_2.8.0'] = {'reviewed_fields':len(translations), 'changed_korean_fields':changed,
    'table_cell_changes':diffs, 'tables':dict(Counter(r['asset'] for r in translations)),
    'excluded':['2.8.1 changelog','existing dungeon description additions'], 'existing_translation_changes':0}
manifest['font'] = font_stats
manifest['validation']['font']['characters'] = font_stats['characters']
manifest['validation']['new_translation_font_coverage'] = 'PASS'
manifest['validation']['old_translation_preserved'] = 'PASS'
manifest['output_sha256'] = {name:sha(out / name) for name in manifest['output_sha256']}
(out / 'build-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2),encoding='utf-8')
print(json.dumps({'translation':manifest['translations_2.8.0'],'font':font_stats,'validation':manifest['validation']},ensure_ascii=False,indent=2))
