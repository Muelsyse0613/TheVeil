"""Entry point for offline rebuilding. Run from anywhere with CPython 3.10+."""
import sys
from places import *
from botany import forest_library
from atlas import atlas
import valley, colliery, passland, north, exchange

def common():
    all_meshes=forest_library()
    import heritage, harbour, railway, crowd
    all_meshes.extend(crowd.library())
    all_meshes.extend([railway.sleeper(),railway.bridge(),railway.train(True),railway.train(False),railway.tender()])
    all_meshes.extend(heritage.architecture())
    all_meshes.extend(harbour.library())
    all_meshes.extend(railway.extras())
    all_meshes.extend(railway.freight())
    all_meshes.extend(valley.library())
    all_meshes.extend(colliery.library())
    all_meshes.extend(passland.library())
    all_meshes.extend(north.library())
    all_meshes.extend(exchange.library())
    import yards, carts
    all_meshes.extend(yards.library())
    all_meshes.extend(carts.library())
    (OUT.parent/'shaders'/'rolling.gdshaderinc').write_text(railway.ROLLING_GLSL)
    by_name={m.name:m for m in all_meshes}
    glb('works',list(by_name.values()))

if __name__=='__main__':
    builders={'lib':common, 'A':harbor, 'B':lambda:valley.valley().save(), 'C':lambda:colliery.colliery().save(),
              'D':lambda:passland.passland().save(), 'E':lambda:north.north().save(), 'W':atlas}
    for k,v in builders.items():
        if len(sys.argv)==1 or k in sys.argv[1:]:v()
