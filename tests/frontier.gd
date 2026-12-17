extends SceneTree
## Seven independent 3D districts, using the actual project layers and picking.
## Godot 4.8, after import: godot --headless --script res://tests/frontier.gd
const District = preload("res://scenes/regions/district.gd")
const Maps = preload("res://scenes/maps.gd")
const STORES = ["camp", "granary", "bunker"]
const EXTRA = {
	"G": ["bridge"], "H": ["farm", "ferry"], "I": ["station"],
	"J": ["observatory"], "K": ["mine", "town", "mill", "depot"],
	"L": ["station"], "M": ["station"]
}
const MARKS = {
	"G": ["tollhouse", "wayhouse"], "H": ["sluice"],
	"I": ["rampart", "gallery", "beacon"], "J": ["armillary", "span"],
	"K": ["turnpike", "kiln"], "L": ["lighthouse", "causeway", "foghorn"],
	"M": ["customs", "quay", "semaphore"]
}
const LEASES = ["house", "market", "store"]
var checks := 0
var errors := 0
var vp := SubViewport.new()
var camera := Camera3D.new()
var zone
var region: String

func _initialize():
	call_deferred("run")

func check(ok: bool, what: String):
	checks += 1
	if not ok:
		errors += 1
		print("FRONTIER failure ", region, " ", what)

func shown(tag: String) -> bool:
	return zone.groups.has(tag) and zone.groups[tag].is_visible_in_tree()

func inventory() -> Array:
	var result = STORES + EXTRA[region]
	if region == "K":
		for i in 6:
			result.append("block" + str(i))
	return result

func contract():
	var props: Dictionary = zone.layout.props
	check(props.view.size() == 5 and props.view[3] >= 12 and props.view[3] <= 62, "usable starting camera")
	var site: AABB = zone.meshes.site.get_aabb()
	check(site.size.x > 180 and site.size.z > 180 and site.size.y > 1, "full relief")
	check(zone.points.size() == props.boxes.size(), "one volume per named site")
	for key in inventory() + MARKS[region]:
		check(zone.points.has(key) and props.boxes.has(key), "missing target " + key)
		if key not in zone.points:
			continue
		var b: AABB = Maps.bounds(zone, key)
		check(b.is_finite() and b.has_volume() and b.has_point(zone.points[key]), "valid box " + key)
	for key in MARKS[region]:
		check(not props.landmarks.get(key, "").is_empty(), "landmark name " + key)
	check(zone.find_children("*", "Label3D", true, false).is_empty(), "no floating nameplates")
	for group in zone.layout.instances:
		for name in zone.layout.instances[group]:
			if name not in zone.meshes or zone.meshes[name].get_surface_count() == 0:
				check(false, "missing mesh " + name)
	for table in ["group_lights", "group_steam", "group_walks", "group_rotors"]:
		for tag in props.get(table, {}):
			check(tag in zone.groups and not props[table][tag].is_empty(), table + " parent " + tag)
	for key in inventory():
		check(zone.groups.has("work_" + key), "construction layer " + key)
		check(zone.groups.has("lot_" + key) or zone.groups.has("old_" + key), "old site " + key)
		if key.begins_with("block"):
			for kind in LEASES:
				check(zone.groups.has("done_" + key + "_" + kind), "finished " + key + " " + kind)
		else:
			check(zone.groups.has("done_" + key), "finished " + key)
	for tag in props.get("group_rotors", {}):
		for wheel in props.group_rotors[tag]:
			check(wheel[0] in zone.meshes and wheel.size() == 7 and wheel[5] > 0 and wheel[6] != 0,
				"rotor payload " + tag)

func apply(finished: Dictionary, jobs := [], frozen := false, idle := false):
	var state = {"finished": finished, "jobs": jobs, "frozen": frozen, "idle": idle}
	var previous = state.duplicate(true)
	zone.refresh(state)
	check(previous == state, "view must not mutate published data")
	var light_groups := []
	for tag in zone.layout.props.group_lights:
		if shown(tag):
			light_groups.append(tag)
	check(zone.atmosphere.active_groups == light_groups, "yard lights follow construction")
	zone.traffic.animate(.063, .41, 1.)
	for key in MARKS[region]:
		if not zone.allows(key):
			check(false, "hidden landmark " + key)
	if region == "H":
		check(shown("floes_H") == frozen, "river cover follows closure")

func single_projects():
	apply({})
	for key in inventory():
		var existing = key in ["town", "camp", "station", "ferry", "farm", "observatory", "mine", "bridge"]
		check(zone.allows(key) == existing, "vacant selection " + key)
		check(shown("old_" + key) or shown("lot_" + key), "vacant or disused " + key)
		check(not shown("work_" + key) and not shown("done_" + key), "no finished building " + key)
	# Test jobs one at a time. A new job must leave every previous site standing.
	var built := {}
	for key in STORES + EXTRA[region]:
		apply(built, [key])
		check(shown("work_" + key) and not shown("done_" + key) and not shown("lot_" + key), "job appears " + key)
		check(zone.allows(key), "selectable works " + key)
		for other in built:
			check(shown("done_" + other) and not shown("work_" + other), "preserve " + other + " while building " + key)
		built[key] = true
		apply(built)
		check(shown("done_" + key) and not shown("old_" + key) and not shown("work_" + key)
			and not shown("lot_" + key), "handover " + key)
		check(zone.allows(key), "selectable project " + key)
	apply({})
	for key in built:
		check(not shown("done_" + key), "clear on reload " + key)

