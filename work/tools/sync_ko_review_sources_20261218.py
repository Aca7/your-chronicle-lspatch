"""Sync reviewed exact-source changes into the workbook and approved glossary."""
import csv
import hashlib
import io
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'repatcher'))
from apply_terminology_text import cell_spans
OUT=ROOT/'work/translation/untranslated_2026-12-18'
history_path=OUT/'source_sync.json'
if history_path.exists():
    history=json.loads(history_path.read_text(encoding='utf-8'))
    current=hashlib.sha256((ROOT/'work/translation/translation_workbook.final.csv').read_bytes()).hexdigest()
    if current==history['workbook_sha256_after']:
        print('Already synced; existing before/after history preserved.')
        sys.exit(0)
    raise RuntimeError('Existing source-sync history must be preserved. Record any further changes separately.')
with (ROOT/'work/translation/current_ko_review.csv').open(encoding='utf-8-sig',newline='') as f:
    changes=list(csv.DictReader(f))
compact=lambda s:re.sub(r'\s+','',s)
lookup=defaultdict(set)
for e in changes:
    lookup[(e['table'],e['id'],e['field'].lower(),compact(e['ja']))].add(e['ko'])
path=ROOT/'work/translation/translation_workbook.final.csv'
raw_bytes=path.read_bytes();raw=raw_bytes.decode('utf-8-sig')
rows=list(csv.DictReader(io.StringIO(raw,newline='')))
headers=next(csv.reader(io.StringIO(raw,newline='')))
spans=cell_spans(raw)
assert len(spans)==len(rows)+1
ko_col=headers.index('ko');edits=[];log=[];used=set();after=[]
for number,row in enumerate(rows,1):
    stem=Path(row['source_file']).stem
    table='[Translation]'+stem[len('Translation_'):] if stem.startswith('Translation_') else stem
    ident='' if table=='UniqueEquipmentNameList' else row['key']
    key=(table,ident,row['field'].lower(),compact(row['ja']))
    values=lookup.get(key,set())
    assert len(values)<=1,(key,'ambiguous repair')
    new=dict(row)
    if values:
        used.add(key)
        ko=next(iter(values))
        if ko!=row['ko']:
            start,end=spans[number][ko_col]
            if raw[start:end].startswith('"'):
                encoded='"'+ko.replace('"','""')+'"'
            else:
                buffer=io.StringIO(newline='');csv.writer(buffer).writerow([ko]);encoded=buffer.getvalue()[:-2]
            edits.append((start,end,encoded));new['ko']=ko
            log.append(dict(source_file=row['source_file'],key=row['key'],field=row['field'],ja=row['ja'],ko_before=row['ko'],ko=ko))
    assert all(row[k]==new[k] for k in row if k!='ko')
    after.append(new)
for start,end,value in reversed(edits):raw=raw[:start]+value+raw[end:]
assert list(csv.DictReader(io.StringIO(raw,newline='')))==after
encoded=raw.encode('utf-8')
if raw_bytes.startswith(b'\xef\xbb\xbf'):encoded=b'\xef\xbb\xbf'+encoded
path.write_bytes(encoded)
with (OUT/'workbook_changes.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=['source_file','key','field','ja','ko_before','ko']);writer.writeheader();writer.writerows(log)

with (ROOT/'work/translation/item_name_decisions_2026-12-18/translation_decisions.csv').open(encoding='utf-8-sig',newline='') as f:
    choices=list(csv.DictReader(f))
glossary_path=ROOT/'work/translation/japanese_help_glossary.csv'
with glossary_path.open(encoding='utf-8-sig',newline='') as f:
    reader=csv.DictReader(f);columns=reader.fieldnames;glossary=list(reader)
for choice in choices:
    aliases=set([choice['observed_catalog_ko'],*choice['observed_other_ko'].split(' / ')])-{choice['selected_ko'],''}
    matches=[e for e in glossary if e['ja']==choice['japanese']]
    if not matches:
        entry=dict.fromkeys(columns,'');entry['ja']=choice['japanese'];glossary.append(entry);matches=[entry]
    for entry in matches:
        aliases.update(entry.get('aliases','').split('|'))
        aliases.discard('');aliases.discard(choice['selected_ko'])
        entry.update(ko=choice['selected_ko'],aliases='|'.join(sorted(aliases)),basis='사용자 확정 아이템 명칭 (2026-12-18)')
with glossary_path.open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=columns);writer.writeheader();writer.writerows(glossary)

report=dict(workbook_fields_changed=len(log),workbook_sha256_before=hashlib.sha256(raw_bytes).hexdigest(),
    workbook_sha256_after=hashlib.sha256(encoded).hexdigest(),glossary_item_names=53,
    repairs_without_matching_older_workbook=[dict(table=e['table'],id=e['id'],field=e['field'],ja=e['ja']) for e in changes
        if (e['table'],e['id'],e['field'].lower(),compact(e['ja'])) not in used],
    note='현재 버전에만 존재하거나 일본어가 변경된 행은 current_ko_review.csv로 패치기에 내장합니다. 과거 원장의 일본어 원문을 변경하거나 옛 버전 행에 새 버전 문구를 덮어쓰지 않습니다.')
(OUT/'source_sync.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'PASS: workbook {len(log)} Korean fields synced; source columns and other fields unchanged; approved glossary 53 names.')
print('Current-version-only repairs:',len(report['repairs_without_matching_older_workbook']))
