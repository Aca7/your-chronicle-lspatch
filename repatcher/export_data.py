"""Build-time only: export the verified r3 translations and known font/UI profiles."""
import argparse,gzip,hashlib,json,struct
from pathlib import Path
from patch_pc_textassets import load_tables,language_groups,identity_header,row_value
from unity_io import close_environment
root=Path(__file__).resolve().parent
repo=root.parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--assets',type=Path,default=repo/'output-r3',help='Verified r3 assets directory; extracted release YourChronicle_Data is also accepted')
data=parser.parse_args().assets.resolve()
manifest_path=data/'build-manifest.json'
if not manifest_path.is_file():manifest_path=data.parent/'build-manifest.json'
manifest=json.loads(manifest_path.read_text(encoding='utf-8-sig'))
for name in ('resources.assets','sharedassets0.assets','sharedassets1.assets','level0','level1'):
    if hashlib.sha256((data/name).read_bytes()).hexdigest()!=manifest['output_sha256'][name]:raise RuntimeError('Unverified source asset: '+name)
tables,envs=load_tables(data)
raw=bytearray()
def integer(n):raw.extend(struct.pack('<i',n))
def string(s):
    b=s.encode('utf-8');integer(len(b));raw.extend(b)
def blob(b):integer(len(b));raw.extend(b)
string('YC-REPATCH-1')
string('r3 / 2.8.1')
string(next(iter(next(iter(envs.values())).files.values())).unity_version)
integer(len(tables))
for name,t in sorted(tables.items()):
    string(name);h=t.rows[0];string(identity_header(h) or '')
    groups,_=language_groups(h)
    def context(row):
        if not any(row_value(row,h,g.get(l)) for g in groups.values() for l in ('en','ja')):return ''
        return '\x1eROW\x1f'+''.join(field.lower()+'\0'+row_value(row,h,g.get('en'))+'\0'+row_value(row,h,g.get('ja'))+'\0' for field,g in sorted(groups.items(),key=lambda item:item[0].lower()))
    integer(len(groups))
    for field,g in sorted(groups.items()):
        string(field)
        records=[]
        for row in t.rows[1:]:
            en=row_value(row,h,g.get('en'));ja=row_value(row,h,g.get('ja'));ko=row_value(row,h,g.get('zh'))
            if not en and not ja:en=context(row)
            if ko and (en or ja):records.append((row_value(row,h,identity_header(h)),en,ja,ko))
        integer(len(records))
        for record in records:
            for s in record:string(s)
integer(4)
for name in ('level0','level1','sharedassets0.assets','sharedassets1.assets'):
    string(name)
    hashes={manifest['source']['clean_files'][name],manifest['output_sha256'][name]}
    for previous in manifest.get('compatible_previous_outputs',[]):hashes.add(previous[name])
    integer(len(hashes))
    for value in sorted(hashes):string(value)
    blob((data/name).read_bytes())
characters=set()
for t in tables.values():
    groups,_=language_groups(t.rows[0])
    for row in t.rows[1:]:
        for g in groups.values():characters.update(c for c in row_value(row,t.rows[0],g.get('zh')) if '\uac00'<=c<='\ud7a3')
for p in ('windows_2.8.1_static.csv',):
    import csv
    for row in csv.DictReader((repo/'work/translation'/p).open(encoding='utf-8-sig',newline='')):characters.update(c for c in row['ko'] if '\uac00'<=c<='\ud7a3')
string(''.join(sorted(characters)))
for e in envs.values():close_environment(e)
with (root/'data.gz').open('wb') as f:
    with gzip.GzipFile(fileobj=f,mode='wb',compresslevel=9,mtime=0) as z:z.write(raw)
print(f'Data: {len(raw):,} bytes -> {(root/"data.gz").stat().st_size:,} bytes')
