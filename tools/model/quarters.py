"""Build Tianmu's plannable street-front residences, works and goods yards.

Run python3 -B tools/model/quarters.py. The output library and anchors are
shared by the five cities. Nothing about simulation state is baked into it.
"""
from quarter_kit import PITCH, OUT, glb, json, MASONRY, TIMBER, PLASTER, STONE
from quarter_rows import house,market
from quarter_fittings import kerb
from quarter_yards import store,workshop,wing
from quarter_sites import activity,stage,marker


def library():
    models=[]
    for build in (house,market,store,workshop):
        models.extend(build(style) for style in range(6 if build is house else 4))
    models.extend([wing(),kerb()])
    models.extend(stage(i) for i in range(3))
    models.extend([activity(False),activity(True),marker(False),marker(True)])
    return models


def course_scale(model):
    # One metre of rough yard masonry differs from one metre of facing brick.
    # Keep the district's wetness and joint shading but reduce the unit gauge
    # on these smaller plots. Leave per-window UVs and pitched slate alone.
    repeat={MASONRY:1.81,TIMBER:1.17,PLASTER:1.153,STONE:1.239}
    for i in range(0,len(model.uv),2):
        density=repeat.get(round(model.mat[i+1]*32))
        if density:
            model.uv[i]*=density
            model.uv[i+1]*=density


def build_all():
    models=library()
    tags={'pitch':PITCH,'anchors':{}}
    for m in models:
        assert m.name not in tags['anchors'],m.name
        assert len(m.idx)>0,m.name
        # Landing, equipment, vents and crane ropes all stay in the legal core.
        x=max(map(abs,m.p[::3]))
        z=max(map(abs,m.p[2::3]))
        assert x<PITCH[0]*.47 and z<PITCH[1]*.47,(m.name,x,z)
        assert not m.loose and not m.gear,m.name
        course_scale(m)
        tags['anchors'][m.name]=m.anchors()
    glb('quarters',models)
    (OUT/'quarters.json').write_text(json.dumps(tags,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':build_all()