func repair():
	apply({})
	check(shown("old_bridge") and not shown("done_temp") and not zone.allows("temp"), "broken long bridge")
	apply({"temp": true})
	check(shown("done_temp") and shown("old_bridge") and zone.allows("temp"), "temporary crossing")
	picks(["temp"], "emergency")
	apply({"temp": true}, ["bridge"])
	check(shown("old_bridge") and shown("work_bridge") and shown("done_temp"), "build over provisional crossing")
	apply({"bridge": true})
	check(shown("done_bridge") and not shown("old_bridge") and not shown("done_temp"), "permanent bridge")
	apply({"camp": true})
	check(shown("old_bridge") and not shown("done_bridge") and not shown("done_temp"), "reload without repairs")

func harvest():
	apply({"farm": true, "ferry": true})
	check(zone.groups.floes_H.material_override != zone.paint, "independent ice material")
	check(not shown("old_ferry") and shown("done_ferry"), "old piles cleared")
	apply({"farm": true, "ferry": true}, [], true)
	check(shown("done_farm") and shown("done_ferry"), "frozen landing still has a moored punt and farm")
	apply({}, [], true)
	check(shown("old_ferry") and not shown("done_ferry"), "before completion in winter")
	apply({})
	check(not shown("floes_H") and shown("old_ferry"), "thaw")

func blocks():
	# The first households of a charter have homes even before the first
	# independent street is assigned. They use the secondary building picker.
	var homes := []
	for token in zone.buildings:
		var entry: Dictionary = zone.buildings[token]
		if entry.group == "done_town" and entry.kind == "street":
			homes.append(token)
	check(homes.size() == 2, "two starter terraces")
	for stage in 3:
		apply({"town": true} if stage == 2 else {}, ["town"] if stage == 1 else [])
		for token in homes:
			var point: Vector3 = Maps.bounds(zone, token).get_center()
			pose(point, 12., .24)
			var found := Maps.pick(camera.unproject_position(point), zone, camera)
			check((found == token) == (stage == 2), "starter household phase %d %s" % [stage, token])
		for i in 6:
			check(shown("lot_block" + str(i)), "charter retains all six sites")
	for shift in 3:
		var built = {"camp": true, "mine": true, "town": true}
		for i in 6:
			var key = "block" + str(i)
			apply(built, [key])
			check(shown("work_" + key) and not shown("lot_" + key) and zone.allows(key), "clear lot " + key)
			for lease in LEASES:
				check(not shown("done_" + key + "_" + lease), "no premature " + lease + " " + key)
			built[key] = LEASES[(i + shift) % 3]
			apply(built)
			check(not shown("work_" + key) and zone.allows(key), "commissioned " + key)
			for j in 6:
				var row = "block" + str(j)
				var active := []
				for kind in LEASES:
					if shown("done_" + row + "_" + kind):
						active.append(kind)
				var expected = [built[row]] if j <= i else []
				check(active == expected and shown("lot_" + row) == (j > i),
					"lease order %d/%d %s active %s" % [shift, i, row, active])
		apply({})
		for i in 6:
			var key = "block" + str(i)
			check(shown("lot_" + key) and not zone.allows(key), "undeveloped on reload " + key)

func machines():
	apply({})
	check(not zone.traffic.gear.is_empty(), "turning gear registered")
	var expected := 0
	var records: Dictionary = zone.layout.props.get("group_rotors", {})
	var drives := ["done_farm"] if region == "H" else ["done_mine", "done_mill"]
	for tag in drives:
		check(not records.get(tag, []).is_empty(), "missing mechanism " + tag)
	for key in records:
		expected += records[key].size()
	check(zone.traffic.gear.size() == expected, "one instance per mechanism")
	for g in zone.traffic.gear:
		check(not g[0].is_visible_in_tree(), "no isolated wheels before commissioning")
	for tag in records:
		var built := {}
		built[tag.trim_prefix("done_")] = true
		apply(built)
		var visible := 0
		for g in zone.traffic.gear:
			if g[0].is_visible_in_tree():
				visible += 1
				var angle: float = g[0].rotation.z
				zone.traffic.animate(.179, .32, 1.)
				check(is_finite(g[0].rotation.z) and absf(angle - g[0].rotation.z) > .001,
					"spindle turns " + tag)
		check(visible == records[tag].size(), "no machinery from neighbouring job " + tag)
	# The market may halt a coal-fired engine. Record shaft angles across a
	# prolonged shortage and resume without replaying the stopped interval.
	var complete := {}
	for tag in records:
		complete[tag.trim_prefix("done_")] = true
	apply(complete)
	var start := []
	for g in zone.traffic.gear:
		start.append(g[0].rotation.z)
	apply(complete, [], false, true)
	zone.traffic.animate(3.145, .4, 1.)
	var paused := []
	for i in zone.traffic.gear.size():
		var g = zone.traffic.gear[i]
		var a: float = g[0].rotation.z
		paused.append(a)
		check(g[0].is_visible_in_tree(), "stopping does not demolish a drive")
		if g[0].get_parent() == zone.groups.get("done_mill"):
			check(absf(angle_difference(start[i], a)) < .0001, "flywheel parks at its last angle")
		else:
			check(absf(angle_difference(start[i], a)) > .1, "mine and irrigation independent of factory fuel")
	apply(complete)
	for i in zone.traffic.gear.size():
		var g = zone.traffic.gear[i]
		var travel := angle_difference(paused[i], g[0].rotation.z)
		check(absf(travel - .063 * g[1]) < .0001, "restart at correct speed without a jump")

