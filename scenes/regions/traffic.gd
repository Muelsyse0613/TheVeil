extends Node3D
## Visual schedules. No station, actor, tween, or callback here can issue freight.
var zone
var elapsed=0.
var mill_elapsed:=0.
var train_start=Vector3.ZERO
var folk=[]
var crowds=[]
var wagons: ShaderMaterial
var fleets=[]
var cart_shown=-1.
var gear=[]
var last_progress=-1.
var clock=0.
var public={}
var last_view_day=-1.
var departed=false
const Routes={
	"A":[[-20.4,.283,1.88,-13.7,.283,1.88],[-7.08,.052,-15.1,-7.08,.052,2.15],
		[6.88,.052,-13.8,6.88,.052,2.32],[-18.33,.285,2.54,-9.14,.285,2.54],
		[7.51,.052,6.22,7.51,.052,15.8],[-21.6,.052,6.82,-8.39,.052,6.82],
		[-20.83,.052,-6,-9.32,.052,-6],[23.8,.052,7.23,9.73,.052,7.23],
		[4.43,.179,-11.02,4.43,.179,-9.61],[-4.62,.178,8.39,-4.62,.178,13.74],
		[17.73,.048,-5.67,9.62,.048,-5.67],[22.1,.041,-5.31,22.1,.041,1.69]],
	"C":[[3.4,.064,-1.78,23.5,.064,-1.78],[-20.3,5.18,-5.91,-11.8,5.18,-5.91]],
	"B":[[-4.16,.30,4.145,20.7,.30,4.145],[-25.0,.06,-3.848,24.5,.06,-3.848]],
	"E":[[-14.61,.22,3.15,-4.1,.22,3.15]]
}

# Cart roads where the generator records none: the main streets.
const Lanes={
	"B":[[1.3,1,-25.0,.06,-3.848,24.5,.06,-3.848]],
	"C":[[1.3,1,3.4,.064,-1.78,23.5,.064,-1.78]]
}
const STEP=.5
# Vehicle kinds on wide roads: 0-2 handcarts (sacks, barrels, crates),
# 3 coal tip cart, 4 goods dray, 5 timber wagon. Narrow roads take handcarts.
# Length of each kind behind its origin (the carter or the horse's shoulder).
const Body=[1.35,1.35,1.35,1.6,2.25,2.85]
const Fleet={"A":[3,4,4,0,1,2],"B":[4,4,0,1],"C":[3,3,4,2],"K":[3,3,4,2],"E":[3,4,0],"F":[4,5,0,1]}

func setup(district):
	zone=district
	if zone.train: train_start=zone.train.position
	var grouped=zone.layout.props.get("group_rotors",{}).duplicate()
	grouped[""]=zone.layout.props.get("rotors",[])
	for key in grouped:
		for r in grouped[key]:
			var rotor=zone._item(r[0],zone.groups[key] if key else self,Vector3(r[1],r[2],r[3]),r[4])
			rotor.scale=Vector3.ONE*r[5]
			gear.append([rotor,r[6]])
	var walks=zone.layout.props.get("group_walks",{})
	for key in walks:
		if zone.groups.has(key):_crowd(walks[key],zone.groups[key])
	if zone.region=="C" and zone.meshes.has("pit_sheave"):
		for z in [-9.47,-8.13]:
			gear.append([zone._item("pit_sheave",self,Vector3(-8.9,15.55,z)),.42])
	_crowd(zone.layout.props.get("walks",Routes.get(zone.region,[])),self)
	# Pavements in front of terraces, from tools/wear.gd.
	var lanes=zone.layout.props.get("pavements",{})
	for key in lanes:
		if key=="":_crowd(lanes[key],self)
		elif zone.groups.has(key):_crowd(lanes[key],zone.groups[key])
	if zone.region=="C":
		_crowd([[12.85,.068,-13.15,12.85,.068,-2.91],[6.12,.43,2.558,21.43,.43,2.558]],zone.groups.done_town)
	_carts()

