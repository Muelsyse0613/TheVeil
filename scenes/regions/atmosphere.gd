extends Node3D
## Weather, illumination and smoke are presentation only. An absolute calendar
## phase drives the representative day regardless of frame rate or scene swaps.
const Smoke=preload("res://art/shaders/vapour.gdshader")
const Flare=preload("res://art/shaders/glimmer.gdshader")
const Fog=preload("res://art/shaders/mist.gdshader")
const NOISE_TEX=preload("res://art/surfaces/stratus.png")

var zone
var plumes := ShaderMaterial.new()
var engine := ShaderMaterial.new()
var glows := ShaderMaterial.new()
var mist := ShaderMaterial.new()
var clouds={}
var tick=0.
var sun_angle=-1.
var snow=0.
var night=0.
var lamps=0.
var last_change=-1.
var wind=0.
var last_loco_pos: Vector3
var engine_cloud: Node3D
var mill_cloud: Node3D
var sparks: Node3D
var clear_ice: Node3D
var sky_value=0.
var active_groups:=[]
var spill_groups:=[]
var base_lamps=[]
var cold_mist=Color("a4b8c2")
var dome_key:=Vector4(-1,-1,-1,-1)

func _billboards(parent: Node3D, group: Array, mat: ShaderMaterial, count: int) -> MultiMeshInstance3D:
	if not group:return null
	var batch=MultiMeshInstance3D.new()
	var data=MultiMesh.new()
	var quad=QuadMesh.new()
	quad.size=Vector2.ONE
	data.transform_format=MultiMesh.TRANSFORM_3D
	data.use_custom_data=true
	data.mesh=quad
	data.instance_count=count*group.size()
	var rng=RandomNumberGenerator.new()
	rng.seed=0x71bc0
	var cursor=0
	for p in group:
		var origin=Vector3(p[0],p[1],p[2])
		for j in count:
			data.set_instance_transform(cursor,Transform3D(Basis.IDENTITY,origin))
			var start=float(j)/count if count>1 else rng.randf()
			data.set_instance_custom_data(cursor,Color(start,rng.randf(),p[3] if p.size()>3 else 2.35,p[4] if p.size()>4 else (.17 if count>1 else 1.0)))
			cursor+=1
	batch.layers=2
	batch.multimesh=data
	batch.material_override=mat
	batch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	batch.extra_cull_margin=23
	parent.add_child(batch)
	return batch

## Window light falling on the pavement in front of each standing terrace.
## Weaker and wider than a street lamp. Only houses whose group is visible.
func _window_spill()->Array:
	var spill=[]
	for tag in zone.layout.instances:
		if tag!="" and not (zone.groups.has(tag) and zone.groups[tag].visible):continue
		for key in zone.layout.instances[tag]:
			if not (key.begins_with("row") and key.length()==5 and key.substr(3).is_valid_int()):continue
			var front: float=zone.meshes[key].get_aabb().end.z
			for a in zone.layout.instances[tag][key]:
				var p=Vector3(a[0],a[1],a[2])+Basis(Vector3.UP,a[3])*Vector3(0,0,(front+.75)*a[4])
				spill.append([p.x,p.y,p.z,2.2*a[4],.5])
	return spill

func _pool(tex: Image,pt: Array,radius: float,weight: float):
	var pos=Vector2(pt[0],pt[2])*6.4+Vector2(256,256)
	for i in range(-int(radius),int(radius)+1):
		for j in range(-int(radius),int(radius)+1):
			var px=Vector2i(int(pos.x)+i,int(pos.y)+j)
			if px.x<0 or px.x>=512 or px.y<0 or px.y>=512:continue
			var q=pos.distance_to(Vector2(px))/radius
			if q>1:continue
			var amount=pow(1.-q*q,3.)*.85*weight
			tex.set_pixelv(px,Color(minf(1.,amount+tex.get_pixelv(px).r),0,0))

