import csv
import json
import re
from collections import defaultdict
from pathlib import Path
from patch_pc_textassets import load_tables, language_groups, row_value, close_environment

root = Path(__file__).resolve().parent
fields = json.loads((root / 'new-fields.json').read_text(encoding='utf-8'))
manual = json.loads((root / 'manual_2.8.0.json').read_text(encoding='utf-8'))
story = json.loads((root / 'story_2.8.0.json').read_text(encoding='utf-8'))
memory = defaultdict(set)
for path in (Path('YourChronicle_Data'), next((root / 'baseline-v1.011').rglob('resources.assets')).parent):
    tables, envs = load_tables(path)
    for t in tables.values():
        headers = t.rows[0]
        groups, _ = language_groups(headers)
        for row in t.rows[1:]:
            for field, g in groups.items():
                en = row_value(row, headers, g.get('en')).strip()
                ko = row_value(row, headers, g.get('zh'))
                if en and re.search('[가-힣]', ko):
                    memory[(field, en)].add(ko)
    for e in envs.values():
        close_environment(e)
story_memory = {}
for item in fields:
    if item['asset'] == '[Translation]Upgrade_Action_Name' and item['field'] == 'description' and str(item['row']) in story:
        story_memory[item['en']] = story[str(item['row'])]
manual['- [ Add ] New Chronicle\n- [ Add ] New Guardian\n- [ Add ] Categories and paging to History\n- [ Add ] Option to show actions cleared in previous runs to History\n- [ Add ] Information of supporters (Painelement, Bright, WizzrobeZC, LemonPlanter, IrisOfGalaxies)\n- [ Balance ] Kraken\n- [ Fix ] Bug of Pride in Chronicle 7 ~ 8\n- [ Fix ] Chronicle 7 ~ 8 guide\n- [ Fix ] Some texts'] = '- [ Add ] 새 연대기 추가\n- [ Add ] 새 수호자 추가\n- [ Add ] 기록에 분류 및 페이지 전환 추가\n- [ Add ] 이전 회차에 완료한 행동을 기록에 표시하는 옵션 추가\n- [ Add ] 후원자 정보 추가 (Painelement, Bright, WizzrobeZC, LemonPlanter, IrisOfGalaxies)\n- [ Balance ] 크라켄 조정\n- [ Fix ] 연대기 7 ~ 8의 오만 관련 오류 수정\n- [ Fix ] 연대기 7 ~ 8 안내 수정\n- [ Fix ] 일부 문구 수정'
result, missing = [], []
for item in fields:
    if item['asset'] == 'yc_version_list' and item['id'] != '2.8.0':
        continue
    # Existing dungeon descriptions were populated in the 2.8.x text fixes;
    # they are outside the requested new 2.8.0 content.
    if item['asset'] == '[Translation]Dungeon_DungeonName' and item['id'] not in {'mhf7', 'Hermit_Chronicle9', 'WorldSerpent_Chronicle9', 'guardianDungeon6'}:
        continue
    en = item['en'].strip()
    choices = memory.get((item['field'], en), set())
    if item['asset'] == '[Translation]Upgrade_Action_Name' and item['field'] == 'description' and item['en'] in story_memory:
        ko = story_memory[item['en']]
    elif len(choices) == 1:
        ko = next(iter(choices))
    elif en in manual:
        ko = manual[en]
    else:
        match = re.fullmatch(r'(.*?) (\d+/\d+)', en)
        ko = manual[match[1]] + ' ' + match[2] if match and match[1] in manual else None
    if ko is None:
        missing.append(item)
        continue
    assert sorted(re.findall(r'\{[^{}]+\}', item['en'])) == sorted(re.findall(r'\{[^{}]+\}', ko)), item
    assert sorted(re.findall(r'<[^>]+>', item['en'])) == sorted(re.findall(r'<[^>]+>', ko)), item
    result.append({**item, 'ko': ko})
print('Translated:', len(result), 'Missing:', len(missing))
for item in missing:
    print(json.dumps({k: item[k] for k in ('asset', 'id', 'row', 'field', 'en', 'ja')}, ensure_ascii=False))
if missing:
    raise SystemExit(1)
(root / 'translations_2.8.0.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
with (root / 'work/translation/windows_2.8.0_additions.csv').open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=('asset','id','row','field','en','ja','ko'))
    writer.writeheader()
    writer.writerows({k:r[k] for k in writer.fieldnames} for r in result)
