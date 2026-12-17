extends SceneTree
## Wall-clock frame intervals on a real window. Leave the simulation, current
## camera effects, ambient sound and interface active. Output is attenuated
## on a private bus. Do not run at the same time as captures or other 3D tests.
## A backgrounded game can skip rendering or pause in the OS compositor.
## Check actual drawn frames and focus alongside the SceneTree step count.
## Use `timestamps` only to diagnose passes. GPU profiling can change the pacing.
var main
var errors=0
var args=OS.get_cmdline_user_args()
var count=240
var total=0
var mix=-1
var pixels=Vector2i.ZERO
var metering="timestamps" in args
var missed=0
var lost_focus=0

func _initialize():
	call_deferred("run")

func wait_frames(n):
	for j in n:await process_frame

func quantile(samples,f):
	return snappedf(samples[clampi(ceili(samples.size()*f)-1,0,samples.size()-1)],.01)

func measure(title,n):
	# Exclude scene construction and shader compilation from steady pacing.
	await wait_frames(40)
	var times=[]
	var gpu=[]
	var train=main.district.train if main.district else null
	var x0=train.position.x if train else 0.
	var calls=0.
	var primitives=0.
	var focus_out=0
	var draw_start=Engine.get_frames_drawn()
	var first=Time.get_ticks_usec()
	var stamp=first
	for j in n:
		await process_frame
		var now=Time.get_ticks_usec()
		times.append((now-stamp)*.001)
		stamp=now
		if not root.has_focus():focus_out+=1
		if metering:gpu.append(RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid()))
		calls+=Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		primitives+=Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
	var elapsed=(stamp-first)*.000001
	total+=n
	times.sort()
	gpu.sort()
	var rendered=Engine.get_frames_drawn()-draw_start
	missed+=maxi(n-rendered,0)
	lost_focus+=focus_out
	var output={"series":title,"drawn":rendered,"unfocused":focus_out,"skin":main.hud.skin,"quality":main.reflections,"size":str(pixels),
		"frames":n,"seconds":snappedf(elapsed,.01),"fps":snappedf(n/elapsed,.1),
		"p50":quantile(times,.5),"p95":quantile(times,.95),"p99":quantile(times,.99),
		"peak":quantile(times,1.),"over33":times.filter(func(v):return v>1000./30.).size(),
		"draws":roundi(calls/n),"primitives":roundi(primitives/n),
		"GPU_MB":roundi(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)/1048576.),
		"static_MB":roundi(Performance.get_monitor(Performance.MEMORY_STATIC)/1048576.)}
	if metering:
		output["GPU_ms"]=quantile(gpu,.5)
		output["GPU_p95"]=quantile(gpu,.95)
	if train:output.travel=snappedf(x0-train.position.x,.001)
	if title=="train":
		if not train or not train.visible or output.travel<1.:errors+=1
	print("STATS ",JSON.stringify(output))

func run():
	if DisplayServer.get_name()=="headless":quit(2);return
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	if not main.qa_mode:quit(2);return
	if "short" in args:count=120
	if "long" in args:count=480
	if "cabin" in args:main.dispatch("skin/cabin")
	if "economy" in args:main.dispatch("option/quality")
	if not main.sound.demo_silent:
		mix=AudioServer.bus_count
		AudioServer.add_bus()
		AudioServer.set_bus_name(mix,"MixedTest")
		var output=AudioEffectAmplify.new()
		output.volume_db=-80.
		AudioServer.add_bus_effect(mix,output)
		for p in main.sound.outputs():p.bus="MixedTest"
	if metering:RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(),true)
	await wait_frames(30)
	await RenderingServer.frame_post_draw
	pixels=root.get_texture().get_image().get_size()
	print("HOST ",OS.get_name()," ",OS.get_version()," ",RenderingServer.get_video_adapter_name(),
		" ",RenderingServer.get_current_rendering_driver_name()," scale=",DisplayServer.screen_get_scale(),
		" size=",pixels," mixed=",mix>=0," motion=",main.motion_art," timestamps=",metering)
	var g=main.game
	await measure("map",count)
	main.dispatch("research")
	main.dispatch("topic/joint")
	await measure("research",count)
	main.dispatch("close")
	main.light_mode="night"
	main.switch_scene("A",false)
	g.auto_pause=false
	# Initial stock can meet all purchases. Wait for the first actual train.
	while not main.district.train.visible and g.s.month<8:g.skip_month()
	print("TRAIN month=",g.s.month," planned=",main.district.train.visible)
	g.paused=false
	g.advance(4.5)
	g.speed=1. if count>300 else 2.
	main.air(0.,true)
	await measure("train",count)
	g.speed=1.
	g.paused=true
	main.switch_scene("W",false)
	main.new_game(41)
	var script=JSON.parse_string(FileAccess.get_file_as_string("res://tests/winter_routes.json")).continent
	for m in range(1,62):
		for code in script.get(str(m),[]):
			var cmd=g.read_code(code)
			if g.order(cmd.op,cmd.id,cmd.arg,cmd.opts):errors+=1
		g.skip_month()
	if g.s.result or g.places("owned").size()!=12:errors+=1
	main.light_mode="day"
	main.hud.show_page("")
	for id in ("FBCDGHIJKLMA" if "tour" in args else "F"):
		var before=Time.get_ticks_usec()
		main.switch_scene(id,false)
		if main.view!=id:errors+=1
		print("SWITCH ",id," ",snappedf((Time.get_ticks_usec()-before)*.001,.1),"ms")
		g.paused=false
		await measure(id,count)
		g.paused=true
		if id=="F" and "split" in args:await split_costs()
	main.switch_scene("W",false)
	main.dispatch("layer/lines")
	await measure("network",count)
	if pixels!=root.size:errors+=1
	main.sound.stop_all()
	await create_timer(.28).timeout
	if mix>=0:AudioServer.remove_bus(mix)
	print("VISIBILITY missed=",missed," unfocused=",lost_focus)
	if missed or lost_focus:
		print("INCOMPLETE Window lost focus or skipped rendering. Re-run the foreground sample.")
		errors+=1
	print("PROFILE frames=",total," errors=",errors)
	quit(1 if errors else 0)

# Compare passes with the same save, clock, camera and output resolution.
# Temporary changes are confined to this district. Restore the camera layers
# and the frame governor before returning to the map.
func split_costs():
	var caps=Engine.max_fps
	var mode=DisplayServer.window_get_vsync_mode()
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var zone=main.district
	var optics=zone.optics
	var eye=main.camera
	var mask=eye.cull_mask
	var a=zone.sun.light_angular_distance
	var n=120
	await measure("steady",n)
	optics.set_process(false)
	await measure("static-reflection",n)
	optics.set_process(true)
	eye.cull_mask=mask&~2
	await measure("no-water",n)
	eye.cull_mask=mask
	optics.grading.set_shader_parameter("contact",0.)
	await measure("no-contact",n)
	optics.filter.visible=false
	await measure("no-optics",n)
	optics.filter.visible=true
	optics.grading.set_shader_parameter("contact",.97)
	zone.sun.light_angular_distance=0.
	await measure("hard-shadows",n)
	zone.sun.light_angular_distance=a
	zone.sun.shadow_enabled=false
	await measure("no-shadows",n)
	zone.sun.shadow_enabled=true
	await measure("steady-again",n)
	Engine.max_fps=caps
	DisplayServer.window_set_vsync_mode(mode)
