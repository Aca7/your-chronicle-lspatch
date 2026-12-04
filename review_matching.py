import json,re
from collections import defaultdict
from pathlib import Path
from patch_pc_textassets import *

current,ce=load_tables(Path('YourChronicle_Data'))
old,oe=load_tables(next(Path('.ko-repair/baseline-v1.011').rglob('resources.assets')).parent)
approved={(x['asset'],x['row'],x['field']) for x in json.loads(Path('.ko-repair/translations_2.8.0.json').read_text(encoding='utf-8'))}
overrides=load_overrides(DEFAULT_OVERRIDES)
unresolved=[];different=[];matched=0
for name,t in current.items():
    s=old.get(name)
    if not s:continue
    by=defaultdict(list);sh=s.rows[0];th=t.rows[0]
    for r in s.rows[1:]:by[row_value(r,sh,identity_header(sh))].append(r)
    groups,_=language_groups(th)
    for i,row in enumerate(t.rows[1:],1):
        ident=row_value(row,th,identity_header(th));candidates=by.get(ident,[])
        if not candidates:continue
        for f,g in groups.items():
            en=row_value(row,th,g.get('en'));ko=row_value(row,th,g.get('zh'))
            if not en.strip():continue
            value,reason=match_source_field(candidates,sh,row,th,f)
            if value is not None:matched+=1
            if not re.search('[가-힣]',ko) or (name,i,f) in approved:continue
            if any(k in overrides for k in [(name,ident,f,normalized(en)),(name,ident,f,'')]):continue
            if value is None:unresolved.append(dict(asset=name,id=ident,row=i,field=f,en=en,ko=ko))
            elif value!=ko:different.append(dict(asset=name,id=ident,row=i,field=f,en=en,ko=ko,baseline=value,reason=reason))
Path('.ko-repair/matching-review.json').write_text(json.dumps(dict(matched=matched,unresolved=unresolved,different=different),ensure_ascii=False,indent=2),encoding='utf-8')
print('Matched',matched,'Unresolved with existing Korean',len(unresolved),'Different from baseline',len(different))
for x in unresolved:print(json.dumps(x,ensure_ascii=False))
for e in list(ce.values())+list(oe.values()):close_environment(e)
