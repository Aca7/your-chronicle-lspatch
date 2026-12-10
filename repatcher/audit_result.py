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
    donor_objects={r.path_id:r for r in me[asset].objects}
    import struct
    def label(raw):
        n=struct.unpack_from('<I',raw,88)[0];assert n<=4096 and 92+n<=len(raw)
        return raw[92:92+n].decode('utf-8'),raw[:88]+raw[(92+n+3)&~3:]
    for path,r in left.items():
        ar=r.get_raw_data();br=right[path].get_raw_data()
        if ar==br:continue
        if asset=='sharedassets0.assets' and path in (2,18,568):
            expected=donor_objects[path].get_raw_data()
            if path==568:assert br[:28]==ar[:28] and br[28:]==expected[28:]
            else:assert br==expected
        elif r.type.name=='MonoBehaviour':
            av,ap=label(ar);bv,bp=label(br);assert ap==bp,(asset,path,'non-text UI fields changed')
            assert bv==label(donor_objects[path].get_raw_data())[0],(asset,path,'unexpected UI translation')
        elif r.type.name=='TextAsset':
            assert str(r.peek_name()) in before,(asset,path,'unrelated TextAsset changed')
        else:raise AssertionError((asset,path,'unrelated object changed'))
    assert next(iter(be[asset].files.values())).unity_version==next(iter(ae[asset].files.values())).unity_version
assert after['yc_version_list'].rows[1][:2]==before['yc_version_list'].rows[1][:2]
t=after['[Translation]Upgrade_Action_Name'];h=t.rows[0];g=language_groups(h)[0]
for key,total in [('drinkFatherC',10),('talkLorem',17)]:
    rows=[r for r in t.rows[1:] if row_value(r,h,identity_header(h))==key and re.search(r'\d+/'+str(total)+r'$',row_value(r,h,g['name']['en']))]
    assert len(rows)==total,(key,len(rows))
    for r in rows:
        for f in ('name','description'):assert re.search('[가-힣]',row_value(r,h,g[f]['zh'])),(key,f)
for env in list(be.values())+list(ae.values())+list(me.values()):close_environment(env)
print(f'PASS: {len(after)} tables, {count} allowed cell changes; exact-source translations; only font/UI/table objects changed; latest version preserved; father 10/10 and Lorem 17/17')
