extends SceneTree
## Active crews only. Add -- --stills without --headless for construction plates.
const District=preload("res://scenes/regions/district.gd")
const GALLERY="res://.work/crew"
const TEAM="TownQuarters/ConstructionTeam"
var lens: Camera3D
var checks:=0
var failures:=0
var floors:={}


func _initialize() -> void:
	call_deferred("run")


func expect(ok: bool,label: String) -> void:
	checks+=1
	if ok:return
	push_error(label)
	failures+=1


func report(lots: Dictionary) -> Dictionary:
	return {"finished":{"town":true},"jobs":[],"lots":lots,"people":10800,"frozen":false,"idle":false}


func contact(d,key: String,p: Vector3) -> bool:
	# Check the source GLB, not a copy of the encoded deck heights.
	var code:=key+"_"+str(roundi(p.y*10000.))
	if not floors.has(code):
		var triangles: PackedVector3Array=d.meshes[key].get_faces()
		var row: Array=[]
		for i in range(0,triangles.size(),3):
			var a:=triangles[i]
			var b:=triangles[i+1]
			var c:=triangles[i+2]
			if absf(a.y-p.y)>.001 or absf(b.y-p.y)>.001 or absf(c.y-p.y)>.001:continue
			row.append([a,b,c])
		floors[code]=row
	for face in floors[code]:
		var hit=Geometry3D.ray_intersects_triangle(p+Vector3.UP*.014,Vector3.DOWN,face[0],face[1],face[2])
		if hit!=null:return true
	return false


func inspect(d,city: String) -> void:
	d.refresh(report({}))
	expect(not d.has_node(TEAM),city+" empty ground")
	var ids: Array=d.plots.keys()
	d.show_lots({ids[0]:"house"})
	expect(not d.has_node(TEAM),city+" trial only")
	d.show_lots({})
	var lots:={}
	for i in ids.size():
		lots[ids[i]]={"state":"work","kind":"house","ratio":i%3/3.}
	d.refresh(report(lots))
	var team=d.get_node(TEAM)
	expect(team.get_child_count()==2,city+" one batch in each direction")
	var crew:={}
	for side in 2:
		var node=team.get_child(side)
		var items: Array=team._batches[side]
		expect(node.multimesh.instance_count==items.size(),city+" batch count")
		for i in items.size():
			var record: Dictionary=items[i]
			var id: String=record.id
			crew.get_or_add(id,[]).append(record.task)
			var expected: bool=d.quarters._physical[id][1]=="qm_active_b"
			expect(bool(side)==expected,city+" site parity "+id)
			# The headless dummy rasterizer returns identity on buffer readback.
			# Check the placement itself there and the actual GPU batch in --stills.
			var uploaded: Transform3D=team.REFLECT*record.world if side else record.world
			if DisplayServer.get_name()!="headless":uploaded=node.multimesh.get_instance_transform(i)
			var rendered: Transform3D=node.transform*uploaded
			var feet: Vector3=record.feet
			if expected:feet.x=-feet.x
			var target: Vector3=d.quarters._pose[id]*feet
			expect(rendered.origin.distance_to(target)<.0001,city+" boot contact "+id)
			var base: String="qm_soil" if record.task=="saw" else d.quarters._physical[id][0]
			var frame: Transform3D=d.quarters._pose[id].affine_inverse()*rendered
			for sign_x in [-1.,1.]:
				var z: float=.052 if record.task in ["ram","spade"] else (.007 if record.task=="saw" else .019)
				var sole:=frame*Vector3(.067*sign_x,0.,z*sign_x)
				expect(contact(d,base,sole),city+" "+id+" boot unsupported on "+base+" "+str(sole))
			expect(uploaded.basis.determinant()>0.,city+" per-instance winding "+id)
			expect(record.tempo>0. and record.offset>=0. and record.offset<1.,city+" phase and pace")
	for i in ids.size():
		var tasks: Array=crew[ids[i]]
		match i%3:
			0:expect("spade" in tasks and "ram" in tasks,city+" foundation")
			1:expect("trowel" in tasks and ("peg" in tasks or "peg_low" in tasks),city+" masonry")
			2:expect("saw" in tasks and "roof" in tasks,city+" truss")
	var old_time: float=team._clock
	team._process(.066)
	expect(team._clock==old_time,city+" no drift while paused")
	d.traffic.animate(.066,.5,0.)
	team._process(.066)
	expect(team._clock>old_time and team._clock==d.traffic.elapsed,city+" district synchronisation")
	var first=team.get_instance_id()
	d.refresh(report(lots))
	expect(d.get_node(TEAM).get_instance_id()==first,city+" same job reuses the crew")
	for id in lots:lots[id].state="stalled"
	d.refresh(report(lots))
	expect(not d.has_node(TEAM),city+" stalled site releases the team")
	lots[ids[0]].state="work"
	d.refresh(report(lots))
	expect(d.get_node(TEAM).get_child_count()==1,city+" a single site after restarting")
	d.show_lots({ids[1]:"store"})
	expect(not d.has_node("TrialLayout/ConstructionTeam"),city+" ghosts have no crew")
	for id in lots:lots[id].state="built"
	d.refresh(report(lots))
	expect(not d.has_node(TEAM),city+" completion")
	expect(not d.meshes.has("qc_joiners"),city+" no crew in permanent mesh cache")


