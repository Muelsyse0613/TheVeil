extends RefCounted
## One survey and two independent views: paid-for works and a temporary draft.
## Local +Z is the street. Simulation IDs and survey IDs must never diverge.
const Blueprint = preload("res://art/shaders/quarter_plan.gdshader")
const KINDS = ["house","market","store","workshop","wing"]
const OPEN = ["work","stalled","built"]
const COBBLES = 8
const GRAVEL = 19
const EARTH = 27
const STONE = 17
const ROAD = 1.894
const EDGE = 2.272
# Place-dependent repertoires. First choices favour tall rentals at the docks,
# compact brick galleries near the mines and shallower farm cottages inland.
const HOUSES = {
	"F":[1,2,0,4,3,5],
	"A":[4,1,2,0,1,5,4,3],
	"B":[3,2,5,0,3,4,5,1],
	"C":[4,0,1,4,2,3,0,5],
	"K":[5,3,2,0,3,4,5,1],
}
const SHOPS = {
	"F":[1,2,0,3], "A":[0,1,3,2],
	"B":[3,2,1,0], "C":[1,3,0,2], "K":[2,3,1,0],
}
const WORKS = {
	"F":[0,1,2,3], "A":[1,0,3,2],
	"B":[3,2,1,0], "C":[0,3,1,2], "K":[2,3,0,1],
}
const SURVEY = "res://art/models/quarters.json"
const LIBRARY = "res://art/models/quarters.glb"

var zone
var plots := {}
var pitch := Vector2(5.8,4.65)
var anchors := {}
var drafts := ShaderMaterial.new()
var _pose := {}
var _street := {}
var _links := []
var _physical := {}
var _preview := {}
var _bounds := {}
var _solid_root: Node3D
var _draft_root: Node3D
var _light_group := ""
var _walkers := []
var _crowd: ShaderMaterial
var _surface: SurfaceTool


func setup(district, survey: Dictionary) -> void:
	zone = district
	plots = survey
	if plots.is_empty():return
	drafts.shader = Blueprint
	drafts.render_priority = 2
	var details = JSON.parse_string(FileAccess.get_file_as_string(SURVEY))
	anchors = details.anchors
	pitch = Vector2(details.pitch[0],details.pitch[1])
	zone._load_meshes(load(LIBRARY))
	for id in plots:
		var lot = plots[id]
		var sx: float = lot.w / pitch.x
		var sz: float = lot.d / pitch.y
		# Storeys scarcely change with depth. Plot size redistributes the court.
		var sy := clampf(sqrt(sx*sz),.827,1.063) * (.973 + str(id,zone.region).hash()%52*.001)
		var basis := Basis(Vector3.UP,lot.rot)*Basis.from_scale(Vector3(sx,sy,sz))
		_pose[id] = Transform3D(basis,Vector3(lot.x,lot.y+.064,lot.z))
		_street[id] = [_pose[id]*Vector3(-EDGE,-.015,ROAD),_pose[id]*Vector3(EDGE,-.015,ROAD)]
	for id in plots:
		for other in plots[id].adj:
			if id < other and plots.has(other):_connect(id,other)


func bounds(id: String) -> AABB:
	# Ephemeral models cannot catch a second click intended to erase a stroke.
	return _bounds.get(id,AABB())


func _model(id: String, kind: String) -> String:
	# The same building appears in its preview and after delivery, even on a
	# reloaded save. A stepped offset prevents identical streets on the next row.
	if kind=="wing":return "qm_wing_0"
	var serial := maxi(int(id.right(2))-1,0)
	var set_list: Dictionary = HOUSES if kind=="house" else (WORKS if kind=="workshop" else SHOPS)
	var styles: Array = set_list.get(zone.region,set_list.F)
	var zone_id: String = plots[id].zone
	var start := 0 if zone_id=="west" else str(zone_id,kind).hash()%styles.size()
	var i := (serial + start + floori(serial / float(styles.size()))) % styles.size()
	var style: int = styles[i]
	if kind=="store" and plots[id].quay and serial%2==0:style = 0
	return "qm_%s_%d"%[kind,style]