func _lighting_map(locations: Array):
	# Baked in scene coordinates. Roads receive one smooth pool per actual
	# street lamp without scheduling a separate shadow pass for every light.
	var tex=Image.create(512,512,false,Image.FORMAT_R8)
	for pt in locations:_pool(tex,pt,17. if pt.size()<4 else pt[3]*6.4,1.)
	for pt in _window_spill():_pool(tex,pt,pt[3]*6.4,pt[4])
	tex.generate_mipmaps()
	var pools=ImageTexture.create_from_image(tex)
	zone.paint.set_shader_parameter("lamplight",pools)
	zone.water.set_shader_parameter("lamplight",pools)
	zone.water.set_shader_parameter("quay",{"A":1,"F":3,"G":3,"H":3,"L":3,"M":3}.get(zone.region,0))
	zone.water.set_shader_parameter("gap",2.16-zone.layout.water)

func update_lights():
	# Fuel can run out or be replenished without any lamp group changing.
	if mill_cloud and zone.traffic:
		mill_cloud.visible=not zone.traffic.public.get("idle",false)
	var ids=[]
	var grouped=zone.layout.props.get("group_lights",{})
	for id in grouped:
		if zone.groups.has(id) and zone.groups[id].visible:ids.append(id)
	# Terraces that just went up change the window spill even without lamps.
	var terraces=[]
	for tag in zone.layout.instances:
		if tag.begins_with("done_") and zone.groups.has(tag) and zone.groups[tag].visible:terraces.append(tag)
	if ids==active_groups and terraces==spill_groups:return
	active_groups=ids
	spill_groups=terraces
	var lights=base_lamps.duplicate()
	for id in ids:lights.append_array(grouped[id])
	_lighting_map(lights)

func setup(district):
	zone=district
	glows.shader=Flare
	glows.render_priority=16
	plumes.shader=Smoke
	plumes.set_shader_parameter("soot",NOISE_TEX)
	engine.shader=Smoke
	engine.set_shader_parameter("soot",NOISE_TEX)
	mist.shader=Fog
	mist.set_shader_parameter("soot",NOISE_TEX)
	mist.render_priority=-12
	var plane=MeshInstance3D.new()
	plane.mesh=PlaneMesh.new()
	plane.mesh.size=Vector2(150,150)
	plane.material_override=mist
	plane.layers=2
	plane.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	plane.position.y=2.23
	add_child(plane)
	var lights=zone.layout.lights.duplicate(true)
	if zone.region=="A":
		for x in [-19.94,-17.44,-14.74,-12.0,-9.54]:
			lights.append([x,2.27,2.28,2.12,1.17])
		for x in [5.882,-5.882]:
			for z in [2.764,5.236]: lights.append([x,1.577,z,2.98,1.25])
		for h in [[-14.74,6.33,1.81],[-16.43,6.33,-.44]]:
			lights.append(h+[4.26,.27])
	base_lamps=lights
	_lighting_map(lights)
	for type in ["group_lights","group_steam"]:
		var grouped=zone.layout.props.get(type,{})
		for key in grouped:
			if key not in zone.groups:continue
			if type=="group_lights":_billboards(zone.groups[key],grouped[key],glows,1)
			else:
				var smoke=_billboards(zone.groups[key],grouped[key],plumes,29)
				if key=="done_mill":mill_cloud=smoke
	_billboards(self,lights,glows,1)
	_billboards(self,zone.layout.steam,plumes,29)
	if zone.train:
		engine_cloud=_billboards(zone.train,[[-1.92,2.66,0,.46,.74]],engine,25)
		sparks=_billboards(zone.train,[[-2.61,1.97,0,4.,1.79]],glows,1)
		last_loco_pos=zone.train.position
	zone.env.glow_enabled=true
	zone.env.glow_blend_mode=Environment.GLOW_BLEND_MODE_ADDITIVE
	zone.env.glow_hdr_threshold=.87
	zone.env.glow_hdr_scale=1.3
	zone.env.glow_intensity=.24
	zone.env.glow_strength=1.04
	zone.env.glow_bloom=.018

