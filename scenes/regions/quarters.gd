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
var _approaches := {}
var _physical := {}
var _preview := {}
var _bounds := {}
var _solid_root: Node3D
var _draft_root: Node3D
var _light_group := ""
var _walkers := []
var _crowd: ShaderMaterial
var _surface: SurfaceTool
var _has_ground := false
var _factories := {}
var _production := {}
var _angles := {}
var _shafts: ShaftBank
var _steam: MultiMeshInstance3D
var _models := {}
var _patina := {}


func setup(district, survey: Dictionary) -> void:
	zone = district
	plots = survey
	if plots.is_empty():return
	drafts.shader = Blueprint
	drafts.render_priority = 2
	var details = JSON.parse_string(FileAccess.get_file_as_string(SURVEY))
	anchors = details.anchors
	var ways: Dictionary = details.get("ways",{}).get(zone.region,{})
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
		var color: Color = {"F":Color(1.,.989,.963),"A":Color(.912,.944,.982),
				"B":Color(.992,.951,.879),"C":Color(.834,.845,.879),
				"K":Color(.986,.898,.814)}.get(zone.region,Color.WHITE)
		color *= .931 + str(id,zone.region,"glaze").hash()%73*.001
		color.a = 1.
		_patina[_pose[id].origin] = color
		_street[id] = [_pose[id]*Vector3(-EDGE,-.015,ROAD),_pose[id]*Vector3(EDGE,-.015,ROAD)]
		if ways.has(id):_approaches[id] = _profile(id,ways[id])
	var ids := plots.keys()
	ids.sort()
	for id in ids:
		_models[id] = {}
		for kind in KINDS:
			_models[id][kind] = _choose_model(id,kind)
		for other in plots[id].adj:
			if id < other and plots.has(other):_connect(id,other)


func bounds(id: String) -> AABB:
	# Ephemeral models cannot catch a second click intended to erase a stroke.
	return _bounds.get(id,AABB())


func _model(id: String, kind: String) -> String:
	return _models[id][kind]


func _choose_model(id: String, kind: String) -> String:
	# The same building appears in its preview and after delivery, even on a
	# reloaded save. A stepped offset prevents identical streets on the next row.
	if kind=="wing":return "qm_wing_0"
	var serial := maxi(int(id.right(2))-1,0)
	var set_list: Dictionary = HOUSES if kind=="house" else (WORKS if kind=="workshop" else SHOPS)
	var styles: Array = set_list.get(zone.region,set_list.F)
	var zone_id: String = plots[id].zone
	var start := 0 if zone_id=="west" else str(zone_id,kind).hash()%styles.size()
	var i := (serial + start + floori(serial / float(styles.size()))) % styles.size()
	if kind=="store" and plots[id].quay:return "qm_store_0"
	var neighbours := []
	for other in plots[id].adj:
		if _models.has(other):neighbours.append(_models[other][kind])
	for offset in styles.size():
		var key := "qm_%s_%d"%[kind,styles[(i+offset)%styles.size()]]
		if not key in neighbours:return key
	return "qm_%s_%d"%[kind,styles[i]]


