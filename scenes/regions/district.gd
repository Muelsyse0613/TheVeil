extends Node3D
## A single visible district. Instancing and atmosphere consume only view data.
const PAINT = preload("res://art/shaders/paint.gdshader")
const WATER = preload("res://art/shaders/river.gdshader")
const Landmarks=preload("res://scenes/regions/landmarks.gd")
const WORKS = preload("res://art/models/works.glb")
var vegetation := ShaderMaterial.new()
var paint := ShaderMaterial.new()
var water := ShaderMaterial.new()
var meshes := {}
var groups := {}
var layout := {}
var points := {}
var buildings := {}
var train: Node3D
var optics=preload("res://scenes/regions/optics.gd").new()
var sun := DirectionalLight3D.new()
var env := Environment.new()
static var index_image:Image
const TERRAIN = preload("res://art/surfaces/terrain_field.png")
const SURVEY = preload("res://art/surfaces/survey_index.png")
var region := ""
var traffic
var elapsed := 0.0
var atmosphere
var received=-1
var impression=0.
var drying:Tween
signal survey_progress

func _load_meshes(scene: PackedScene) -> void:
	var source = scene.instantiate()
	for child in source.find_children("*", "MeshInstance3D"):
		meshes[str(child.name)] = child.mesh
	if source is MeshInstance3D:
		meshes[str(source.name)] = source.mesh
	source.free()

func _item(key: String, parent: Node3D, position3d: Vector3, angle: float = 0.0) -> MeshInstance3D:
	var mesh := MeshInstance3D.new()
	mesh.mesh = meshes[key]
	mesh.material_override = paint
	parent.add_child(mesh)
	mesh.position = position3d
	mesh.rotation.y = angle
	return mesh

func _instances(root: Node3D, key: String, items: Array, group: String) -> void:
	var node := MultiMeshInstance3D.new()
	var multi := MultiMesh.new()
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.mesh = meshes[key]
	multi.instance_count = items.size()
	for i in items.size():
		var a = items[i]
		var pose=Transform3D(Basis(Vector3.UP,a[3]).scaled(Vector3.ONE*a[4]), Vector3(a[0],a[1],a[2]))
		multi.set_instance_transform(i,pose)
		if region!="W":Landmarks.register(self,group,key,pose,i)
	node.multimesh = multi
	node.material_override = vegetation if key.begins_with("pine") or key.begins_with("elm") or key.begins_with("fir") or key.begins_with("bush") else paint
	if key=="valley_glass":
		var glass=StandardMaterial3D.new()
		glass.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		glass.cull_mode=BaseMaterial3D.CULL_DISABLED
		glass.albedo_color=Color(.35,.67,.69,.34)
		glass.roughness=.22
		glass.metallic=.25
		glass.render_priority=1
		node.material_override=glass
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.name = key
	root.add_child(node)

func setup(id: String) -> void:
	region = id
	vegetation.shader=preload("res://art/shaders/foliage.gdshader")
	vegetation.set_shader_parameter("growth",preload("res://art/surfaces/growth.png"))
	paint.shader = PAINT
	paint.set_shader_parameter("material_color",preload("res://art/surfaces/colors.res"))
	paint.set_shader_parameter("surface",preload("res://art/surfaces/detail.res"))
	paint.set_shader_parameter("chart",id=="W")
	water.shader = WATER
	if id=="W":
		if not index_image:index_image=SURVEY.get_image()
		paint.set_shader_parameter("atlas_field",TERRAIN)
		water.set_shader_parameter("atlas_areas",SURVEY)
	add_child(optics)
	_load_meshes(WORKS)
	_load_meshes(load("res://art/models/region_%s.glb" % id))
	layout = JSON.parse_string(FileAccess.get_file_as_string("res://art/models/region_%s.json" % id))
	_item("site",self,Vector3.ZERO)
	for tag in layout.instances:
		var group := Node3D.new()
		add_child(group)
		groups[tag] = group
		for key in layout.instances[tag]:
			_instances(group,key,layout.instances[tag][key],tag)
	for name in meshes:
		if name.get_slice("_",0) in ["old","done","work","lot"] or name.begins_with("floes"):
			if groups.has(name):_item(name,groups[name],Vector3.ZERO)
			else:groups[name]=_item(name,self,Vector3.ZERO)
	for a in layout.points:
		points[a[0]] = Vector3(a[1],a[2],a[3])
	if id=="B":
		points.station=Vector3(-.542,4.,1.028)
		points.mill=Vector3(-8.617,5.6,.092)
		points.windmill=Vector3(-6.98,10.1,-14.375)
	if id=="C":points.station=Vector3(13.35,3.7,.556)
	var plane := MeshInstance3D.new()
	plane.mesh = PlaneMesh.new()
	plane.mesh.size = Vector2(422,422) if id=="W" else Vector2(196,196)
	plane.position.y = layout.water
	plane.material_override = water
	plane.layers = 2
	plane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(plane)
	var starts={"A":Vector3(9.9,.315,4),"B":Vector3(-1.2,.315,5.5),"C":Vector3(-10.15,.315,4),"D":Vector3(22,1.746,2),"E":Vector3(24,.315,4)}
	if id in starts:
		train=Node3D.new()
		add_child(train)
		if id=="A":_sign("灯 港 中 央 车 站", Vector3(-14.74,2.956,1.255),0.,1.945)
		if id=="B":_sign("穗 谷 站", Vector3(-.542,2.329,3.833),0.,1.13)
		if id=="C":_sign("铁 松 岭 站", Vector3(13.35,2.904,2.345),0.,2.08,groups.get("done_town"))
		if id=="E":
			_sign("北 汀 谷 物 交 易 所", Vector3(-4.2,2.949,-10.506),0.,3.21)
			_sign("北 汀 车 站", Vector3(8.16,3.184,1.68),0.,1.996)
		train.position=starts[id]
		points.train=train.position+Vector3(0,2.45,0)
		_item("loco",train,Vector3.ZERO,PI)
		for i in 6:
			var cargo="graincar" if i%2 else "boxcar"
			if id not in ["B","D","E"]:cargo="coal"
			_item("tender" if i==0 else cargo,train,Vector3(4.885+3.77*i,0,0),PI)

	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("38636e")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("829eb8")
	env.ambient_light_energy = .61
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.025
	env.tonemap_white = 3.2
	env.fog_enabled = true
	env.fog_light_color = Color("b1c7ca")
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_density = .67
	env.fog_depth_begin = 71
	env.fog_depth_end = 129
	env.fog_depth_curve = 2.4
	env.fog_aerial_perspective = .1
	add_child(sun)
	sun.shadow_enabled = true
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 140
	sun.shadow_normal_bias = 1.3
	sun.shadow_bias = .035
	sun.light_angular_distance = 1.3
	sun.light_color = Color("ffd7b0")
	sun.light_energy = 2.12
	sun.rotation_degrees = Vector3(-23,78,0)

