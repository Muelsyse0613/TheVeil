extends "res://tests/interaction.gd"
## Exercise input in pixel coordinates through Input, including window scaling.
## The older sound panel tests use local UI units and inject directly at Viewport.
var p
var gains
var previous_pixel=Vector2.ZERO
func pixel(at:Vector2,kind:String):
	var e
	if kind in ["move","hover"]:
		e=InputEventMouseMotion.new()
		e.relative=at-previous_pixel
		e.screen_relative=e.relative
	else:
		e=InputEventMouseButton.new()
		e.button_index=MOUSE_BUTTON_LEFT
		e.pressed=kind=="down"
		inputs+=1
	previous_pixel=at
	e.position=at
	e.global_position=at
	e.button_mask=MOUSE_BUTTON_MASK_LEFT if kind in ["down","move"] else 0
	e.window_id=root.get_window_id()
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func stretch_drag(start:Vector2,middle:Vector2,end:Vector2,values:Array):
	pixel(start,"hover")
	await frames(2)
	pixel(start,"down")
	await frames(2)
	expect("grab knob","ui",p.drag_gain)
	expect("starting value",values[0],gains.ui)
	# A pointer refresh without a button mask is not a mouse-up event.
	pixel(start,"hover")
	await frames(1)
	expect("still held after pointer refresh","ui",p.drag_gain)
	pixel(middle,"move")
	await frames(2)
	expect("value during drag",values[1],gains.ui)
	expect("still grabbed","ui",p.drag_gain)
	pixel(end,"move")
	pixel(end,"up")
	await frames(2)
	expect("value at release",values[2],gains.ui)
	expect("knob released","",p.drag_gain)
	pixel(start,"hover")
	await frames(2)
	expect("no change after release",values[2],gains.ui)
	expect("no pan",false,main.moving)
	print("FADER ",values," actual ",gains.ui)
func _run():
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	if not main.qa_mode or DisplayServer.get_name()=="headless":quit(2);return
	p=main.hud.panel
	gains=main.sound.levels
	label="Retina"
	await frames(10)
	expect("size",Vector2i(2560,1600),root.size)
	await b("menu")
	await b("sound",true)
	expect("page","sound",main.current_page)
	var saved=gains.duplicate()
	var before=main.pivot
	# The shown track runs from x=1097 to 1331 in a 1440 x 900 layout.
	# At 2560 x 1600 this is x=1950..2366. Exercise physical pixels
	# independently from the UI's own coordinate conversion.
	await stretch_drag(Vector2(2216,446),Vector2(2158,446),Vector2(2096,446),[64,50,35])
	await stretch_drag(Vector2(2096,446),Vector2(2262,446),Vector2(2358,446),[35,75,98])
	await stretch_drag(Vector2(2358,446),Vector2(1950,446),Vector2(1450,333),[98,0,0])
	await stretch_drag(Vector2(1950,446),Vector2(2158,444),Vector2(2547,490),[0,50,100])
	# Synthetic capture continues beyond the window bounds before mouse-up.
	await stretch_drag(Vector2(2366,446),Vector2(2158,446),Vector2(-51,416),[100,50,0])
	await stretch_drag(Vector2(1950,446),Vector2(2262,446),Vector2(2620,403),[0,75,100])
	expect("camera unaffected",before,main.pivot)
	for channel in ["notice","world","music"]:
		expect("unchanged "+channel,saved[channel],gains[channel])
	await b("audio_reset",true)
	expect("defaults",saved,gains)
	var cap=Engine.max_fps
	if "--test-background" in OS.get_cmdline_user_args():
		pixel(Vector2(2216,446),"down")
		await frames(2)
		expect("holding before focus change","ui",p.drag_gain)
		main.notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_OUT)
		expect("capture cancelled","",p.drag_gain)
		expect("paused background",12,Engine.max_fps)
		pixel(Vector2(2096,446),"up")
		await frames(2)
		expect("ignore detached release",saved,gains)
		main.notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_IN)
		expect("original frame rate",cap,Engine.max_fps)
		await close_page()
		await key(KEY_SPACE)
		expect("running",false,main.game.paused)
		main.notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_OUT)
		expect("time running normally",cap,Engine.max_fps)
		await key(KEY_SPACE)
		await frames(1)
		expect("pause in background",12,Engine.max_fps)
		main.notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_IN)
		expect("normal on return",cap,Engine.max_fps)
		Engine.max_fps=10
		main.notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_OUT)
		expect("respect low cap",10,Engine.max_fps)
		main.notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_IN)
		expect("return to low cap",10,Engine.max_fps)
		Engine.max_fps=cap
	print("FADERS inputs=",inputs," checks=",checks," errors=",errors)
	quit(1 if errors else 0)
