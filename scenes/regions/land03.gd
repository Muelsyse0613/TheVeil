extends RefCounted
## Parish land and standing trees. All masks are surveyed offline in land03.py.
## The permanent forest and the cuttable margin share one draw per species.
## Draft, construction and recovery use the same set of occupied parcel IDs.

var _district: Node3D
var _stands := {}
var _cleared := {}
var _hill_road := false


func _retired(key: String) -> bool:
	if key.begins_with("bay_pioneers"):
		return key != "bay_pioneers0"
	return key.begins_with("block") or key.get_slice("_", 1).begins_with("block")


func _remove_old_lots(layout: Dictionary, meshes: Dictionary) -> void:
	# The founding cottages are now permanent members of White Elm's old town.
	# Keep their original meadow until the charter takes effect.
	if layout.instances.has("bay_pioneers0"):
		layout.instances["bay_precinct"] = layout.instances.lot_block0
	for tab in [layout.instances, meshes]:
		for key in tab.keys():
			if _retired(key):
				tab.erase(key)
	layout.points = layout.points.filter(func(p): return not _retired(p[0]))
	for field in ["boxes", "group_lights", "group_steam", "group_walks",
			"group_rotors", "pavements", "roads", "cart_roads"]:
		var entries = layout.props.get(field)
		if entries is Dictionary:
			for key in entries.keys():
				if _retired(key):
					entries.erase(key)
	if layout.props.has("annexes"):
		layout.props.annexes = layout.props.annexes.filter(func(p): return not _retired(p[0]))


func setup(district: Node3D, plots: Dictionary) -> void:
	if plots.is_empty():
		return
	_district = district
	_remove_old_lots(district.layout, district.meshes)
	var path := "res://art/models/land03_%s.json" % district.region
	if not FileAccess.file_exists(path):
		return
	var forest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var corrections: Dictionary = forest.get("@roads", {})
	for table in corrections:
		if not district.layout.props.has(table):
			continue
		for fix in corrections[table]:
			var row: Array = district.layout.props[table][fix[0]][int(fix[1])]
			row[int(fix[2])] = fix[3]
	forest.erase("@roads")
	var pruning: Dictionary = forest.get("@pruning", {})
	for group in pruning:
		for fix in pruning[group]:
			var tree: Array = district.layout.instances[group][fix[0]][int(fix[1])]
			tree[3] = fix[2]
			tree[4] = fix[3]
	forest.erase("@pruning")
	var always: Dictionary = district.layout.instances[""]
	for key in forest:
		var series: Dictionary = forest[key]
		var poses: Array = always.get(key, [])
		var removed := {}
		for i in series.get("remove", []):
			removed[int(i)] = true
		var kept := []
		for i in poses.size():
			if not removed.has(i):
				kept.append(poses[i])
		kept.append_array(series.get("add", []))
		var base := kept.size()
		var cohorts := []
		var transforms: Array[Transform3D] = []
		for patch in series.get("stands", []):
			cohorts.append([patch[0], patch[1].size()])
			kept.append_array(patch[1])
			for a in patch[1]:
				var basis := Basis(Vector3.UP, a[3]).scaled(Vector3.ONE * a[4])
				transforms.append(Transform3D(basis, Vector3(a[0], a[1], a[2])))
		if not cohorts.is_empty():
			_stands[key] = {"base":base, "cohorts":cohorts, "poses":transforms, "batch":null}
		if kept.is_empty():
			always.erase(key)
		else:
			always[key] = kept


func refresh(occupied: Dictionary) -> void:
	if not is_instance_valid(_district):
		return
	var groups: Dictionary = _district.groups
	var uphill := false
	if groups.has("bay_precinct"):
		groups.bay_precinct.visible = not groups.done_town.visible
		groups.bay_pioneers0.visible = groups.done_town.visible
		if groups.done_town.visible:
			for key in ["farm", "mill"]:
				if key in _district.visible_projects or key in _district.site_jobs:
					uphill = true
			for id in _district.lots:
				if id in _district.plots and _district.plots[id].y > 2.0 and _district.lots[id].state in ["work", "stalled", "built"]:
					uphill = true
					break
		groups.bay_upper_lane.visible = uphill
	if uphill == _hill_road and _cleared.size() == occupied.size() and _cleared.has_all(occupied.keys()):
		return
	_hill_road = uphill
	_cleared.clear()
	for key in occupied:
		_cleared[key] = true
	for key in _stands:
		var stand: Dictionary = _stands[key]
		if stand.batch == null:
			stand.batch = groups[""].get_node(NodePath(key)).multimesh
		var batch: MultiMesh = stand.batch
		var visible: int = stand.base
		var src := 0
		for cohort in stand.cohorts:
			var felled := false
			for id in cohort[0]:
				if _cleared.has(id) or (id == "@hill" and uphill):
					felled = true
					break
			if not felled:
				for i in cohort[1]:
					batch.set_instance_transform(visible, stand.poses[src + i])
					visible += 1
			src += cohort[1]
		batch.visible_instance_count = visible
