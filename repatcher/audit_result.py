"""Independent UnityPy audit of an isolated repatcher result; never writes game data."""
import csv,re,sys
from collections import defaultdict
from pathlib import Path
from patch_pc_textassets import load_tables,language_groups,identity_header,row_value
from unity_io import close_environment

root=Path(__file__).resolve().parent
original=Path(sys.argv[1]);patched=Path(sys.argv[2]);donor=Path(sys.argv[3]) if len(sys.argv)>3 else root.parent/'output-r3'
before,be=load_tables(original);after,ae=load_tables(patched);memory,me=load_tables(donor)
aliases=[]
for row in csv.DictReader((root.parent/'work/translation/place_names.windows_2.8.2.csv').open(encoding='utf-8-sig',newline='')):
    aliases.extend((alias,row['canonical_ko']) for alias in row['aliases'].split('|'))
aliases.sort(key=lambda x:len(x[0]),reverse=True)
def normalized(ko):
    for alias,canonical in aliases:ko=ko.replace(alias,canonical)
    return ko
updates=list(csv.DictReader((root.parent/'work/translation/windows_2.8.2_additions.csv').open(encoding='utf-8-sig',newline='')))
repairs=list(csv.DictReader((root.parent/'work/translation/japanese_help_term_repairs.csv').open(encoding='utf-8-sig',newline='')))
repair_lookup={(r['table'],r['id'],r['field'],r['en'],r['ja']):r['ko'] for r in repairs}
def reviewed(table,ident,field,en,ja,ko):
    # Legacy source-empty fields are indexed with a synthetic row context.
    if not en and not ja:
        candidates=[r for r in repairs if r['table']==table and r['id']==ident and r['field']==field and not r['ja']]
        if len(candidates)==1:ko=candidates[0]['ko']
    else:ko=repair_lookup.get((table,ident,field,en,ja),ko)
    return normalized(ko)
for asset in ('level0','level1'):
    import UnityPy
    be[asset]=UnityPy.load(str(original/asset));ae[asset]=UnityPy.load(str(patched/asset));me[asset]=UnityPy.load(str(donor/asset))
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
            ko=row_value(r,mh,g.get('zh'))
            if name!='backers' or f in {'UpgradeName','UpgradeDescription'}:ko=reviewed(name,ident,f,row_value(r,mh,g.get('en')),row_value(r,mh,g.get('ja')),ko)
            lookup[(ident,f,row_value(r,mh,g.get('en')),row_value(r,mh,g.get('ja')))].add(ko)
    for r in a.rows[1:]:
        ident=row_value(r,h,identity_header(h))
        for f,g in groups.items():
            values=lookup.get((ident,f,row_value(r,h,g.get('en')),row_value(r,h,g.get('ja'))),set())
            if len(values)==1:assert row_value(r,h,g['zh']) in values,(name,ident,f,'translation mismatch')
badges=0;place_labels=0
for asset in be:
    left={r.path_id:r for r in be[asset].objects};right={r.path_id:r for r in ae[asset].objects}
    assert left.keys()==right.keys()
    donor_objects={r.path_id:r for r in me[asset].objects}
    import struct
    def label(raw):
        n=struct.unpack_from('<I',raw,88)[0];assert n<=4096 and 92+n<=len(raw)
        return raw[92:92+n].decode('utf-8'),raw[:88]+raw[(92+n+3)&~3:]
    def expected_label(path):
        obj=donor_objects[path];raw=obj.get_raw_data();ko=label(raw)[0]
        go=donor_objects.get(struct.unpack_from('<q',raw,4)[0]);name=str(go.peek_name()) if go else ''
        return 'New' if asset in {'level1','sharedassets1.assets'} and name=='[Text (TMP)]new' and ko=='신규' else normalized(ko).replace('화염구','파이어볼')
    for path,r in donor_objects.items():
        if r.type.name!='MonoBehaviour':continue
        raw=r.get_raw_data()
        if len(raw)<92:continue
        try:ko=label(raw)[0]
        except (AssertionError,UnicodeDecodeError,struct.error):continue
        go=donor_objects.get(struct.unpack_from('<q',raw,4)[0]);name=str(go.peek_name()) if go else ''
        if asset in {'level1','sharedassets1.assets'} and ko=='신규' and name=='[Text (TMP)]new':
            assert label(right[path].get_raw_data())[0]=='New',(asset,path,'badge was not restored')
            assert label(left[path].get_raw_data())[1]==label(right[path].get_raw_data())[1],(asset,path,'badge color/style changed')
            badges+=1
    for path,r in left.items():
        ar=r.get_raw_data();br=right[path].get_raw_data()
        if ar==br:continue
        if asset=='sharedassets0.assets' and path in (2,18,568):
            expected=donor_objects[path].get_raw_data()
            if path==568:assert br[:28]==ar[:28] and br[28:]==expected[28:]
            else:assert br==expected
        elif r.type.name=='MonoBehaviour':
            av,ap=label(ar);bv,bp=label(br);assert ap==bp,(asset,path,'non-text UI fields changed')
            assert bv==expected_label(path),(asset,path,'unexpected UI translation')
            if bv!=label(donor_objects[path].get_raw_data())[0] and bv!='New':place_labels+=1
        elif r.type.name=='TextAsset':
            assert str(r.peek_name()) in before,(asset,path,'unrelated TextAsset changed')
        else:raise AssertionError((asset,path,'unrelated object changed'))
    assert next(iter(be[asset].files.values())).unity_version==next(iter(ae[asset].files.values())).unity_version
