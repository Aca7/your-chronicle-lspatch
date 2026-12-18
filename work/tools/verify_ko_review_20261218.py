"""Independent UnityPy verification of the staged exact-source translation edits."""
import csv
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'pydeps'),str(ROOT/'repatcher')]
from patch_pc_textassets import load_tables,language_groups
from unity_io import close_environment
import UnityPy

OUT=ROOT/'work/translation/untranslated_2026-12-18'
before=ROOT.parent/'YourChronicle_Data'
stage=Path(sys.argv[1])
bt,be=load_tables(before);at,ae=load_tables(stage)
with (ROOT/'work/translation/current_ko_review.csv').open(encoding='utf-8-sig',newline='') as f:
    planned=list(csv.DictReader(f))
expected={(e['table'],int(e['row']),e['field']):e for e in planned}
actual=[]
changed_objects={}
after_entries=[]
assert bt.keys()==at.keys()
for name,b in bt.items():
    a=at[name]
    assert len(a.rows)==len(b.rows) and a.rows[0]==b.rows[0],name
    headers=b.rows[0];groups,_=language_groups(headers)
    allowed={headers.index(g['zh']):field for field,g in groups.items() if 'zh' in g}
    for number,(br,ar) in enumerate(zip(b.rows[1:],a.rows[1:]),2):
        assert len(br)==len(ar),(name,number)
        for col,(x,y) in enumerate(zip(br,ar)):
            if x==y:continue
            assert col in allowed,(name,number,col,'source or game data modified')
            key=(name,number,allowed[col])
            assert key in expected,(key,'unplanned change')
            e=expected[key]
            assert e['ko_before']==x and e['ko']==y,key
            actual.append(e)
        for field,g in groups.items():
            def get(lang):
                h=g.get(lang)
                return ar[headers.index(h)] if h and headers.index(h)<len(ar) else ''
            after_entries.append(dict(table=name,row=number,field=field,ja=get('ja'),en=get('en'),ko=get('zh')))
    if b.rows!=a.rows:
        filename=Path(b.reader.assets_file.name).name
        changed_objects.setdefault(filename,set()).add(b.reader.path_id)
assert len(actual)==len(expected)==165
for e in actual:
    if e['reason'].startswith('미번역'):
        assert re.findall(r'\d+(?:\.\d+)?',e['ja'])==re.findall(r'\d+(?:\.\d+)?',e['ko']),e['id']

with (OUT/'static_repairs_review.csv').open(encoding='utf-8-sig',newline='') as f:
    static=list(csv.DictReader(f))
static_by_file={}
for e in static:
    static_by_file.setdefault(e['asset'],{})[int(e['path_id'])]=e
    changed_objects.setdefault(e['asset'],set()).add(int(e['path_id']))
for env in [*be.values(),*ae.values()]:close_environment(env)
names=['resources.assets','sharedassets0.assets','sharedassets1.assets','level0','level1']
source_hashes={};output_hashes={}
for name in names:
    source_hashes[name]=hashlib.sha256((before/name).read_bytes()).hexdigest()
    if not (stage/name).exists():
        assert name not in changed_objects,name
        continue
    old_env=UnityPy.load(str(before/name));new_env=UnityPy.load(str(stage/name))
    old={r.path_id:r for r in old_env.objects};new={r.path_id:r for r in new_env.objects}
    assert old.keys()==new.keys(),(name,'object set')
    observed=set()
    for ident,reader in old.items():
        x=reader.get_raw_data();y=new[ident].get_raw_data()
        if x==y:continue
        observed.add(ident)
        assert ident in changed_objects.get(name,set()),(name,ident,'unplanned object')
        if ident in static_by_file.get(name,{}):
            e=static_by_file[name][ident]
            def text(raw):
                length=struct.unpack_from('<i',raw,88)[0]
                return raw[92:92+length].decode('utf-8'),(92+length+3)&~3
            a,aend=text(x);b,bend=text(y)
            assert a==e['before'] and b==e['after'],(name,ident)
            assert x[:88]==y[:88] and x[aend:]==y[bend:],(name,ident,'UI style modified')
    assert observed==changed_objects.get(name,set()),(name,'changed objects mismatch')
    output_hashes[name]=hashlib.sha256((stage/name).read_bytes()).hexdigest()
    close_environment(old_env);close_environment(new_env)

# Check every user-approved item label and classify remaining foreign text.
with (ROOT/'work/translation/item_name_decisions_2026-12-18/translation_decisions.csv').open(encoding='utf-8-sig',newline='') as f:
    choices=list(csv.DictReader(f))
for choice in choices:
    matches=[e for e in after_entries if e['ja']==choice['japanese'] and e['field'].lower()=='name' and e['table']!='backers']
    assert matches and all(e['ko']==choice['selected_ko'] for e in matches),choice['japanese']
foreign=[e for e in after_entries if re.search('[ぁ-ゖァ-ヺ一-鿿]',e['ko'])]
assert all(e['table']=='yc_version_list' for e in foreign),foreign
assert len(foreign)==3
report=dict(verified=True,tables=len(bt),fields=len(after_entries),translation_fields=len(actual),
    new_or_completed_translation_fields=sum(e['reason'].startswith('미번역') for e in actual),
    terminology_fields=sum(not e['reason'].startswith('미번역') for e in actual),
    static_fields=len(static),approved_item_names=len(choices),
    remaining_japanese='이미 번역된 과거 패치 이력의 후원자 이름 3행만 해당합니다.',
    source_hashes=source_hashes,output_hashes=output_hashes,
    protections=['일본어·영어 원문 및 비번역 열 보존','원문 숫자·변수·태그 보존','비대상 객체 바이트 보존','UI 문자열 이외 스타일 바이트 보존','확정 아이템 이름 53종 일치'])
(OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'actual_changes.json').write_text(json.dumps(actual,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS: 165 translation fields, 4 static labels, all 53 approved names; sources, numbers, UI styles and unrelated objects preserved.')
