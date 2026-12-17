extends SceneTree
## Bake ground wear maps from the built district meshes.
## godot --headless --path . --script res://tools/wear.gd [-- A B ...]
## Writes art/surfaces/wear_<ID>.png over the site mesh footprint:
## R  road verge. Paved, gravel and quay tops, softened to about 0.7 m.
## G  lot skirt. Anything solid standing 0.9 m over the terrain, seen from
##    above (roofs, tanks, decks), softened to about 1.4 m.
## B  trodden ground. Both of the above, softened to about 2.8 m.
## Unbuilt plans (work_, done_) and ice are left out, so empty sites stay clean.
const District=preload("res://scenes/regions/district.gd")
const SIZE=1024
const REGIONS="ABCDFGHIJKLM"
const ROAD=[8,19,15,17]          # TARMAC, GRAVEL, MORTAR, STONE
const GROUND=[3,12,27,20]        # GRASS, FIELD, SOIL, ROCK
const STANDING=.9
const SKIP=["pine","elm","fir","bush","valley_glass"]

var road: Image
var roof: Image
var height: Image
var origin: Vector2
var extent: Vector2
var cache={}

func _initialize():call_deferred("run")

func run():
	var ids=[]
	for arg in OS.get_cmdline_user_args():
		if arg.length()==1 and arg in REGIONS:ids.append(arg)
	if not ids:ids=Array(REGIONS.split(""))
	for id in ids:bake(id)
	quit(0)

## Triangles of one mesh split by role, in mesh space. Cached per mesh.
func split(mesh: Mesh)->Array:
	if mesh in cache:return cache[mesh]
	var found=[PackedVector3Array(),PackedVector3Array(),PackedVector3Array()]
	for s in mesh.get_surface_count():
		var a=mesh.surface_get_arrays(s)
		var v: PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var uv2=a[Mesh.ARRAY_TEX_UV2]
		var idx=a[Mesh.ARRAY_INDEX]
		if uv2==null or uv2.is_empty():continue
		var count=idx.size() if idx else v.size()
		for t in range(0,count,3):
			var i0=idx[t] if idx else t
			var i1=idx[t+1] if idx else t+1
			var i2=idx[t+2] if idx else t+2
			var k=int(round(uv2[i0].y*32.))
			var role=0 if k in ROAD else (2 if k in GROUND else 1)
			var n=(v[i1]-v[i0]).cross(v[i2]-v[i0])
			if n.length_squared()<1e-10:continue
			# Only faces that look up. Their plan view is the surface itself.
			if absf(n.normalized().y)<.45:continue
			found[role].append_array([v[i0],v[i1],v[i2]])
	cache[mesh]=found
	return found

func pixel(p: Vector3)->Vector2:
	return (Vector2(p.x,p.z)-origin)/extent*SIZE

func fill(img: Image,a: Vector2,b: Vector2,c: Vector2):
	var lo=a.min(b).min(c).floor().clamp(Vector2.ZERO,Vector2(SIZE-1,SIZE-1))
	var hi=a.max(b).max(c).ceil().clamp(Vector2.ZERO,Vector2(SIZE-1,SIZE-1))
	var area=(b-a).cross(c-a)
	if absf(area)<1e-6:return
	for y in range(int(lo.y),int(hi.y)+1):
		for x in range(int(lo.x),int(hi.x)+1):
			var p=Vector2(x+.5,y+.5)
			var w0=(b-p).cross(c-p)/area
			var w1=(c-p).cross(a-p)/area
			if w0>=-.02 and w1>=-.02 and 1.-w0-w1>=-.02:img.set_pixel(x,y,Color.WHITE)

