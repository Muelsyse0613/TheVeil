extends SceneTree
## District overlays only. No simulation, saves or window are needed.
## Run after import with godot --headless --script res://tests/annex.gd
const District=preload("res://scenes/regions/district.gd")
const Maps=preload("res://scenes/maps.gd")
const SITES={
	"A":["home","mill","depot","granary","bunker"],
	"B":["granary","bunker"],
	"C":["mine","mill","depot","granary","bunker"],
	"D":["camp","observatory","granary","bunker"]
}
const DistrictLots=preload("res://tests/district_lots.gd")
const BASE={"A":{},"B":{"farm":true,"hub":true},"C":{"town":true},
	"D":{"survey":true,"plate":true,"ad":true,"de":true}}
var vp:=SubViewport.new()
var camera:=Camera3D.new()
var zone
var district_id: String
var sites: Array
var checks:=0
var errors:=0
var leases:=0
var clicks:=0

func _initialize():
	call_deferred("run")

func check(ok:bool,message:String):
	checks+=1
	if not ok:
		errors+=1
		print("ANNEX failure ",district_id," ",message)

func shown(group:String)->bool:
	return zone.groups.has(group) and zone.groups[group].is_visible_in_tree()

func read_layout(stem:String)->Dictionary:
	var file="res://art/models/%s_%s.json"%[stem,district_id]
	return JSON.parse_string(FileAccess.get_file_as_string(file))

func assembly():
	var base=read_layout("region")
	var annex=read_layout("annex")
	var placed=zone.layout.instances
	var forest={}
	var path="res://art/models/land03_%s.json"%district_id
	if FileAccess.file_exists(path):forest=JSON.parse_string(FileAccess.get_file_as_string(path))
	# JSON numbers become floats. Use the original indexes to reconstruct
	# exactly which trees, tents and ruins should remain in each batch.
	for group in annex.prune:
		for key in annex.prune[group]:
			if "_block" in group:continue
			var old=base.instances[group][key]
			var remaining=old.duplicate()
			var indexes=annex.prune[group][key].duplicate()
			indexes.sort()
			indexes.reverse()
			for idx in indexes:remaining.remove_at(int(idx))
			remaining.append_array(annex.instances.get(group,{}).get(key,[]))
			if not group and key in forest:
				var tree=forest[key]
				var removals=tree.get("remove",[]).duplicate()
				removals.sort()
				removals.reverse()
				for idx in removals:remaining.remove_at(int(idx))
				remaining.append_array(tree.get("add",[]))
				for patch in tree.get("stands",[]):remaining.append_array(patch[1])
			check(placed[group].get(key,[])==remaining,"original batch "+group+" "+key)
	for group in annex.instances:
		if "_block" in group:continue
		for key in annex.instances[group]:
			var expected=annex.instances[group][key].duplicate(true)
			var merged=placed[group].get(key,[])
			# The 0.3 land survey trims only listed trees. Preserve positions,
			# the order of the old batch, and every unlisted transform.
			for fix in forest.get("@pruning",{}).get(group,[]):
				if fix[0]!=key:continue
				var at=int(fix[1])-(merged.size()-expected.size())
				if at<0:continue
				check(at<expected.size() and fix[3]>0 and fix[3]<=expected[at][4],"crown limited to approved tree")
				if at>=expected.size():continue
				check(expected[at].slice(0,3)==merged[int(fix[1])].slice(0,3),"root untouched")
				expected[at][3]=fix[2]
				expected[at][4]=fix[3]
			if group or key not in forest:check(merged.slice(-expected.size())==expected,"appended poses "+group+" "+key)
			var node=zone.groups[group].get_node_or_null(NodePath(key))
			check(node is MultiMeshInstance3D and node.multimesh.instance_count==merged.size()
				and node.multimesh.mesh==zone.meshes[key],"instanced mesh "+group+" "+key)
	for field in ["group_lights","group_walks","group_rotors","group_steam"]:
		for group in annex.props[field]:
			if "_block" in group:continue
			var entries=annex.props[field][group]
			var current=zone.layout.props[field].get(group,[])
			check(group in zone.groups and current.slice(-entries.size())==entries,field+" "+group)
			if field=="group_rotors":
				for item in entries:check(zone.meshes.has(item[0]),"moving part "+item[0])
	var anchors={}
	for p in zone.layout.points:anchors[p[0]]=true
	check(anchors.size()==zone.layout.points.size(),"no duplicate primary point")
	for key in sites:
		check(zone.points.has(key) and key in zone.layout.props.boxes,"point and bounds "+key)
		var box=Maps.bounds(zone,key)
		check(box.has_volume() and box.has_point(zone.points[key]),"usable bounds "+key)
		check(zone.groups.has("work_"+key),"assembly stage "+key)

