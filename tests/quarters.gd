extends SceneTree
## Rendering contract, using actual GLBs and the district's lighting and traffic.
## godot --headless --path . --script res://tests/quarters.gd
const District = preload("res://scenes/regions/district.gd")
var failures := 0
var checks := 0


func _initialize() -> void:
	call_deferred("review" if "--stills" in OS.get_cmdline_user_args() else "run")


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
		expect(not district.has_node("TownQuarters/qm_soil"),city+" survey does not disturb grass")
		expect(not district.has_node("TownQuarters/qm_curb"),city+" reservation has no paving")
		lots[a].state="work"
		var mirror := (int(a.substr(1))%2)==1
		var side := "b" if mirror else ""
		for i in 3:
			lots[a].ratio = i/3.
			district.refresh(public_state(lots))
			expect(district.has_node("TownQuarters/qm_site_%d"%i+side),city+" progress "+str(i))
			expect(q.bounds(a).has_volume(),city+" construction picking")
			expect(district.has_node("TownQuarters/qm_soil"),city+" work tracks at stage "+str(i))
			expect(not district.has_node("TownQuarters/qm_curb"),city+" pavement too early at stage "+str(i))
			expect(district.atmosphere.active_groups.size()==lights+1,city+" site lamps")
			expect(district.traffic.crowds.size()==crowds+1,city+" builders")
		lots[b]={"state":"work","kind":"house","ratio":.72}
		district.refresh(public_state(lots))
		expect(q._physical[a][0]!=q._physical[b][0],city+" adjacent work types differ")
		expect(q._physical[a][1]!=q._physical[b][1],city+" gate and supply variation")
		lots.erase(b)
		lots[a].state="stalled"
		district.refresh(public_state(lots))
		expect(district.has_node("TownQuarters/qm_stalled"+("_b" if mirror else "")),city+" stalled overlay")
		expect(district.has_node("TownQuarters/qm_site_2"+side),city+" stall retains frame")
		expect(district.atmosphere.active_groups.size()==lights,city+" idle lamps removed")
		expect(district.traffic.crowds.size()==crowds,city+" idle site empty")
		expect(district.traffic.folk.size()==walkers,city+" no orphan walker data")
		lots.clear()
		var kinds := ["house","market","store","workshop","wing"]
		for i in ids.size():
			lots[ids[i]] = {"state":"built","kind":kinds[i%5]}
		district.refresh(public_state(lots))
		expect(chosen==q._physical[a][0],city+" placed house matches draft")
		var pavement = district.get_node_or_null("TownQuarters/qm_curb")
		expect(pavement!=null and pavement.multimesh.instance_count==lots.size(),city+" single batch of paved courts")
		expect(not district.has_node("TownQuarters/qm_soil"),city+" finished streets have no soil tracks")
		district.show_lots({a:"workshop"})
		expect(not district.has_node("TrialLayout"),city+" completed buildings cannot be overpainted")
		instance = q._solid_root.get_instance_id()
		district.refresh(public_state(lots.duplicate(true)))
		expect(q._solid_root.get_instance_id()==instance,city+" no rebuild on repeated tick")
		for id in ids:
			var box: AABB = q.bounds(id)
			expect(box.has_volume() and box.has_point(district.plot_point(id)+Vector3.UP*.34),city+" hit at "+id)
		var report := public_state({a:{"kind":"workshop","state":"built"}})
		report.staff_lots = {}
		district.refresh(report)
		var building: int = q._solid_root.get_instance_id()
		expect(q._shafts!=null,city+" workshop drive installed")
		expect(not is_instance_valid(q._steam),city+" no output without labour")
		var still: float = q._angles[a]
		district.traffic.elapsed += .05
		q._shafts._process(.05)
		expect(is_equal_approx(still,q._angles[a]),city+" flywheel stopped")
		report.staff_lots[a] = {"output":47}
		district.refresh(report)
		expect(q._production[a]==47 and is_instance_valid(q._steam),city+" partial operation")
		district.traffic.elapsed += .05
		q._shafts._process(.05)
		var first: float = angle_difference(still,q._angles[a])
		expect(absf(first)>.001,city+" flywheel starts")
		still = q._angles[a]
		report.staff_lots[a].output = 100
		district.refresh(report)
		district.traffic.elapsed += .05
		q._shafts._process(.05)
		var second: float = angle_difference(still,q._angles[a])
		expect(absf(first/second-.47)<.001,city+" flywheel follows output")
		report.staff_lots[a].output = 0
		district.refresh(report)
		expect(q._solid_root.get_instance_id()==building,city+" activity leaves the building in place")
		expect(not is_instance_valid(q._steam),city+" smoke disappears when the works stop")
		for kind in kinds:
			var seen := {}
			for id in ids:
				var name: String = q._model(id,kind)
				seen[name] = true
				expect(district.meshes.has(name),city+" model present "+name)
				if kind=="wing":continue
				for other in survey[id].adj:
					if id<other:
						expect(name!=q._model(other,kind),city+" distinct neighbouring "+kind+" at "+id+" and "+other)
			var count: int = {"house":6,"market":4,"store":4,"workshop":4,"wing":1}[kind]
			expect(seen.size()==count,city+" local silhouette range "+kind)
		district.refresh(public_state({}))
		district.refresh(public_state({a:{"state":"built","kind":"house"}}))
		expect(district.has_node("TownQuarters/qm_curb"),city+" curb without frame delay")
		var camera := Camera3D.new()
		root.add_child(camera)
		camera.projection = Camera3D.PROJECTION_ORTHOGONAL
		camera.current = true
		camera.far = 240.
		var focus: Vector3 = q.bounds(a).get_center()
		for span in [9.,39.]:
			for yaw in [.29,.29+PI*.655,.29+PI]:
				var angle := Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,deg_to_rad(-38.))
				camera.transform = Transform3D(angle,focus+angle.z*82.)
				camera.size = span
				await process_frame
				var screen := camera.unproject_position(focus)
				expect(district.parcel_at(screen,camera)==a,city+" pick actual house at zoom "+str(span)+" and azimuth "+str(yaw))
		camera.queue_free()
		district.refresh(public_state({}))
		expect(not district.has_node("TownQuarters"),city+" no abandoned batches")
		expect(district.traffic.folk.size()==walkers,city+" walker cleanup")
		expect(district.atmosphere.active_groups.size()==lights,city+" lighting cleanup")
		district.queue_free()
		await process_frame
	print("QUARTERS checks=",checks," failures=",failures)
	quit(1 if failures else 0)

