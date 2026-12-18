extends Node3D
## Shared animated labourers. One batch per site handedness, no per-worker
## nodes. Only an active, paid-for site creates a crew. Poses come from
## tools/model/quarter_crew_pose.py and use the same clock as pedestrians.
const MOVEMENT = "res://art/models/quarter_crew.json"
const WORKERS = "res://art/models/quarter_crew.glb"
const REFLECT = Transform3D(Basis(Vector3.LEFT,Vector3.UP,Vector3.BACK),Vector3.ZERO)

# Each joint occupies three neighbouring texels of the pose table. Two
# consecutive poses are blended here, including the duplicated closing pose.
# Inactive tools collapse to a point. The same vertex motion casts shadows.
const SKIN = """
shader_type spatial;
uniform sampler2D motions: filter_nearest, repeat_disable;
uniform int steps = 64;
uniform float seconds = 0.0;
varying flat float metal;
vec4 joint(ivec2 p, float k) {
	return mix(texelFetch(motions,p,0), texelFetch(motions,p+ivec2(0,1),0), k);
}
void vertex() {
	float time = fract(seconds*INSTANCE_CUSTOM.z+INSTANCE_CUSTOM.y)*float(steps);
	int row = int(round(INSTANCE_CUSTOM.x))*(steps+1)+int(floor(time));
	int bone = int(round(UV2.x))*3;
	vec4 a = joint(ivec2(bone,row),fract(time));
	vec4 b = joint(ivec2(bone+1,row),fract(time));
	vec4 c = joint(ivec2(bone+2,row),fract(time));
	vec4 p = vec4(VERTEX,1.);
	VERTEX = vec3(dot(p,a),dot(p,b),dot(p,c));
	vec3 n = vec3(dot(a.xyz,NORMAL),dot(b.xyz,NORMAL),dot(c.xyz,NORMAL));
	NORMAL = (dot(n,n)>.0001) ? normalize(n) : vec3(0.,1.,0.);
	float dye = INSTANCE_CUSTOM.w;
	int surface = int(round(UV2.y*32.));
	vec3 cloth = vec3(1.);
	if(surface==2)cloth=mix(vec3(.038,.047,.051),vec3(.154,.088,.051),dye);
	if(surface==3)cloth=mix(vec3(.033,.042,.055),vec3(.089,.073,.058),fract(dye*1.77));
	if(surface==4)cloth=mix(vec3(.258,.281,.273),vec3(.601,.497,.345),fract(dye*2.26));
	if(surface==5)cloth=dye<.4?vec3(.117,.067,.038):(dye<.7?vec3(.077,.109,.091):vec3(.047,.077,.108));
	if(surface==6)cloth=dye<.5?vec3(.274,.043,.024):vec3(.329,.163,.043);
	if(surface==10)cloth=vec3(.764+.428*fract(dye*2.81));
	metal = surface==8?.438:0.;
	COLOR.rgb *= cloth;
}
void fragment() {
	ALBEDO=COLOR.rgb*1.083;
	ROUGHNESS=.902-metal;
	METALLIC=metal;
}
"""

var _traffic
var _finish: ShaderMaterial
var _labels: Array
var _clock := -1.
var _batches := [[],[]]
# The local mixer follows the very same clock, pose, offset and pace as the shader.
var sound_sources: Array = []


func setup(district, sites: Array) -> void:
	name="ConstructionTeam"
	_traffic=district.traffic
	for site in sites:
		_place(district.region,site[0],site[1],site[2],site[3])
	# The GLB only supplies a mesh. Keep no source scene and leave no crew in
	# district.meshes after a tender is paused, cancelled or completed.
	var scene: PackedScene = load(WORKERS)
	var source := scene.instantiate()
	var model: MeshInstance3D = source if source is MeshInstance3D else source.find_children("*","MeshInstance3D")[0]
	var mesh := model.mesh
	source.free()
	var table: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MOVEMENT))
	_labels=table.labels
	var image:=Image.create_from_data(table.width,table.height,false,Image.FORMAT_RGBAH,
		Marshalls.base64_to_raw(table.matrices))
	_finish=ShaderMaterial.new()
	_finish.shader=Shader.new()
	_finish.shader.code=SKIN
	_finish.set_shader_parameter("motions",ImageTexture.create_from_image(image))
	_finish.set_shader_parameter("steps",int(table.frames))
	_sync_time()
	for side in 2:
		if not _batches[side].is_empty():_install(mesh,side)