func stacks():
	# Reuse the same visible groups throughout. A fuel shortage changes
	# production even if the scene does not need a new lighting map.
	var finished = {"mill": true, "mine": true, "camp": true, "town": true,
		"bunker": true, "block0": "house"}
	var smoke := {}
	for tag in ["done_mill", "done_mine", "done_camp", "done_town", "done_bunker", "done_block0_house"]:
		for child in zone.groups[tag].get_children():
			if child is MultiMeshInstance3D and child.material_override == zone.atmosphere.plumes:
				smoke[tag] = child
		check(smoke.has(tag), "plume group " + tag)
	if not smoke.has("done_mill"):
		return
	for stopped in [true, false, true, false]:
		apply(finished, [], false, stopped)
		check(shown("done_mill"), "fuel status leaves the engine house in place")
		for tag in smoke:
			check(smoke[tag].is_visible_in_tree() == (not stopped or tag != "done_mill"),
				"smoke follows factory activity " + tag)
	apply({}, ["mill"])
	check(not smoke.done_mill.is_visible_in_tree(), "no smoke from an unfinished engine house")

func pose(origin: Vector3, size: float, angle: float):
	var axes := Basis(Vector3.UP, angle) * Basis(Vector3.RIGHT, deg_to_rad(-38.))
	camera.transform = Transform3D(axes, origin + axes.z * 82.)
	camera.size = size

func picks(targets: Array, context: String):
	var view: Array = zone.layout.props.view
	var centre := Vector3(view[0], view[1], view[2])
	for size in [Vector2i(1280, 800), Vector2i(1920, 1080)]:
		vp.size = size
		for key in targets:
			if key not in zone.points:
				continue
			var target: Vector3 = zone.points[key]
			pose(centre, view[3], view[4])
			var pixel := camera.unproject_position(target)
			var frame := Rect2(Vector2.ZERO, Vector2(size))
			check(frame.has_point(pixel), "%s %s off screen %s" % [context, key, size])
			var found: String = Maps.pick(pixel, zone, camera)
			check(found == key, "%s overview %s picked %s at %s" % [context, key, found, size])
			pose(target, 12., -.24)
			found = Maps.pick(camera.unproject_position(target), zone, camera)
			check(found == key, "%s close %s picked %s at %s" % [context, key, found, size])

func selection():
	apply({})
	var existing := []
	for key in zone.points:
		if zone.allows(key):
			existing.append(key)
	picks(existing, "before")
	var built := {}
	for key in inventory():
		built[key] = LEASES[int(key.right(1)) % 3] if key.begins_with("block") else true
	apply(built)
	picks(inventory() + MARKS[region], "after")
	zone.atmosphere.animate(.06, 1, .3, 1, "night", true, 1., true)
	check(zone.atmosphere.lamps > .5 and zone.atmosphere.snow > .5, "winter and gas lamps")
	zone.atmosphere.animate(.06, 7, .3, 0, "day", true, 1., true)
	check(zone.atmosphere.lamps < .05 and zone.atmosphere.snow < .01, "summer daylight")

func run():
	vp.own_world_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	vp.size = Vector2i(1440, 900)
	root.add_child(vp)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.far = 260.
	vp.add_child(camera)
	camera.current = true
	for id in EXTRA:
		region = id
		zone = District.new()
		vp.add_child(zone)
		zone.setup(region)
		zone.optics.setup(camera, zone, 0)
		zone.prepare_air()
		contract()
		single_projects()
		if region == "G":
			repair()
		if region == "H":
			harvest()
		if region == "K":
			blocks()
			stacks()
		if region in ["H", "K"]:
			machines()
		selection()
		zone.free()
	vp.free()
	print("FRONTIER districts=%d checks=%d errors=%d" % [EXTRA.size(), checks, errors])
	quit(int(errors > 0))