func plate(d,label: String,id: String,width: float,height: float,yaw: float,time: float,tilt: float=-34.) -> void:
	var angle:=Basis(Vector3.UP,d.plots[id].rot+yaw)*Basis(Vector3.RIGHT,deg_to_rad(tilt))
	var focus: Vector3=d.plot_point(id)+Vector3.UP*height
	lens.transform=Transform3D(angle,focus+angle.z*82.)
	lens.size=width
	d.optics.update()
	d.traffic.elapsed=time
	d.traffic.animate(0.,.5,0.)
	d.atmosphere.animate(.02,6,.5,0,"day",false,0.,true)
	for i in 8:await process_frame
	await RenderingServer.frame_post_draw
	var frame:=root.get_texture().get_image()
	expect(frame.save_png(GALLERY.path_join(label+".png"))==OK,label)


func plates(d) -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(GALLERY))
	lens=Camera3D.new()
	root.add_child(lens)
	lens.projection=Camera3D.PROJECTION_ORTHOGONAL
	lens.far=260.
	lens.current=true
	d.optics.setup(lens,d,1)
	var lots:={}
	for i in 3:lots["W0%d"%(i+1)]={"state":"work","kind":"house","ratio":i/3.}
	d.refresh(report(lots))
	await plate(d,"street","W02",9.8,1.35,.29,1.273,-38.)
	for i in 3:
		var id: String="W0%d"%(i+1)
		var key: String=["dig","mason","roof"][i]
		var h: float=[.446,1.022,2.213][i]
		await plate(d,key,id,3.634,h,.233,1.273)
		await plate(d,key+"_later",id,3.634,h,.233,1.78)
		await plate(d,key+"_reverse",id,4.784,h,PI+.29,2.26,-46.)
	await plate(d,"spade_detail","W01",2.61,.233,.404,2.531,-36.)
	await plate(d,"mortar_detail","W02",2.966,.904,.601,.777,-53.)

	lots.W02.state="stalled"
	d.refresh(report(lots))
	await plate(d,"paused","W02",9.8,1.35,.29,1.273,-38.)
	for id in lots:lots[id]={"state":"work","kind":"house","ratio":.37}
	d.refresh(report(lots))
	await plate(d,"stagger","W02",8.63,1.24,.29,1.273,-38.)
	for id in lots:lots[id].ratio=.78
	d.refresh(report(lots))
	await plate(d,"joinery_detail","W01",3.8,.764,.307,1.481,-30.)
	await plate(d,"joinery","W02",8.71,1.471,.172,2.376,-38.)
	lens.queue_free()


func run() -> void:
	var capture: bool="--stills" in OS.get_cmdline_user_args()
	if capture and DisplayServer.get_name()=="headless":
		push_error("The --stills option needs a display.")
		quit(1)
		return
	for city in ["F","A","B","C","K"]:
		var d=District.new()
		root.add_child(d)
		d.setup(city)
		d.prepare_air()
		inspect(d,city)
		if capture and city=="F":await plates(d)
		d.queue_free()
		await process_frame
	print("QUARTER_CREW checks=",checks," failures=",failures)
	quit(1 if failures else 0)