## Terrain height under each pixel, from the up-facing ground of the site.
func survey(mesh: Mesh):
	var tris: PackedVector3Array=split(mesh)[2]
	for t in range(0,tris.size(),3):
		var a=pixel(tris[t]);var b=pixel(tris[t+1]);var c=pixel(tris[t+2])
		var lo=a.min(b).min(c).floor().clamp(Vector2.ZERO,Vector2(SIZE-1,SIZE-1))
		var hi=a.max(b).max(c).ceil().clamp(Vector2.ZERO,Vector2(SIZE-1,SIZE-1))
		var y=(tris[t].y+tris[t+1].y+tris[t+2].y)/3.
		for py in range(int(lo.y),int(hi.y)+1):
			for px in range(int(lo.x),int(hi.x)+1):height.set_pixel(px,py,Color(y,0,0))

func standing(p: Vector3)->bool:
	var q=pixel(p).clamp(Vector2.ZERO,Vector2(SIZE-1,SIZE-1))
	return p.y>height.get_pixel(int(q.x),int(q.y)).r+STANDING

func stamp(mesh: Mesh,pose: Transform3D):
	var parts=split(mesh)
	for role in 2:
		var tris: PackedVector3Array=parts[role]
		var img=road if role==0 else roof
		for t in range(0,tris.size(),3):
			var a=pose*tris[t];var b=pose*tris[t+1];var c=pose*tris[t+2]
			if role==1 and not standing((a+b+c)/3.):continue
			fill(img,pixel(a),pixel(b),pixel(c))

func soften(img: Image,steps: int)->Image:
	var out=img.duplicate()
	out.resize(SIZE>>steps,SIZE>>steps,Image.INTERPOLATE_BILINEAR)
	out.resize(SIZE,SIZE,Image.INTERPOLATE_CUBIC)
	return out

func bake(id: String):
	var zone=District.new()
	root.add_child(zone)
	zone.setup(id)
	var box: AABB=zone.meshes["site"].get_aabb()
	origin=Vector2(box.position.x,box.position.z)
	extent=Vector2(box.size.x,box.size.z)
	road=Image.create(SIZE,SIZE,false,Image.FORMAT_L8)
	roof=Image.create(SIZE,SIZE,false,Image.FORMAT_L8)
	height=Image.create(SIZE,SIZE,false,Image.FORMAT_RF)
	height.fill(Color(-50,0,0))
	survey(zone.meshes["site"])
	var hidden=[]
	for tag in zone.groups:
		if tag.begins_with("work_") or tag.begins_with("done_") or tag.begins_with("floes"):hidden.append(zone.groups[tag])
	var stack=[zone]
	while stack:
		var node=stack.pop_back()
		if node in hidden:continue
		stack.append_array(node.get_children())
		if node is MeshInstance3D and node.mesh and node.layers==1:
			stamp(node.mesh,node.global_transform)
	# Instanced pieces come from the layout table. The headless renderer does
	# not keep MultiMesh transforms, and the table is what the scene builds from.
	for tag in zone.layout.instances:
		if tag.begins_with("work_") or tag.begins_with("done_"):continue
		for key in zone.layout.instances[tag]:
			if SKIP.any(func(s):return key.begins_with(s)) or not key in zone.meshes:continue
			var parts=split(zone.meshes[key])
			if parts[0].is_empty() and parts[1].is_empty():continue
			for a in zone.layout.instances[tag][key]:
				stamp(zone.meshes[key],Transform3D(Basis(Vector3.UP,a[3]).scaled(Vector3.ONE*a[4]),Vector3(a[0],a[1],a[2])))
	var verge=soften(road,2)
	var skirt=soften(roof,3)
	var both=road.duplicate()
	for y in SIZE:
		for x in SIZE:
			if roof.get_pixel(x,y).r>.5:both.set_pixel(x,y,Color.WHITE)
	both=soften(both,4)
	var out=Image.create(SIZE,SIZE,false,Image.FORMAT_RGB8)
	for y in SIZE:
		for x in SIZE:
			out.set_pixel(x,y,Color(verge.get_pixel(x,y).r,skirt.get_pixel(x,y).r,both.get_pixel(x,y).r))
	var path="res://art/surfaces/wear_%s.png"%id
	out.save_png(path)
	print("WEAR ",id," origin=",origin," extent=",extent," meshes=",cache.size())
	zone.free()
	cache.clear()