func refresh(lots: Dictionary, preview: Dictionary={}) -> void:
	if plots.is_empty():return
	var solid := {}
	var draft := {}
	for id in lots:
		if not plots.has(id):continue
		var lot = lots[id]
		var state: String = lot.get("state","")
		var kind: String = lot.get("kind","")
		if state == "built" and kind in KINDS:
			solid[id] = [_model(id,kind),"",true]
		elif state in ["work","stalled"]:
			var ratio: float = lot.get("ratio",0.)
			var stage := 0 if ratio<.3 else (1 if ratio<.65 else 2)
			solid[id] = ["qm_site_%d"%stage,"qm_stalled" if state=="stalled" else "qm_active",false]
		elif state in ["plan","reserved"]:
			solid[id] = ["qm_reserve" if state=="reserved" else "qm_plan","",false]
	for id in preview:
		if not plots.has(id) or not preview[id] in KINDS:continue
		if lots.get(id,{}).get("state","") in OPEN:continue
		draft[id] = [_model(id,preview[id]),"",true]
	var changed := solid != _physical
	if changed:
		_physical = solid
		_rebuild(false)
	if draft != _preview or (changed and not draft.is_empty()):
		_preview = draft
		_rebuild(true)


func _remove(root: Node3D) -> void:
	if not is_instance_valid(root):return
	# Removing now prevents a stale ghost or a double exposure in the next frame.
	root.get_parent().remove_child(root)
	root.queue_free()


func _reset_effects() -> void:
	if _light_group:
		zone.groups.erase(_light_group)
		zone.layout.props.group_lights.erase(_light_group)
		_light_group = ""
	if _crowd != null:
		zone.traffic.crowds.erase(_crowd)
		for row in _walkers:zone.traffic.folk.erase(row)
		_walkers.clear()
		_crowd = null
	_bounds.clear()


func _rebuild(ghost: bool) -> void:
	var source := _preview if ghost else _physical
	if ghost:
		_remove(_draft_root)
		_draft_root = null
	else:
		_reset_effects()
		_remove(_solid_root)
		_solid_root = null
	if source.is_empty():return
	var root := Node3D.new()
	if ghost:_draft_root = root
	else:_solid_root = root
	root.name = "TrialLayout" if ghost else "TownQuarters"
	zone.add_child(root)
	var batches := {}
	var lamps := []
	var smoke := []
	var walks := []
	var streets := {}
	var ids = source.keys()
	ids.sort()
	_surface = SurfaceTool.new()
	_surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for id in ids:
		var item: Array = source[id]
		var pose: Transform3D = _pose[id]
		for key in [item[0],item[1]]:
			if key == "":continue
			batches.get_or_add(key,[]).append(pose)
			if ghost:continue
			_add_anchors(lamps,anchors[key].lamps,pose)
			_add_anchors(smoke,anchors[key].steam,pose)
		if not item[2] and item[1] == "":continue # Survey marks only.
		streets[id] = true
		_yard(pose,id,item[2])
		var line: Array = _street[id]
		_lane(line[0],line[1],plots[id].d*.18,item[2],true)
		if item[2] and anchors.has("qm_curb"):
			batches.get_or_add("qm_curb",[]).append(pose)
		if plots[id].road:_apron(pose,id,item[2])
		if not ghost:
			_bounds[id] = pose * zone.meshes[item[0]].get_aabb()
			if item[1]!="qm_stalled":_walk(walks,line[0],line[1])
	for link in _links:
		var a: String = link[0]
		var b: String = link[1]
		if not (streets.has(a) or streets.has(b)):continue
		if not (_has_lane(a,ghost) and _has_lane(b,ghost)):continue
		var path: Array = link[2]
		var paved := _is_paved(a,ghost) and _is_paved(b,ghost)
		for j in range(1,path.size()):
			_lane(path[j-1],path[j],link[3],paved)
	for key in batches:
		_instances(root,key,batches[key],ghost)
	if streets:
		var ground := MeshInstance3D.new()
		ground.name = "AccessAndCourts"
		_surface.generate_tangents()
		ground.mesh = _surface.commit()
		ground.material_override = drafts if ghost else zone.paint
		ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(ground)
	_surface = null
	if not ghost:_effects(root,lamps,smoke,walks)


func _instances(root: Node3D, key: String, poses: Array, ghost: bool) -> void:
	var batch := MultiMeshInstance3D.new()
	var instances := MultiMesh.new()
	instances.mesh = zone.meshes[key]
	instances.transform_format = MultiMesh.TRANSFORM_3D
	instances.instance_count = poses.size()
	for i in poses.size():instances.set_instance_transform(i,poses[i])
	batch.multimesh = instances
	batch.name = key
	batch.material_override = drafts if ghost else zone.paint
	if ghost:batch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(batch)


