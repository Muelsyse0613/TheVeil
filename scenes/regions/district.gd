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
var region := ""
var traffic
var elapsed := 0.0
var atmosphere
var landmark_groups={}
var visible_projects={}
var site_jobs=[]
var ferry
var steam
var plots={}
var lots={}
var preview={}
var land=preload("res://scenes/regions/land03.gd").new()
var quarters
var ground_index

func survey_ground():
	if not ground_index:ground_index=preload("res://scenes/regions/ground_index.gd").new(self)
	return ground_index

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

## Extensions retain the old street mesh and all of its valid interaction IDs.
func _annex(id: String):
	var filename="res://art/models/annex_"+id+".json"
	if not FileAccess.file_exists(filename):return
	_load_meshes(load("res://art/models/annex.glb"))
	var annex=JSON.parse_string(FileAccess.get_file_as_string(filename))
	for tag in annex.get("prune",{}):
		for key in annex.prune[tag]:
			var original=layout.instances[tag][key]
			var kept=[]
			for idx in original.size():
				if float(idx) not in annex.prune[tag][key]:kept.append(original[idx])
			if kept:layout.instances[tag][key]=kept
			else:layout.instances[tag].erase(key)
	for tag in annex.instances:
		var group=layout.instances.get_or_add(tag,{})
		for key in annex.instances[tag]:
			group.get_or_add(key,[]).append_array(annex.instances[tag][key])
	for field in ["lights","steam","points"]:
		layout[field].append_array(annex.get(field,[]))
	for field in ["boxes","group_lights","group_walks","group_steam","group_rotors","landmarks"]:
		if not annex.props.has(field):continue
		var data=annex.props[field]
		if data is Array:layout.props.get_or_add(field,[]).append_array(data)
		else:
			var old=layout.props.get_or_add(field,{})
			for group in data:
				if group in old and old[group] is Array:old[group].append_array(data[group])
				else:old[group]=data[group]

## Back yards baked by tools/wear.gd. They join the same build group as their
## house, so a yard appears only when its terrace stands.
func _yards(id: String):
	var filename="res://art/models/yards_"+id+".json"
	if not FileAccess.file_exists(filename):return
	var yards=JSON.parse_string(FileAccess.get_file_as_string(filename))
	for tag in yards.instances:
		var group=layout.instances.get_or_add(tag,{})
		for key in yards.instances[tag]:
			if key in meshes:group.get_or_add(key,[]).append_array(yards.instances[tag][key])
	layout.props["pavements"]=yards.get("walks",{})
	# Cart roads cleared of buildings and water by the same bake.
	if yards.has("roads"):layout.props["cart_roads"]=yards.roads

func setup(id: String,survey: Dictionary={}) -> void:
	region = id
	vegetation.shader=preload("res://art/shaders/foliage.gdshader")
	vegetation.set_shader_parameter("growth",preload("res://art/surfaces/growth.png"))
	paint.shader = PAINT
	paint.set_shader_parameter("material_color",preload("res://art/surfaces/colors.res"))
	paint.set_shader_parameter("surface",preload("res://art/surfaces/detail.res"))
	paint.set_shader_parameter("chart",false)
	water.shader = WATER
	add_child(optics)
	_load_meshes(WORKS)
	for path in ["res://art/models/frontier.glb" if id in ["G","H","I","J","K","L","M"] else ("res://art/models/elm.glb" if id=="F" else "")]:
		if path and ResourceLoader.exists(path):_load_meshes(load(path))
	_load_meshes(load("res://art/models/region_%s.glb" % id))
	layout = JSON.parse_string(FileAccess.get_file_as_string("res://art/models/region_%s.json" % id))
	if id in ["A","B","C","D"]:_annex(id)
	_yards(id)
	plots=survey
	if not plots and id in ["A","B","C","F","K"]:
		plots=JSON.parse_string(FileAccess.get_file_as_string("res://data/parcels.json")).get(id,{})
	land.setup(self,plots)
	var wear_map="res://art/surfaces/wear_%s.png"%id
	if ResourceLoader.exists(wear_map):
		var box:AABB=meshes["site"].get_aabb()
		paint.set_shader_parameter("wear",load(wear_map))
		paint.set_shader_parameter("wear_rect",Vector4(box.position.x,box.position.z,box.size.x,box.size.z))
		paint.set_shader_parameter("has_wear",true)
	# Red dust and dry grass on the sandstone of Chiyantai. Elsewhere the
	# shader defaults give brown earth verges and moss on rock ledges.
	if id=="K":
		paint.set_shader_parameter("verge_tint",Vector3(.30,.135,.082))
		paint.set_shader_parameter("ledge_tint",Vector3(.19,.155,.062))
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
	if groups.has("floes_H"):
		var ice=groups.floes_H
		ice.material_override=paint.duplicate()
		ice.material_override.set_shader_parameter("snow",.36)
		ice.material_override.set_shader_parameter("lamps",0.)
		ice.material_override.set_shader_parameter("lamplight",null)
		ice.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for a in layout.points:
		points[a[0]] = Vector3(a[1],a[2],a[3])
	if id=="B":
		points.station=Vector3(-.542,4.,1.028)
		points.mill=Vector3(-8.617,5.6,.092)
		points.windmill=Vector3(-6.98,10.1,-14.375)
	if id=="C":points.station=Vector3(13.35,3.7,.556)
	var plane := MeshInstance3D.new()
	plane.mesh = PlaneMesh.new()
	plane.mesh.size = Vector2(196,196)
	plane.position.y = layout.water
	plane.material_override = water
	plane.layers = 2
	plane.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(plane)
	var starts={"A":Vector3(9.9,.315,4),"B":Vector3(-1.2,.315,5.5),"C":Vector3(-10.15,.315,4),"D":Vector3(22,1.746,2)}
	if id in starts:
		train=Node3D.new()
		add_child(train)
		if id=="A":_sign("灯 港 中 央 车 站", Vector3(-14.74,2.956,1.255),0.,1.945)
		if id=="B":_sign("穗 谷 站", Vector3(-.542,2.329,3.833),0.,1.13)
		if id=="C":_sign("铁 松 岭 站", Vector3(13.35,2.904,2.345),0.,2.08,groups.get("done_town"))
		train.position=starts[id]
		points.train=train.position+Vector3(0,2.45,0)
		_item("loco",train,Vector3.ZERO,PI)
		for i in 6:
			var cargo="graincar" if i%2 else "boxcar"
			if id not in ["B","D"]:cargo="coal"
			_item("tender" if i==0 else cargo,train,Vector3(4.885+3.77*i,0,0),PI)

	var world := WorldEnvironment.new()
	world.environment = env
	add_child(world)
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("38636e")
	# A flat ambient colour. The paint and foliage shaders add a hemispheric
	# fill on top (atmosphere.gd), which costs far less than sampling a sky.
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
	atmosphere=preload("res://scenes/regions/atmosphere.gd").new()
	add_child(atmosphere)
	atmosphere.setup(self)
	traffic=preload("res://scenes/regions/traffic.gd").new()
	add_child(traffic)
	traffic.setup(self)
	if plots and ResourceLoader.exists("res://scenes/regions/quarters.gd"):
		quarters=load("res://scenes/regions/quarters.gd").new()
		quarters.setup(self,plots)
		show_lots(preview)
	if region=="F" and ResourceLoader.exists("res://scenes/regions/elm_river.gd"):
		ferry=load("res://scenes/regions/elm_river.gd").new()
		add_child(ferry)
		ferry.setup(self)

