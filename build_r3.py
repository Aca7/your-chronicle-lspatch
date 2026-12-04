"""Build and exhaustively verify the r3 translation repair from the verified r2 output."""
import base64,csv,hashlib,json,re,shutil,subprocess
from collections import Counter
from pathlib import Path
import UnityPy
from patch_pc_textassets import *
from patch_pc_scene_static_text import current_m_text
from rebuild_pretendard_tmp_font import make_windows_font_node,rebuild_pretendard_font,FONT_NAME,NORMAL_STYLE
from build_mac_v1006_port import validate_static_labels,validate_header_alignment
from patch_party_layout import validate_party_layout

root=Path(__file__).resolve().parent
source=root/'output-2.8.0-ko-v2'
out=root/'output-r3'
if out.exists():raise RuntimeError('Output already exists')
manifest=json.loads((source/'build-manifest.json').read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
out.mkdir()
for name,expected in manifest['output_sha256'].items():
    assert sha(source/name)==expected,name
    shutil.copy2(source/name,out/name)
changes=json.loads((root/'r3-fields.json').read_text(encoding='utf-8'))
static=json.loads((root/'r3-static.json').read_text(encoding='utf-8'))
before,be=load_tables(source)
tables,envs=load_tables(out)
allowed=set()
tags=lambda s:re.findall(r'</?(?:b|i|u|s|color|size|sprite|link|line-height|align|margin-right|nobr)(?:[ =][^>]*)?>',s)
for x in changes:
    t=tables[x['asset']];h=t.rows[0];row=t.rows[x['row']];g=language_groups(h)[0][x['field']]
    assert row_value(row,h,identity_header(h))==x['id']
    assert row_value(row,h,g['zh'])==x['ko'],(x['id'],x['field'])
    assert Counter(re.findall(r'\{[^{}]+\}',x['en']))==Counter(re.findall(r'\{[^{}]+\}',x['replacement'])),x
    assert tags(x['en'])==tags(x['replacement']),(x['id'],'tags')
    col=h.index(g['zh']);row[col]=x['replacement'];allowed.add((t.name,x['row'],col))
    if t.name=='backers' and x['field'] in {'UpgradeName','UpgradeDescription'}:
        col=h.index(g['en']);row[col]=x['replacement'];allowed.add((t.name,x['row'],col))
for t in tables.values():save_table(t)
serialized=out/'serialized';serialized.mkdir()
for e in envs.values():e.save(out_path=str(serialized));close_environment(e)
for p in serialized.iterdir():shutil.move(str(p),out/p.name)
serialized.rmdir()
helper=root/'work/tools/pc_scene_labels_assets_tools/bin/Release/net10.0/pc_scene_labels_assets_tools.dll'
for asset in ('level0','level1','sharedassets0.assets','sharedassets1.assets'):
    entries=[x for x in static if x['asset']==asset]
    if not entries:continue
    # The inventory was restricted to actual TMP script references.
    for x in entries:assert tags(x['old'])==tags(x['new']),(x['old'],'static tags')
    encode=lambda s:base64.b64encode(s.encode('utf-8')).decode('ascii')
    p=out/(asset+'.tsv')
    p.write_text('\n'.join(f"{x['path_id']}\t{encode(x['old'])}\t{encode(x['new'])}" for x in entries)+'\n',encoding='ascii')
    dest=out/(asset+'.patched')
    subprocess.run(['dotnet',str(helper),str(out/asset),str(dest),'manifest',str(p)],check=True,stdout=subprocess.DEVNULL)
    dest.replace(out/asset);p.unlink()
node=make_windows_font_node(Path('YourChronicle_Data').resolve())
rebuilt=out/'font.assets'
font_stats=rebuild_pretendard_font(out/'sharedassets0.assets',rebuilt,None,node=node,normal_style=NORMAL_STYLE)
rebuilt.replace(out/'sharedassets0.assets')
after,ae=load_tables(out)
cell_changes=0;english=[];empty=[];retained=[]
for name,a in before.items():
    b=after[name];assert len(a.rows)==len(b.rows);h=b.rows[0];groups,_=language_groups(h)
    for i,(ar,br) in enumerate(zip(a.rows,b.rows)):
        assert len(ar)==len(br),(name,i)
        for j,(av,bv) in enumerate(zip(ar,br)):
            if av!=bv:assert (name,i,j) in allowed,(name,i,j);cell_changes+=1
        if i==0:continue
        for f,g in groups.items():
            en=row_value(br,h,g.get('en'));ko=row_value(br,h,g.get('zh'))
            visible=re.sub(r'<[^>]*>|https?://\S+|\{[^}]*\}','',ko)
            if en.strip() and not ko.strip():empty.append((name,i,f))
            if re.search('[A-Za-z]',visible) and not re.search('[가-힣]',visible):
                if re.fullmatch(r'ED\d+|HP\s*:?\s*|A→Z|Z→A',ko.strip()):retained.append(dict(asset=name,row=i,field=f,text=ko,reason='ending code, status abbreviation, or sorting notation'))
                else:english.append(dict(asset=name,row=i,field=f,text=ko))
assert not english,english
assert not empty,empty
for key,count in [('drinkFatherC',10),('talkLorem',17)]:
    t=after['[Translation]Upgrade_Action_Name'];h=t.rows[0];g=language_groups(h)[0]
    rows=[r for r in t.rows[1:] if row_value(r,h,identity_header(h))==key]
    numbered=[r for r in rows if re.search(r'\d+/'+str(count)+r'$',row_value(r,h,g['name']['en']))]
    assert len(numbered)==count,(key,len(numbered))
    for r in numbered:
        for field in ('name','description'):assert re.search('[가-힣]',row_value(r,h,g[field]['zh'])),(key,field)
font_reader=next(r for r in ae['sharedassets0.assets'].objects if r.type.name=='MonoBehaviour' and str(r.peek_name())==FONT_NAME)
font=font_reader.parse_as_dict(node=node,check_read=False)
coverage={chr(x['m_Unicode']) for x in font['m_CharacterTable']}
texts=[]
for t in after.values():
    groups,_=language_groups(t.rows[0])
    texts.extend(row_value(r,t.rows[0],g.get('zh')) for r in t.rows[1:] for g in groups.values())
texts.extend(x['new'] for x in static)
missing={c for s in texts for c in s if '가'<=c<='힣'}-coverage
assert not missing,missing
for asset in {x['asset'] for x in static}:
    env=UnityPy.load(str(out/asset));objects={r.path_id:r for r in env.objects}
    for x in static:
        if x['asset']==asset:assert (current_m_text(objects[x['path_id']]) or '')==x['new'],x
    close_environment(env)
validate_static_labels(out);validate_header_alignment(out);validate_party_layout(out/'level1',out/'sharedassets1.assets')
# Export reviewed dialogue with speaker and register for future updates.
reviewed={(x['asset'],x['row']) for x in changes}
reviewed|={(x['asset'],x['row']) for x in json.loads((root/'translations_2.8.0.json').read_text(encoding='utf-8'))}
t=after['[Translation]Upgrade_Action_Name'];h=t.rows[0];g=language_groups(h)[0]
with (root/'work/translation/dialogue_reference.windows_2.8.1.csv').open('w',encoding='utf-8-sig',newline='') as handle:
    w=csv.DictWriter(handle,fieldnames=['id','row','title','speaker','register','en','ja','ko']);w.writeheader()
    for i,r in enumerate(t.rows[1:],1):
        if (t.name,i) not in reviewed:continue
        title=row_value(r,h,g['name']['zh']);ident=row_value(r,h,identity_header(h))
        speaker='서술';register='평서문'
        if ident=='drinkFatherC':speaker='아버지';register='아들에게 친근한 반말'
        elif re.match(r'(?:talkLorem|LoremC9)',ident) and (re.match(r'로렘(?:과 대화하기)?(?: \d+/\d+)?$',title)):
            speaker='로렘';register='정중체, 격분 시 원문에 맞춘 반말'
        elif ident.startswith('talkFenia'):speaker='페니아';register='친근한 반말'
        elif ident.startswith('talkIari'):speaker='이아리';register='원문·기존 대사 존대 유지'
        elif ident=='talkY':speaker='여나';register='원문·기존 대사 존대 유지'
        w.writerow(dict(id=ident,row=i,title=title,speaker=speaker,register=register,en=row_value(r,h,g['description'].get('en')),ja=row_value(r,h,g['description'].get('ja')),ko=row_value(r,h,g['description'].get('zh'))))
from dialogue_reference import write_reference
assert write_reference(after,root)==188
for e in list(be.values())+list(ae.values()):close_environment(e)
matching_review=json.loads((root/'matching-review.json').read_text(encoding='utf-8'))
static_review=json.loads((root/'r3-static-review.json').read_text(encoding='utf-8'))
assert not static_review['unresolved'],static_review['unresolved']
report=dict(version='windows-2.8.1-r3',table_count=len(after),source_fields_matched=matching_review['matched'],changed_source_fields_reviewed=len(matching_review['unresolved'])+len(matching_review['different']),table_repairs=len(changes),table_cell_changes=cell_changes,static_repairs=len(static),english_only_untranslated_fields=english,empty_translations=empty,intentional_latin_only_fields=retained,font=font_stats,old_and_new_dialogue_steps='PASS: father 10/10, Lorem 17/17',structure_and_allowed_changes='PASS',font_coverage='PASS',static_and_layout='PASS',runtime_test='not performed')
(root/'work/translation/windows_2.8.1_translation_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
manifest['compatible_previous_outputs']=[manifest['output_sha256'],manifest['compatible_previous_output_sha256']]
manifest['output_sha256']={n:sha(out/n) for n in manifest['output_sha256']}
manifest['font']=font_stats
manifest['validation']['font']['characters']=font_stats['characters']
manifest['r3_translation_audit']=report
(out/'build-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='intentional_latin_only_fields'},ensure_ascii=False,indent=2))