func animate(delta: float, month: int, fraction: float, grade: int, mode: String, running: bool, speed: float, snap:=false, local_weather: Dictionary={}) -> void:
	tick+=delta
	var target=fposmod(fraction+.057,1.)
	if mode!="auto":target={"day":.25,"dusk":.462,"night":.69,"dawn":.057}.get(mode,.25)
	elif speed>=3.:target=.25
	if sun_angle<0. or snap:sun_angle=target
	elif (running or mode!="auto") and not is_equal_approx(target,sun_angle):
		var offset=wrapf(target-sun_angle,-.5,.5)
		if absf(offset)<.009:sun_angle=target
		else:sun_angle=fposmod(sun_angle+offset*(1.-exp(-delta*3.6)),1.)
	# Early-spring residual snow lies only on ice, deep winter also covers roofs.
	var months=[.92,.94,.64,.07,0.,0.,0.,0.,0.,0.,.04,.28,.92,.94]
	var seasons=[0.,0.,0.,0.,0.,0.,0.,0.,.12,.62,1.,.61,0.,0.]
	var growth=[.01,.01,.14,.55,.91,1.,1.,1.,1.,.92,.77,.19,.01,.01]
	var u=smoothstep(.1,.95,fraction)
	snow=lerpf(months[month],months[month+1],u)
	var fall=lerpf(seasons[month],seasons[month+1],u)
	var leaf=lerpf(growth[month],growth[month+1],u)
	sky_value=grade*.5
	if local_weather:
		# Only the river pilot has observed ground temperatures. A late
		# thaw keeps last season's frost without whitening a clear summer.
		var thaw=smoothstep(-68.,48.,float(local_weather.soil))
		var frost=1.-thaw
		snow=maxf(snow,.82*frost)
		leaf=lerpf(.025,leaf,thaw)
		fall*=thaw
		sky_value=clampf((100-local_weather.sun)*.014,0.,1.)
	var altitude=sin(TAU*sun_angle)
	var day=smoothstep(-.28,.36,altitude)
	night=1.-day
	var noon=smoothstep(.28,.86,altitude)
	var gold=1.-noon
	var twilight=smoothstep(-.34,.13,altitude)*(1.-smoothstep(.22,.62,altitude))
	lamps=clampf(1.-smoothstep(-.06,.51+sky_value*.49,altitude)+sky_value*.17,0.,1.)
	if zone.groups.has("floes0"):
		zone.groups.floes0.visible=month in [12,1,2,3] or (month==4 and fraction<.7)
		zone.groups.floes1.visible=snow>.32
		zone.groups.floes2.visible=snow>.72
	var sun=zone.sun
	var env=zone.env
	var az=99.-sun_angle*388.
	var alt=lerpf(6.,58.,maxf(0.,altitude))
	if altitude<0.:
		az+=180.
		alt=lerpf(5.,50.,-altitude)
	sun.rotation_degrees=Vector3(-alt,az,0.)
	var sun_color=Color("afceff").lerp(Color("ffca90").lerp(Color("fff4dc"),noon),day)
	sun.light_color=sun_color.lerp(Color("e6e6d9"),sky_value*.62*day)
	sun.light_energy=lerpf(.22,1.92+.63*noon,day)*(1.-sky_value*.69)
	# A crisp key in clear weather. The veil still diffuses it.
	sun.light_angular_distance=.55+2.7*sky_value
	sun.shadow_opacity=1.-sky_value*.38
	env.ambient_light_color=Color("698bb3").lerp(Color("849db9").lerp(Color("a4b5bf"),noon),day).lerp(Color("b2bbbe"),sky_value*day*.44)
	# Part of the fill moves to the hemispheric term of the paint shader.
	env.ambient_light_energy=(.28+.39*day+sky_value*day*.055)*.9
	_dome(day,twilight,snow,sky_value)
	# Crisper shadows and occlusion take light out of the frame. Give it back.
	env.tonemap_exposure=(.99+.055*night+.05*gold)*1.07
	env.glow_intensity=.13+night*.39+twilight*.13
	# Clear days keep the play field legible. Haze closes in only under the veil.
	env.fog_depth_begin=lerpf(73.,86.,day*(1.-sky_value))-13.*sky_value
	env.fog_depth_end=lerpf(133.,148.,day*(1.-sky_value))-14.*sky_value
	env.fog_density=lerpf(.63,.5,day*(1.-sky_value))+.25*sky_value
	env.fog_depth_curve=2.2-.22*sky_value
	var tint=Color("294361").lerp(cold_mist.lerp(Color("dbdad2"),sky_value),day)
	tint=tint.lerp(Color("d99e7d"),twilight*.18)
	env.fog_light_color=tint
	env.background_color=tint.darkened(.45)
	zone.paint.set_shader_parameter("lamps",lamps)
	zone.paint.set_shader_parameter("snow",snow)
	zone.paint.set_shader_parameter("autumn",fall)
	zone.paint.set_shader_parameter("wilt",sky_value)
	zone.paint.set_shader_parameter("wet",.41+.19*sky_value+.21*gold)
	zone.vegetation.set_shader_parameter("phase",tick)
	zone.vegetation.set_shader_parameter("snow",snow)
	zone.vegetation.set_shader_parameter("autumn",fall)
	zone.vegetation.set_shader_parameter("leaf",leaf)
	zone.water.set_shader_parameter("evening",night)
	zone.water.set_shader_parameter("lamps",lamps)
	zone.water.set_shader_parameter("flow",tick)
	zone.water.set_shader_parameter("cover",sky_value)
	var optics=zone.optics
	optics.grading.set_shader_parameter("night",night)
	optics.grading.set_shader_parameter("haze",sky_value)
	if optics.mirror:
		optics.mirror.environment.ambient_light_energy=env.ambient_light_energy
		optics.mirror.environment.ambient_light_color=env.ambient_light_color
		optics.mirror.environment.background_color=tint.lerp(Color("153747"),.78).darkened(night*.74)
	for m in [plumes,engine]:
		m.set_shader_parameter("seconds",tick)
		m.set_shader_parameter("night",night)
		m.set_shader_parameter("cover",sky_value)
		m.set_shader_parameter("activity",.53 if running and speed>=3 else 1.)
	if zone.train and delta>0.00001:
		var v=(zone.train.position-last_loco_pos)/delta
		last_loco_pos=zone.train.position
		engine.set_shader_parameter("velocity",Vector2(v.x,v.z).limit_length(4.))
	glows.set_shader_parameter("seconds",tick)
	glows.set_shader_parameter("light",smoothstep(.01,.85,lamps))
	mist.set_shader_parameter("seconds",tick)
	mist.set_shader_parameter("density",.024+twilight*.052+sky_value*.104)
	mist.set_shader_parameter("tint",tint)

## Hemispheric fill for paint and foliage. Roofs take the sky, walls the
## horizon, eaves and arcades warm ground bounce. Updated in coarse steps.
func _dome(day: float,twilight: float,cover: float,haze: float) -> void:
	var key=Vector4(roundf(day*24.),roundf(twilight*12.),roundf(cover*12.),roundf(haze*8.))
	if key==dome_key:return
	dome_key=key
	var top=Color("1b2a44").lerp(Color("6f97c8"),day).lerp(Color("a7b2ba"),haze*day*.6)
	top=top.lerp(Color("e2b190"),twilight*.25)
	# Ground bounce. Warm earth in the open season, bright and cool over snow.
	var earth=Color("2c241d").lerp(Color("7a6a52"),day).lerp(Color("c3ccd3"),cover*(.35+.65*day))
	var strength=lerpf(.09,.24,day)
	var sky_fill=Vector3(top.r,top.g,top.b)*strength
	var ground_fill=Vector3(earth.r,earth.g,earth.b)*strength*.75
	for m in [zone.paint,zone.vegetation]:
		m.set_shader_parameter("fill_sky",sky_fill)
		m.set_shader_parameter("fill_ground",ground_fill)