static func phase(ratio:float)->int:
	return 0 if ratio<.3 else (1 if ratio<.65 else 2)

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
			var stage := phase(ratio)
			var opposite := (int(id.substr(1))%2)==1
			var gate := "qm_stalled" if state=="stalled" else "qm_active"
			solid[id] = ["qm_site_%d"%stage+("b" if opposite else ""),gate+("_b" if opposite else ""),false]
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
	_industry_activity()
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
	_factories.clear()
	_production.clear()
	_shafts = null
	_steam = null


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
	var shafts := []
	var active_sites := []
	var streets := {}
	var ids = source.keys()
	ids.sort()
	_surface = SurfaceTool.new()
	_surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	_surface.set_tangent(Plane(1.,0.,0.,-1.))
	_has_ground = false
	for id in ids:
		var item: Array = source[id]
		var pose: Transform3D = _pose[id]
		for key in [item[0],item[1]]:
			if key == "":continue
			batches.get_or_add(key,[]).append(pose)
			for r in anchors[key].get("shafts",[]):
				var centre := Vector3(r[0],r[1],r[2])
				var spindle := Transform3D(Basis(Vector3.UP,r[3]).scaled(Vector3.ONE*r[4]),centre)
				if ghost:batches.get_or_add("qm_flywheel",[]).append(pose*spindle)
				else:shafts.append([id,pose*spindle,r[5]])
			if ghost:continue
			_add_anchors(lamps,anchors[key].lamps,pose)
			if key.begins_with("qm_workshop"):
				_factories[id] = []
				_add_anchors(_factories[id],anchors[key].steam,pose)
			else:
				_add_anchors(smoke,anchors[key].steam,pose)
		if not item[2] and item[1] == "":continue # Survey marks only.
		streets[id] = true
		var line: Array = _street[id]
		batches.get_or_add("qm_curb" if item[2] else "qm_soil",[]).append(pose)
		if _approaches.has(id):_measured_apron(id,item[2])
		elif plots[id].road:_apron(pose,id,item[2])
		if not ghost:
			_bounds[id] = pose * zone.meshes[item[0]].get_aabb()
			if not item[1].begins_with("qm_stalled"):_walk(walks,line[0],line[1])
			if item[1] in ["qm_active","qm_active_b"]:
				active_sites.append([id,pose,int(item[0].trim_prefix("qm_site_").left(1)),item[1]=="qm_active_b"])
	for link in _links:
		var a: String = link[0]
		var b: String = link[1]
		if not (streets.has(a) or streets.has(b)):continue
		if not (_has_lane(a,ghost) and _has_lane(b,ghost)):continue
		var path: Array = link[2]
		var paved := _is_paved(a,ghost) and _is_paved(b,ghost)
		_passage(a,b,path,batches,paved)
		for j in range(1,path.size()):
			_lane(path[j-1],path[j],link[3],paved)
	for key in batches:
		_instances(root,key,batches[key],ghost)
	if _has_ground:
		var ground := MeshInstance3D.new()
		ground.name = "AccessAndCourts"
		ground.mesh = _surface.commit()
		ground.material_override = drafts if ghost else zone.paint
		ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(ground)
	_surface = null
	if not ghost:
		if active_sites and zone.traffic:
			var team=load("res://scenes/regions/quarter_crew.gd").new()
			root.add_child(team)
			team.setup(zone,active_sites)
		_install_shafts(root,shafts)
		_effects(root,lamps,smoke,walks)


func _instances(root: Node3D, key: String, poses: Array, ghost: bool) -> void:
	var batch := MultiMeshInstance3D.new()
	var instances := MultiMesh.new()
	instances.mesh = zone.meshes[key]
	instances.transform_format = MultiMesh.TRANSFORM_3D
	instances.use_colors = not ghost
	instances.instance_count = poses.size()
	for i in poses.size():
		var pose: Transform3D = poses[i]
		instances.set_instance_transform(i,pose)
		if not ghost:instances.set_instance_color(i,_patina.get(pose.origin,Color.WHITE))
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


## Work wheels take their clock from district traffic. The shaft stops in place
## at zero output and restarts from that angle, without advancing during pause.
class ShaftBank extends MultiMeshInstance3D:
	var traffic
	var positions := []
	var angles := {}
	var loads := {}
	var last := 0.

	func set_load(output: Dictionary) -> void:
		loads = output
		last = traffic.elapsed
		var turning := false
		for i in positions.size():
			var wheel: Array = positions[i]
			var id: String = wheel[0]
			if loads[id]>0:turning = true
			if not angles.has(id):angles[id] = id.hash()%53*.105
			multimesh.set_instance_transform(i,wheel[1]*Transform3D(Basis(Vector3.BACK,angles[id]),Vector3.ZERO))
		set_process(turning)

	func _process(_delta: float) -> void:
		var dt: float = clampf(traffic.elapsed-last,0.,.1)
		last = traffic.elapsed
		if dt<=0. or not is_visible_in_tree():return
		for i in positions.size():
			var wheel: Array = positions[i]
			var id: String = wheel[0]
			var load_factor: float = loads[id]*.01
			if load_factor<=0.:continue
			angles[id] = fposmod(angles[id] + dt*wheel[2]*load_factor,TAU)
			multimesh.set_instance_transform(i,wheel[1]*Transform3D(Basis(Vector3.BACK,angles[id]),Vector3.ZERO))