## Optional, deterministic plate views from the same district used by the game.
## Run without --headless. These tests never open a save or write into user://.
const GALLERY = "res://.work/quarters/stills"
var lens: Camera3D
var scene


func plate(label: String,lots: Dictionary,focus: String="W02",span: float=9.8,month: int=6,period: String="day",draft: Dictionary={}) -> void:
	var report := public_state(lots)
	report.people=16200
	report.freight=26
	report.staff_lots={}
	for id in lots:report.staff_lots[id]={"output":100}
	scene.refresh(report)
	scene.show_lots(draft)
	var yaw: float = .29+scene.plots[focus].rot
	var angle := Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,deg_to_rad(-38.))
	lens.transform = Transform3D(angle,scene.plot_point(focus)+Vector3.UP*1.35+angle.z*82.)
	lens.size = span
	scene.optics.update()
	scene.traffic.elapsed=1.273
	scene.traffic.animate(.016,.5,0.)
	scene.atmosphere.animate(.016,month,.5,0,period,false,0.,true)
	for i in 8:await process_frame
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	expect(frame!=null and frame.save_png(GALLERY.path_join(label+".png"))==OK,label+" saved")
	if span<21. or not "--timing" in OS.get_cmdline_user_args():return
	var samples := []
	for i in 45:await process_frame
	var start := Time.get_ticks_usec()
	var last := start
	for i in 240:
		scene.traffic.animate(.016,.5,0.)
		scene.atmosphere.animate(.016,month,.5,0,period,false,0.,true)
		await process_frame
		var now := Time.get_ticks_usec()
		samples.append((now-last)*.001)
		last=now
	samples.sort()
	print("QUARTERS ",label," frames=240 viewport=",root.get_visible_rect().size,
		" fps=",snappedf(240000000./(last-start),.01)," median_ms=",samples[120],
		" p95_ms=",samples[228]," max_ms=",samples.back())


func review() -> void:
	if DisplayServer.get_name()=="headless":
		push_error("The --stills option needs a display.")
		quit(1)
		return
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(GALLERY))
	lens=Camera3D.new()
	root.add_child(lens)
	lens.projection=Camera3D.PROJECTION_ORTHOGONAL
	lens.current=true
	lens.far=260.
	scene=District.new()
	root.add_child(scene)
	scene.setup("F")
	scene.prepare_air()
	scene.optics.setup(lens,scene,1)
	var lots := {}
	await plate("empty",lots)
	await plate("drawing",lots,"W02",9.8,6,"day",{"W01":"house","W02":"house","W03":"house"})
	await plate("drawing_winter",lots,"W02",14.,1,"day",{"W01":"house","W02":"house","W03":"market"})
	for i in 3:
		lots["W0%d"%(i+1)]={"state":"work","kind":"house","ratio":i/3.}
	await plate("building",lots)
	lots.W02.state="stalled"
	await plate("stalled",lots)
	for kind in ["house","market","store","workshop"]:
		for id in lots:lots[id]={"state":"built","kind":kind}
		await plate(kind,lots)
		if kind=="house":
			await plate("lamps",lots,"W02",9.8,6,"night")
			await plate("winter",lots,"W02",9.8,1)
	lots.clear()
	for i in 3:lots["W0%d"%(i+4)]={"state":"built","kind":"house"}
	await plate("approach",lots,"W05")
	lots.clear()
	for id in scene.plots:
		lots[id]={"state":"built","kind":["house","store","market","workshop"][lots.size()%4]}
	await plate("street",lots,"W02",21.)
	await plate("district",lots,"W02",39.)
	print("QUARTERS stills=",checks-failures," failures=",failures)
	quit(1 if failures else 0)
