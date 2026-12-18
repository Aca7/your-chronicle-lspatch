"""Build exact-source Korean repairs from reviewed choices and untranslated fields."""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'work/translation/untranslated_2026-12-18'
DECISIONS = ROOT / 'work/translation/item_name_decisions_2026-12-18'
entries = json.loads((DECISIONS/'baseline_installed_entries.json').read_text(encoding='utf-8'))
with (DECISIONS/'translation_decisions.csv').open(encoding='utf-8-sig', newline='') as f:
    choices = list(csv.DictReader(f))
manual = json.loads((OUT/'manual_translations.json').read_text(encoding='utf-8'))
manual = {(t, i, f): ko for t, i, f, ko in manual}

rules = []
for choice in choices:
    aliases = set([choice['observed_catalog_ko'], *choice['observed_other_ko'].split(' / ')]) - {''}
    if choice['group'] == 'ITEM-28':
        aliases.add('목상')
    rules.append(dict(ja=choice['japanese'], ko=choice['selected_ko'], aliases=aliases, group=choice['group']))
rules.sort(key=lambda r: len(r['ja']), reverse=True)

def particle(ko, old):
    last = next((c for c in reversed(ko) if '가' <= c <= '힣'), None)
    if not last:
        return old
    tail = (ord(last) - 0xac00) % 28
    for yes, no in [('은','는'), ('이','가'), ('을','를'), ('과','와')]:
        if old in (yes,no):
            return yes if tail else no
    if old in ('으로','로'):
        return '으로' if tail and tail != 8 else '로'
    if old in ('이랑','랑'):
        return '이랑' if tail else '랑'
    if old == '이에요':
        return '이에요' if tail else '예요'
    if old.startswith('이') and len(old)>1:
        return old if tail else old[1:]
    return old

def rewrite(ko, active):
    aliases = {}
    for rule in active:
        for alias in rule['aliases']:
            if alias in aliases:
                assert aliases[alias] == rule['ko'], alias
            aliases[alias] = rule['ko']
    if not aliases:
        return ko
    pattern = re.compile('('+'|'.join(re.escape(s) for s in sorted(aliases,key=len,reverse=True))+r')(이군요|이구나|이네요|이라니|이라도|이라고|이란|이에요|이죠|이지만|이어서|이랑|으로|랑|로|은|는|이|가|을|를|과|와)?')
    def replace(match):
        old, post = match[1], match[2] or ''
        new = aliases[old]
        return old+post if old == new else new+(particle(new,post) if post else '')
    return pattern.sub(replace,ko)

def active_rules(ja):
    covered = []
    active = []
    for rule in rules:
        variants = [rule['ja']]
        if rule['group'] == 'ITEM-28':
            variants += ['木像', '木彫りの神像']
        if rule['group'] == 'ITEM-32':
            variants += ['銅の宝箱']
        spans = [(m.start(),m.end()) for term in variants for m in re.finditer(re.escape(term),ja)]
        spans = [(a,b) for a,b in spans if not any(a >= x and b <= y for x,y in covered)]
        if spans:
            active.append(rule)
            covered.extend(spans)
    return active