func _install_shafts(root: Node3D, items: Array) -> void:
	if items.is_empty() or not zone.traffic:return
	_shafts = ShaftBank.new()
	_shafts.name = "PowerShafts"
	_shafts.material_override = zone.paint
	_shafts.multimesh = MultiMesh.new()
	_shafts.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	_shafts.multimesh.mesh = zone.meshes["qm_flywheel"]
	_shafts.multimesh.instance_count = items.size()
	_shafts.traffic = zone.traffic
	_shafts.angles = _angles
	_shafts.positions = items
	root.add_child(_shafts)


func _industry_activity() -> void:
	if _factories.is_empty() or not zone.traffic:return
	var public: Dictionary = zone.traffic.public
	var actual := public.has("staff_lots")
	var values: Dictionary = public.get("staff_lots",{})
	var output := {}
	for id in _factories:
		var percent := clampi(int(values.get(id,{}).get("output",0)),0,100)
		# Isolated art tests can run without a monthly report. In a game an
		# empty entry means a newly opened or unstaffed shop, still without fuel.
		if not actual:percent = 0 if public.get("idle",false) else 100
		output[id] = percent
	if _production == output:return
	_production = output
	if _shafts != null:_shafts.set_load(output)
	if not zone.atmosphere:return
	_remove(_steam)
	_steam = null
	var vents := []
	for id in _factories:
		if output[id]==0:continue
		var fraction: float = output[id]*.01
		for p in _factories[id]:
			vents.append([p[0],p[1],p[2],p[3]*(.57+.43*fraction),p[4]*sqrt(fraction)])
	if vents:
		_steam = zone.atmosphere._billboards(_solid_root,vents,zone.atmosphere.plumes,19)
		_steam.name = "WorkshopVapour"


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


func _street_edge(id: String, other: String) -> Array:
	# Endpoints run parallel to the shared plot boundary. The paved court ends
	# under the lip of this strip rather than spilling into the neighbouring lot.
	var pose: Transform3D = _pose[id]
	var delta: Vector3 = pose.affine_inverse()*_pose[other].origin
	if absf(delta.x)>absf(delta.z):
		var side := 2.417 if delta.x>=0. else -2.417
		return [pose*Vector3(side,-.008,-2.067), pose*Vector3(side,-.008,1.628)]
	var rear := -2.016 if delta.z<0. else 2.222
	return [pose*Vector3(-2.459,-.011,rear), pose*Vector3(2.459,-.011,rear)]


func _passage(a: String,b: String,track: Array,batches: Dictionary,paved: bool) -> void:
	var left := _street_edge(a,b)
	var right := _street_edge(b,a)
	if (left[1]-left[0]).dot(right[1]-right[0])<0.:right.reverse()
	var base := Color("776c58" if paved else "6c5843").srgb_to_linear()
	# Short courses with darker drainage channels under both party walls.
	for i in 5:
		var l0: Vector3 = left[0].lerp(left[1],i*.2)
		var l1: Vector3 = left[0].lerp(left[1],i*.2+.2)
		var r0: Vector3 = right[0].lerp(right[1],i*.2)
		var r1: Vector3 = right[0].lerp(right[1],i*.2+.2)
		var n0 := l0.lerp(r0,.16)-Vector3.UP*.008
		var n1 := l1.lerp(r1,.16)-Vector3.UP*.008
		var f0 := l0.lerp(r0,.84)-Vector3.UP*.008
		var f1 := l1.lerp(r1,.84)-Vector3.UP*.008
		var shade := .85+.071*((i+a.hash())%3)
		_quad(l0,l1,n1,n0,base*.61,GRAVEL)
		_quad(n0,n1,f1,f0,base*shade,COBBLES if paved else EARTH)
		_quad(f0,f1,r1,r0,base*.67,GRAVEL)
	if track.size()!=2:return
	if _approaches.has(a) and _approaches.has(b):_shared_verge(a,b,paved)
	if not paved:return
	# A lantern keeper's ashbin or a stack of firewood hugs the wall. Narrow
	# openings stay clear. The middle of a back passage is always passable.
	var seed := str(zone.region,a,b).hash()
	var t := .264 + .13*(seed%4)
	var l: Vector3 = left[0].lerp(left[1],t)
	var r: Vector3 = right[0].lerp(right[1],t)
	var span := l.distance_to(r)
	if span<.573:return
	if seed%2==1:
		var v := l
		l = r
		r = v
	var u := l.lerp(r,minf(.32,.176/span))
	u.y -= .008
	var axis := (r-l).normalized()
	var size := clampf(span*.939,.649,.923)
	var oriented := Basis(Vector3.UP,atan2(-axis.z,axis.x)).scaled(Vector3.ONE*size)
	var key := "qm_alley_%d"%(floori(seed/7.)%4)
	if anchors.has(key):batches.get_or_add(key,[]).append(Transform3D(oriented,u))