## Carts on the recorded roads. Each road becomes a row of a float texture,
## resampled at equal spacing; carts.gdshader drives every vehicle along it.
func _carts():
	var roads=zone.layout.props.get("cart_roads",zone.layout.props.get("roads",{}))
	if not roads and Lanes.has(zone.region):roads={"":Lanes[zone.region]}
	var lines=[]
	for tag in roads:
		if tag!="" and not zone.groups.has(tag):continue
		for r in roads[tag]:
			if r[0]<.8:continue
			var pts=PackedVector3Array()
			for i in range(2,r.size(),3):pts.append(Vector3(r[i],r[i+1],r[i+2]))
			var length=0.
			for i in range(1,pts.size()):length+=pts[i].distance_to(pts[i-1])
			if length<7.:continue
			lines.append({"tag":tag,"width":float(r[0]),"pts":pts,"length":length})
	if not lines:return
	var cols=2
	for l in lines:cols=maxi(cols,ceili(l.length/STEP)+1)
	cols=mini(cols,2048)
	var image=Image.create(cols,lines.size(),false,Image.FORMAT_RGBAF)
	for row in lines.size():
		var l=lines[row]
		var n=mini(ceili(l.length/STEP),cols-1)
		l.n=n
		var pts: PackedVector3Array=l.pts
		var seg=0
		var start=0.
		for k in cols:
			var s=minf(k,n)*l.length/n
			while seg<pts.size()-2 and start+pts[seg].distance_to(pts[seg+1])<s:
				start+=pts[seg].distance_to(pts[seg+1])
				seg+=1
			var d=pts[seg].distance_to(pts[seg+1])
			var p=pts[seg].lerp(pts[seg+1],clampf((s-start)/maxf(d,1e-6),0.,1.))
			image.set_pixel(k,row,Color(p.x,p.y,p.z,0.))
	wagons=ShaderMaterial.new()
	wagons.shader=preload("res://art/shaders/carts.gdshader")
	wagons.set_shader_parameter("road",ImageTexture.create_from_image(image))
	var rng=RandomNumberGenerator.new()
	rng.seed=51713
	var fleet=Fleet.get(zone.region,[5,5,4,0])
	var batches={}
	var bounds={}
	for row in lines.size():
		var l=lines[row]
		var count=maxi(1,roundi(l.length/6.))
		var lane=clampf(l.width*.24,.2,.4)
		var box=AABB(l.pts[0],Vector3.ZERO)
		for p in l.pts:box=box.expand(p)
		box=box.grow(3.)
		for j in count:
			var kind=fleet[rng.randi()%fleet.size()] if l.width>=1.3 else rng.randi()%3
			var speed=rng.randf_range(.5,.62) if kind>=3 else rng.randf_range(.4,.52)
			var key=l.tag+"|"+str(kind)
			batches.get_or_add(key,[]).append([row,l.length,speed,(j+rng.randf_range(.1,.9))/count,lane,l.n,rng.randf(),rng.randf_range(.95,1.04)])
			bounds[key]=bounds[key].merge(box) if bounds.has(key) else box
	for key in batches:
		var tag=key.get_slice("|",0)
		var kind=int(key.get_slice("|",1))
		var name=("cart%d"%kind) if kind<3 else ("wagon%d"%(kind-3))
		if not zone.meshes.has(name):continue
		# Lowest rank first, so that only the carts out on the road are drawn.
		batches[key].sort_custom(func(a,b):return a[6]<b[6])
		var ranks=PackedFloat32Array()
		for c in batches[key]:ranks.append(c[6])
		var data=MultiMesh.new()
		data.transform_format=MultiMesh.TRANSFORM_3D
		data.use_custom_data=true
		data.mesh=zone.meshes[name]
		data.instance_count=batches[key].size()
		data.custom_aabb=bounds[key]
		for i in batches[key].size():
			var c=batches[key][i]
			var basis=Basis(Vector3(c[7],0,Body[kind]),Vector3(c[4],c[7],0),Vector3(c[6],0,c[7]))
			data.set_instance_transform(i,Transform3D(basis,Vector3(c[5],0,0)))
			data.set_instance_custom_data(i,Color(c[0],c[1],c[2],c[3]))
		fleets.append([data,ranks])
		var batch=MultiMeshInstance3D.new()
		batch.multimesh=data
		batch.material_override=wagons
		batch.name="carts_"+name
		(zone.groups[tag] if tag else self).add_child(batch)

