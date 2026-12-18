extends SceneTree
## Bake ground wear maps from the built district meshes.
## godot --headless --path . --script res://tools/wear.gd [-- A B ...]
## Pass --wear-only after -- to leave existing yards and cart routes in place.
## Writes art/surfaces/wear_<ID>.png over the site mesh footprint:
## R  road verge. Paved, gravel and quay tops, softened to about 0.7 m.
## G  lot skirt. Anything solid standing 0.9 m over the terrain, seen from
##    above (roofs, tanks, decks), softened to about 1.4 m.
## B  trodden ground. Both of the above, softened to about 2.8 m.
## A  scree. Plan footprint of boulders and shale, softened to about 1.4 m.
## Unbuilt plans (work_, done_) and ice are left out, so empty sites stay clean.
## Also writes art/models/yards_<ID>.json: a back yard behind each row house
## whose plot is free of roads, buildings, other yards, slope and water. Houses
## in a build group are tested against that group's built state and their
## yards join the same group. The same file lists pavement walks along the
## fronts of terraces, merged across neighbouring houses and cut where a
## building stands in the way. Cart roads recorded by the generators are cut
## where anything stands on them in any build state, or where they dip into
## water, and the clear stretches are written there as well.
const District=preload("res://scenes/regions/district.gd")
const SIZE=1024
const REGIONS="ABCDFGHIJKLM"
const ROAD=[8,19,15,17]          # TARMAC, GRAVEL, MORTAR, STONE
const GROUND=[3,12,27,20]        # GRASS, FIELD, SOIL, ROCK
const STANDING=.9
const SKIP=["pine","elm","fir","bush","valley_glass"]
const BOULDERS=["crag","fr_shale"]
const YARD_DEPTH={"d":2.6,"s":1.3}
const YARD_KINDS={"d":4,"s":3}

var road: Image
var roof: Image
var height: Image
var scree: Image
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

## Boulder plan view. Upward rock faces of one instance, whatever their height.
func footprint(mesh: Mesh,pose: Transform3D):
	var tris: PackedVector3Array=split(mesh)[2]
	for t in range(0,tris.size(),3):
		fill(scree,pixel(pose*tris[t]),pixel(pose*tris[t+1]),pixel(pose*tris[t+2]))

func soften(img: Image,steps: int)->Image:
	var out=img.duplicate()
	out.resize(SIZE>>steps,SIZE>>steps,Image.INTERPOLATE_BILINEAR)
	out.resize(SIZE,SIZE,Image.INTERPOLATE_CUBIC)
	return out

func temporary(tag: String) -> bool:
	# Unchartered hill roads and founding cottages otherwise leave a dark
	# permanent impression on the vacant meadow, even before the first house.
	return tag.begins_with("work_") or tag.begins_with("done_") or tag.begins_with("floes") or tag.begins_with("bay_pioneers") or tag == "bay_upper_lane"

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
	scree=Image.create(SIZE,SIZE,false,Image.FORMAT_L8)
	height.fill(Color(-50,0,0))
	survey(zone.meshes["site"])
	var hidden=[]
	for tag in zone.groups:
		if temporary(tag):hidden.append(zone.groups[tag])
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
		if temporary(tag):continue
		for key in zone.layout.instances[tag]:
			if SKIP.any(func(s):return key.begins_with(s)) or key.begins_with("yard_") or not key in zone.meshes:continue
			if BOULDERS.any(func(s):return key.begins_with(s)):
				for a in zone.layout.instances[tag][key]:
					footprint(zone.meshes[key],Transform3D(Basis(Vector3.UP,a[3]).scaled(Vector3.ONE*a[4]),Vector3(a[0],a[1],a[2])))
				continue
			var parts=split(zone.meshes[key])
			if parts[0].is_empty() and parts[1].is_empty():continue
			for a in zone.layout.instances[tag][key]:
				stamp(zone.meshes[key],Transform3D(Basis(Vector3.UP,a[3]).scaled(Vector3.ONE*a[4]),Vector3(a[0],a[1],a[2])))
	if "--wear-only" not in OS.get_cmdline_user_args():
		var found=plan_yards(zone)
		var roads=cart_roads(zone)
		var yard_path="res://art/models/yards_%s.json"%id
		if found[0] or found[1] or roads:
			var file=FileAccess.open(yard_path,FileAccess.WRITE)
			file.store_string(JSON.stringify({"instances":found[0],"walks":found[1],"roads":roads},"",false))
			file.close()
		elif FileAccess.file_exists(yard_path):DirAccess.remove_absolute(ProjectSettings.globalize_path(yard_path))
	var verge=soften(road,2)
	var skirt=soften(roof,3)
	var both=road.duplicate()
	for y in SIZE:
		for x in SIZE:
			if roof.get_pixel(x,y).r>.5:both.set_pixel(x,y,Color.WHITE)
	both=soften(both,4)
	var fall=soften(scree,3)
	var out=Image.create(SIZE,SIZE,false,Image.FORMAT_RGBA8)
	for y in SIZE:
		for x in SIZE:
			out.set_pixel(x,y,Color(verge.get_pixel(x,y).r,skirt.get_pixel(x,y).r,both.get_pixel(x,y).r,fall.get_pixel(x,y).r))
	var path="res://art/surfaces/wear_%s.png"%id
	out.save_png(path)
	print("WEAR ",id," origin=",origin," extent=",extent," meshes=",cache.size())
	zone.free()
	cache.clear()

