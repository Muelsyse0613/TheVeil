extends SceneTree
## Standalone White Elm Bend view regression. No simulation or save paths.
## Run with godot --headless --script res://tests/elm.gd after import.
const District=preload("res://scenes/regions/district.gd")
const Maps=preload("res://scenes/maps.gd")
const PROJECTS=["camp","ferry","town","farm","granary","bunker","mill","depot"]
const KINDS=["house","market","store"]
const VILLAGE={"camp":true,"ferry":true,"town":true}
var checks:=0
var errors:=0
var zone
var river
var vp:=SubViewport.new()
var camera:=Camera3D.new()

func _initialize():
	call_deferred("run")

func check(ok:bool,detail:String):
	checks+=1
	if not ok:
		errors+=1
		print("ELM failure ",detail)

func shown(group:String)->bool:
	return zone.groups.has(group) and zone.groups[group].is_visible_in_tree()

func apply(built:Dictionary,jobs:=[],ice:=false,idle:=false):
	var state={"finished":built,"jobs":jobs,"frozen":ice,"idle":idle}
	var original=state.duplicate(true)
	zone.refresh(state)
	# Advance the packet manually in these tests so CPU and GPU schedules agree.
	river.set_process(false)
	check(state==original,"published state must remain unchanged")
	var enabled=[]
	for tag in zone.layout.props.group_lights:
		if shown(tag):enabled.append(tag)
	check(zone.atmosphere.active_groups==enabled,"lighting must follow visible works")
	check(river.ice.visible==ice,"ice follows published closure")
	check(river.packet.visible==built.has("ferry"),"packet follows passenger landing")

func asset_contract():
	var all_meshes:=true
	for tag in zone.layout.instances:
		for key in zone.layout.instances[tag]:
			if not key in zone.meshes or zone.meshes[key].get_surface_count()==0:
				print("ELM missing mesh ",key)
				all_meshes=false
	check(all_meshes,"complete mesh library")
	for table in ["group_walks","group_lights","group_rotors","group_steam"]:
		var complete:=true
		for key in zone.layout.props[table]:
			if not zone.groups.has(key):complete=false
		check(complete,"valid parent groups for "+table)
	check(zone.layout.props.view.size()==5,"camera data")
	var annexes:=[]
	for entry in zone.layout.props.annexes:
		if entry not in annexes:annexes.append(entry)
	check(annexes.size()==zone.layout.props.annexes.size(),"unique secondary pick volumes")
	var projects=PROJECTS.duplicate()
	for i in 6:projects.append("block"+str(i))
	for key in projects:
		check(zone.points.has(key) and zone.layout.props.boxes.has(key),"pick volume "+key)
		check(zone.groups.has("lot_"+key) and zone.groups.has("work_"+key),"site and scaffolds "+key)
	check(zone.layout.props.landmarks.has("bay_packet") and zone.layout.props.landmarks.has("bay_belfry"),"district landmarks")

func projects():
	apply({})
	check(shown("lot_ferry") and shown("lot_town") and not shown("done_camp"),"old landing before settlement")
	check("bay_packet" not in zone.points and "bay_belfry" not in zone.points,"no invisible landmarks")
	check(zone.allows("town") and zone.allows("ferry") and not zone.allows("granary"),"old sites stay selectable")
	for key in PROJECTS:
		apply({},[key])
		check(shown("work_"+key) and not shown("lot_"+key) and not shown("done_"+key),"scaffold "+key)
		check(zone.allows(key),"work selectable "+key)
		var ready={key:true}
		apply(ready)
		check(not shown("work_"+key) and not shown("lot_"+key) and shown("done_"+key),"independent project "+key)
		check(zone.allows(key),"finished project selectable "+key)
		var independent:=true
		for other in PROJECTS:
			if key!=other and shown("done_"+other):independent=false
		check(independent,"independent visibility "+key)
	apply({"camp":true,"ferry":true})
	check(shown("bay_canvas") and not shown("bay_survey"),"survey under canvas")
	apply(VILLAGE)
	check(shown("bay_survey") and not shown("bay_canvas"),"survey office")
	check("bay_belfry" in zone.points,"tower after charter")
	check(not shown("bay_upper_lane"),"no hillside street before expansion")
	apply(VILLAGE,["farm"])
	check(shown("bay_upper_lane"),"provision of hill access")
	apply(VILLAGE,["granary"])
	check(not shown("bay_upper_lane"),"quay work does not pave the hill")
	apply({"camp":true})
	check(shown("bay_canvas") and not shown("bay_survey") and "bay_belfry" not in zone.points,"earlier save restores camp")
	check(absf(Maps.bounds(zone,"camp").position.y)<.001,"camp pick volume after transition")

func blocks():
	for i in 6:
		var key="block"+str(i)
		var temporary="bay_pioneers"+str(i)
		var occupied=i in [0,1,3]
		apply(VILLAGE)
		check(shown(temporary)==occupied and shown("lot_"+key)!=occupied,"pioneer plots "+key)
		check(not zone.allows(key),"vacant block not selectable "+key)
		apply(VILLAGE,[key])
		check(not shown(temporary) and not shown("lot_"+key) and shown("work_"+key),"clearance "+key)
		check(zone.allows(key),"block work selectable "+key)
		check(shown("bay_upper_lane")==bool(i in [3,4]),"hill access "+key)
		for kind in KINDS:
			var ready=VILLAGE.duplicate()
			ready[key]=kind
			apply(ready)
			var active=[]
			for style in KINDS:
				if shown("done_"+key+"_"+style):active.append(style)
			check(active==[kind],"exclusive lease "+key+" "+kind)
			check(not shown("work_"+key) and not shown(temporary) and not shown("lot_"+key),"clear completed block "+key)
			check(zone.allows(key),"occupied block selectable "+key+" "+kind)
	apply({})
	check(not shown("bay_pioneers0") and shown("lot_block0"),"return land to meadow")