func allows(key: String) -> bool:
	if (region in ["A","C"] and key=="depot") or (region=="C" and key in ["mine","mill"]) or (region=="D" and key in ["camp","observatory"]):
		return key in visible_projects or key in site_jobs
	if (region in ["I","L","M"] and key=="station") or (region=="H" and key=="farm") or (region=="K" and key=="mine"):return true
	if key in ["town","ferry","bridge","observatory","camp"] or layout.props.get("landmarks",{}).has(key):return true
	if key.begins_with("block"):return false
	if region in ["A","B","C","D"] and key not in ["bunker","granary"]:return true
	return not groups.has("done_"+key) or key in visible_projects or key in site_jobs

func refresh(public: Dictionary) -> void:
	if traffic:traffic.public=public
	visible_projects=public.finished
	site_jobs=public.jobs
	for tag in groups:
		if tag.begins_with("floes_"):groups[tag].visible=public.frozen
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
	if ferry:ferry.apply_traffic(public.frozen,public.finished.has("ferry"),public.get("idle",false))
	if region=="F" and public.get("heating",{}) and not steam:
		steam=load("res://scenes/regions/steam03.gd").new()
		add_child(steam)
		steam.setup(self)
	if steam:steam.refresh(public)
	lots=public.get("lots",{})
	show_lots(preview)
	if atmosphere:atmosphere.update_lights()

func show_lots(draft: Dictionary) -> void:
	preview={}
	if not plots:return
	var occupied={}
	for id in lots:
		if lots[id].state in ["work","stalled","built"]:occupied[id]=true
	for id in draft:
		if id in plots and not occupied.has(id) and lots.get(id,{}).get("state","")!="reserved":
			preview[id]=draft[id]
			occupied[id]=true
	land.refresh(occupied)
	if quarters:quarters.refresh(lots,preview)

func plot_point(id:String)->Vector3:
	var p=plots[id]
	return Vector3(p.x,p.y,p.z)

func outline(id:String,camera:Camera3D)->PackedVector2Array:
	var p=plots[id]
	var poly=PackedVector2Array()
	for i in p.polygon.size():
		var corner=p.polygon[i]
		var height=p.heights[i] if p.has("heights") else p.y
		poly.append(camera.unproject_position(Vector3(corner[0],height+.03,corner[1])))
	return poly

func parcel_at(screen:Vector2,camera:Camera3D,roofs:=true)->String:
	if not plots:return ""
	var winner=""
	var dist=INF
	if roofs and quarters:
		var origin=camera.project_ray_origin(screen)
		var ray=camera.project_ray_normal(screen)
		for id in lots:
			if lots[id].state not in ["work","stalled","built"]:continue
			var box:AABB=quarters.bounds(id)
			if not box.has_volume():continue
			var hit=box.intersects_ray(origin,ray)
			if hit!=null and origin.distance_to(hit)<dist:
				dist=origin.distance_to(hit)
				winner=id
	if winner:return winner
	for id in plots:
		if Geometry2D.is_point_in_polygon(screen,outline(id,camera)):return id
	return ""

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
