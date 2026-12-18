extends SceneTree
## Native scene regression. No simulation, audio, display, input or save files.
## godot --headless --path . --script res://tests/land03.gd

const District = preload("res://scenes/regions/district.gd")
const COUNTS = {"F":45, "A":53, "B":46, "C":46, "K":48}
const HARVEST = ["valley_wheat", "valley_oats", "valley_fodder", "valley_roots"]
var checks := 0
var failures := 0


func _initialize() -> void:
	call_deferred("run")


func expect(ok: bool, note: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(note)


func published(lots := {}) -> Dictionary:
	return {"finished":{"town":true}, "jobs":[], "frozen":false, "idle":false, "lots":lots}


func visible_trees(zone) -> int:
	var count := 0
	for mesh in zone.land._stands:
		var batch: MultiMesh = zone.groups[""].get_node(NodePath(mesh)).multimesh
		var visible := batch.visible_instance_count
		if visible < 0:
			visible = batch.instance_count
		count += visible - int(zone.land._stands[mesh].base)
	return count


func survey(city: String, plots: Dictionary) -> void:
	expect(plots.size() == COUNTS[city], city + " parcel count")
	var reachable := []
	var deferred := 0
	for id in plots:
		var d = plots[id]
		expect(d.quay == (city == "F" and id == "R01"), city + id + " public easement")
		expect(d.ward != "" and d.zone in ["west", "east", "river"], city + id + " local name")
		expect(d.polygon.size() == d.heights.size(), city + id + " sampled contour")
		var poly := PackedVector2Array()
		for point in d.polygon:
			poly.append(Vector2(point[0], point[1]))
		for i in d.heights.size():
			expect(absf(d.heights[i] - d.y) <= .065, city + id + " level frontage")
		for corner in [Vector2(-1,-1), Vector2(1,-1), Vector2(1,1), Vector2(-1,1)]:
			var p: Vector2 = (corner * Vector2(d.w, d.d) * .47).rotated(-d.rot)
			p += Vector2(d.x, d.z)
			expect(Geometry2D.is_point_in_polygon(p,poly), city + id + " inner footprint")
		for other in d.adj:
			expect(plots.has(other) and id in plots[other].adj, city + id + " return route")
			var common := false
			var line = plots[other].polygon
			for i in d.polygon.size():
				for j in line.size():
					if d.polygon[i] == line[(j+1)%line.size()] and d.polygon[(i+1)%d.polygon.size()] == line[j]:
						common = true
			expect(common, city + id + " nonzero shared edge")
		if d.road:
			reachable.append(id)
		else:
			deferred += 1
	var cursor := 0
	while cursor < reachable.size():
		for other in plots[reachable[cursor]].adj:
			if other not in reachable:
				reachable.append(other)
		cursor += 1
	expect(deferred > 0 and reachable.size() == plots.size(), city + " connected outlying land")
	if city == "F":
		expect(plots.W01.road and plots.W03.road and plots.R01.road, "F opening permits")
		expect("W03" not in plots.W01.adj, "F two separate investments")
		expect("W02" in plots.W01.adj and "W05" in plots.W02.adj and "W04" in plots.W05.adj and "W01" in plots.W04.adj, "F circular frontage")


func clearance(city: String, plots: Dictionary) -> void:
	var zone = District.new()
	root.add_child(zone)
	zone.setup(city,plots)
	zone.refresh(published())
	for tag in zone.groups:
		expect("_block" not in tag, city + " old group " + tag)
	for field in [zone.points, zone.layout.props.get("boxes", {})]:
		for key in field:
			expect(not key.begins_with("block"), city + " old hit box " + key)
	var standing := visible_trees(zone)
	expect(standing > plots.size() * 3, city + " natural vegetation")
	var touched := {}
	for name in zone.land._stands:
		var stand = zone.land._stands[name]
		var n := 0
		for cohort in stand.cohorts:
			for id in cohort[0]:
				expect(plots.has(id) or (city == "F" and id == "@hill"), city + " known mask " + id)
				touched[id] = true
			n += int(cohort[1])
		expect(n == stand.poses.size(), city + " plant poses " + name)
	var built := {}
	for id in plots:
		expect(touched.has(id), city + id + " wild land")
		built[id] = {"state":"built", "kind":"house"}
	var idle := {"W01":{"state":"plan","kind":"house"}}
	if city == "F":
		idle["R01"] = {"state":"reserved"}
	zone.refresh(published(idle))
	expect(visible_trees(zone) == standing, city + " no felling on plan or reserve")
	zone.show_lots({"W01":"house"})
	var preview := visible_trees(zone)
	expect(preview < standing, city + " clear temporary footprint")
	zone.show_lots({})
	expect(visible_trees(zone) == standing, city + " cancel draft")
	for state in ["work", "stalled", "built"]:
		var message := published({"W01":{"kind":"house","state":state}})
		var copy := message.duplicate(true)
		zone.refresh(message)
		expect(message == copy, city + " read-only public data")
		expect(visible_trees(zone) == preview, city + " same clearance in " + state)
	zone.refresh(published(built))
	expect(visible_trees(zone) == 0, city + " no trees in any developed footprint")
	if city == "B":
		var original = JSON.parse_string(FileAccess.get_file_as_string("res://art/models/region_B.json"))
		for key in HARVEST:
			expect(zone.layout.instances[""][key].size() == original.instances[""][key].size(), "B crop count " + key)
	if city == "F":
		expect(zone.groups.bay_upper_lane.visible, "F high street after construction")
	zone.refresh(published())
	expect(visible_trees(zone) == standing, city + " repeated refresh restores all")
	if city == "F":
		expect(not zone.groups.bay_upper_lane.visible, "F no high street before access")
		expect(zone.groups.bay_pioneers0.visible and not zone.groups.bay_precinct.visible, "F founding cottages")
	print("LAND ",city," titles=",plots.size()," removable=",standing)
	zone.free()


func run() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/parcels.json"))
	for city in COUNTS:
		survey(city,data[city])
		clearance(city,data[city])
	print("LAND checks=",checks," failures=",failures)
	quit(1 if failures else 0)
