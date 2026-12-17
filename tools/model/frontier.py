"""Offline builders and self-checks for the seven outlying districts.

Run with CPython 3.10+ from the repository root:
    python3 tools/model/frontier.py
    python3 tools/model/frontier.py lib G K
    python3 tools/model/frontier.py --check
"""
from argparse import ArgumentParser
from importlib import import_module
from pathlib import Path
import json
import math
import struct
import forge

BUILDERS={
    'G':('frontier_bridge','bridge'),
    'H':('frontier_marsh','marsh'),
    'I':('frontier_pass','saddle'),
    'J':('frontier_pass','spruce'),
    'K':('frontier_iron','redrock'),
    'L':('frontier_coast','west'),
    'M':('frontier_coast','east'),
}
SPECIAL={
    'G':('bridge','temp'),'H':('farm','ferry'),'I':('station',),'J':('observatory',),
    'K':('town','mine','mill','depot',*[f'block{i}' for i in range(6)]),
    'L':('station',),'M':('station',),
}

def names(path):
    with path.open('rb') as handle:
        marker,version,size,n,kind=struct.unpack('<4sIIII',handle.read(20))
        assert marker==b'glTF' and version==2 and kind==0x4E4F534A and size==path.stat().st_size,path
        gltf=json.loads(handle.read(n))
    labels=[m['name'] for m in gltf['meshes']]
    assert labels and len(labels)==len(set(labels)),path
    for mesh in gltf['meshes']:
        for primitive in mesh['primitives']:
            accessor=gltf['accessors'][primitive['indices']]
            assert accessor['count']>0 and accessor['count']%3==0,(path,mesh['name'])
    return set(labels)

def finite(row,n):
    return len(row)==n and all(math.isfinite(value) for value in row)

def check(key):
    base=forge.OUT
    src=Path(__file__).resolve().parents[2]/'art'/'models'
    shared=names(base/'frontier.glb')
    common=names(src/'works.glb')
    if key=='lib':
        assert shared.isdisjoint(common)
        print('lib',len(shared),'shared meshes, OK')
        return
    mesh=names(base/f'region_{key}.glb')
    assert 'site' in mesh and not mesh&shared and not (mesh|shared)&common
    assert ('floes_H' in mesh)==(key=='H')
    scene=json.loads((base/f'region_{key}.json').read_text())
    inst=scene['instances']
    labels=mesh|shared|common
    props=scene['props']
    pts={id_:point for id_,*point in scene['points']}
    assert len(pts)==len(scene['points'])
    projects=('camp','granary','bunker',*SPECIAL[key])
    assert finite(props['view'],5) and 12<=props['view'][3]<=62
    assert all(finite(point,3) for point in pts.values())
    assert set(pts)==set(props['boxes'])==set(props['landmarks'])|set(projects)
    assert all(finite(v,3) and min(v)>0 for v in props['boxes'].values())
    visible={m for m in mesh if m.startswith(('lot_','old_','done_','work_'))}
    groups=set(inst)|visible
    for g,objects in inst.items():
        for label,items in objects.items():
            assert label in labels and items,(key,label)
            for data in items:
                assert finite(data,5) and data[4]>0
    for q in ('group_lights','group_walks','group_steam'):
        assert set(props[q])<=groups
        assert all(finite(line,6 if q=='group_walks' else 5)
                   for values in props[q].values() for line in values)
    for tag,turning in props.get('group_rotors',{}).items():
        assert tag in groups and all(row[0] in labels and finite(row[1:],6) and row[5]>0 and row[6]!=0
                                     for row in turning)
    for project in projects:
        assert project in pts,(key,project)
        if project!='temp':
            assert 'work_'+project in groups,(key,project)
            assert 'lot_'+project in groups or 'old_'+project in groups,(key,project)
        if project.startswith('block'):
            assert all('done_'+project+'_'+variant in groups for variant in ('house','store','market'))
        else:assert 'done_'+project in groups,(key,project)
    print(key,len(groups),'groups',len(pts),'sites',
          sum(len(data) for o in inst.values() for data in o.values()),'instances, OK')

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('districts',nargs='*',default=['lib',*BUILDERS])
    parser.add_argument('--out',type=Path,default=forge.OUT,help='Override the model folder for isolation')
    parser.add_argument('--check',action='store_true',help='Validate existing assets without writing them')
    args=parser.parse_args()
    forge.OUT=args.out.resolve()
    for key in args.districts:
        if key not in BUILDERS and key!='lib':parser.error('unknown district '+key)
    if not args.check:
        forge.OUT.mkdir(parents=True,exist_ok=True)
        if 'lib' in args.districts:
            from frontier_yard import library
            from frontier_post import coach
            forge.glb('frontier',[*library(),coach()])
        for key in args.districts:
            if key=='lib':continue
            module,method=BUILDERS[key]
            scene=getattr(import_module(module),method)()
            assert scene.id==key
            scene.save()
    for key in args.districts:check(key)

if __name__=='__main__':
    main()
