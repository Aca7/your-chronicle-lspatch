import json
from pathlib import Path
from collections import Counter
from patch_pc_textassets import load_tables, identity_header, language_groups, row_value, close_environment

old_path = next((Path('.ko-repair/baseline-v1.011')).rglob('resources.assets')).parent
old, old_env = load_tables(old_path)
new, new_env = load_tables(Path('YourChronicle_Data'))
findings = []
for name, table in new.items():
    headers = table.rows[0]
    key = identity_header(headers)
    groups, _ = language_groups(headers)
    baseline = old.get(name)
    old_ids = set()
    if baseline:
        old_key = identity_header(baseline.rows[0])
        old_ids = {row_value(r, baseline.rows[0], old_key) for r in baseline.rows[1:]}
    for index, row in enumerate(table.rows[1:], 1):
        ident = row_value(row, headers, key)
        for field, group in groups.items():
            en = row_value(row, headers, group.get('en'))
            if not en:
                continue
            if ident in old_ids:
                old_groups, _ = language_groups(baseline.rows[0])
                matching = [r for r in baseline.rows[1:] if row_value(r, baseline.rows[0], old_key) == ident]
                if any(row_value(r, baseline.rows[0], old_groups.get(field, {}).get('en')) for r in matching):
                    continue
            findings.append(dict(asset=name, id=ident, row=index, field=field, en=en,
                                 ja=row_value(row, headers, group.get('ja')), ko=row_value(row, headers, group.get('zh'))))
Path('.ko-repair/new-fields.json').write_text(json.dumps(findings, ensure_ascii=False, indent=2), encoding='utf-8')
print('New fields:', len(findings))
print(json.dumps(dict(Counter(f['asset'] for f in findings)), ensure_ascii=False, indent=2))
t = new['yc_version_list']
for r in t.rows[1:10]:
    print(r)
for env in list(old_env.values()) + list(new_env.values()):
    close_environment(env)
