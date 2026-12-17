extends Node3D
## Visual schedules. No station, actor, tween, or callback here can issue freight.
var zone
var elapsed=0.
var mill_elapsed:=0.
var train_start=Vector3.ZERO
var folk=[]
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
	if zone.region=="C":
		_crowd([[12.85,.068,-13.15,12.85,.068,-2.91],[6.12,.43,2.558,21.43,.43,2.558]],zone.groups.done_town)

func _crowd(routes,parent):
	if not routes:return
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://art/shaders/passengers.gdshader")
	var rng=RandomNumberGenerator.new()
	rng.seed=94267
	var groups={}
	for i in routes.size():
		var r=routes[i]
		var start=Vector3(r[0],r[1],r[2])
		var end=Vector3(r[3],r[4],r[5])
		var count=ceili(start.distance_to(end)/4.2)
		for j in count:
			var type=rng.randi()%8
			if not groups.has(type):groups[type]=[]
			var duration=start.distance_to(end)/rng.randf_range(.427,.718)
			var offset=(j+rng.randf_range(.13,.87))/count
			if (j+i)%2==0:offset=2.-offset
			var side=Vector3.UP.cross((end-start).normalized())*rng.randf_range(-.16,.16)
			groups[type].append([start+side,end+side,duration,offset,rng.randf_range(.91,1.05)])
	for key in groups:
		var batch=MultiMeshInstance3D.new()
		var data=MultiMesh.new()
		data.transform_format=MultiMesh.TRANSFORM_3D
		data.use_custom_data=true
		data.mesh=zone.meshes["folk%d"%key]
		data.instance_count=groups[key].size()
		batch.multimesh=data
		batch.material_override=mat
		batch.extra_cull_margin=2
		parent.add_child(batch)
		for i in groups[key].size():
			folk.append([data,i]+groups[key][i]+[parent])
	_people()

func _people():
	for person in folk:
		if not person.back().is_visible_in_tree():continue
		var data=person[0]
		var j=person[1]
		var start=person[2]
		var end=person[3]
		var time=fposmod(elapsed/person[4]+person[5],2.)
		var at=1.-absf(time-1.)
		var pause=smoothstep(0.,.062,minf(at,1.-at))
		var facing=atan2(start.z-end.z,end.x-start.x)+PI*smoothstep(.969,1.031,time)+PI*smoothstep(1.97,2.,time)
		var sz=person[6]
		var pose=Transform3D(Basis(Vector3.UP,facing).scaled(Vector3.ONE*sz),start.lerp(end,at))
		data.set_instance_transform(j,pose)
		var step=time*start.distance_to(end)*TAU/(.672*sz)
		data.set_instance_custom_data(j,Color(fposmod(step,TAU),pause,0,0))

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
	if clock>1./33.:
		_people()
		clock=0.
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
