"""Export original UI phrase hashes; do not change the embedded r3 translation pack."""
import argparse,ast,csv,gzip,hashlib,json,struct
from collections import defaultdict
from pathlib import Path
import UnityPy
from unity_io import close_environment
root=Path(__file__).resolve().parent;repo=root.parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--assets',type=Path,default=repo/'output-r3')
parser.add_argument('--repairs',type=Path,default=repo/'work/translation/windows_2.8.1_static_repairs.json')
args=parser.parse_args()
translations=defaultdict(set);per_object=defaultdict(set);known=defaultdict(set)
def add(en,ko):
    if en!=ko:translations[ko].add(en)
tree=ast.parse((repo/'work/tools/patch_level_scene_text.py').read_text(encoding='utf-8'))
for node in tree.body:
    if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='KO' for t in node.targets):
        for en,ko in ast.literal_eval(node.value).items():add(en,ko)
for row in csv.DictReader((repo/'work/translation/windows_2.8.1_static.csv').open(encoding='utf-8-sig',newline='')):
    add(row['en'],row['ko']);known[row['asset']].add(int(row['path_id']));per_object[(row['asset'],int(row['path_id']),row['ko'])].add(row['en'])
for row in json.loads(args.repairs.read_text(encoding='utf-8-sig')):
    if row['old'] in {'ll','lll'}:
        continue  # Pause bars and drag handles must never become blank labels.
    add(row['old'],row['new']);known[row['asset']].add(row['path_id']);per_object[(row['asset'],row['path_id'],row['new'])].add(row['old'])
for en,ko in [('PDEF','물·방'),('PATK','물·공'),('MATK','마·공'),('MDEF','마·방')]:add(en,ko)
entries=[]
def string(raw,offset):
    n=struct.unpack_from('<I',raw,offset)[0]
    if n>16384 or offset+4+n>len(raw):raise ValueError()
    return raw[offset+4:offset+4+n].decode('utf-8')
digest=lambda s:hashlib.sha256(s.encode('utf-8')).hexdigest()
for name in ('level0','level1','sharedassets0.assets','sharedassets1.assets'):
    env=UnityPy.load(str(args.assets/name));objects={o.path_id:o for o in env.objects}
    types={objects[id].serialized_type.old_type_hash for id in known[name] if id in objects}
    for obj in env.objects:
        if obj.type.name!='MonoBehaviour' or obj.serialized_type.old_type_hash not in types:continue
        raw=obj.get_raw_data()
        try:
            ko=string(raw,88);go=objects.get(struct.unpack_from('<q',raw,4)[0]);go_name=str(go.peek_name()) if go else ''
        except (ValueError,UnicodeDecodeError,struct.error):continue
        phrases=translations[ko]|per_object[(name,obj.path_id,ko)]
        phrases={x for x in phrases if x!=ko}
        if phrases:entries.append((name,obj.path_id,go_name,digest(ko),sorted(digest(x) for x in phrases)))
    close_environment(env)
raw=bytearray()
def integer(n):raw.extend(struct.pack('<i',n))
def write(s):b=s.encode('utf-8');integer(len(b));raw.extend(b)
write('YC-UI-1');integer(len(entries))
for name,id,go,ko,phrases in entries:
    write(name);raw.extend(struct.pack('<q',id));write(go);write(ko);integer(len(phrases))
    for phrase in phrases:write(phrase)
with (root/'ui-sources.gz').open('wb') as f:
    with gzip.GzipFile(fileobj=f,mode='wb',compresslevel=9,mtime=0) as z:z.write(raw)
print(f'UI source anchors: {len(entries)} / {(root/"ui-sources.gz").stat().st_size:,} bytes; r3 data.gz unchanged')