func _profile(id: String, measurements: Array) -> Array:
	# The approach follows the as-built terrain on the uncut side of the plot.
	# Profile samples are unscaled distances from the plot centre, in scene units.
	var lot = plots[id]
	var ground := Vector3(lot.x,lot.y,lot.z)
	var basis := Basis(Vector3.UP,lot.rot)
	var points := []
	for i in measurements.size():
		var row := [_pose[id]*Vector3((i-4)*.5626,-.034,2.219)]
		for sample in measurements[i]:
			row.append(ground+basis*Vector3(sample[0],sample[1],sample[2]))
		points.append(row)
	return points


func _measured_apron(id: String, paved: bool) -> void:
	var stone := Color("887963" if paved else "715d45").srgb_to_linear()
	if zone.region=="K":stone=stone.lerp(Color("995d47").srgb_to_linear(),.26)
	var points: Array = _approaches[id]
	var previous := []
	var basis := Basis(Vector3.UP,plots[id].rot)
	for i in points.size():
		var row: Array = points[i]
		for j in range(1,row.size()):
			if i!=0:
				var value: float = [.742,.914,.774,1.008,.997,.796,.919,.747][i-1]
				var material := COBBLES if paved and j==1 and i>1 and i<8 else GRAVEL
				_quad(previous[j-1],previous[j],row[j],row[j-1],stone*value,material)
			if i==0 or i==points.size()-1:
				var edge := basis*Vector3(-.117 if i==0 else .117,-.083,0)
				_quad(row[j-1],row[j],row[j]+edge,row[j-1]+edge,stone*.746,EARTH)
		previous = row


func _shared_verge(a: String,b: String,paved: bool) -> void:
	# Joined frontages wear the same shoulder flat. Isolated approaches remain
	# tapered and the herbaceous strip is left in place beside unworked land.
	var left: Transform3D = _pose[a]
	var right: Transform3D = _pose[b]
	if left.basis.z.normalized().dot(right.basis.z.normalized())<.95:return
	var side := left.basis.x.dot(right.origin-left.origin)>0.
	var u: Array = _approaches[a][-1 if side else 0]
	var v: Array = _approaches[b][0 if side else -1]
	if u.back().distance_to(v.back())>2.65 or absf(u.back().y-v.back().y)>.25:return
	var apron := Color("7d715c" if paved else "755941").srgb_to_linear()
	for j in range(1,u.size()):
		_quad(u[j-1],u[j],v[j],v[j-1],apron*[.894,.948,.919,.879][j-1],GRAVEL)


func _quad(a: Vector3,b: Vector3,c: Vector3,d: Vector3,col: Color,k: int) -> void:
	var normal := (b-a).cross(d-a)
	if normal.length_squared()<.0000001:return
	_has_ground = true
	var reversed := normal.y>0
	if not reversed:normal = -normal
	_surface.set_normal(normal.normalized())
	_surface.set_color(col)
	_surface.set_uv2(Vector2(0.,k/32.))
	var density := 1.38 if k==COBBLES else 1.
	if reversed:
		var u := b
		b=d
		d=u
	_surface.set_uv(Vector2(a.x,a.z)*density)
	_surface.add_vertex(a)
	_surface.set_uv(Vector2(b.x,b.z)*density)
	_surface.add_vertex(b)
	_surface.set_uv(Vector2(c.x,c.z)*density)
	_surface.add_vertex(c)
	_surface.set_uv(Vector2(c.x,c.z)*density)
	_surface.add_vertex(c)
	_surface.set_uv(Vector2(d.x,d.z)*density)
	_surface.add_vertex(d)
	_surface.set_uv(Vector2(a.x,a.z)*density)
	_surface.add_vertex(a)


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


func _lane(p: Vector3,q: Vector3,width: float,paved: bool) -> void:
	var t := (q-p).normalized()
	if t.length_squared()<.01:return
	var side := t.cross(Vector3.UP).normalized()*width*.5
	var a := p-t*.009
	var b := q+t*.009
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
