"""Small-scale still life studio. All dimensions are in decimetres."""
import bpy
from mathutils import Matrix, Vector, Euler, Quaternion
import math
from math import sin, cos, pi, tau, radians, sqrt, atan2
import random
from functools import lru_cache

V = Vector
Z = V((0, 0, 1))
Y = V((0, 1, 0))
X = V((1, 0, 0))
O = V((0, 0, 0))
rng = random.Random(1803)
collection = None


def begin(name):
    global collection
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    rng.seed(1931)
    material.cache_clear()
    palettes()
    return scene


def srgb(value):
    def linear(s):
        f = int(s, 16) / 255
        return f / 12.92 if f <= .04045 else ((f + .055) / 1.055) ** 2.4
    return tuple(linear(value[i:i + 2]) for i in (0, 2, 4)) + (1.0,)


@lru_cache(None)
def material(name, light, dark="", metal=0., rough=.46, pitch=4., grain=0., kind="", glow=0.):
    """Pigment, roughness variation and microrelief are generated analytically."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    n = tree.nodes
    nodes = n.new
    def wire(a, output, b, socket):
        tree.links.new(a.outputs[output], b.inputs[socket])
    bs = n.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = srgb(light)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if kind in ("textile", "wool", "leather", "felt"):
        bs.inputs["Sheen Weight"].default_value = .28 if kind != "leather" else .09
        bs.inputs["Sheen Tint"].default_value = srgb(light)
    if kind in ("leather", "lacquer"):
        bs.inputs["Coat Weight"].default_value = .18 if kind == "leather" else .4
        bs.inputs["Coat Roughness"].default_value = rough * .8
    if glow:
        bs.inputs["Emission Color"].default_value = srgb(light)
        bs.inputs["Emission Strength"].default_value = glow
    if not dark and not grain:
        return m
    coord = nodes("ShaderNodeTexCoord")
    geo = nodes("ShaderNodeNewGeometry")
    def noise(scale, detail=5., roughness=.64):
        node = nodes("ShaderNodeTexNoise")
        node.inputs["Scale"].default_value = scale
        node.inputs["Detail"].default_value = detail
        node.inputs["Roughness"].default_value = roughness
        wire(geo, "Position", node, "Vector")
        return node
    def ramp(source, x, lo, y, hi):
        r = nodes("ShaderNodeValToRGB")
        for i, (stop, val) in enumerate(((x, lo), (y, hi))):
            el = r.color_ramp.elements[i]
            el.position = stop
            el.color = srgb(val) if isinstance(val, str) else (val, val, val, 1.)
        wire(source, "Fac", r, "Fac")
        return r
    field = noise(pitch)
    if dark:
        wire(ramp(field, .23, dark, .76, light), "Color", bs, "Base Color")
    wire(ramp(field, .23, min(1., rough + .10), .72, max(.08, rough - .07)), "Color", bs, "Roughness")
    if grain:
        texture = noise(68. if kind == "leather" else 92., 3., .72)
        if kind in ("textile", "felt"):
            # UVs follow the seams. A crossed, slightly irregular warp and weft.
            comb = nodes("ShaderNodeMath")
            comb.operation = "MULTIPLY"
            for i in range(2):
                wave = nodes("ShaderNodeTexWave")
                wave.bands_direction = "XY"[i]
                wave.inputs["Scale"].default_value = 94. if i == 0 else 58.
                wave.inputs["Distortion"].default_value = 2.8
                wave.inputs["Detail"].default_value = 3.
                wire(coord, "UV", wave, "Vector")
                wire(wave, "Fac", comb, i)
            mix = nodes("ShaderNodeMath")
            mix.operation = "MULTIPLY_ADD"
            mix.inputs[1].default_value = .43
            wire(comb, "Value", mix, 0)
            wire(texture, "Fac", mix, 2)
            source = (mix, "Value")
        else:
            source = (texture, "Fac")
        bump = nodes("ShaderNodeBump")
        bump.inputs["Strength"].default_value = grain
        bump.inputs["Distance"].default_value = .008 if kind != "wool" else .021
        wire(*source, bump, "Height")
        wire(bump, "Normal", bs, "Normal")
    return m


class P:
    pass


def palettes():
    P.brass = material("Polished bronze", "F7C77C", "A75C25", .90, .29, 5., .18)
    P.gold = material("Minted gold", "FFE59C", "D49031", .90, .26, 5., .12)
    P.bronze = material("Old brass", "D89754", "7D4122", .81, .35, 7., .21)
    P.silver = material("Nickel silver", "F0E9D1", "929490", .87, .27, 6., .12)
    P.iron = material("Forged iron", "68727C", "292E31", .71, .41, 7., .24)
    P.rail = material("Blued steel", "738491", "1E2D33", .77, .32, 6., .18)
    P.patina = material("Verdigris", "478181", "174343", .57, .45, 6., .29)
    P.black = material("Iron shadow", "20222B", "111319", .48, .6, 12., .15)
    P.edge = material("Leather edge", "552D1D", "1A0C0B", 0., .5, 7., .21, "leather")
    P.hide = material("Bridle leather", "A46135", "472115", 0., .43, 6., .34, "leather")
    P.red = material("Morocco red", "B4492C", "551412", 0., .39, 5., .37, "leather")
    P.thread = material("Waxed linen", "E4C590", "997142", 0., .59, 14., .23)
    P.cream = material("Warm vellum", "FFF0CA", "CDA96B", 0., .54, 5., .22)
    P.string = material("Hemp", "BF8B4D", "7D4C20", 0., .71, 14., .27)
    P.blue = material("Bottle blue", "357177", "0D353D", .42, .32, 4., .24, "lacquer")
    P.rust = material("Red oxide", "C8542F", "702F1D", .4, .43, 6., .29)


def obj(name, data=None, parent=None, pos=O, rot=None):
    o = bpy.data.objects.new(name, data)
    collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    o.location = pos
    if rot is not None:
        if isinstance(rot, Quaternion):
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = rot
        else:
            o.rotation_euler = rot
    return o


def mesh(name, verts, faces, surface, parent=None, smooth=False, uv=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.materials.append(surface)
    if smooth:
        data.polygons.foreach_set("use_smooth", [True] * len(data.polygons))
    if uv:
        uvl = data.uv_layers.new()
        uvl.data.foreach_set("uv", [f for i in data.loops for f in uv[i.vertex_index]])
    data.update()
    return obj(name, data, parent)


def soften(o, width, segments=3):
    if width:
        mod = o.modifiers.new("Ground edges", 'BEVEL')
        mod.width = width
        mod.segments = segments
        mod.limit_method = 'ANGLE'
        mod.harden_normals = True
        mod = o.modifiers.new("Planar facets", 'WEIGHTED_NORMAL')
        mod.keep_sharp = True
    return o


def box(parent, pos, size, mat, bevel=0., rot=None, name="Block"):
    x, y, z = (a * .5 for a in size)
    verts = [(u*x,v*y,w*z) for w in (-1,1) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    faces = [(3,2,1,0),(4,5,6,7)] + [(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    o = mesh(name, verts, faces, mat, parent)
    o.location = pos
    if rot is not None:
        if isinstance(rot, Quaternion):
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = rot
        else:
            o.rotation_euler = rot
    return soften(o, bevel)


def beam(parent, a, b, width, mat, thickness=None, bevel=.006, name="Lath"):
    a,b = V(a),V(b)
    v = b-a
    return box(parent,(a+b)*.5,(width,thickness or width,v.length),mat,bevel,v.to_track_quat('Z','Y'),name)


def lathe(parent, profile, mat, count=48, pivot=O, closed=False, name="Turning", smooth=True, rot=None):
    verts = [(r*cos(tau*j/count),r*sin(tau*j/count),h) for r,h in profile for j in range(count)]
    faces = []
    n = len(profile)
    for i in range(n if closed else n-1):
        for j in range(count):
            a = i*count
            b = ((i+1)%n)*count
            k = (j+1)%count
            faces.append((a+j,a+k,b+k,b+j))
    if not closed:
        faces.append(tuple(reversed(range(count))))
        faces.append(tuple(range((n-1)*count,n*count)))
    o = mesh(name,verts,faces,mat,parent,smooth)
    if smooth and not closed:
        o.data.polygons[-1].use_smooth=False
        o.data.polygons[-2].use_smooth=False
    o.location = pivot
    if rot is not None:
        if isinstance(rot,Quaternion):
            o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = rot
        else:
            o.rotation_euler = rot
    return o


def rod(parent, a, b, radius, mat, top=None, n=20, bevel=0., name="Pin"):
    a,b=V(a),V(b)
    v=b-a
    if v.length <= 1e-6:
        return None
    o=lathe(parent,[(radius,0.),(top if top is not None else radius,v.length)],mat,n,a,name=name,rot=Z.rotation_difference(v.normalized()))
    return soften(o,bevel)


def ball(parent, pos, radius, mat, rot=None, n=20, name="Bead"):
    dims=(radius,)*3 if isinstance(radius,(float,int)) else radius
    slices=max(n//2,6)
    profile=[(cos(a),sin(a)) for a in ((i/slices-.5)*pi for i in range(slices+1))]
    o=lathe(parent,profile,mat,n,pos,name=name,rot=rot)
    o.scale=dims
    return o


def ring(parent, pos, radius, section, mat, rot=None, n=48, name="Band", steps=12):
    p=[(radius+section*cos(tau*i/steps),section*sin(tau*i/steps)) for i in range(steps)]
    return lathe(parent,p,mat,n,pos,True,name,True,rot)


def wire(parent, points, radius, mat, loop=False, smooth=False, n=2, name="Cord"):
    data=bpy.data.curves.new(name, "CURVE")
    data.dimensions='3D'
    data.resolution_u=8
    data.bevel_depth=radius
    data.bevel_resolution=n
    data.use_fill_caps=True
    data.materials.append(mat)
    spline=data.splines.new("BEZIER" if smooth else "POLY")
    spline.use_cyclic_u=loop
    if smooth:
        spline.bezier_points.add(len(points)-1)
        for b,p in zip(spline.bezier_points,points):
            b.co=p
            b.handle_left_type='AUTO'
            b.handle_right_type='AUTO'
    else:
        spline.points.add(len(points)-1)
        for b,p in zip(spline.points,points):
            b.co=(*p,1.)
    return obj(name,data,parent)


def circle(parent, pos, rx, ry, section, mat, rot=None, n=72):
    group=obj("Elliptical band",parent=parent,pos=pos,rot=rot)
    return wire(group,[(rx*cos(tau*i/n),ry*sin(tau*i/n),0) for i in range(n)],section,mat,True)


def spline(rows, t):
    u = max(0., min(len(rows)-1.00000001, t))
    i = int(u)
    f = u-i
    a,b,c,d = (rows[max(0,min(len(rows)-1,j))] for j in [i-1,i,i+1,i+2])
    return tuple(b0+.5*f*((c0-a0)+f*((2*a0-5*b0+4*c0-d0)+f*(3*b0-a0-3*c0+d0))) for a0,b0,c0,d0 in zip(a,b,c,d))


def cloth(parent, name, fn, cols, rows, mat, start=0., end=1., reverse=False):
    verts=[]
    uv=[]
    faces=[]
    for i in range(rows+1):
        t = start+(end-start)*(i/rows)
        for j in range(cols+1):
            u=j/cols
            verts.append(fn(u,t))
            uv.append((u,t))
            if i==0 or j==0:continue
            q=i*(cols+1)+j
            face=(q-cols-2,q-cols-1,q,q-1)
            faces.append(face[::-1] if reverse else face)
    return mesh(name,verts,faces,mat,parent,True,uv)


def instanced(parent, source, name, pos=O, rot=None, scale=1.):
    o=obj(name,parent=parent,pos=pos,rot=rot)
    o.instance_type='COLLECTION'
    o.instance_collection=source
    o.scale=(scale,scale,scale)
    return o


def render(scene, filename, size, samples, azimuth=12., elevation=20., coverage=.934, spin=0., exposure=0., rim=0.):
    camera=bpy.data.cameras.new("Plate camera")
    camera.type='ORTHO'
    cam=obj("Plate camera",camera)
    scene.camera=cam
    ray=V((sin(radians(azimuth))*cos(radians(elevation)),-cos(radians(azimuth))*cos(radians(elevation)),sin(radians(elevation))))
    turn=(-ray).to_track_quat('-Z','Y') @ Quaternion(Z,radians(spin))
    cam.rotation_euler=turn.to_euler()
    bpy.context.view_layer.update()
    g=bpy.context.evaluated_depsgraph_get()
    inv=turn.inverted().to_matrix().to_4x4()
    low=V((1e6,1e6,1e6))
    high=-low
    # Tight projected bounds of the actual silhouettes, including instanced coins.
    for inst in g.object_instances:
        o=inst.object
        if o.type not in ('MESH','CURVE'):continue
        matrix=inv@inst.matrix_world
        data=o.data if o.type=='MESH' else o.to_mesh()
        for vert in data.vertices:
            p=matrix@vert.co
            for i in range(3):
                if p[i]<low[i]:low[i]=p[i]
                if p[i]>high[i]:high[i]=p[i]
        if o.type=='CURVE':o.to_mesh_clear()
    center=turn@((low+high)*.5)
    span=max((high-low).x,(high-low).y)
    camera.ortho_scale=span/coverage
    cam.location=center+ray*span*4.
    print("plate",filename,"size",size,"objects",len(scene.objects),"span",round(span,3),flush=True)
    def source(name, offset, power, width, color, ratio=1.):
        data=bpy.data.lights.new(name,'AREA')
        data.shape='RECTANGLE'
        data.size=width*span
        data.size_y=width*span*ratio
        data.energy=power*span**2
        data.color=color
        item=obj(name,data)
        item.location=center+V(offset)*span
        item.rotation_euler=(center-item.location).to_track_quat('-Z','Y').to_euler()
    source("Northern window",(-.78,-1.1,1.13),43.,.85,(1.,.82,.59),1.33)
    source("Cool bounce",(1.20,-.35,.75),22.,.87,(.62,.79,1.),1.50)
    source("Skylight",(0.,.74,1.24),56.,.87,(1.,.88,.71),.50)
    source("Edge strip",(-1.05,.24,.15),20.,.13,(1.,.63,.33),6.)
    source("Front strip",(.51,-1.02,.15),7.0,.18,(1.,.85,.64),3.7)
    if rim:
        source("Cool contour",(1.12,.95,.26),rim*72.,.18,(.58,.84,1.),4.2)
        source("Low softbox",(-.47,-1.1,-.28),rim*5.,.4,(.76,.83,1.),1.7)
    world=bpy.data.worlds.new("Museum studio")
    scene.world=world
    world.use_nodes=True
    bg=world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value=(.27,.31,.35,1.)
    bg.inputs["Strength"].default_value=.40
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=exposure
    s=scene.render
    s.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=samples
    scene.cycles.use_denoising=True
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    scene.cycles.adaptive_threshold=.02
    scene.cycles.max_bounces=7
    scene.cycles.diffuse_bounces=3
    scene.cycles.glossy_bounces=4
    scene.cycles.sample_clamp_indirect=5.
    scene.cycles.seed=1901
    s.resolution_x=size
    s.resolution_y=size
    s.resolution_percentage=100
    s.image_settings.file_format='PNG'
    s.image_settings.color_mode='RGBA'
    s.image_settings.color_depth='8'
    s.film_transparent=True
    s.filepath=str(filename)
    bpy.ops.render.render(write_still=True)