assert after['yc_version_list'].rows[1][:2]==before['yc_version_list'].rows[1][:2]
applicable_updates=0;changed_update_sources=0
for update in updates:
    table=after[update['table']];h=table.rows[0];g=language_groups(h)[0][update['field']]
    rows=[r for r in table.rows[1:] if row_value(r,h,identity_header(h))==update['id'] and row_value(r,h,g.get('en'))==update['en'] and row_value(r,h,g.get('ja'))==update['ja']]
    if not rows:
        changed_update_sources+=1
        # New Japanese source must remain intact instead of receiving this stale entry.
        current=[r for r in table.rows[1:] if row_value(r,h,identity_header(h))==update['id']]
        for r in current:
            if row_value(r,h,g.get('ja'))!=update['ja']:
                assert row_value(r,h,g['zh'])!=normalized(update['ko']),(update['id'],'stale translation on changed source')
        continue
    assert len(rows)==1 and row_value(rows[0],h,g['zh'])==normalized(update['ko']),(update['id'],'2.8.2 translation')
    applicable_updates+=1
assert badges==37,badges

# Verify every reviewed source cell, including source-empty descriptions backed
# by the Japanese help. Nontranslation columns were already compared above.
reviewed_count=0
for repair in repairs:
    table=after[repair['table']];h=table.rows[0];g=language_groups(h)[0][repair['field']]
    expected_en='' if repair['en'].startswith('\x1eROW\x1f') else repair['en']
    rows=[r for r in table.rows[1:] if row_value(r,h,identity_header(h))==repair['id'] and row_value(r,h,g.get('en'))==expected_en and row_value(r,h,g.get('ja'))==repair['ja']]
    assert rows and all(row_value(r,h,g['zh'])==normalized(repair['ko']) for r in rows),(repair['id'],repair['field'],'Japanese-reviewed translation')
    reviewed_count+=len(rows)
    def slots(value):return sorted(re.findall(r'(?<!\{)\{\d+(?:,\s*-?\d+)?(?::[^{}]*)?\}(?!\})',value))
    if repair['ja']:assert slots(repair['ja'])==slots(repair['ko']),(repair['id'],'Japanese placeholders')
    if '<sprite=' in repair['ja']:
        assert re.findall(r'<[^>]+>',repair['ja'])==re.findall(r'<[^>]+>',repair['ko']),(repair['id'],'Japanese markup')
t=after['[Translation]Upgrade_Action_Name'];h=t.rows[0];g=language_groups(h)[0]
for key,total in [('drinkFatherC',10),('talkLorem',17)]:
    rows=[r for r in t.rows[1:] if row_value(r,h,identity_header(h))==key and re.search(r'\d+/'+str(total)+r'$',row_value(r,h,g['name']['en']))]
    assert len(rows)==total,(key,len(rows))
    for r in rows:
        for f in ('name','description'):assert re.search('[가-힣]',row_value(r,h,g[f]['zh'])),(key,f)
for env in list(be.values())+list(ae.values())+list(me.values()):close_environment(env)
print(f'PASS: {len(after)} tables, {count} allowed cell changes; {applicable_updates} applicable 2.8.2 translations, {changed_update_sources} changed sources excluded; {reviewed_count} Japanese-reviewed fields; {badges} New badges with unchanged colors/styles; {place_labels} static terminology labels normalized; latest version preserved; father 10/10 and Lorem 17/17')