func machinery():
	var built={"mill":true,"farm":true}
	apply(built)
	check(shown("bay_engine") and not shown("bay_idle"),"factory running")
	var rotating=0
	zone.traffic.animate(.697,.3,1.)
	for part in zone.traffic.gear:
		if part[0].is_visible_in_tree() and absf(part[0].rotation.z)>.001:rotating+=1
	check(rotating==3,"pump and synchronized flywheels")
	apply(built,[],true,true)
	check(not shown("bay_engine") and shown("bay_idle"),"parked gear and cold chimney")
	check("bay_engine" not in zone.atmosphere.active_groups,"cold furnace")
	check(shown("done_mill"),"idle factory keeps building")
	apply(built,[],true,false)
	check(shown("bay_engine") and not shown("bay_idle"),"supplied mill independent of ice")
	apply({},["mill"],false,true)
	check(not shown("bay_engine") and not shown("bay_idle"),"worksite without engine")

func navigation():
	apply({},[],true)
	check("bay_packet" not in zone.points and river.ice.visible,"frozen wild reach")
	apply({"ferry":true},[],true)
	var berth=river.packet.position
	river._process(.08)
	check(berth==river.packet.position and not river.crew.visible and not river.wake.visible,"packet locked at landing")
	apply({"ferry":true})
	check(river.crew.visible and "bay_packet" in zone.points,"thaw and embarkation")
	for i in 210:river._process(.05)
	check(river.current.x>river.mooring.x+4. and river.wake.visible,"eastbound departure")
	check(absf(river.blades[0].rotation.z)>.01 and river.blades[0].rotation.z==river.blades[1].rotation.z,"coupled paddle shafts")
	var sailing=river.current
	apply({"ferry":true})
	check(river.current==sailing and river.wake.visible,"refresh preserves navigation")
	var moored:=false
	var to_west:=false
	var correct:=true
	for i in 1550:
		river._process(.05)
		if absf(river.clock-44.)<.21 and not river.wake.visible:moored=true
		if river.current.x<river.mooring.x-29.:to_west=true
		var position:Vector3=river.packet.position
		if not position.is_finite() or absf(position.y-zone.layout.water)>.036:correct=false
		if not (position+Vector3(0.,2.68,0.)).is_equal_approx(zone.points.bay_packet):correct=false
	check(moored and to_west and river.current.distance_to(river.mooring)<.01,"round trip in both directions")
	check(correct,"waterline and moving pick volume throughout run")
	for i in 209:river._process(.05)
	apply({"ferry":true},[],true)
	check(berth.is_equal_approx(river.packet.position) and not river.wake.visible,"mid-journey freeze")
	check(river.exhaust.get_shader_parameter("activity")==0.,"cold packet")
	apply({})
	check(not river.packet.visible and "bay_packet" not in zone.points and not river.wake.visible,"inactive packet clears pick target")

func camera_pose(target:Vector3,span:float,angle:float):
	var axes=Basis(Vector3.UP,angle)*Basis(Vector3.RIGHT,deg_to_rad(-38))
	camera.transform=Transform3D(axes,target+axes.z*82.)
	camera.size=span

func selection():
	var complete={}
	for key in PROJECTS:complete[key]=true
	for i in 6:complete["block"+str(i)]=KINDS[i%3]
	apply(complete)
	var view=zone.layout.props.view
	var origin=Vector3(view[0],view[1],view[2])
	for dim in [Vector2i(1440,900),Vector2i(1280,800)]:
		vp.size=dim
		for item in zone.points:
			var pos:Vector3=zone.points[item]
			camera_pose(origin,view[3],view[4])
			var pixel=camera.unproject_position(pos)
			check(Rect2(Vector2.ZERO,Vector2(dim)).has_point(pixel),"inside default frame %s %s"%[item,dim])
			var hit=Maps.pick(pixel,zone,camera)
			check(hit==item,"default pick %s %s returned %s"%[item,dim,hit])
			camera_pose(pos,14.,-.24)
			hit=Maps.pick(camera.unproject_position(pos),zone,camera)
			check(hit==item,"close pick %s %s returned %s"%[item,dim,hit])
	# Separate wharves forward clicks to the main project accounts.
	for entry in zone.layout.props.annexes:
		if entry[1]=="street":continue
		var mark=Vector3(entry[2],entry[3],entry[4])+Vector3.UP*48.
		var hit=zone.Landmarks.pick(zone,mark,Vector3.DOWN)
		check(hit in zone.buildings and zone.buildings[hit].kind==entry[1],"wharf click "+str(entry[1]))
	apply({})
	for key in ["granary","bunker","mill","farm","depot","block2"]:
		check(not zone.allows(key),"vacant after reload "+key)

func run():
	vp.own_world_3d=true
	vp.size=Vector2i(1440,900)
	vp.render_target_update_mode=SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.far=260.
	vp.add_child(camera)
	camera.current=true
	zone=District.new()
	vp.add_child(zone)
	zone.setup("F")
	zone.optics.setup(camera,zone,0)
	zone.prepare_air()
	river=zone.ferry
	asset_contract()
	projects()
	blocks()
	machinery()
	navigation()
	selection()
	vp.free()
	print("ELM district checks=%d errors=%d"%[checks,errors])
	quit(int(errors>0))
