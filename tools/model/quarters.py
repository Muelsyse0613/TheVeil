"""Build Tianmu's plannable street-front residences, works and goods yards.

Run python3 -B tools/model/quarters.py. The output library and anchors are
shared by the five cities. Nothing about simulation state is baked into it.
"""
import argparse
import filecmp
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from quarter_kit import PITCH, OUT, glb, MASONRY, TIMBER, PLASTER, STONE, TARMAC
from quarter_rows import house,market
from quarter_fittings import kerb,alley,yard_ground
from quarter_paths import paths
from quarter_yards import store,workshop,wing,flywheel
from quarter_sites import activity,stage,marker


def library():
    models=[]
    for build in (house,market,store,workshop):
        models.extend(build(style) for style in range(6 if build is house else 4))
    models.extend([wing(),kerb(),yard_ground(),flywheel()])
    models.extend(alley(i) for i in range(4))
    for second in (False,True):
        models.extend(stage(i,second) for i in range(3))
        models.extend([activity(False,second),activity(True,second)])
    models.extend([marker(False),marker(True)])
    return models


def course_scale(model):
    # One metre of rough yard masonry differs from one metre of facing brick.
    # Keep the district's wetness and joint shading but reduce the unit gauge
    # on these smaller plots. Leave per-window UVs and pitched slate alone.
    repeat={MASONRY:1.81,TIMBER:1.17,PLASTER:1.153,STONE:1.239,TARMAC:1.193}
    for i in range(0,len(model.uv),2):
        density=repeat.get(round(model.mat[i+1]*32))
        if density:
            model.uv[i]*=density
            model.uv[i+1]*=density


def build_all(folder=OUT):
    models=library()
    tags={'pitch':PITCH,'anchors':{},'ways':paths()}
    for m in models:
        assert m.name not in tags['anchors'],m.name
        assert len(m.idx)>0,m.name
        # Landing, equipment, vents and crane ropes all stay in the legal core.
        x=max(map(abs,m.p[::3]))
        z=max(map(abs,m.p[2::3]))
        # Only the buried shoulder of the approach road may cross the edge.
        road=m.name in ('qm_curb','qm_soil')
        assert x<PITCH[0]*.47 and z<PITCH[1]*(.518 if road else .47),(m.name,x,z)
        if road:
            for h,d in zip(m.p[1::3],m.p[2::3]):
                assert d<PITCH[1]*.5 or h<-.12,(m.name,h,d)
        assert not m.loose,m.name
        course_scale(m)
        tags['anchors'][m.name]=m.anchors()
    glb('quarters' if folder==OUT else str(folder.resolve()/'quarters'),models)
    (folder/'quarters.json').write_text(json.dumps(tags,separators=(',',':'))+'\n',encoding='utf-8')


def verify():
    # Compare exact bytes, including measured road profiles. The source region
    # meshes and the running build remain untouched throughout this operation.
    work=OUT.parents[1]/'.work'/'quarters'
    work.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=work) as temporary:
        folder=Path(temporary)
        build_all(folder)
        stale=[filename for filename in ('quarters.glb','quarters.json')
               if not (OUT/filename).exists() or not filecmp.cmp(folder/filename,OUT/filename,shallow=False)]
    if stale:
        raise SystemExit('Stale assets: '+', '.join(stale)+'. Run python3 -B tools/model/quarters.py')
    print('Model library, fixtures and approach profiles match.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='verify committed files without overwriting them')
    if parser.parse_args().check:
        verify()
    else:
        build_all()
