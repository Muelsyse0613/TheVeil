extends SceneTree
var main
var errors=0
func _initialize():
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.work/shots"))
	_run.call_deferred()
func frames(n=4):
	for j in n:await process_frame
func shot(key):
	await frames(8)
	RenderingServer.force_draw(false)
	var im=root.get_texture().get_image()
	if im==null or im.is_empty() or im.get_size()!=root.size:
		printerr("Missing frame ",key)
		errors+=1
		return
	if im.save_png("res://.work/shots/"+key+".png")!=OK:errors+=1
	print(key, " ", im.get_size(), "  ",main.view, " ",main.current_page,"  ",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)," draws")
func click(id,panel=false):
	await frames(2)
	var ctrl=main.hud.panel if panel else main.hud
	var found=false
	for rect in ctrl.hits:
		if rect.id==id and not rect.disabled:
			var pos=ctrl.global_position+rect.rect.get_center()
			var move=InputEventMouseMotion.new()
			move.position=pos
			move.global_position=pos
			root.push_input(move,true)
			for down in [true,false]:
				var e=InputEventMouseButton.new()
				e.position=pos
				e.global_position=pos
				e.button_index=MOUSE_BUTTON_LEFT
				e.pressed=down
				root.push_input(e,true)
			found=true
			break
	if not found:
		printerr("button unavailable ",id, " ",main.current_page)
		errors+=1
	await frames(2)

func _run():
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await shot("port")
	await click("open_mail")
	await shot("letter")
	await click("locate/D",true)
	await frames(20)
	await shot("pass")
	await click("order/survey",true)
	await shot("order")
	await click("confirm/survey",true)
	await shot("corps")
	if main.hud.report.ac.cap!=8:errors+=1
	await click("next")
	await shot("reply")
	if not main.game.s.wire or main.game.s.north or main.game.s.month!=2:errors+=1
	await click("close",true)
	await shot("world")
	print("M0_ERRORS=",errors)
	quit(1 if errors else 0)
