extends SceneTree
## Rendering contract, using actual GLBs and the district's lighting and traffic.
## godot --headless --path . --script res://tests/quarters.gd
const District = preload("res://scenes/regions/district.gd")
var failures := 0
var checks := 0


func _initialize() -> void:
	call_deferred("run")


func expect(ok: bool, context: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(context)


func public_state(lots: Dictionary) -> Dictionary:
	return {"finished":{"town":"town"},"frozen":false,"jobs":[],"lots":lots,"idle":false}


func run() -> void:
	var cities: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/parcels.json"))
	for city in cities:
		var survey: Dictionary = cities[city]
		if survey.size()<2:continue
		var district = District.new()
		root.add_child(district)
		district.setup(city,survey)
		district.prepare_air()
		var q = district.quarters
		var ids := survey.keys()
		var a = ids[0]
		var b = ids[1]
		district.refresh(public_state({}))
		expect(not district.has_node("TownQuarters"),city+" empty landscape")
		var crowds: int = district.traffic.crowds.size()
		var walkers: int = district.traffic.folk.size()
		var lights: int = district.atmosphere.active_groups.size()
		var graph := 0
		for id in ids:graph += survey[id].adj.size()
		expect(q._links.size()*2==graph,city+" undirected street graph")
		district.show_lots({a:"house",b:"market"})
		expect(district.has_node("TrialLayout/AccessAndCourts"),city+" temporary streets")
		expect(not q.bounds(a).has_volume(),city+" draft cannot occlude deselection")
		expect(district.traffic.crowds.size()==crowds,city+" no draft traffic")
		var chosen: String = q._preview[a][0]
		var instance: int = q._draft_root.get_instance_id()
		district.show_lots({a:"house",b:"market"})
		expect(q._draft_root.get_instance_id()==instance,city+" unchanged draft cache")
		district.show_lots({})
		district.show_lots({a:"store"})
		expect(district.has_node("TrialLayout"),city+" redraw in same frame")
		district.show_lots({})
		var lots := {a:{"kind":"house","state":"plan"},b:{"state":"reserved"}}
		district.refresh(public_state(lots))
		expect(not district.has_node("TrialLayout"),city+" clear draft")
		expect(not district.has_node("TownQuarters/AccessAndCourts"),city+" plans leave ground intact")
		lots[a].state="work"
		for i in 3:
			lots[a].ratio = i/3.
			district.refresh(public_state(lots))
			expect(district.has_node("TownQuarters/qm_site_%d"%i),city+" progress "+str(i))
			expect(q.bounds(a).has_volume(),city+" construction picking")
			expect(district.atmosphere.active_groups.size()==lights+1,city+" site lamps")
			expect(district.traffic.crowds.size()==crowds+1,city+" builders")
		lots[a].state="stalled"
		district.refresh(public_state(lots))
		expect(district.has_node("TownQuarters/qm_stalled"),city+" stalled overlay")
		expect(district.has_node("TownQuarters/qm_site_2"),city+" stall retains frame")
		expect(district.atmosphere.active_groups.size()==lights,city+" idle lamps removed")
		expect(district.traffic.crowds.size()==crowds,city+" idle site empty")
		expect(district.traffic.folk.size()==walkers,city+" no orphan walker data")
		lots.clear()
		var kinds := ["house","market","store","workshop","wing"]
		for i in ids.size():
			lots[ids[i]] = {"state":"built","kind":kinds[i%5]}
		district.refresh(public_state(lots))
		expect(chosen==q._physical[a][0],city+" placed house matches draft")
		instance = q._solid_root.get_instance_id()
		district.refresh(public_state(lots.duplicate(true)))
		expect(q._solid_root.get_instance_id()==instance,city+" no rebuild on repeated tick")
		for id in ids:
			var box: AABB = q.bounds(id)
			expect(box.has_volume() and box.has_point(district.plot_point(id)+Vector3.UP*.34),city+" hit at "+id)
		for kind in kinds:
			var seen := {}
			for id in ids:
				var name: String = q._model(id,kind)
				seen[name] = true
				expect(district.meshes.has(name),city+" model present "+name)
			var count: int = {"house":6,"market":4,"store":4,"workshop":4,"wing":1}[kind]
			expect(seen.size()==count,city+" local silhouette range "+kind)
		district.refresh(public_state({}))
		district.refresh(public_state({a:{"state":"built","kind":"house"}}))
		expect(district.has_node("TownQuarters/qm_curb"),city+" curb without frame delay")
		district.refresh(public_state({}))
		expect(not district.has_node("TownQuarters"),city+" no abandoned batches")
		expect(district.traffic.folk.size()==walkers,city+" walker cleanup")
		expect(district.atmosphere.active_groups.size()==lights,city+" lighting cleanup")
		district.queue_free()
		await process_frame
	print("QUARTERS checks=",checks," failures=",failures)
	quit(1 if failures else 0)