func _add_anchors(group: Array, places: Array, pose: Transform3D) -> void:
	for p in places:
		var a := pose*Vector3(p[0],p[1],p[2])
		group.append([a.x,a.y,a.z,p[3]*pose.basis.y.length(),p[4]])


func _effects(root: Node3D, lamps: Array, smoke: Array, walks: Array) -> void:
	if zone.atmosphere:
		if lamps:
			# The street pools are rebaked by District.refresh/update_lights. Their
			# cache key changes on placement, not when a draft moves or time ticks.
			_light_group = "quarterlamps_%d"%lamps.hash()
			zone.groups[_light_group] = root
			zone.layout.props.get_or_add("group_lights",{})[_light_group] = lamps
			zone.atmosphere._billboards(root,lamps,zone.atmosphere.glows,1)
		if smoke:zone.atmosphere._billboards(root,smoke,zone.atmosphere.plumes,16)
	if zone.traffic and walks and zone.meshes.has("folk0"):
		var start: int = zone.traffic.folk.size()
		zone.traffic._crowd(walks,root)
		_crowd = zone.traffic.crowds.back()
		_walkers = zone.traffic.folk.slice(start)


func _walk(routes: Array, a: Vector3,b: Vector3) -> void:
	routes.append([a.x,a.y+.011,a.z,b.x,b.y+.011,b.z])


func _has_lane(id: String, ghost: bool) -> bool:
	if ghost and _preview.has(id):return true
	if not _physical.has(id):return false
	return _physical[id][2] or _physical[id][1]!=""

func _is_paved(id: String, ghost: bool) -> bool:
	return (ghost and _preview.has(id)) or (_physical.has(id) and _physical[id][2])


func _connect(a: String, b: String) -> void:
	# Lateral neighbours carry one continuous cross street. Back-to-back rows
	# share a narrower service alley which runs beside, never through, the yards.
	var pair := [a,b]
	var joins := []
	var width: float = minf(plots[a].d,plots[b].d)*.18
	for i in 2:
		var id: String = pair[i]
		var other: String = pair[1-i]
		var pose: Transform3D = _pose[id]
		var delta: Vector3 = pose.affine_inverse()*_pose[other].origin
		var sign_x := 1. if delta.x>=0. else -1.
		if absf(delta.z)>absf(delta.x):
			# Keep both ends of a rear passage on the same side in world space.
			if i==0:sign_x = 1.
			elif _pose[a].basis.x.dot(pose.basis.x)<0.:sign_x = -1.
			else:sign_x = 1.
		var branch := [_street[id][1 if sign_x>0. else 0]]
		if delta.z < -2.55:
			width = minf(width,.36)
			branch.append(pose*Vector3(sign_x*2.589,-.016,ROAD))
			branch.append(pose*Vector3(sign_x*2.589,-.019,-2.08))
		joins.append(branch)
	joins[1].reverse()
	var path: Array = joins[0]+joins[1]
	_links.append([a,b,path,width])


func _triangle(a: Vector3,b: Vector3,c: Vector3,col: Color,k: int) -> void:
	var normal := (b-a).cross(c-a)
	if normal.length_squared()<.0000001:return
	var verts := [a,b,c] if normal.y<0 else [a,c,b]
	if normal.y<0:normal = -normal
	_surface.set_normal(normal.normalized())
	_surface.set_color(col)
	_surface.set_uv2(Vector2(0.,k/32.))
	for p in verts:
		_surface.set_uv(Vector2(p.x,p.z)*(1.38 if k==COBBLES else 1.))
		_surface.add_vertex(p)


func _quad(a: Vector3,b: Vector3,c: Vector3,d: Vector3,col: Color,k: int) -> void:
	_triangle(a,b,c,col,k)
	_triangle(c,d,a,col,k)