## Walkers per route. The pool is dense (one per 1.7 m); a presence rank per
## walker against the crowd level decides who is out. All motion happens in
## passengers.gdshader, so a busier street costs no CPU time per frame.
func _crowd(routes,parent):
	if not routes:return
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://art/shaders/passengers.gdshader")
	crowds.append(mat)
	var rng=RandomNumberGenerator.new()
	rng.seed=94267+crowds.size()*7919
	var groups={}
	var bounds={}
	for i in routes.size():
		var r=routes[i]
		var start=Vector3(r[0],r[1],r[2])
		var end=Vector3(r[3],r[4],r[5])
		var count=ceili(start.distance_to(end)/1.7)
		for j in count:
			var type=rng.randi()%8
			if not groups.has(type):groups[type]=[]
			var duration=start.distance_to(end)/rng.randf_range(.427,.718)
			var offset=(j+rng.randf_range(.13,.87))/count
			if (j+i)%2==0:offset=2.-offset
			var side=Vector3.UP.cross((end-start).normalized())*rng.randf_range(-.18,.18)
			groups[type].append([start+side,end+side,duration,offset,rng.randf_range(.91,1.05),rng.randf()])
			var box=AABB(start+side,Vector3.ZERO).expand(end+side)
			bounds[type]=bounds[type].merge(box) if bounds.has(type) else box
	for key in groups:
		var batch=MultiMeshInstance3D.new()
		var data=MultiMesh.new()
		data.transform_format=MultiMesh.TRANSFORM_3D
		data.use_custom_data=true
		data.mesh=zone.meshes["folk%d"%key]
		data.instance_count=groups[key].size()
		# Instances carry route data, not poses, so give culling the routes' extent.
		data.custom_aabb=bounds[key].grow(1.2)
		batch.multimesh=data
		batch.material_override=mat
		parent.add_child(batch)
		for i in groups[key].size():
			var w=groups[key][i]
			var run: Vector3=w[1]-w[0]
			var basis=Basis(Vector3(w[4],0,0),Vector3(run.y,w[4],0),Vector3(w[5],0,w[4]))
			data.set_instance_transform(i,Transform3D(basis,w[0]))
			data.set_instance_custom_data(i,Color(run.x,run.z,w[2],w[3]))
			folk.append([data,i])

## Carts on the road follow last month's freight through the district.
func cart_level()->float:
	var freight: float=public.get("freight",0)
	var night=zone.atmosphere.night if zone.atmosphere else 0.
	var cold=zone.atmosphere.snow if zone.atmosphere else 0.
	return clampf(.3+freight/20.,.3,1.)*(1.-.8*night)*(1.-.35*cold)

## Who is out: more people in a bigger town, few after dark, fewer in winter.
func crowd_level()->float:
	var people: float=public.get("people",0)
	var base=clampf(.32+people/32000.,.32,1.) if people>0 else .45
	var night=zone.atmosphere.night if zone.atmosphere else 0.
	var cold=zone.atmosphere.snow if zone.atmosphere else 0.
	return base*(1.-.78*night)*(1.-.3*cold)

func animate(delta: float, phase: float, speed: float):
	elapsed+=delta
	clock+=delta
	# Keep the ironworks flywheel at its stopped angle through a fuel shortage.
	# The mine's sheaves and the irrigation pump have their own drives.
	if not public.get("idle",false):mill_elapsed+=delta
	for g in gear:
		var drive_time=mill_elapsed if g[0].get_parent()==zone.groups.get("done_mill") else elapsed
		if zone.region=="C":g[0].rotation.z=sin(.27*drive_time)*1.54
		else:g[0].rotation.z=fposmod(drive_time*g[1],TAU)
	var level=crowd_level()
	for mat in crowds:
		mat.set_shader_parameter("seconds",elapsed)
		mat.set_shader_parameter("crowd",level)
	if wagons:
		var out=cart_level()
		wagons.set_shader_parameter("seconds",elapsed)
		wagons.set_shader_parameter("traffic",out)
		if absf(out-cart_shown)>.004:
			cart_shown=out
			for f in fleets:f[0].visible_instance_count=f[1].bsearch(out,false)
		wagons.set_shader_parameter("lamps",zone.atmosphere.night if zone.atmosphere else 0.)
		wagons.set_shader_parameter("snow",zone.atmosphere.snow if zone.atmosphere else 0.)
	if not zone.train:return
	var id=zone.region
	var allowed=public.get("planned",false)
	zone.train.visible=allowed
	if not allowed:return
	var t=clampf((phase-.023)/.77,0.,1.)
	var distance=0.
	if id=="A":
		# Stop on the platform, then depart beyond the western approach.
		distance=24.6*smoothstep(0.,.38,t)+55.*smoothstep(.52,1.,t)
	else:
		distance=(train_start.x+79.)*smoothstep(.01,1.,t)
	zone.train.position=train_start-Vector3(distance,0,0)
	if id=="D" and zone.atmosphere.engine_cloud:zone.atmosphere.engine_cloud.visible=zone.train.position.x<14.2
	zone.paint.set_shader_parameter("rail_distance",distance)
	if zone.points.has("train"):zone.points.train=zone.train.position+Vector3(0,2.45,0)
	last_progress=phase
