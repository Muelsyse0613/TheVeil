extends SceneTree
## Art QA of different states, driven by real commands. No game saves are used.
var main
func _initialize():
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.work/shots"))
	call_deferred("start")
func shot(key: String,lit="dawn",pos=null,zoom=0.,yaw=0.):
	main.hud.toast_time=0
	main.light_mode=lit
	main.air(.02,true)
	if pos!=null:
		main.pivot=pos
		main.span=zoom
		main.angle=yaw
		main.update_camera()
	for j in 9:await process_frame
	RenderingServer.force_draw(false)
	var pic=root.get_texture().get_image()
	pic.save_png("res://.work/shots/"+key+".png")
	pic.resize(900,563,Image.INTERPOLATE_LANCZOS)
	pic.save_png("res://.work/shots/"+key+"-sm.png")
	print(key,"  ",main.view,"   ",main.game.s.month,"   ",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)," draws")
func order(list):
	for id in list:
		if id==".":main.game.skip_month()
		else:
			var err=main.game.command(id,main.game.c.sites.get(id,""))
			if err:printerr("Order ",id," failed ",err)
	main.hud.show_page("")
func start():
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	main.hud.visible=false
	main.game.auto_pause=false
	var areas=OS.get_cmdline_user_args()
	for id in areas:
		if not id in ["A","B","C","D","E","W"]:continue
		main.game.start(41)
		if id=="E":order(["survey",".","lease"])
		main.switch_scene(id,false)
		await shot(id+"-start")
		if id=="B":
			order(["farm"])
			await shot("B-work","day")
			order([".",".","hub","."])
			await shot("B-done","dawn")
			await shot("B-detail","day",main.district.points.farm,17.,-.37)
			await shot("B-wheat","dawn",Vector3(5,1,10),16.,-.57)
			await shot("B-wheel","dawn",Vector3(-9,1,-2),15.,-.66)
			await shot("B-market","day",Vector3(9,1,-6),14.5,.65)
		elif id=="C":
			order(["town"])
			await shot("C-work","day")
			order([".",".",".",".",".","."])
			await shot("C-done","day")
			await shot("C-night","night")
			await shot("C-detail","dawn",main.district.points.town,21.,-.3)
			await shot("C-pit","day",Vector3(-11.6,9.3,-8.),22.,.54)
		elif id=="A":
			order(["home"])
			await shot("A-work","day",Vector3(-17.,4.,-11.),19.,-.63)
			order([".","."])
			await shot("A-done","dusk")
		elif id=="D" or id=="W":
			if id=="D":
				await shot("D-ruin","day",Vector3(6.82,7.8,-9.),16.,-.52)
				await shot("D-bridge","dawn",Vector3(-7.,2.,2.),18.,.37)
				main.reset_camera()
			order(["survey",".","swap","ad"])
			await shot(id+"-work","day")
			order([".",".","de",".","."])
			main.game.s.day=11
			main.refresh()
			await shot(id+"-done","dawn")
		elif id=="E":
			await shot("E-exchange","dawn",Vector3(-4.2,3.773,-13.4),14.,-.53)
			await shot("E-terminal","day",Vector3(8.161,4.82,-1.),15.,-.44)
			main.reset_camera()
			order(["ad",".",".","de",".","."])
			main.game.s.day=8
			main.refresh()
			await shot("E-done","dusk")
		main.reset_camera()
	quit()
