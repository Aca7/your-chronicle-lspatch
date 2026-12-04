import csv,json,re,struct
from collections import Counter
from pathlib import Path
import UnityPy
from patch_pc_textassets import *
from patch_pc_scene_static_text import current_m_text,game_object_path_id

ROOT=Path(__file__).resolve().parent
manual=json.loads((ROOT/'r3_manual.json').read_text(encoding='utf-8'))
fixed=json.loads((ROOT/'static_ko_r3.json').read_text(encoding='utf-8'))
new_names=json.loads((ROOT/'manual_2.8.0.json').read_text(encoding='utf-8'))
fixed={**new_names,**fixed}
fixed['Stone Bullet']='스톤 불릿'
fixed['White Lightning Slash']='백뢰참'
tables,envs=load_tables(Path('YourChronicle_Data'))
changes=json.loads((ROOT/'recovered-fields.json').read_text(encoding='utf-8'))
bykey={(x['asset'],x['row'],x['field']):x for x in changes}
baseline_updates=json.loads((ROOT/'matching-review.json').read_text(encoding='utf-8'))['different']
for x in baseline_updates:
    bykey[(x['asset'],x['row'],x['field'])]={**x,'replacement':x['baseline'],'reason':'v1.011-sync'}
for t in tables.values():
    h=t.rows[0];groups,_=language_groups(h)
    for i,row in enumerate(t.rows[1:],1):
        ident=row_value(row,h,identity_header(h))
        for f,g in groups.items():
            key=(t.name,i,f)
            en=row_value(row,h,g.get('en'));ja=row_value(row,h,g.get('ja'));ko=row_value(row,h,g.get('zh'))
            new=bykey[key]['replacement'] if key in bykey else ko
            reason=bykey[key]['reason'] if key in bykey else 'embedded-english'
            if t.name=='[Translation]History_Name' and f=='name' and ident in manual['renamed_history']:
                new=manual['renamed_history'][ident];reason='changed-source-translation'
            if t.name=='[Translation]Dungeon_GuardianKey' and ident=='key6' and f=='name':
                new='관측자의 열쇠';reason='changed-source-translation'
            if t.name=='yc_version_list':
                if ident=='2.8.1':new=manual['version_2.8.1'];reason='new-translation'
                for english,korean in manual['changelog_tags'].items():
                    new=re.sub(r'\[\s*'+re.escape(english)+r'\s*\]',f'[ {korean} ]',new)
            if t.name=='[Translation]Dungeon_DungeonName' and f=='description' and ident in manual['dungeons']:
                new=manual['dungeons'][ident];reason='new-translation'
            # Translate ordinary English explanations, retaining keys, formulas,
            # brands, version labels, supporter names and meaningful abbreviations.
            for a,b in {'오파츠(OOPArts)':'오파츠','상한(Capped)':'상한 도달','딜(Deal)':'배분','픽(Pick)':'선택','정위치(Upright)':'정위치','역위치(Reversed)':'역위치'}.items():
                new=new.replace(a,b)
            if t.name=='yc_version_list':
                new=re.sub(r'\((?:Pin|You|town|village|Evil|Malice)\)','',new)
            for english,korean in manual['embedded'].items():
                new=re.sub(r'\b'+re.escape(english)+r'\b',korean,new)
            if new!=ko:
                bykey[key]=dict(asset=t.name,id=ident,row=i,field=f,en=en,ja=ja,ko=ko,replacement=new,reason=reason)
changes=list(bykey.values())
(ROOT/'r3-fields.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),encoding='utf-8')
for e in envs.values():close_environment(e)

def valid_tmp(reader,env):
    if reader.type.name!='MonoBehaviour':return False
    raw=reader.get_raw_data()
    if len(raw)<28:return False
    file_id,script_id=struct.unpack_from('<iq',raw,16)
    externals=next(iter(env.files.values())).externals
    return script_id==3318 and 1<=file_id<=len(externals) and str(externals[file_id-1].path).endswith('globalgamemanagers.assets')

def static_translate(s):
    s_original=s
    if re.fullmatch(r'\s*No\.\d+',s):return s
    if s in fixed:return fixed[s]
    if re.fullmatch(r'(?:New Text)+|l{2,}|aaafdasfsdgfdasfg|gree+aaa+t!*(?:a+)?',s):return ''
    # Replace complete visible UI terms, never asset/controller identifiers.
    new=s
    for a,b in sorted(fixed.items(),key=lambda x:len(x[0]),reverse=True):
        if a and re.search('[A-Za-z]',a):
            new=re.sub(r'(?<![A-Za-z])'+re.escape(a)+r'(?![A-Za-z])',lambda m:b,new)
    new=new.replace('Yellow SlimeSlime','노란 슬라임슬라임')
    new=new.replace('< cost >','< 비용 >')
    return new

statics=[];unresolved={};static_retained=[]
for asset in ('level0','level1','sharedassets0.assets','sharedassets1.assets'):
    e=UnityPy.load(str(Path('YourChronicle_Data')/asset))
    names={r.path_id:str(r.peek_name()) for r in e.objects if r.type.name=='GameObject'}
    for r in e.objects:
        if not valid_tmp(r,e):continue
        old=current_m_text(r)
        if old is None:continue
        new=static_translate(old)
        if old!=new:
            statics.append(dict(asset=asset,path_id=r.path_id,object=names.get(game_object_path_id(r),''),old=old,new=new))
        visible=re.sub(r'</?(?:b|i|u|s|color|size|sprite|link|line-height|align|margin-right|nobr)(?:[ =][^>]*)?>','',new)
        if new=='게으름\n(x<u>o</u>o)':visible='게으름' # Existing decorative emoticon.
        # Expected scientific notation/roman numerals/keys are reviewed separately.
        words=re.findall('[A-Za-z]+',visible)
        allowed={'Your','Chronicle','Samurai','Games','HP','Lv','x','s','m','h','d','e','K','M','B','T','Qi','Qua','Ods','Kreds','No','Auto','Atk','Def','MAtk','MDef','exp','X','C','v','IV','III','XXI','XI','AoE','O','Shift','Click','Ctrl','H','A','I','D','oo','XXX','ED','min'}
        if any(w not in allowed for w in words):unresolved[old]=dict(new=new,object=names.get(game_object_path_id(r),''))
        elif words:static_retained.append(dict(asset=asset,path_id=r.path_id,text=new,reason='reviewed brand, abbreviation, key, numerical unit, roman numeral or decorative emoticon'))
    close_environment(e)
(ROOT/'r3-static.json').write_text(json.dumps(statics,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'r3-static-review.json').write_text(json.dumps(dict(unresolved=unresolved,retained=static_retained),ensure_ascii=False,indent=2),encoding='utf-8')
with (ROOT/'work/translation/windows_2.8.1_repairs.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['asset','id','row','field','en','ja','ko','reason']);w.writeheader()
    for r in changes:w.writerow({**{k:r.get(k,'') for k in w.fieldnames},'ko':r['replacement']})
with (ROOT/'work/translation/windows_2.8.1_static.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['asset','path_id','object','en','ko']);w.writeheader()
    for r in statics:w.writerow(dict(asset=r['asset'],path_id=r['path_id'],object=r['object'],en=r['old'],ko=r['new']))
print('Table repairs',len(changes),'Static repairs',len(statics))
print('Remaining unreviewed static text:',json.dumps(unresolved,ensure_ascii=False,indent=2))