TAG = re.compile(r'</?(?:b|i|u|s|size|sprite|link|color|alpha|font|material|align|voffset|cspace|mspace|indent|line-height|mark|nobr|style|sub|sup)\b[^>]*>', re.I)
SLOT = re.compile(r'(?<!\{)\{\d+(?:,\s*-?\d+)?(?::[^{}]*)?\}(?!\})')
changes = []
updated = []
for entry in entries:
    entry = dict(entry)
    old = ko = entry['ko']
    active = active_rules(entry['ja'])
    contextual = {
        ('[Translation]Upgrade_Action_Name', 'bossEventE4'): ['ITEM-03'],
        ('[Translation]Upgrade_Action_Name', 'A2EventD3'): ['ITEM-28'],
        ('[Translation]Upgrade_Action_Name', 'A2EventD4'): ['ITEM-28'],
        ('[Translation]Upgrade_Action_Name', 'A13_FranzSteelStatue'): ['ITEM-45'],
        ('YC_HelpSection', 'equipment'): ['ITEM-42'],
    }.get((entry['table'],entry['id']),[])
    active += [r for r in rules if r['group'] in contextual and r not in active]
    if entry['table'] != 'backers':
        ko = rewrite(ko, active)
    if entry['table'] == '[Translation]Loop_Action_Name' and entry['id'] == 'carveWoodenStatue' and entry['field'] == 'name':
        ko = '나무 조각상 깎기'
    if entry['table'] == '[Translation]Other_Name' and entry['id'] == 'Equipment_gold' and entry['field'] == 'name':
        ko = '장비: 마나 결정 생성 효율'
    if entry['table'] == 'YC_HelpSection' and entry['id'] == 'levelup_party' and entry['field'] == 'Explanation':
        ko = ko.replace('물리, 마법, 특수 씨앗', '근력의 씨앗, 마력의 씨앗, 능력의 씨앗')
    if entry['table'] == 'YC_HelpSection' and entry['id'] == 'equipment' and entry['field'] == 'Explanation':
        ko = ko.replace('마나 파편과 크리스탈', '마나 파편과 마나 결정')
    key = (entry['table'],entry['id'],entry['field'])
    is_manual = key in manual
    if is_manual:
        ko = manual[key]
    if ko != old:
        assert TAG.findall(old) == TAG.findall(ko), (key,'tags')
        assert SLOT.findall(entry['ja'] or entry['en']) == SLOT.findall(ko), (key,'slots')
        if not is_manual:
            assert re.findall(r'\d+(?:\.\d+)?',old) == re.findall(r'\d+(?:\.\d+)?',ko), (key,'numbers')
        changed_groups = [r['group'] for r in active if rewrite(old,[r]) != old]
        if entry['table'] == 'YC_HelpSection' and entry['id'] == 'levelup_party':
            changed_groups += ['ITEM-38','ITEM-39','ITEM-40']
        if entry['table'] == '[Translation]Other_Name' and entry['id'] == 'Equipment_gold':
            changed_groups += ['ITEM-42']
        if entry['table'] == '[Translation]Loop_Action_Name' and entry['id'] == 'carveWoodenStatue':
            changed_groups += ['ITEM-28']
        changes.append({**entry, 'ko_before':old, 'ko':ko,
            'reason':'미번역·누락 설명 번역' if is_manual else '사용자 확정 아이템 명칭 통일',
            'groups':'|'.join(sorted(set(changed_groups)))})
    entry['ko'] = ko
    updated.append(entry)

def write_csv(path,rows,fields):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore')
        writer.writeheader();writer.writerows(rows)

fields=['table','id','field','en','ja','ko_before','ko','reason','groups','row']
write_csv(OUT/'reviewed_repairs.csv',changes,fields)
write_csv(ROOT/'work/translation/current_ko_review.csv',changes,fields)
(OUT/'translated_entries.json').write_text(json.dumps(updated,ensure_ascii=False,indent=2),encoding='utf-8')

# Static text has no Japanese column. Review the generated list before applying.
static = json.loads((OUT/'static_texts.json').read_text(encoding='utf-8'))
static_changes=[]
for item in static:
    text=item['text'];new=text
    if text=='Unlock':
        new='해금'
    # Known Korean item labels can reuse the approved item-name replacements.
    elif re.search('[가-힣]',text):
        active=[r for r in rules if any(alias in text for alias in r['aliases'])]
        # Short generic alternatives are ambiguous without a Japanese source.
        active=[r for r in active if all(len(a)>2 for a in r['aliases'])]
        new=rewrite(text,active)
    if new!=text:
        static_changes.append(dict(asset=item['asset'],object=item['object'],before=text,after=new,path_id=item['path_id']))
write_csv(OUT/'static_repairs_review.csv',static_changes,['asset','object','before','after','path_id'])

print(f'Prepared {len(changes)} exact-source field repairs; manual translations {sum(c["reason"].startswith("미번역") for c in changes)}; static review {len(static_changes)}.')
for e in changes:
    if e['reason'].startswith('미번역'):
        print(e['table'],e['id'],e['field'])
for e in static_changes:
    print('STATIC',e['asset'],e['object'],repr(e['before']),'=>',repr(e['after']))
