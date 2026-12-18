extends SceneTree
## Run the identical rig in the merged art base and the current project, at
## 1440x900, -- --live-art. This publishes render fixtures, never player data.
var m
var out="res://.work/district-performance"
var counts=180
var failures=0
var revised=false

func _initialize():call_deferred("run")

func frames(n):
	for j in n:await process_frame

func run():
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):out=a.trim_prefix("--out=")
		if a.begins_with("--measure="):counts=clampi(int(a.trim_prefix("--measure=")),60,900)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	DisplayServer.window_set_input_event_callback(Callable(),root.get_window_id())
	m=load("res://scenes/main.tscn").instantiate()
	root.add_child(m)
	await frames(7)
	revised=m.game.c.has("parcels")
	var set_up=ProjectSettings.get_setting("application/config/version")
	print("COMPARISON ",set_up," ",root.get_texture().get_size()," ",RenderingServer.get_video_adapter_name()," vsync=",DisplayServer.window_get_vsync_mode())
	m.game.paused=true
	if "--detail" in OS.get_cmdline_user_args():
		await shot(["F","trail",6,"day",Vector3(-26.1,1.23,-12.45),7.,.41])
		await shot(["F","homes",6,"day",Vector3(-26.51,2.03,-5.21),10.,.265],true)
		await shot(["F","dusk",10,"dusk",Vector3(-26.43,2.22,-5.36),9.,-.34],true)
		await shot(["F","summer",7,"day",Vector3(-20.5,1.6,-5.2),21.,.29])
		print("DONE detail errors=",failures)
		await finish()
		return
	for spec in [
		["A","lamps",7,"day",Vector3(0.,1.5,-3.),33.,.36],
		["F","bank",7,"day",Vector3(-20.5,1.6,-5.2),21.,.29],
		["F","ice",12,"dawn",Vector3(-7.3,1.8,-2.1),28.,.29]]:
		await shot(spec)
	if revised and "--busy" in OS.get_cmdline_user_args():
		await shot(["F","built",7,"day",Vector3(-20.5,1.6,-5.2),21.,.29],true)
		await shot(["F","works",7,"day",Vector3(-20.5,1.6,-5.2),21.,.29],true)
	print("DONE comparison errors=",failures)
	await finish()

func finish():
	# The final sample may still be playing a streamed sound. Let the
	# mix thread consume its stop queue outside the measured frame window.
	m.set_process(false)
	m.sound.stop_all()
	await create_timer(.34).timeout
	m.queue_free()
	await frames(4)
	quit(int(failures>0))

func shot(spec,busy:=false):
	var k=spec[0]
	var id=spec[1]
	m.game.s.regions[k].known=true
	m.game.s.month=posmod(spec[2]-4,12)+1
	m.game.s.day=15
	m.game.clear_cache()
	m.light_mode=spec[3]
	m.switch_scene(k,false,true)
	m.pivot=spec[4]
	m.span=spec[5]
	m.angle=spec[6]
	m.hud.visible=false
	var progress={"town":true,"camp":true,"ferry":true,"bunker":true} if k=="F" else {"town":true}
	var blocks={}
	if busy:
		for p in m.district.plots:
			var n=blocks.size()
			if id=="works":blocks[p]={"state":"work","kind":"house","ratio":float(n%3)*.37}
			elif id in ["homes","dusk"]:
				if p in ["W01","W02"]:blocks[p]={"state":"built","kind":"house","ratio":1.}
			else:blocks[p]={"state":"built","kind":["house","market","store","workshop"][n%4],"ratio":1.}
	# Same crowd level: old population was in hundreds before 20x expansion.
	var units=3 if k=="F" else 10
	m.district.refresh({"idle":false,"lots":blocks,"jobs":[],"finished":progress,
		"people":units*(2000 if revised else 1),"freight":14,"planned":false,"frozen":spec[2]==12})
	m.update_camera()
	m.air(0.,true)
	if busy and id=="works" and not m.district.has_node("TownQuarters/ConstructionTeam"):failures+=1
	await frames(45)
	var picture=root.get_texture().get_image()
	if picture.save_png(out.path_join(id+".png"))!=OK:failures+=1
	await frames(14)
	var drawn=Engine.get_frames_drawn()
	var ms=[]
	var calls=0.
	var primitives=0.
	var capped=0
	var a=Time.get_ticks_usec()
	var t=a
	for i in counts:
		await process_frame
		var b=Time.get_ticks_usec()
		ms.append((b-t)*.001)
		t=b
		calls+=Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		primitives+=Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
		capped+=int(Engine.max_fps<60 and Engine.max_fps>0)
	var n=Engine.get_frames_drawn()-drawn
	ms.sort()
	var row={"scene":id,"camera":[m.pivot.x,m.pivot.y,m.pivot.z,m.span,m.angle],"v":counts,"frames":n,
		"fps":n*1e6/(t-a),"median_ms":ms[ms.size()/2],"p95_ms":ms[ceili(ms.size()*.95)-1],
		"max_ms":ms[-1],"calls":roundi(calls/counts),"triangles":roundi(primitives/counts),"limited":capped}
	if capped or n<counts-1:failures+=1
	print("STATS ",JSON.stringify(row))
	var file=FileAccess.open(out.path_join(id+".json"),FileAccess.WRITE)
	file.store_string(JSON.stringify(row,"  ")+"\n")
	file.close()