func pose_of(a: Array)->Transform3D:
	return Transform3D(Basis(Vector3.UP,a[3]).scaled(Vector3.ONE*a[4]),Vector3(a[0],a[1],a[2]))

func blocked(img: Image,p: Vector3)->bool:
	var q=pixel(p)
	if q.x<0 or q.y<0 or q.x>=SIZE or q.y>=SIZE:return true
	return img.get_pixel(int(q.x),int(q.y)).r>.5

## Depth of free plot behind a house, testing 5 x n points from the back wall.
func fits(pose: Transform3D,back: float,width: float,depth: float,base: float,water: float,masks: Array)->bool:
	var z=back-.35
	while z>=back-depth:
		for j in 5:
			var x=(j/4.-.5)*width*.9
			var p=pose*Vector3(x,0,z)
			for img in masks:
				if blocked(img,p):return false
			var q=pixel(p)
			var ground=height.get_pixel(int(q.x),int(q.y)).r
			if absf(ground-base)>.45 or ground<water+.05:return false
		z-=.25
	return true

func claim(img: Image,pose: Transform3D,back: float,width: float,depth: float):
	var a=pose*Vector3(-width*.5,0,back);var b=pose*Vector3(width*.5,0,back)
	var c=pose*Vector3(width*.5,0,back-depth);var d=pose*Vector3(-width*.5,0,back-depth)
	fill(img,pixel(a),pixel(b),pixel(c));fill(img,pixel(a),pixel(c),pixel(d))

func plan_yards(zone)->Array:
	var plan={}
	var claimed=Image.create(SIZE,SIZE,false,Image.FORMAT_L8)
	var water: float=zone.layout.water
	var tags=zone.layout.instances.keys()
	tags.sort()
	var placed=0
	var walks={}
	for tag in tags:
		if tag.begins_with("work_"):continue
		var group=zone.layout.instances[tag]
		var houses=[]
		for key in group:
			if is_house(key) and key in zone.meshes:houses.append(key)
		if not houses:continue
		var built_road=road
		var built_roof=roof
		if tag.begins_with("done_"):
			# The block as it will stand once built, on top of the base state.
			var keep_road=road;var keep_roof=roof
			road=keep_road.duplicate();roof=keep_roof.duplicate()
			for key in group:
				# Yards from an earlier bake are merged in by district.gd. They
				# must not block this one, so that the bake is repeatable.
				if key in zone.meshes and not key.begins_with("yard_") and not SKIP.any(func(s):return key.begins_with(s)):
					for a in group[key]:stamp(zone.meshes[key],pose_of(a))
			built_road=road;built_roof=roof
			road=keep_road;roof=keep_roof
		houses.sort()
		for key in houses:
			var box: AABB=zone.meshes[key].get_aabb()
			for a in group[key]:
				var pose=pose_of(a)
				# Own roof overhang lies within the first 0.35 m behind the wall.
				var back=box.position.z
				var width=box.size.x*.96
				var masks=[built_road,built_roof,claimed]
				var kind=""
				for k in ["d","s"]:
					if fits(pose,back,width,YARD_DEPTH[k],a[1],water,masks):
						kind=k
						break
				if not kind:continue
				claim(claimed,pose,back,width,YARD_DEPTH[kind]+.1)
				var n=int(absf(a[0]*7.13+a[2]*3.71))%YARD_KINDS[kind]
				var origin=pose*Vector3(0,0,back)
				var item=[snappedf(origin.x,.0001),snappedf(a[1],.0001),snappedf(origin.z,.0001),snappedf(fposmod(a[3]+PI,TAU),.0001),a[4]]
				var mirror="m" if key.begins_with("bay_house") else ""
				plan.get_or_add(tag,{}).get_or_add("yard_%s%s%d"%[kind,mirror,n],[]).append(item)
				placed+=1
		var routes=pavements(zone,group,houses,built_roof,water)
		if routes:walks[tag]=routes
	var lanes=0
	for tag in walks:lanes+=walks[tag].size()
	print("YARDS ",placed," pavements ",lanes)
	return [plan,walks]

## Everything that may ever stand on the site: the base state with every
## project of every group built over it.
func future_roof(zone)->Image:
	var keep_road=road;var keep_roof=roof
	road=keep_road.duplicate();roof=keep_roof.duplicate()
	for tag in zone.groups:
		if not (tag.begins_with("work_") or tag.begins_with("done_")):continue
		var stack=[zone.groups[tag]]
		while stack:
			var node=stack.pop_back()
			stack.append_array(node.get_children())
			if node is MeshInstance3D and node.mesh and node.layers==1:stamp(node.mesh,node.global_transform)
		for key in zone.layout.instances.get(tag,{}):
			if key in zone.meshes and not key.begins_with("yard_") and not SKIP.any(func(s):return key.begins_with(s)):
				for a in zone.layout.instances[tag][key]:stamp(zone.meshes[key],pose_of(a))
	var out=roof
	road=keep_road;roof=keep_roof
	return out

