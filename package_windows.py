"""Package only modified game assets and release documentation; verify ZIP payloads."""
import hashlib
import json
from pathlib import Path
import zipfile

root = Path(__file__).resolve().parent
stage = root / 'windows-release'
output = root / 'output-r3'
dist = root / 'dist'
dist.mkdir(exist_ok=True)
manifest = json.loads((output / 'build-manifest.json').read_text(encoding='utf-8'))
changed = ('resources.assets', 'sharedassets0.assets', 'sharedassets1.assets', 'level0', 'level1')
entries = {f'YourChronicle_Data/{name}': output / name for name in changed}
entries.update({p.name: p for p in stage.iterdir() if p.is_file()})
entries['Pretendard-OFL.txt'] = root / 'work/fonts/pretendard/LICENSE'
entries['build-manifest.json'] = output / 'build-manifest.json'
entries['translations-2.8.0.csv'] = root / 'work/translation/windows_2.8.0_additions.csv'
for name in ('windows_2.8.1_repairs.csv','windows_2.8.1_static.csv','fantasy_glossary.windows_2.8.1.csv','dialogue_reference.windows_2.8.1.csv','windows_2.8.1_translation_audit.json'):
    entries['translation-reference/'+name]=root/'work/translation'/name
entries['translation-reference/WINDOWS_TRANSLATION_RULES.md']=root/'docs/WINDOWS_TRANSLATION_RULES.md'
archive = dist / 'your-chronicle-windows-2.8.1-ko-r3.zip'
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for name, path in sorted(entries.items()):
        data = path.read_bytes()
        if name.startswith('YourChronicle_Data/'):
            assert hashlib.sha256(data).hexdigest() == manifest['output_sha256'][path.name]
        elif name.endswith(('.txt', '.ps1', '.md')):
            # Windows PowerShell 5.1 and Notepad recognize UTF-8 with BOM.
            data = data.decode('utf-8-sig').encode('utf-8-sig')
        z.writestr(name, data)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert set(z.namelist()) == set(entries)
    for name in changed:
        assert hashlib.sha256(z.read(f'YourChronicle_Data/{name}')).hexdigest() == manifest['output_sha256'][name]
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
(dist / 'SHA256SUMS.txt').write_text(f'{digest}  {archive.name}\n', encoding='ascii')
print(f'ZIP verified: {archive}\nSize: {archive.stat().st_size:,} bytes\nSHA256: {digest}')
