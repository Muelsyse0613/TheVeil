extends SceneTree
## Check short approaches against imported roads and the actual ground batch.
## godot --headless --path . --script res://tests/verges.gd

const District = preload("res://scenes/regions/district.gd")
const APPROACHES = {"F": 25, "A": 23, "B": 25, "C": 21, "K": 22}
const ROADS = {"F": 20, "A": 22, "B": 18, "C": 20, "K": 18}
const PAVED = 8
const GRAVEL = 19
const DIRT = 27
var checks := 0
var failures := 0
var visited := 0


func _initialize() -> void:
	call_deferred("run")


func expect(ok: bool, note: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(note)


func xz(p: Vector3) -> Vector2:
	return Vector2(p.x, p.z)


func signed_area(a: Vector3, b: Vector3, c: Vector3) -> float:
	return (b - a).cross(c - a).y


# Match the longitudinal end of each approach against the old city surfaces.
# A dirt road has gravel ruts, soil shoulders and an undulating crown.
func match_road(mesh: Mesh, cells: Dictionary, hits: Dictionary) -> void:
	for surface in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface)
		var pos: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var mat: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
		var idx: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		for i in range(0, idx.size(), 3):
			var material := roundi(mat[idx[i]].y * 32.0)
			if material != PAVED and material != GRAVEL and material != DIRT:
				continue
			var a := pos[idx[i]]
			var b := pos[idx[i + 1]]
			var c := pos[idx[i + 2]]
			var area := signed_area(a, b, c)
			if absf(area) < 0.00001:
				continue
			var lo := Vector2i(xz(a.min(b).min(c)).floor())
			var hi := Vector2i(xz(a.max(b).max(c)).floor())
			for x in range(lo.x, hi.x + 1):
				for z in range(lo.y, hi.y + 1):
					var cell := Vector2i(x, z)
					if not cells.has(cell):
						continue
					for p in cells[cell]:
						var u := signed_area(p, b, c) / area
						var v := signed_area(a, p, c) / area
						var w := 1.0 - u - v
						if minf(u, minf(v, w)) < -0.001:
							continue
						var height := a.y * u + b.y * v + c.y * w
						if absf(height - p.y) <= 0.068:
							hits[p] = true


func country_lane(zone,city: String) -> void:
	var g=zone.survey_ground()
	var view=Camera3D.new()
	root.add_child(view)
	view.projection=Camera3D.PROJECTION_ORTHOGONAL
	view.size=120.
	view.transform=Transform3D(Basis(Vector3.RIGHT,-PI*.5),Vector3(0.,90.,0.))
	var marks={}
	var sections=0
	var sampled=0
	# Use the imported triangles. Imported UV2 keeps the road profile apart
	# from the train motion codes and the gravel at the bottom of the river.
	var arrays=zone.meshes.site.surface_get_arrays(0)
	var uv:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV2]
	var pos:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var faces:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	for i in range(0,faces.size(),3):
		var tag=uv[faces[i]]
		if not roundi(tag.y*32.) in [GRAVEL,DIRT] or tag.x<.035 or tag.x>.93:continue
		sections+=1
		for j in 3:marks[roundi(uv[faces[i+j]].x*100.)]=true
		if i%7 or sampled>=32:continue
		var centre=(pos[faces[i]]+pos[faces[i+1]]+pos[faces[i+2]])/3.
		if g.sample(zone,view.unproject_position(centre),view)=="road":sampled+=1
	expect(sections>200,city+" dirt-road surface")
	expect(marks.size()==8,city+" edges, ruts and crown")
	expect(sampled==32,city+" carts above the natural ground")
	view.free()

func check_city(city: String, lots: Dictionary) -> void:
	var zone = District.new()
	root.add_child(zone)
	zone.setup(city, lots)
	zone.prepare_air()
	country_lane(zone,city)
	var routes: Dictionary = zone.quarters._approaches
	expect(routes.size() == APPROACHES[city], city + " measured approaches")
	var cells := {}
	var built := {}
	var direct := 0
	for id in lots:
		if lots[id].road:
			direct += 1
			expect(routes.has(id), city + id + " surveyed street connection")
		built[id] = {"state": "built", "kind": "house"}
		if not routes.has(id):
			continue
		var rows: Array = routes[id]
		expect(rows.size() == 9, city + id + " transverse samples")
		for i in rows.size():
			var row: Array = rows[i]
			expect(row.size() == 5, city + id + " longitudinal samples")
			var end: Vector3 = row.back()
			cells.get_or_add(Vector2i(xz(end).floor()), []).append(end)
			if i == 0:
				continue
			var prev: Array = rows[i-1]
			for j in range(1, row.size()):
				var first := signed_area(prev[j-1], prev[j], row[j])
				var second := signed_area(row[j], row[j-1], prev[j-1])
				expect(minf(first, second) > 0.00001, city + id + " unfolded ribbon")
	expect(direct == ROADS[city], city + " access count")
	zone.refresh({"finished": {"town":true}, "jobs":[], "lots":built, "frozen":false, "idle":true})
	var hits := {}
	for name in ["site", "done_town", "bay_hill", "pit_streets"]:
		if zone.meshes.has(name):
			match_road(zone.meshes[name], cells, hits)
	var ground := zone.get_node_or_null("TownQuarters/AccessAndCourts") as MeshInstance3D
	expect(ground != null, city + " generated access geometry")
	var rendered := {}
	if ground:
		var points: PackedVector3Array = ground.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		for point in points:
			rendered[point] = true
	for id in routes:
		var contact := 0
		for row in routes[id]:
			var end: Vector3 = row.back()
			expect(rendered.has(end), city + id + " actual mesh endpoint")
			if hits.has(end):
				contact += 1
		expect(contact >= 3, city + id + " no road at measured endpoint")
	print("VERGES ", city, " direct=", direct, " profiles=", routes.size())
	zone.free()
	visited += 1


func run() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/parcels.json"))
	for city in APPROACHES:
		check_city(city, data[city])
	expect(visited == APPROACHES.size(), "all districts checked")
	print("VERGES checks=", checks, " failures=", failures)
	quit(1 if failures else 0)
