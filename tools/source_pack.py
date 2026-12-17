"""Create and verify an offline source archive containing only the game and its tools."""
import os
import json
import wave
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]
BUNDLE=ROOT/'builds'/'天幕-源码.zip'
FOLDERS=('art','audio','data','docs','scenes','sim','tests','tools','ui')
TOP=('README.md','project.godot','export_presets.cfg','.gitignore')
SKIP={'.DS_Store','__pycache__','.git','.work','.godot','.env','.cache'}

def files():
    for name in TOP:
        yield ROOT/name
    for folder in FOLDERS:
        for src in sorted((ROOT/folder).rglob('*')):
            rel=src.relative_to(ROOT)
            if SKIP.intersection(rel.parts) or src.suffix in ('.pyc','.tmp','.bak','.log','.swp'):
                continue
            if src.is_symlink():
                raise ValueError(f'Unexpected symlink at {rel}')
            if src.is_file():
                yield src

def verify_audio():
    fields=json.loads((ROOT/'tools/recordings.json').read_text())
    orchestra=json.loads((ROOT/'tools/instruments.json').read_text())
    byline=(ROOT/'art/licenses/FieldRecordings.txt').read_text()
    if len(fields)!=31 or len(orchestra['notes'])!=19 or orchestra['license']!='CC0-1.0':
        raise ValueError('Incomplete sound manifest')
    for source in [*fields,*orchestra['notes']]:
        h=source['sha256']
        if len(bytes.fromhex(h))!=32:raise ValueError('Missing source digest')
        if 'page' in source:
            if source['license']!='CC0-1.0' or source['author'] not in byline or source['page'] not in byline:
                raise ValueError('Missing recording credit')
        elif source['path'] not in byline:raise ValueError('Missing instrument credit')
    tracks=sorted((ROOT/'audio').glob('*.wav'))
    if len(tracks)!=34:raise ValueError('Incomplete set of PCM masters')
    for f in tracks:
        with wave.open(str(f),'rb') as stream:
            if (stream.getsampwidth(),stream.getframerate(),stream.getnchannels())!=(2,44100,2):
                raise ValueError(f'Unexpected format for {f.name}')
            frames=stream.getnframes()
            if frames<12000 or len(stream.readframes(frames))!=4*frames:
                raise ValueError(f'Incomplete track {f.name}')
        if not f.with_suffix('.wav.import').is_file():
            raise ValueError(f'Missing audio import for {f.name}')
    print('Verified all 34 PCM masters and 50 credited inputs')

def make():
    verify_audio()
    BUNDLE.parent.mkdir(exist_ok=True)
    (BUNDLE.parent/'.gdignore').touch()
    target=BUNDLE.with_suffix('.zip.part')
    inputs=list(files())
    with zipfile.ZipFile(target,mode='w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for src in inputs:
            z.write(src,'Tianmu/'+src.relative_to(ROOT).as_posix())
        z.writestr('Tianmu/builds/.gdignore',b'')
    with zipfile.ZipFile(target) as z:
        corrupt=z.testzip()
        if corrupt:
            raise ValueError(f'Archive CRC failure at {corrupt}')
        for src in inputs:
            name='Tianmu/'+src.relative_to(ROOT).as_posix()
            if src.read_bytes()!=z.read(name):
                raise ValueError(f'Source changed during compression at {name}')
        for rel in ['art/fonts/NorthLine.ttf','tests/fixtures/Tianmu_TestCases.json',
                    'docs/Tianmu_Demo.md','docs/QA.md','art/licenses/Godot-LICENSE.txt',
                    'art/licenses/FieldRecordings.txt','tools/recordings.json','tools/instruments.json',
                    'tests/acoustics.gd','tests/faders.gd','tests/sound_ui.gd',
                    'audio/soundscape.gd','docs/screenshots/sound.png',
                    'art/models/works.glb','art/surfaces/colors.res','scenes/main.tscn']:
            z.getinfo('Tianmu/'+rel)
    os.replace(target,BUNDLE)
    print(f'Checked {len(inputs)} source files against archive. {BUNDLE.name} {BUNDLE.stat().st_size:,} bytes')

if __name__=='__main__':
    make()
