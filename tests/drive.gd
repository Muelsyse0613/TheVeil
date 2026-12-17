extends SceneTree
## Tests send real viewport inputs. Isolated saves are selected by --script.
var main
var errors=0
var inputs=0
var label=""
var checks=0
var args=OS.get_cmdline_user_args()
var out="res://.work/south/shots"

func _initialize():
	root.title="天幕 · 自动测试 · 独立存档"
	for arg in args:
		if arg.begins_with("--shots-dir="):out=arg.trim_prefix("--shots-dir=")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	call_deferred("_run")

func frames(n:=4):
	var drawn=Engine.get_frames_drawn()
	for i in n:await process_frame
	# A covered macOS window may step without drawing. Rebuild the live hit
	# regions before the next injected click uses those coordinates.
	if n>0 and drawn==Engine.get_frames_drawn():RenderingServer.force_draw(false)

func isolate_input():
	# The fixture injects real events at the Viewport. Keep incidental desktop
	# input out of this test window. The Retina fader test bypasses boot() to
	# exercise the OS-pixel -> logical-coordinate path via the input server.
	DisplayServer.window_set_input_event_callback(Callable(),root.get_window_id())

func boot():
	isolate_input()
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await frames(6)
	if "cabin" in args:await key(KEY_F3)
	if "big" in args:
		main.hud.text_scale=1.30
		main.hud.layout()
		await frames()

func shot(id):
	if not "shots" in args:return
	await frames(3)
	RenderingServer.force_draw(false)
	var image=root.get_texture().get_image()
	if image==null or image.is_empty():
		errors+=1
		return
	if image.save_png(out.path_join(id+".png"))!=OK:errors+=1
	print("SHOT ",id," ",image.get_size()," draws=",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))

func done(id):
	print("%s inputs=%d checks=%d errors=%d"%[id,inputs,checks,errors])
	quit(1 if errors else 0)

func _run():
	await boot()
	done("BOOT")

func expect(k,v,actual):
	checks+=1
	if v!=actual:
		printerr("%s 月 %d 字段 %s 期望 %s 实际 %s"%[label,main.game.s.month,k,str(v).left(140),str(actual).left(140)])
		errors+=1

func key(code):
	for down in [true,false]:
		var e=InputEventKey.new()
		e.keycode=code
		e.pressed=down
		root.push_input(e,true)
	inputs+=1
	await frames(2)

func press(pos,wheel=0):
	var mot=InputEventMouseMotion.new()
	mot.position=pos
	mot.global_position=pos
	root.push_input(mot,true)
	for pressed in [true,false]:
		var e=InputEventMouseButton.new()
		e.button_index=MOUSE_BUTTON_LEFT if wheel==0 else (MOUSE_BUTTON_WHEEL_DOWN if wheel>0 else MOUSE_BUTTON_WHEEL_UP)
		e.factor=absf(wheel) if wheel else 1
		e.position=pos
		e.global_position=pos
		e.pressed=pressed
		root.push_input(e,true)
	inputs+=1
	await frames(2)

func b(id,on_panel=false):
	if errors:return
	var h=main.hud
	var p=h.panel
	on_panel=on_panel or (p.visible and p.wide)
	var control=p if on_panel else h
	var did_wrap=false
	for attempt in 32:
		for item in control.hits:
			if item.id!=id:continue
			if item.disabled:
				expect("disabled "+id,"",item.tip)
				return
			var pos=item.rect.get_center()
			if on_panel and not p.wide and id!="close" and (pos.y<91 or pos.y>=p.size.y-23):continue
			await press(control.global_position+pos)
			return
		if not on_panel or not p.visible or p.extent<1:break
		if p.scroll>=p.extent-.01:
			if did_wrap:break
			did_wrap=true
			await press(p.global_position+Vector2(44,p.size.y*.5),-120.)
		else:await press(p.global_position+Vector2(44,p.size.y*.5),6.)
	var names=[]
	for h1 in control.hits:names.append(h1.id)
	printerr("不可达：",id," ",p.page,"/",p.detail," ",main.view," modal ",h.modal," scroll ",p.scroll,"/",p.extent," ",names)
	errors+=1

