"""Independent UnityPy audit of an isolated repatcher result; never writes game data."""
import re,sys
from collections import defaultdict
from pathlib import Path
from patch_pc_textassets import load_tables,language_groups,identity_header,row_value
from unity_io import close_environment

root=Path(__file__).resolve().parent
original=Path(sys.argv[1]);patched=Path(sys.argv[2]);donor=root.parent/'output-r3'
before,be=load_tables(original);after,ae=load_tables(patched);memory,me=load_tables(donor)
assert before.keys()==after.keys()
count=0
for name,t in before.items():
    a=after[name];h=t.rows[0];groups,_=language_groups(h)
    assert len(t.rows)==len(a.rows),(name,'row count')
    permitted={h.index(g['zh']) for g in groups.values()}
    if name=='backers':permitted|={h.index(g['en']) for f,g in groups.items() if f in {'UpgradeName','UpgradeDescription'}}
    for i,(br,ar) in enumerate(zip(t.rows,a.rows)):
        assert len(br)==len(ar),(name,i,'columns')
        for j,(bv,av) in enumerate(zip(br,ar)):
            if bv!=av:
                assert (i>0 and j in permitted) or (name=='backers' and i==0 and j==0),(name,i,j,'unexpected data change')
                count+=1
    # Exact source pairs have an independently determined, unambiguous translation.
    m=memory[name];mh=m.rows[0];mg,_=language_groups(mh)
    lookup=defaultdict(set)
    for r in m.rows[1:]:
        ident=row_value(r,mh,identity_header(mh))
        for f,g in mg.items():
            lookup[(ident,f,row_value(r,mh,g.get('en')),row_value(r,mh,g.get('ja')))].add(row_value(r,mh,g.get('zh')))
    for r in a.rows[1:]:
        ident=row_value(r,h,identity_header(h))
        for f,g in groups.items():
            values=lookup.get((ident,f,row_value(r,h,g.get('en')),row_value(r,h,g.get('ja'))),set())
            if len(values)==1:assert row_value(r,h,g['zh']) in values,(name,ident,f,'translation mismatch')
for asset in be:
    left={r.path_id:r for r in be[asset].objects};right={r.path_id:r for r in ae[asset].objects}
    assert left.keys()==right.keys()
    for path,r in left.items():
        if r.type.name!='TextAsset':assert r.get_raw_data()==right[path].get_raw_data(),(asset,path,'non-text object changed')
t=after['[Translation]Upgrade_Action_Name'];h=t.rows[0];g=language_groups(h)[0]
for key,total in [('drinkFatherC',10),('talkLorem',17)]:
    rows=[r for r in t.rows[1:] if row_value(r,h,identity_header(h))==key and re.search(r'\d+/'+str(total)+r'$',row_value(r,h,g['name']['en']))]
    assert len(rows)==total,(key,len(rows))
    for r in rows:
        for f in ('name','description'):assert re.search('[가-힣]',row_value(r,h,g[f]['zh'])),(key,f)
for env in list(be.values())+list(ae.values())+list(me.values()):close_environment(env)
print(f'PASS: {len(after)} tables, {count} allowed cell changes; exact-source translations; unchanged object IDs/non-text objects; father 10/10 and Lorem 17/17')
