extends Node
## Orthographic reflection is rendered into a smaller viewport. Only its water
## and lens layers are excluded. No duplicate district or duplicated simulation.
const OPTICS=preload("res://art/shaders/optics.gdshader")
var water_view: SubViewport
var mirror: Camera3D
var grading := ShaderMaterial.new()
var filter: MeshInstance3D
var camera: Camera3D
var surface: ShaderMaterial
var water_height: float
var chart=false
var quality=1
var dirty=0
var since=0.0

func setup(source: Camera3D, district, level: int):
	camera=source
	quality=level
	chart=district.region=="W"
	surface=district.water
	surface.set_shader_parameter("chart",float(chart))
	water_height=district.layout.water
	camera.cull_mask=7
	if level>0 and not chart and water_height>-10.:
		water_view=SubViewport.new()
		water_view.disable_3d=false
		water_view.size=Vector2i(720,450)
		water_view.render_target_update_mode=SubViewport.UPDATE_DISABLED
		water_view.world_3d=camera.get_world_3d()
		add_child(water_view)
		mirror=Camera3D.new()
		mirror.projection=Camera3D.PROJECTION_ORTHOGONAL
		mirror.cull_mask=1
		water_view.add_child(mirror)
		mirror.current=true
		mirror.environment=district.env.duplicate()
		mirror.environment.fog_enabled=false
		mirror.environment.background_color=Color("1c4049")
		surface.set_shader_parameter("reflected",water_view.get_texture())
		surface.set_shader_parameter("has_reflect",true)
	filter=MeshInstance3D.new()
	filter.mesh=QuadMesh.new()
	filter.mesh.size=Vector2(2,2)
	filter.extra_cull_margin=200
	filter.layers=4
	filter.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	grading.shader=OPTICS
	grading.render_priority=-80
	grading.set_shader_parameter("chart",float(chart))
	if chart:
		grading.set_shader_parameter("survey_index",district.SURVEY)
		grading.set_shader_parameter("survey_folds",district.TERRAIN)
		grading.set_shader_parameter("fibres",preload("res://art/stationery/fibres.png"))
		grading.set_shader_parameter("alignment",preload("res://art/surfaces/alignment.png"))
	grading.set_shader_parameter("contact",(.62 if chart else .97) if quality else 0.)
	filter.material_override=grading
	district.add_child(filter)
	update()

func update():
	if not camera:return
	grading.set_shader_parameter("span",camera.size)
	grading.set_shader_parameter("far_clip",camera.far)
	if not mirror:return
	var dim=get_viewport().get_visible_rect().size
	var h=400 if quality==1 else 600
	var wh=Vector2i(roundi(h*dim.x/maxf(dim.y,1.)),h)
	if water_view.size!=wh:water_view.size=wh
	var pose=camera.transform
	var up=Vector3.UP
	pose.origin.y=water_height*2.-pose.origin.y
	pose.basis=Basis(pose.basis.x.bounce(up),-pose.basis.y.bounce(up),pose.basis.z.bounce(up))
	mirror.transform=pose
	mirror.size=camera.size
	mirror.far=camera.far
	water_view.render_target_update_mode=SubViewport.UPDATE_ONCE
	dirty=2

func _process(delta):
	if not mirror:return
	since+=delta
	if since>=.25 or dirty>0:
		since=0
		dirty=maxi(0,dirty-1)
		water_view.render_target_update_mode=SubViewport.UPDATE_ONCE
