extends SceneTree
var main
var durations=[]
var failures=0
var options=[]
var pixels=Vector2i.ZERO
var monitor_bus=-1
func _initialize():
	options=OS.get_cmdline_user_args()
	call_deferred("begin")

func percentile(samples: Array, fraction: float):
	return snappedf(samples[clampi(ceili(samples.size()*fraction)-1,0,samples.size()-1)],.01)

func collect(title: String, frames: int):
	var begin=Time.get_ticks_usec()
	var start=begin
	var x0=main.district.train.position.x if main.district.train else 0.
	var calls=0
	var triangles=0
	durations.clear()
	for i in frames:
		await process_frame
		var now=Time.get_ticks_usec()
		durations.append((now-start)/1000.)
		start=now
		calls+=Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		triangles+=Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
	var elapsed=(start-begin)*.000001
	durations.sort()
	var resident=OS.get_memory_info()
	var x1=main.district.train.position.x if main.district.train else 0.
	var late=durations.filter(func(n):return n>1000./30.).size()
	if title.begins_with("port_night") and (x0-x1<2. or not main.district.train.visible or main.district.atmosphere.night<.91):failures+=1
	print("PROFILE ",JSON.stringify({"test":title,"mixed":monitor_bus>=0,"skin":main.hud.skin,"fx":main.reflections,"framebuffer":str(pixels),"frames_over_33ms":late,"train_pos":[snappedf(x0,.01),snappedf(x1,.01)],"os":OS.get_name()+" "+OS.get_version(),"gpu":RenderingServer.get_video_adapter_name(),"viewport":str(root.size),"hidpi":DisplayServer.screen_get_scale(),"driver":RenderingServer.get_current_rendering_driver_name(),"method":RenderingServer.get_current_rendering_method(),"seconds":snappedf(elapsed,.01),"frames":frames,"fps":snappedf(frames/elapsed,.1),"ms50":percentile(durations,.5),"ms95":percentile(durations,.95),"ms99":percentile(durations,.99),"max_ms":percentile(durations,1.),"video_memory_mb":roundi(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)/1048576.),"engine_static_mb":roundi(Performance.get_monitor(Performance.MEMORY_STATIC)/1048576.),"ram_mb":roundi(resident.get("physical",0)/1048576.),"draws":roundi(calls/float(frames)),"primitives":roundi(triangles/float(frames))}))

func begin():
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	if not main.qa_mode or DisplayServer.get_name()=="headless":quit(2);return
	if "--listen" in options:
		if main.sound.demo_silent:quit(2);return
		monitor_bus=AudioServer.bus_count
		AudioServer.add_bus()
		AudioServer.set_bus_name(monitor_bus,"BenchmarkMix")
		var output=AudioEffectAmplify.new()
		output.volume_db=-80.
		AudioServer.add_bus_effect(monitor_bus,output)
		for stream in main.sound.outputs():stream.bus="BenchmarkMix"
	if "cabin" in options:main.dispatch("skin/cabin")
	if "economy" in options:main.dispatch("option/quality")
	main.light_mode="night"
	main.game.auto_pause=false
	main.air(0.,true)
	print("BENCH_PID=",OS.get_process_id())
	var count=420
	if "quick" in options:count=120
	for i in 90:await process_frame
	await RenderingServer.frame_post_draw
	pixels=root.get_texture().get_image().get_size()
	for i in 12:await process_frame
	main.game.paused=false
	main.game.advance(5.7)
	main.game.speed=3.
	main.air(.02,true)
	await collect("port_night_approach",count)
	main.game.paused=true
	if "tour" in options:
		for order in ["survey",".","swap","ad",".",".","de",".","."]:
			if order==".":main.game.skip_month()
			elif main.game.command(order,main.game.c.sites.get(order,"")):failures+=1
		main.hud.show_page("")
		if not main.game.s.north:failures+=1
		main.game.speed=1.
		main.game.paused=false
		main.game.advance(24.)
		for id in ["W","B","C","D","E","A"]:
			main.switch_scene(id,false)
			if main.view!=id:failures+=1
			for i in 36:await process_frame
			await collect(id,120 if "quick" in options else 240)
	if Vector2i(root.size)!=pixels:failures+=1
	if monitor_bus>=0:
		if not main.sound.beds.valley_wind.playing:failures+=1
		main.sound.stop_all()
		await create_timer(.21).timeout
		AudioServer.remove_bus(monitor_bus)
	print("PROFILE_ERRORS=",failures)
	quit(1 if failures else 0)
