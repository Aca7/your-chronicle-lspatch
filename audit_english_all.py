import json
import re
import sys,struct
from collections import Counter
from pathlib import Path
import UnityPy
from patch_pc_textassets import load_tables, language_groups, row_value, identity_header, close_environment
from patch_pc_scene_static_text import current_m_text, game_object_path_id

input_root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('YourChronicle_Data')
suffix='-r3' if len(sys.argv)>1 else ''
tables, envs = load_tables(input_root)
findings = []
for t in tables.values():
    h=t.rows[0]; groups,_=language_groups(h)
    for i,row in enumerate(t.rows[1:],1):
        for f,g in groups.items():
            ko=row_value(row,h,g.get('zh'))
            visible=re.sub(r'<[^>]*>|https?://\S+|\{[^}]*\}', '', ko)
            if re.search('[A-Za-z]', visible):
                findings.append(dict(asset=t.name,id=row_value(row,h,identity_header(h)),row=i,field=f,
                    en=row_value(row,h,g.get('en')),ja=row_value(row,h,g.get('ja')),ko=ko,
                    no_hangul=not bool(re.search('[가-힣]',visible))))
Path(f'.ko-repair/english-all{suffix}.json').write_text(json.dumps(findings,ensure_ascii=False,indent=2),encoding='utf-8')
print('Table fields with Latin text:',len(findings),'No Korean:',sum(x['no_hangul'] for x in findings))
for x in findings:
    if x['no_hangul']:
        print(json.dumps({k:x[k] for k in ('asset','id','field','ko')},ensure_ascii=False))
for e in envs.values(): close_environment(e)
static=[]
for name in ('level0','level1','sharedassets0.assets','sharedassets1.assets'):
    e=UnityPy.load(str(input_root/name))
    names={r.path_id:str(r.peek_name()) for r in e.objects if r.type.name=='GameObject'}
    for r in e.objects:
        if r.type.name!='MonoBehaviour':continue
        raw=r.get_raw_data()
        if len(raw)<28 or struct.unpack_from('<q',raw,20)[0]!=3318:continue
        s=current_m_text(r)
        if s and re.search('[A-Za-z]',re.sub(r'<[^>]*>','',s)):
            static.append(dict(asset=name,path_id=r.path_id,object=names.get(game_object_path_id(r),''),text=s))
    close_environment(e)
Path(f'.ko-repair/static-english-all{suffix}.json').write_text(json.dumps(static,ensure_ascii=False,indent=2),encoding='utf-8')
print('Static UI entries with Latin text:',len(static))
print(json.dumps(dict(Counter(x['text'] for x in static)),ensure_ascii=False,indent=2))
