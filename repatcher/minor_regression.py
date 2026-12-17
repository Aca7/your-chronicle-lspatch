"""Exercise future-minor changes in isolated files, never in the installed game."""
import copy,csv,io,shutil,struct,subprocess,sys,uuid
from pathlib import Path
import UnityPy
from patch_pc_textassets import decode_text_asset,encode_text_asset,text
from unity_io import close_environment
root=Path(__file__).resolve().parent
game=Path(sys.argv[1]);exe=root/'dist/한국어패치기.exe'
test=root/('test-minor-'+uuid.uuid4().hex);source=test/'input';source.mkdir(parents=True)
names=('resources.assets','sharedassets0.assets','sharedassets1.assets','level0','level1','globalgamemanagers.assets')
for name in names:shutil.copyfile(game/name,source/name)
def end(raw,at):return (at+4+struct.unpack_from('<I',raw,at)[0]+3)&~3
def s(value):
    b=value.encode('utf-8');return struct.pack('<I',len(b))+b+b'\0'*((-len(b))%4)
def script(raw,value):
    at=end(raw,0);return raw[:at]+s(value)+raw[end(raw,at):]
def save(env,path):
    data=next(iter(env.files.values())).save();close_environment(env);path.write_bytes(data)
e=UnityPy.load(str(source/'resources.assets'));objects={str(x.peek_name()):x for x in e.objects if x.type.name=='TextAsset'}
bad=objects['[Translation]Formation_Name'];bad_id=bad.path_id;bad.set_raw_data(script(bad.get_raw_data(),'!!!!unknown minor encoding!!!!'))
option=objects['[Translation]Option_OptionName'];option_id=option.path_id
plain,key=decode_text_asset(str(option.peek_name()),text(option.read().m_Script));rows=list(csv.reader(io.StringIO(plain)));headers=rows[0]
row=['']*len(headers)
for h,value in [('id','minor-regression-option'),('US name','New minor option {0}'),('JP name','新しい設定 {0}'),('CN name','新选项 {0}')]:row[headers.index(h)]=value
rows.append(row);out=io.StringIO(newline='');csv.writer(out,lineterminator='\n').writerows(rows)
option.set_raw_data(script(option.get_raw_data(),encode_text_asset(out.getvalue(),key)));save(e,source/'resources.assets')
e=UnityPy.load(str(source/'sharedassets0.assets'));f=next(iter(e.files.values()));objects={x.path_id:x for x in e.objects}
ui=objects[569];raw=ui.get_raw_data();ui.set_raw_data(raw[:88]+s('Minor update label')+raw[end(raw,88):])
history=objects[22];history.set_raw_data(script(history.get_raw_data(),text(history.read().m_Script)+'\nminor metadata marker\n'))
extra=copy.copy(history);extra.path_id=999999;extra.set_raw_data(s('UnrelatedMinorUpdateData')+s('new payload is preserved'))
f.objects[extra.path_id]=extra;save(e,source/'sharedassets0.assets')
e=UnityPy.load(str(source/'sharedassets0.assets'));f=next(iter(e.files.values()));external=copy.copy(f.externals[0]);external.path='unrelated_minor_dependency.assets';f.externals.append(external);save(e,source/'sharedassets0.assets')
(source/'level0').unlink()
def run(input_dir,output,expected):
    report=output.parent/(output.name+'.txt')
    p=subprocess.run([str(exe),'--stage',str(input_dir),str(output),'--report',str(report)])
    message=report.read_text(encoding='utf-8-sig')
    assert p.returncode==expected,message
    print(message.strip())
    return message
output=test/'partial';message=run(source,output,0)
assert '건너뜀 3개' in message,message
for name,ids in [('resources.assets',[bad_id]),('sharedassets0.assets',[22,569,999999])]:
    a=UnityPy.load(str(source/name));b=UnityPy.load(str(output/name));av={o.path_id:o for o in a.objects};bv={o.path_id:o for o in b.objects}
    assert av.keys()==bv.keys()
    for id in ids:assert av[id].get_raw_data()==bv[id].get_raw_data(),(name,id,'unsupported/new object overwritten')
    if name=='resources.assets':
        plain,_=decode_text_asset(str(bv[option_id].peek_name()),text(bv[option_id].read().m_Script));rows=list(csv.reader(io.StringIO(plain)))
        assert rows[-1][headers.index('id')]=='minor-regression-option'
        assert rows[-1][headers.index('CN name')]=='新しい設定 {0}'
        assert av[option_id].get_raw_data()!=bv[option_id].get_raw_data()
    close_environment(a);close_environment(b)
# A real font-reference incompatibility must reject before writing any candidate.
e=UnityPy.load(str(source/'sharedassets0.assets'));font=next(o for o in e.objects if o.path_id==568);raw=bytearray(font.get_raw_data());struct.pack_into('<q',raw,20,999998);font.set_raw_data(raw);save(e,source/'sharedassets0.assets')
rejected=test/'rejected';run(source,rejected,1);assert not rejected.exists()
print('PASS: changed UI/malformed table/missing optional asset skipped; other translations restored; new row kept in Japanese; new objects/history/dependencies preserved; incompatible font rejected before output')
