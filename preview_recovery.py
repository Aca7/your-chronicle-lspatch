import json
import re
from collections import defaultdict,Counter
from pathlib import Path
from patch_pc_textassets import load_tables, language_groups, identity_header, row_value, match_source_field,close_environment
current,ce=load_tables(Path('YourChronicle_Data'))
old,oe=load_tables(next(Path('.ko-repair/baseline-v1.011').rglob('resources.assets')).parent)
findings=json.loads(Path('.ko-repair/english-all.json').read_text(encoding='utf-8'))
recovered=[]; unresolved=[]
for x in findings:
    if not x['no_hangul']:continue
    t=current[x['asset']]; s=old.get(x['asset'])
    value,reason=None,'no-table'
    if s:
        key=identity_header(s.rows[0])
        rows=[r for r in s.rows[1:] if row_value(r,s.rows[0],key)==x['id']]
        value,reason=match_source_field(rows,s.rows[0],t.rows[x['row']],t.rows[0],x['field'])
    if value and re.search('[가-힣]',value):
        recovered.append({**x,'replacement':value,'reason':reason})
    else:unresolved.append(x)
Path('.ko-repair/recovered-fields.json').write_text(json.dumps(recovered,ensure_ascii=False,indent=2),encoding='utf-8')
print('Recoverable',len(recovered),dict(Counter(x['reason'] for x in recovered)))
for x in unresolved:
    print(json.dumps(x,ensure_ascii=False))
for e in list(ce.values())+list(oe.values()):close_environment(e)