func _yard(pose: Transform3D, id: String, built: bool) -> void:
	# Tread darkens under walls. The sloping gravel skirt intersects terrain at
	# irregular intervals. No surveying line is traced by the outline of a yard.
	var inner := [Vector3(-2.451,0,-2.054),Vector3(2.451,0,-2.054),
		Vector3(2.451,0,1.453),Vector3(-2.451,0,1.453)]
	var rng := RandomNumberGenerator.new()
	rng.seed = id.hash()
	var floor_color := Color("796e5b" if built else "6e533f").srgb_to_linear()
	var verge := Color("705f49" if built else "68543f").srgb_to_linear()
	if zone.region=="K":
		floor_color = floor_color.lerp(Color("955b42").srgb_to_linear(),.235)
		verge = Color("82523b").srgb_to_linear()
	var k := COBBLES if built else EARTH
	var widths := [-2.451,-2.241,2.238,2.451]
	var courses := [-2.054,-1.819,.794,1.019,1.453]
	for j in 4:
		var a: float = courses[j]
		var b: float = courses[j+1]
		for i in 3:
			var p: float = widths[i]
			var q: float = widths[i+1]
			var shade: float = [.839,.72,.81,1.0][j]
			if i!=1:shade = .899
			_quad(pose*Vector3(p,0,a),pose*Vector3(q,0,a),
				pose*Vector3(q,0,b),pose*Vector3(p,0,b),floor_color*shade,k)
	for side in 4:
		var a: Vector3 = inner[side]
		var b: Vector3 = inner[(side+1)%4]
		var end := Vector3(a.x*1.089,-.133,a.z*1.076)
		for j in 12:
			var p := a.lerp(b,j/12.)
			var q := a.lerp(b,(j+1)/12.)
			var edge := Vector3(q.x*1.089,-.133,q.z*1.076)
			if j!=11:
				edge.x *= rng.randf_range(.991,1.023)
				edge.z *= rng.randf_range(.99,1.019)
				edge.y = rng.randf_range(-.139,-.054)
			_quad(pose*p,pose*q,pose*edge,pose*end,verge*rng.randf_range(.83,1.078),GRAVEL)
			end = edge


func _apron(pose: Transform3D, id: String, paved: bool) -> void:
	# Gravel lip grading to the main road. The permanent way is slightly
	# higher, so this piece disappears under it without double paving.
	var rng := RandomNumberGenerator.new()
	rng.seed = id.hash()+883
	var earth := Color("736149" if paved else "71583e").srgb_to_linear()
	var end := Vector3(-2.47,-.13,2.43)
	for i in 14:
		var x := 4.55*(i/14.-.5)
		var q := x+4.55/14.
		var brink := Vector3(q,-.025,2.506+rng.randf_range(-.053,.089))
		if i==13:brink = Vector3(2.47,-.13,2.43)
		var a := pose*Vector3(x,-.038,2.21)
		var b := pose*Vector3(q,-.038,2.21)
		_quad(a,b,pose*brink,pose*end,earth*rng.randf_range(.901,1.039),GRAVEL)
		var lip := Vector3(0.,-.116,.242)
		_quad(pose*end,pose*brink,pose*(brink+lip),pose*(end+lip),earth*.837,EARTH)
		end = brink


func _lane(p: Vector3,q: Vector3,width: float,paved: bool,front: bool=false) -> void:
	var t := (q-p).normalized()
	if t.length_squared()<.01:return
	var side := t.cross(Vector3.UP).normalized()*width*.5
	var a := p-t*.009
	var b := q+t*.009
	if not front:
		a.y += .003
		b.y += .003
	var shoulder := Color("655442").srgb_to_linear()
	var bed := Color("827666" if paved else "7c6349").srgb_to_linear()
	var k := COBBLES if paved else GRAVEL
	# Crown, wheel tracks and outer courses belong to a single road surface.
	var sections := [-1.,-.84,-.61,-.466,.466,.61,.84,1.]
	var levels := [-.012,-.004,0.,.001,.001,0.,-.004,-.012]
	var paving := [.749,.923,.84,1.,.828,.927,.79]
	var tracks := [.719,.977,.528,.92,.556,.942,.751]
	for i in 7:
		var u: Vector3 = side*sections[i]+Vector3.UP*levels[i]
		var v: Vector3 = side*sections[i+1]+Vector3.UP*levels[i+1]
		var damp: float = paving[i] if paved else tracks[i]
		var stone := paved and (i==0 or i==6)
		_quad(a+u,b+u,b+v,a+v,bed*damp,STONE if stone else k)
	for s in [-1.,1.]:
		var edge: Vector3 = side*s-Vector3.UP*.012
		var lip: Vector3 = edge*1.18-Vector3.UP*.091
		_quad(a+edge,b+edge,b+lip,a+lip,shoulder,GRAVEL)
