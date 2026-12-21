"""Apply approved speech-register decisions with exact current-source matching."""
import argparse
import csv
import hashlib
import io
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'work/translation/speech_register_2026-12-21'
GAME = ROOT.parent / 'YourChronicle_Data'
CURRENT = ROOT / 'work/translation/current_ko_review.csv'
sys.path[:0] = [str(ROOT/'pydeps'), str(ROOT/'repatcher')]
from patch_pc_textassets import load_tables, language_groups
from unity_io import close_environment
from apply_terminology_text import cell_spans
import UnityPy

def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader=csv.DictReader(f)
        return list(reader.fieldnames), list(reader)

def write_csv(path, columns, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer=csv.DictWriter(f, fieldnames=columns, extrasaction='ignore')
        writer.writeheader(); writer.writerows(rows)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def identity(e):
    return tuple(e[k] for k in ('table','id','field','en','ja'))

def prepare():
    comparison=read_json(OUT/'current_source_comparison.json')
    assert not comparison['conflicts'] and comparison['match_counts']=={'same-before':155}
    for name, sha in comparison['source_hashes'].items():
        assert digest(GAME/name)==sha, ('Game changed since re-extraction',name)
    if (OUT/'application_plan.json').exists():
        plan=read_json(OUT/'application_plan.json')
        assert digest(CURRENT)==plan['current_review_sha256_after']
        print('Already prepared; preserved the original application plan.')
        return
    _,proposals=read_csv(OUT/'reviewed_proposals.csv')
    entries=read_json(OUT/'current_entries.before.json')
    columns,merged=read_csv(CURRENT)
    indices={identity(e):i for i,e in enumerate(merged)}
    assert len(indices)==len(merged)
    repairs=[]
    preserve=re.compile(r'</?[^>]+>|\{\d+(?:[^{}]*)?\}|\d+(?:\.\d+)?')
    for p in proposals:
        matches=[e for e in entries if all(e[k]==p[k] for k in ('table','id','field','ja'))]
        assert len(matches)==1, p['row']
        e=matches[0]
        assert e['ko']==p['ko_before'] and e['ko']!=p['ko']
        assert preserve.findall(e['ko'])==preserve.findall(p['ko']), p['row']
        repair={**e,'ko_before':e['ko'],'ko':p['ko'],'reason':p['reason'],
                'group':p['group'],'groups':'speech:'+p['group'],'proposal_row':p['row']}
        repairs.append(repair)
        key=identity(repair)
        if key in indices:
            old=merged[indices[key]]
            assert old['ko']==p['ko_before'], ('Conflicting existing review',key)
            merged[indices[key]]={**repair,'ko_before':old['ko_before']}
        else:
            indices[key]=len(merged);merged.append(repair)
    assert len(repairs)==155 and len(merged)==320
    shutil.copyfile(CURRENT,OUT/'current_ko_review.before.csv')
    write_csv(CURRENT,columns,merged)
    repair_columns=['table','row','id','field','en','ja','ko_before','ko','group','reason','proposal_row']
    write_csv(OUT/'applied_repairs.csv',repair_columns,repairs)
    plan=dict(count=155,merged_count=320,source_hashes=comparison['source_hashes'],
              repairs_by_group=dict(Counter(r['group'] for r in repairs)),
              bundle_sha256=digest(OUT/'bundle_decisions.json'),
              first_pass_sha256=digest(OUT/'review_decisions.pass1.json'),
              current_review_sha256_before=digest(OUT/'current_ko_review.before.csv'),
              current_review_sha256_after=digest(CURRENT))
    write_json(OUT/'application_plan.json',plan)
    print('Prepared 155 approved dialogue changes; merged review now contains 320 exact-source entries.')

def sync():
    _,repairs=read_csv(OUT/'applied_repairs.csv')
    path=ROOT/'work/translation/translation_workbook.final.csv'
    if (OUT/'workbook_application.json').exists():
        assert digest(path)==read_json(OUT/'workbook_application.json')['sha256_after']
        print('Workbook already synced; original change history preserved.')
        return
    raw_bytes=path.read_bytes();raw=raw_bytes.decode('utf-8-sig')
    before=list(csv.DictReader(io.StringIO(raw,newline='')))
    headers=next(csv.reader(io.StringIO(raw,newline='')))
    spans=cell_spans(raw)
    assert len(spans)==len(before)+1
    ko_col=headers.index('ko'); edits=[]; after=[]; log=[]; matched=set(); legacy=[]
    compact=lambda s:re.sub(r'\s+','',s)
    lookup={(e['table'],e['id'],e['field'],compact(e['ja'])):e for e in repairs}
    assert len(lookup)==155
    for n,row in enumerate(before,1):
        stem=Path(row['source_file']).stem
        table='[Translation]'+stem[len('Translation_'):] if stem.startswith('Translation_') else stem
        key=(table,row['key'],row['field'],compact(row['ja']))
        new=dict(row)
        repair=lookup.get(key)
        if repair is None and table=='[Translation]Upgrade_Action_Name' and row['key']=='talkY' and row['field']=='description':
            old_ja='運命の呪いは強力です。あなたがここまで来られたのは、アカシックレコードの力が呪いを抑え込んでいるからでしょう。'
            new_ja='運命の呪いは強力です。あなたがここまで来られたのは、世界の記憶の力が呪いを抑え込んでいるからでしょう。'
            # Explicitly reviewed source-version difference: the system noun
            # changed, while the Korean sentence and speech decision agree.
            # Preserve both Japanese texts and provide a separate match entry.
            current_key=(table,row['key'],row['field'],compact(new_ja))
            if row['ja']==old_ja and current_key in lookup:
                repair=lookup[current_key]
                assert row['ko']==repair['ko_before']
                matched.add(current_key)
                legacy.append(dict(table=table,id=row['key'],field=row['field'],en=row['en'],ja=row['ja'],
                    ko_before=row['ko'],ko=repair['ko'],reason='승인된 말투 검수: 구버전 아카식 레코드/현행 세계의 기억 원문별 대응',
                    groups='speech:'+repair['group'],row=row['row_number']))
        elif repair is not None:
            matched.add(key)
        if repair is not None:
            new['ko']=repair['ko']
        if new['ko']!=row['ko']:
            start,end=spans[n][ko_col]
            if raw[start:end].startswith('"'):
                encoded='"'+new['ko'].replace('"','""')+'"'
            else:
                buffer=io.StringIO(newline='');csv.writer(buffer).writerow([new['ko']]);encoded=buffer.getvalue()[:-2]
            edits.append((start,end,encoded))
            log.append(dict(source_file=row['source_file'],key=row['key'],field=row['field'],
                            ja=row['ja'],ko_before=row['ko'],ko=new['ko']))
        assert all(row[k]==new[k] for k in row if k!='ko')
        after.append(new)
    assert len(matched)==155 and len(log)==155, (len(matched),len(log))
    for start,end,value in reversed(edits):raw=raw[:start]+value+raw[end:]
    assert list(csv.DictReader(io.StringIO(raw,newline='')))==after
    review_columns,review_rows=read_csv(CURRENT)
    for extra in legacy:
        assert not any(identity(e)==identity(extra) for e in review_rows)
        review_rows.append(extra)
    assert len(legacy)==1 and len(review_rows)==321
    encoded=raw.encode('utf-8')
    if raw_bytes.startswith(b'\xef\xbb\xbf'):encoded=b'\xef\xbb\xbf'+encoded
    path.write_bytes(encoded)
    write_csv(CURRENT,review_columns,review_rows)
    write_csv(OUT/'legacy_source_variants.csv',review_columns,legacy)
    plan=read_json(OUT/'application_plan.json')
    plan.update(merged_count=len(review_rows),legacy_source_variants=len(legacy),current_review_sha256_after=digest(CURRENT))
    write_json(OUT/'application_plan.json',plan)
    write_csv(OUT/'workbook_changes.csv',['source_file','key','field','ja','ko_before','ko'],log)
    write_json(OUT/'workbook_application.json',dict(changed_fields=len(log),
               sha256_before=hashlib.sha256(raw_bytes).hexdigest(),sha256_after=digest(path),
               only_korean_cells_changed=True,all_approved_sources_matched=True,
               explicit_legacy_source_variants=len(legacy)))
    print('Synced 155 Korean workbook cells; all source and other cells preserved; 1 explicit legacy source variant retained.')

def verify(stage):
    plan=read_json(OUT/'application_plan.json')
    for name,sha in plan['source_hashes'].items():assert digest(GAME/name)==sha,name
    # The patcher emits changed files only. Overlay unchanged table inputs for
    # independent table inspection; their bytes must stay identical.
    for name in ('resources.assets','sharedassets0.assets','sharedassets1.assets'):
        if not (stage/name).exists():shutil.copyfile(GAME/name,stage/name)
    bt,be=load_tables(GAME);at,ae=load_tables(stage)
    _,repairs=read_csv(OUT/'applied_repairs.csv')
    expected={(r['table'],int(r['row']),r['field']):r for r in repairs}
    actual=set(); changed_objects={}
    for name,b in bt.items():
        a=at[name];assert b.rows[0]==a.rows[0] and len(b.rows)==len(a.rows),name
        h=b.rows[0];groups,_=language_groups(h)
        allowed={h.index(g['zh']):field for field,g in groups.items() if 'zh' in g}
        for n,(br,ar) in enumerate(zip(b.rows[1:],a.rows[1:]),2):
            assert len(br)==len(ar),(name,n)
            for col,(x,y) in enumerate(zip(br,ar)):
                if x==y:continue
                assert col in allowed,(name,n,col,'source/game-data change')
                key=(name,n,allowed[col]);assert key in expected,('unexpected edit',key)
                assert x==expected[key]['ko_before'] and y==expected[key]['ko'],key
                actual.add(key)
        if b.rows!=a.rows:
            changed_objects.setdefault(Path(b.reader.assets_file.name).name,set()).add(b.reader.path_id)
    assert actual==set(expected) and len(actual)==155
    upgrade=at['[Translation]Upgrade_Action_Name'];h=upgrade.rows[0]
    groups,_=language_groups(h);column=h.index(groups['description']['zh'])
    snapshot={int(e['row']):e for e in read_json(OUT/'current_entries.before.json')
              if e['table']=='[Translation]Upgrade_Action_Name' and e['field']=='description'}
    bishop=read_json(OUT/'bundle_decisions.json')['bishop']
    for row in bishop['rows']:
        text=upgrade.rows[row-1][column]
        own=re.sub(r'"[^"]*"','',text)
        assert not re.search(r'(요|죠)[.!?…。！？~”"\s]*($|\n)|(요|죠)[.!?…。！？]',own),row
        assert re.search(r'(니다|니까|십시오)',own),row
    for row in (386,389,391):
        assert re.findall(r'"[^"]*"',snapshot[row]['ko'])==re.findall(r'"[^"]*"',upgrade.rows[row-1][column]),row
    _,contexts=read_csv(OUT/'group_context_review.csv')
    checked_context=set()
    for c in contexts:
        row=int(c['row']);key=('[Translation]Upgrade_Action_Name',row,'description')
        target=expected[key]['ko'] if key in expected else snapshot[row]['ko']
        assert upgrade.rows[row-1][column]==target,row
        checked_context.add(row)
    assert len(checked_context)==304
    for env in [*be.values(),*ae.values()]:close_environment(env)
    output_hashes={}
    for name in plan['source_hashes']:
        if not (stage/name).exists():
            assert name not in changed_objects
            continue
        a=UnityPy.load(str(GAME/name));b=UnityPy.load(str(stage/name))
        left={o.path_id:o for o in a.objects};right={o.path_id:o for o in b.objects}
        assert left.keys()==right.keys(),name
        observed={ident for ident,o in left.items() if o.get_raw_data()!=right[ident].get_raw_data()}
        assert observed==changed_objects.get(name,set()),(name,'non-target object changed')
        output_hashes[name]=digest(stage/name)
        close_environment(a);close_environment(b)
    write_json(OUT/'application_verification.json',dict(verified=True,changed_fields=155,
        changed_textassets=sum(len(s) for s in changed_objects.values()),bishop_rows_checked=36,
        bishop_quotes_preserved=True,context_rows_checked=len(checked_context),
        japanese_english_and_game_data_preserved=True,other_objects_preserved=True,
        ui_and_font_objects_unchanged=True,output_hashes=output_hashes))
    print('PASS: 155 exact changes, 36 bishop rows, 3 quoted passages and 304 context rows; sources and non-target objects preserved.')

def finalize():
    plan=read_json(OUT/'application_plan.json');verification=read_json(OUT/'application_verification.json')
    for name,sha in plan['source_hashes'].items():
        assert digest(GAME/name)==verification['output_hashes'].get(name,sha),name
    repeat=(OUT/'reapply.txt').read_text(encoding='utf-8-sig')
    assert '한글 복원 0개' in repeat and 'UI 복원 0개' in repeat and '교체할 파일 0개' in repeat
    assert digest(ROOT.parent/'한국어패치기.exe')==digest(ROOT/'repatcher/dist/한국어패치기.exe')
    result=dict(applied_to_game=True,applied_to_workbook=True,applied_to_patcher=True,
        date='2026-12-21',patcher_version='0.2.7',changed_fields=155,
        bundle_sha256=plan['bundle_sha256'],first_pass_sha256=plan['first_pass_sha256'],
        bishop_rows_checked=36,context_rows_checked=304,reapply_changes=0,
        game_sha256={name:digest(GAME/name) for name in plan['source_hashes']},
        patcher_sha256=digest(ROOT.parent/'한국어패치기.exe'),
        external_release_published=False)
    write_json(OUT/'application_result.json',result)
    lines=['# 2026-12-21 대사 말투 검수 적용 결과','',
      '검수안 155개 대사를 현재 설치본과 대조한 후 번역 원장·패치기 v0.2.7 및 설치 게임에 반영했습니다.','',
      '## 적용 내용','',
      '- 주교 대사 36개 중 28개를 수정해 입니다·합니다체로 맞췄습니다. 다른 인물의 직접 인용문은 보존했습니다.',
      '- 보류되어 있던 10개 묶음의 판정을 반영했습니다. 어머니·대정령·그리폰·엠블라·시구르드·엘루이시아·마담 팻·정령왕/이오나/질투·마법 연구서·주인공의 상대별 말투를 구분했습니다.',
      '- 1차 검수의 숲 식당·선생님·이아리 등 수정안도 함께 반영했습니다.',
      '- 어머니의 설명 1018행에서 일본어에 없는 직접 인용을 제거했습니다.',
      '- 사용자 확정 이름·아이템명과 이번 검수에서 유지하기로 한 독백·격분·다른 화자의 말투는 보존했습니다.','',
      '## 검증','',
      '- 현재 게임을 다시 추출했고, 155개 수정 대상의 일본어·영어·기존 한국어가 검수 기준과 모두 일치했습니다.',
      '- 독립 검증에서 승인된 한국어 155필드만 변경되었고 일본어·영어·게임 데이터 및 비대상 객체 바이트가 보존되었음을 확인했습니다.',
      '- 주교 대사 36개, 직접 인용문 3곳, 묶음 문맥 304행을 확인했습니다.',
      '- UI·폰트 객체 변경은 0개이며 재적용 결과도 번역·UI·파일 변경 모두 0개입니다.',
      '- 게임 실행 화면의 육안 확인은 수행하지 않았습니다.','',
      '## 변경 전후 기록','',
      '- [실제 대사 변경 155필드](applied_repairs.csv)',
      '- [원장 변경 내역](workbook_changes.csv)',
      '- [현행 원문 대조](current_source_comparison.json)',
      '- [독립 검증](application_verification.json)',
      '- [적용 보고](apply.txt) · [재적용 보고](reapply.txt)','',
      '| 대화 묶음 | 변경 필드 |','|---|---:|']
    lines += [f'| {name} | {count} |' for name,count in plan['repairs_by_group'].items()]
    lines.append('')
    (OUT/'적용결과.md').write_text('\n'.join(lines),encoding='utf-8')
    print('Recorded local application: 155 dialogue fields; patcher v0.2.7; no changes on repeat.')

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('phase',choices=['prepare','sync','verify','finalize'])
parser.add_argument('--stage',type=Path)
args=parser.parse_args()
if args.phase=='prepare':prepare()
elif args.phase=='sync':sync()
elif args.phase=='verify':
    assert args.stage
    verify(args.stage.resolve())
else:finalize()
