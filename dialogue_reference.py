import csv,json,re
from pathlib import Path
from patch_pc_textassets import language_groups,row_value,identity_header,load_tables,close_environment

def speaker_for(ident,index,title):
    if ident=='A13_ClumsyWoman':return '덜렁거리는 여성','원문·기존 대사의 말투 유지'
    if ident=='drinkFatherC':return '아버지','아들에게 친근한 반말'
    if ident=='talkLorem':return '로렘','정중체'
    if ident.startswith('talkIari'):return '이아리','기존 존대 유지'
    if ident=='talkY':return '여나','기존 존대 유지'
    if index in {4308,4309,4320,4338,4339,4350}:return '기계음','기계적인 안내문'
    if 4353<=index<=4355:return '석비 기록','과거를 기록한 평서문'
    if 4356<=index<=4361:return '고대 일기','과거를 기록한 평서문'
    if index in {4326,4327,4329} or 4425<=index<=4434:return '페니아','친근한 반말'
    if index in {4328,4393,4402,4411,4414}:return '플레이어','대화 상대에 맞춘 말투'
    if index in {4371,4372}:return '은둔자','조롱하는 반말'
    lorem=index in {3890,4298,4314,4317,4344,4347,4352,4365,4366,4369,4373,4413}
    lorem |= any(a<=index<=b for a,b in [(4289,4297),(4299,4300),(4302,4304),(4310,4313),(4322,4323),(4330,4332),(4340,4343),(4362,4363),(4390,4392),(4394,4398),(4400,4401),(4403,4405),(4415,4422)])
    if lorem:return '로렘',('격분한 반말' if index in {4365,4366,4373} else '정중체')
    if 4381<=index<=4389:return '시스템','간결한 안내문'
    return '서술','평서문'

def write_reference(tables,root):
    changes=json.loads((root/'r3-fields.json').read_text(encoding='utf-8'))
    reviewed={(x['asset'],x['row']) for x in changes}
    reviewed|={(x['asset'],x['row']) for x in json.loads((root/'translations_2.8.0.json').read_text(encoding='utf-8'))}
    t=tables['[Translation]Upgrade_Action_Name'];h=t.rows[0];g=language_groups(h)[0]
    path=root/'work/translation/dialogue_reference.windows_2.8.1.csv'
    count=0
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['id','row','title','speaker','register','en','ja','ko']);w.writeheader()
        for i,r in enumerate(t.rows[1:],1):
            if (t.name,i) not in reviewed:continue
            title=row_value(r,h,g['name']['zh']);ident=row_value(r,h,identity_header(h));speaker,register=speaker_for(ident,i,title)
            w.writerow(dict(id=ident,row=i,title=title,speaker=speaker,register=register,en=row_value(r,h,g['description'].get('en')),ja=row_value(r,h,g['description'].get('ja')),ko=row_value(r,h,g['description'].get('zh'))));count+=1
    return count

if __name__=='__main__':
    root=Path(__file__).resolve().parent
    ts,es=load_tables(root/'output-r3')
    print('Reviewed dialogue entries:',write_reference(ts,root))
    for e in es.values():close_environment(e)