func refresh(built:Dictionary,jobs:=[]):
	var snapshot={"finished":built,"jobs":jobs,"planned":false,"frozen":false}
	var saved=snapshot.duplicate(true)
	zone.refresh(snapshot)
	zone.traffic.animate(.128,.4,1.)
	check(snapshot==saved,"view leaves publication unchanged")
	var luminous=[]
	for key in zone.layout.props.group_lights:
		if shown(key):luminous.append(key)
	check(luminous==zone.atmosphere.active_groups,"illumination follows the visible groups")
	for key in sites:
		var active=key in jobs
		var done=key in built
		var live=done or active
		check(shown("work_"+key)==active,"construction "+key)
		if zone.groups.has("lot_"+key):
			check(shown("lot_"+key)!=live,"cleared lot "+key)
		check(shown("done_"+key)==done,"completed building "+key)
		var original=district_id=="A" and key in ["home","mill"]
		check(zone.allows(key)==(live or original),"selectability "+key)
	if district_id=="D":
		check(shown("old_observatory")==not built.has("observatory"),"one masonry shell")
		check(shown("done_plate")==built.has("plate"),"independent plate inspection")
		check(shown("done_ad")==built.has("ad") and shown("done_de")==built.has("de"),"bridge and tunnel")
	if district_id=="C":
		check(shown("done_town")==built.has("town"),"town opens rear path")
	for gear in zone.traffic.gear:
		if gear[0].is_visible_in_tree():check(absf(gear[0].rotation.z)>.0001,"animated gear")

func frame(target:Vector3,yaw:float,span:float):
	var axes=Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,deg_to_rad(-38.))
	camera.transform=Transform3D(axes,target+axes.z*82.)
	camera.size=span

func pick_geometry(key:String,stage:String):
	if key=="plate":return
	var tag="work_"+key if stage=="work" else "done_"+key
	var count=0
	# The headless renderer has no instance buffer to read back. Apply each
	# published pose to the imported mesh bounds, independently of Maps.boxes.
	for model in zone.layout.instances[tag]:
		if not model.begins_with("annex_"):continue
		var pose=zone.layout.instances[tag][model][0]
		var basis=Basis(Vector3.UP,pose[3]).scaled(Vector3.ONE*pose[4])
		var box=Transform3D(basis,Vector3(pose[0],pose[1],pose[2]))*zone.meshes[model].get_aabb()
		var roof=box.get_center()+Vector3.UP*box.size.y*.14
		var hit=Maps.pick(camera.unproject_position(roof),zone,camera)
		var expected="plate" if model in ["annex_meridian","annex_domestage"] else key
		check(hit==expected,"%s %s geometry hit %s"%[stage,model,hit])
		clicks+=1
		count+=1
		# The restoration has two separate doors. The optical instrument
		# retains its original plate log, the recording hall opens the works.
		if key!="observatory" or count==2:break
	check(count==(2 if key=="observatory" else 1),"principal geometry "+key)

func pick_area(key:String,stage:String):
	var anchor:Vector3=zone.points[key]
	var center:Vector3=Maps.bounds(zone,key).get_center()
	var view=Maps.VIEWS[district_id]
	var angle=view[4]
	# Query the same orthographic rays as the UI. At close range a target
	# should remain easy to hit across a small patch, including its centre.
	for dim in [Vector2i(1440,900),Vector2i(1280,800)]:
		vp.size=dim
		frame(center,angle,14.)
		var pixel=camera.unproject_position(anchor)
		check(Rect2(Vector2.ZERO,Vector2(dim)).has_point(pixel),"close frame "+key)
		var middle=Maps.pick(camera.unproject_position(center),zone,camera)
		clicks+=1
		check(middle==key,"%s %s center hit %s"%[stage,key,middle])
		pick_geometry(key,stage)
		for delta in [Vector2.ZERO,Vector2(9,0),Vector2(-9,0),Vector2(0,9),Vector2(0,-9)]:
			var result=Maps.pick(pixel+delta,zone,camera)
			clicks+=1
			check(result==key,"%s %s %s %s hit %s"%[stage,key,dim,delta,result])
		frame(Vector3(view[0],view[1],view[2]),angle,view[3])
		pixel=camera.unproject_position(anchor)
		if Rect2(Vector2.ZERO,Vector2(dim)).has_point(pixel):
			var result=Maps.pick(pixel,zone,camera)
			clicks+=1
			check(result==key,"%s %s overview hit %s"%[stage,key,result])

func projects():
	var base=BASE[district_id]
	refresh({})
	refresh(base)
	for key in sites:
		refresh(base,[key])
		pick_area(key,"work")
		var built=base.duplicate()
		built[key]=true
		refresh(built)
		pick_area(key,"done")
	var complete=base.duplicate()
	for key in sites:complete[key]=true
	refresh(complete)
	for key in sites:pick_area(key,"done")
	if district_id=="D":
		pick_area("plate","done")
		complete.erase("ad")
		complete.erase("de")
		refresh(complete,["ad","de"])
	else:
		leases+=DistrictLots.verify(zone,camera,complete,check)
	refresh({})

func run():
	vp.own_world_3d=true
	vp.size=Vector2i(1440,900)
	vp.render_target_update_mode=SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.far=260.
	vp.add_child(camera)
	camera.current=true
	var count=0
	for id in SITES:
		district_id=id
		zone=District.new()
		vp.add_child(zone)
		zone.setup(id)
		zone.optics.setup(camera,zone,0)
		zone.prepare_air()
		sites=SITES[id].duplicate()
		count+=sites.size()
		assembly()
		projects()
		zone.free()
	check(count==16 and leases>=360,"site and lease coverage")
	vp.free()
	print("ANNEX sites=%d leases=%d picks=%d checks=%d errors=%d"%[count,leases,clicks,checks,errors])
	quit(int(errors>0))