func prepare_air() -> void:
	if region!="W":
		atmosphere=preload("res://scenes/regions/atmosphere.gd").new()
		add_child(atmosphere)
		atmosphere.setup(self)
		traffic=preload("res://scenes/regions/traffic.gd").new()
		add_child(traffic)
		traffic.setup(self)
	else:
		traffic=preload("res://scenes/world/convoy.gd").new()
		add_child(traffic)
		traffic.setup(self)

func configure_atlas() -> void:
	for key in ["ab","ac","ad","de","ruinad","ruinde","wire"]:
		groups[key]=_item(key,self,Vector3.ZERO)
	env.fog_enabled=false
	env.ambient_light_energy=.59
	sun.light_energy=1.73
	sun.light_color=Color("ffdeb0")
	sun.rotation_degrees=Vector3(-36,-53,0)
	sun.shadow_bias=.236
	sun.shadow_normal_bias=2.4
	sun.shadow_opacity=.69
	sun.light_angular_distance=.0
	paint.set_shader_parameter("lamps",.37)
	vegetation.set_shader_parameter("leaf",.96)

func develop(progress:float):
	impression=progress
	optics.grading.set_shader_parameter("contacted",progress)
	survey_progress.emit()

func refresh(public: Dictionary) -> void:
	if traffic:traffic.public=public
	for tag in groups:
		var stage=tag.get_slice("_",0)
		if not stage in ["lot","old","work","done"]:continue
		var key=tag.get_slice("_",1)
		var done=public.finished.has(key)
		var working=key in public.jobs
		match stage:
			"lot":groups[tag].visible=not working and not done
			"old":groups[tag].visible=not done
			"work":groups[tag].visible=working
			"done":groups[tag].visible=done
	if region=="W":
		# Restore an already explored atlas immediately. A live first reply
		# travels up the wire and develops the northern sheet only once.
		if received!=int(public.wire):
			if drying:drying.kill()
			if received==0 and public.wire:
				drying=create_tween()
				drying.tween_method(develop,0.,1.,1.38)
			else:develop(float(public.wire))
			received=int(public.wire)
		optics.grading.set_shader_parameter("restored",Vector2(float(public.south),float(public.north)))
		paint.set_shader_parameter("season",smoothstep(7.,10.,float((public.month+2)%12+1)))
		groups.ad.visible=public.south
		groups.de.visible=public.north
		groups.ruinad.visible=not public.south
		groups.ruinde.visible=not public.north
		groups.wire.visible=public.wire
		groups.contact.visible=public.wire
		points.corps=Vector3(-9.5,2.05,-13.4) if public.wire or "survey" in public.jobs else Vector3(-15.75,2.05,24.32)

func _sign(text: String, point: Vector3, angle: float, w: float, parent=null):
	var l=Label3D.new()
	l.text=text
	l.font=preload("res://art/fonts/NorthSerif.ttf")
	l.font_size=64
	l.outline_size=0
	l.modulate=Color("f4dda8")
	l.pixel_size=w/l.font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,64).x
	l.rotation.y=angle
	l.position=point
	l.alpha_cut=Label3D.ALPHA_CUT_DISCARD
	if parent:parent.add_child(l)
	else:add_child(l)
