"""Compare restored original, published v0.2.7 and fixed staged UI assets.

The installed originals are only read. No game or save is launched or patched.
"""
import argparse
import hashlib
import json
import struct
import sys
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(ROOT/'pydeps'),str(ROOT/'work/tools'),str(ROOT/'repatcher')]
import UnityPy
from unity_io import close_environment
from patch_pc_textassets import load_tables

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('original',type=Path)
parser.add_argument('published',type=Path)
parser.add_argument('fixed',type=Path)
parser.add_argument('--report',type=Path,required=True)
args=parser.parse_args()
names=('resources.assets','sharedassets0.assets','sharedassets1.assets','level0','level1')
before={name:hashlib.sha256((args.original/name).read_bytes()).hexdigest() for name in names}

def text(raw):
    if len(raw)<92:return None
    size=struct.unpack_from('<i',raw,88)[0]
    if size<0 or size>4096 or 92+size>len(raw):return None
    try:return raw[92:92+size].decode('utf-8')
    except UnicodeDecodeError:return None

global_env=UnityPy.load(str(args.original/'globalgamemanagers.assets'))
ui_script=next(o.path_id for o in global_env.objects if o.type.name=='MonoScript'
               and o.read().m_ClassName=='TextMeshProUGUI' and o.read().m_Namespace=='TMPro')
close_environment(global_env)
controls=[];differences=[];all_changed_types=Counter()
for name in names:
    source=UnityPy.load(str(args.original/name))
    old=UnityPy.load(str(args.published/name))
    fixed=UnityPy.load(str(args.fixed/name))
    a={o.path_id:o for o in source.objects};b={o.path_id:o for o in old.objects};c={o.path_id:o for o in fixed.objects}
    assert a.keys()==b.keys()==c.keys(),(name,'object set')
    gos={o.path_id:o.peek_name() for o in source.objects if o.type.name=='GameObject'}
    for ident,obj in a.items():
        original=obj.get_raw_data();bad=b[ident].get_raw_data();good=c[ident].get_raw_data()
        is_tmp=False
        if obj.type.name=='MonoBehaviour' and len(original)>=28:
            fid,pid=struct.unpack_from('<iq',original,16)
            is_tmp=pid==ui_script and 0<fid<=len(obj.assets_file.externals) and obj.assets_file.externals[fid-1].path=='globalgamemanagers.assets'
        marker=text(original) if is_tmp else None
        if marker in {'ll','lll'}:
            assert text(bad)=='',(name,ident,'published bug not reproduced')
            assert original==good,(name,ident,'control text/style/reference changed')
            go=struct.unpack_from('<q',original,4)[0]
            controls.append(dict(asset=name,path_id=ident,object=gos.get(go,''),original=marker,published='',fixed=marker))
        if bad!=good:
            assert is_tmp and marker in {'ll','lll'},(name,ident,'unrelated difference from v0.2.7')
            differences.append((name,ident));all_changed_types[obj.type.name]+=1
        if obj.type.name=='GameObject' or obj.type.name=='Transform' or obj.type.name=='RectTransform':
            assert original==good,(name,ident,'object/hierarchy/layout changed')
        if obj.type.name=='MonoBehaviour' and not is_tmp and not (name=='sharedassets0.assets' and ident==568):
            assert original==good,(name,ident,'button/event/other component changed')
    for env in (source,old,fixed):close_environment(env)
assert len(controls)==len(differences)==14,(len(controls),len(differences))
assert Counter(c['original'] for c in controls)=={'ll':6,'lll':8}
# Every translated table is byte-for-cell identical to the released patch.
bt,be=load_tables(args.published);ft,fe=load_tables(args.fixed)
assert bt.keys()==ft.keys()
for name in bt:assert bt[name].rows==ft[name].rows,(name,'translation changed')
for env in [*be.values(),*fe.values()]:close_environment(env)
after={name:hashlib.sha256((args.original/name).read_bytes()).hexdigest() for name in names}
assert before==after,'Restored originals were modified'
result=dict(passed=True,pause_labels_preserved=6,drag_handles_preserved=8,controls=controls,
    original_hashes=before,fixed_hashes={name:hashlib.sha256((args.fixed/name).read_bytes()).hexdigest() for name in names},
    differences_from_v027=len(differences),other_objects_identical_to_v027=True,
    translated_tables_identical_to_v027=True,restored_originals_unchanged=True,
    control_text_style_font_references_unchanged=True,button_and_event_components_unchanged=True)
args.report.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS: 6 pause labels and 8 drag handles preserved byte-for-byte; all other objects and translated tables match v0.2.7; restored originals unchanged.')