## Cart roads cut to the stretches a cart can drive: nothing standing on the
## centre line or on either lane with the cart's width, and above water. Gaps
## under 0.75 m (lamp heads, sign arms) do not count.
func cart_roads(zone)->Dictionary:
	var source=zone.layout.props.get("roads",{})
	if not source:return {}
	var mask=future_roof(zone)
	var water: float=zone.layout.water
	var out={}
	var kept=0
	for tag in source:
		for r in source[tag]:
			var width=float(r[0])
			var reach=clampf(width*.24,.2,.4)+.3
			var pts=[]
			for i in range(2,r.size(),3):pts.append(Vector3(r[i],r[i+1],r[i+2]))
			var samples=[]
			for i in pts.size()-1:
				var a: Vector3=pts[i];var b: Vector3=pts[i+1]
				var n=maxi(1,ceili(a.distance_to(b)/.25))
				var side=Vector3(a.z-b.z,0,b.x-a.x).normalized()
				for k in n+int(i==pts.size()-2):
					var p=a.lerp(b,float(k)/n)
					var q=pixel(p).clamp(Vector2.ZERO,Vector2(SIZE-1,SIZE-1))
					var wet=height.get_pixel(int(q.x),int(q.y)).r<water+.03
					samples.append([p,not wet and not (blocked(mask,p) or blocked(mask,p+side*reach) or blocked(mask,p-side*reach))])
			var i=0
			while i<samples.size():
				if samples[i][1]:
					i+=1;continue
				var j=i
				while j<samples.size() and not samples[j][1]:j+=1
				if j-i<3 and i>0 and j<samples.size():
					for k in range(i,j):samples[k][1]=true
				i=j
			var run=[]
			for k in samples.size()+1:
				if k<samples.size() and samples[k][1]:
					run.append(samples[k][0]);continue
				var length=0.
				for m in range(1,run.size()):length+=run[m].distance_to(run[m-1])
				if length>=6.:
					var line=[r[0],r[1]]
					for m in run.size():
						if m%2==0 or m==run.size()-1:line.append_array([snappedf(run[m].x,.001),snappedf(run[m].y,.001),snappedf(run[m].z,.001)])
					out.get_or_add(tag,[]).append(line)
					kept+=1
				run=[]
	print("ROADS ",kept," clear stretches")
	return out

func is_house(key: String)->bool:
	if key.begins_with("row") and key.length()==5 and key.substr(3).is_valid_int():return true
	return key.begins_with("bay_house") and key.length()==10

## Pavement routes 0.65 m in front of each terrace, one per street line.
func pavements(zone,group: Dictionary,houses: Array,built_roof: Image,water: float)->Array:
	var lines={}
	for key in houses:
		var box: AABB=zone.meshes[key].get_aabb()
		for a in group[key]:
			var pose=pose_of(a)
			var u=pose.basis.x.normalized()
			var n=pose.basis.z.normalized()
			var p0=pose*Vector3(box.position.x,0,box.end.z+.65)
			var p1=pose*Vector3(box.end.x,0,box.end.z+.65)
			p0.y=a[1]+.02;p1.y=p0.y
			var bin="%d_%d"%[roundi(fposmod(a[3],TAU)*10.),roundi(p0.dot(n)*2.)]
			lines.get_or_add(bin,[]).append([p0.dot(u),p1.dot(u),p0,p1])
	var routes=[]
	for bin in lines:
		var spans=lines[bin]
		spans.sort_custom(func(x,y):return x[0]<y[0])
		var run=spans[0].duplicate()
		for i in range(1,spans.size()+1):
			if i<spans.size() and spans[i][0]-run[1]<1.6:
				run[1]=maxf(run[1],spans[i][1]);run[3]=spans[i][3]
				continue
			routes.append_array(clear_runs(run[2],run[3],built_roof,water))
			if i<spans.size():run=spans[i].duplicate()
	return routes

## Splits a pavement where a building or water interrupts it. Keeps runs of 4 m.
func clear_runs(a: Vector3,b: Vector3,built_roof: Image,water: float)->Array:
	var out=[]
	var steps=maxi(2,int(a.distance_to(b)/.5))
	var start=-1
	for i in steps+1:
		var p=a.lerp(b,float(i)/steps)
		var q=pixel(p).clamp(Vector2.ZERO,Vector2(SIZE-1,SIZE-1))
		var free=not blocked(built_roof,p) and height.get_pixel(int(q.x),int(q.y)).r>water+.05
		if free and start<0:start=i
		if (not free or i==steps) and start>=0:
			var end=i if free else i-1
			var p0=a.lerp(b,float(start)/steps);var p1=a.lerp(b,float(end)/steps)
			if p0.distance_to(p1)>=4.:
				out.append([snappedf(p0.x,.001),snappedf(p0.y,.001),snappedf(p0.z,.001),snappedf(p1.x,.001),snappedf(p1.y,.001),snappedf(p1.z,.001)])
			start=-1
	return out