func _install(mesh: Mesh,side: int) -> void:
	var records: Array = _batches[side]
	var root := MultiMeshInstance3D.new()
	var data := MultiMesh.new()
	data.transform_format=MultiMesh.TRANSFORM_3D
	data.use_custom_data=true
	data.mesh=mesh
	data.instance_count=records.size()
	# Mirroring both the node and the world-space placement keeps every
	# individual transform right handed. Godot then flips face winding once.
	if side:root.transform=REFLECT
	var bounds := AABB()
	for i in records.size():
		var r: Dictionary = records[i]
		var pose: Transform3D = REFLECT*r.world if side else r.world
		data.set_instance_transform(i,pose)
		data.set_instance_custom_data(i,Color(_labels.find(r.task),r.offset,r.tempo,r.dye))
		var box:=pose*AABB(Vector3(-.33,-.054,-.24),Vector3(.66,1.06,1.19))
		bounds=box if i==0 else bounds.merge(box)
	data.custom_aabb=bounds
	root.name="Reversed" if side else "Regular"
	root.material_override=_finish
	root.multimesh=data
	add_child(root)


func _place(city: String,id: String,lot: Transform3D,stage: int,mirror: bool) -> void:
	var seed_value := str(city,"/",id,"/work").hash()
	var drift := (seed_value%29-14)*.002
	var other := ((seed_value>>6)%23-11)*.003
	var side := 1 if mirror else 0
	if mirror:lot=lot*REFLECT
	# Locations are taken from the actual surfaces in quarter_sites.py.
	# Shoes end at local y=0. Tools meet the same wall caps as the next stage.
	match stage:
		0:
			_add(side,id,lot,"spade",Vector3(-.044+other,.0635,-.498+drift),-PI*.5+.038)
			_add(side,id,lot,"ram",Vector3(.643+drift,.0635,-.681+other),PI*.5-.116)
		1:
			var east := (seed_value>>8)%2==0
			var pier := .4043 if east else -.4043
			_add(side,id,lot,"peg_low" if east else "peg",Vector3(pier+.104,1.076,.751),PI)
			_add(side,id,lot,"trowel",Vector3((-.83 if east else .773)+drift,.2485,-1.219),PI)
		2:
			_add(side,id,lot,"roof",Vector3(.5083,2.165,.775),PI)
			_add(side,id,lot,"saw",Vector3(-1.206+drift,0.,1.441),PI)
			if (seed_value>>7)%3!=0:
				_add(side,id,lot,"trowel",Vector3(-.833+other,.2485,.148),0.)


func _add(side: int,id: String,lot: Transform3D,task: String,feet: Vector3,yaw: float) -> void:
	var seed_value := str(id,"/",task,"/",lot.origin).hash()
	var world := lot*Transform3D(Basis(Vector3.UP,yaw),feet)
	var rate: float = {"spade":.349,"ram":.702,"trowel":.483,"peg":.789,
			"peg_low":.758,"saw":.811,"roof":.754}[task]
	var instance := {"id":id,"task":task,"feet":feet,"world":world,
		"offset":(seed_value%1193)/1193.,"tempo":rate*(.929+(seed_value>>8)%147*.001),
		"dye":((seed_value>>11)%113)/113.}
	_batches[side].append(instance)
	sound_sources.append(instance)


func _sync_time() -> void:
	var now: float = _traffic.elapsed
	if now==_clock:return
	_clock=now
	_finish.set_shader_parameter("seconds",now)


func _process(_delta: float) -> void:
	if is_visible_in_tree():_sync_time()
