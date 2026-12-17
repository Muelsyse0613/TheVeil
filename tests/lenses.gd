extends SceneTree
## Orbit extremes, projection of the four corners at water level, nameplate
## collision checks, and deterministic UI replay when the lens is locked.
var main
var errors=0
var checks=0
var orientations=0
var chart_views=0
var visible_names=0
func _initialize():call_deferred("run")
func check(desc,predicate):
	checks+=1
	if predicate:return
	if errors<12:printerr("LENS ",desc," ",main.view," ",main.angle," ",main.span," ",main.pivot)
	errors+=1

func check_ground():
	var cam=main.camera
	var box=main.district.meshes.site.get_aabb()
	var water=main.district.layout.water
	for v in [Vector2.ZERO,Vector2.RIGHT,Vector2.DOWN,Vector2.ONE]:
		var pos=main.hud.size*v
		var ray=cam.project_ray_normal(pos)
		var start=cam.project_ray_origin(pos)
		var p=start+ray*((water-start.y)/ray.y)
		check("视野边缘 x",p.x>box.position.x+.85 and p.x<box.end.x-.85)
		check("视野边缘 z",p.z>box.position.z+.85 and p.z<box.end.z-.85)
	orientations+=1

func check_labels():
	var h=main.hud
	var labels=h.map_labels
	chart_views+=1
	visible_names+=labels.size()
	for j in labels.size():
		var r=labels[j]
		check("顶栏",r.position.y>=(104. if h.skin=="cabin" else 71.))
		check("底栏",r.end.y<=(h.size.y-110. if h.skin=="cabin" else h.size.y-90.))
		if h.panel.visible:check("检查页",not r.intersects(h.panel.get_rect()))
		for elem in h.hits:
			if elem.id.begins_with("pin/") and elem.id!="pin/corps":continue
			check(elem.id,not r.intersects(elem.rect))
		for k in range(j+1,labels.size()):
			check("地名碰撞",not r.intersects(labels[k]))

func run():
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	if not main.qa_mode or DisplayServer.get_name()=="headless":quit(2);return
	var g=main.game
	check("工兵",g.command("survey","pass")=="")
	g.skip_month()
	for id in ["A","B","C","D","E","W"]:
		main.switch_scene(id,false)
		await process_frame
		var state=g.s.duplicate(true)
		for mark in 24:
			main.angle=TAU*mark/24.
			for pos in [Vector2(1,1),Vector2(-1,-1),Vector2(-1,1),Vector2(1,-1)]:
				for span in ([18.,85.,103.] if id=="W" else [12.,42.,62.]):
					main.pivot.x=pos.x*95.
					main.pivot.z=pos.y*95.
					main.span=span
					main.update_camera()
					check_ground()
		main.reset_camera()
		check("时间和账本",g.s==state)
	if "geometry" not in OS.get_cmdline_user_args():
		# Ask the renderer for an actual frame. macOS can defer screen
		# presentation indefinitely while another window covers the game.
		for style in ["field","cabin"]:
			main.dispatch("skin/"+style)
			for idx in [1,3]:
				main.dispatch("scale/"+str(idx))
				for j in 16:
					main.angle=PI*j/8.
					main.pivot=Vector3.ZERO
					main.span=[85.,65.,103.,49.][j%4]
					main.update_camera()
					await process_frame
					RenderingServer.force_draw(false)
					check_labels()
					for k in ["C","E"]:
						main.pin(k)
						await process_frame
						RenderingServer.force_draw(false)
						check_labels()
						main.dispatch("close")
				main.reset_camera()
		check("地图实绘次数", chart_views==192)
		check("实际可见地名",visible_names>=192)
		print("CHART frames=",chart_views," total_names=",visible_names)
	main.dispatch("skin/field")
	main.dispatch("scale/1")
	main.new_game(41)
	main.game.auto_pause=false
	main.dispatch("mode/dusk")
	var baseline=main.Game.new(41)
	var fixture=main.Game.integers(JSON.parse_string(FileAccess.get_file_as_string("res://tests/fixtures/Tianmu_TestCases.json"))).cases[2]
	check("验收路线",fixture.id=="T2")
	for m in 18:
		var n=m+1
		for cmd in fixture.orders:
			if cmd.month==n:
				for action in cmd.commands:
					var site=main.game.c.sites.get(action,"")
					check(action,baseline.command(action,site)=="")
					check(action,main.game.command(action,site)=="")
		baseline.skip_month()
		main.game.speed=1. if m%2 else 5.
		main.game.paused=false
		main.game.advance(90./main.game.speed)
		main.game.paused=true
		main.switch_scene("W",false)
		main.dispatch("skin/cabin" if m%2 else "skin/field")
		main.switch_scene(["A","B","C","D","E"][m%5],false)
		await process_frame
		check("单月切图回放 "+str(n),baseline.s==main.game.s)
		check("锁定黄昏",is_equal_approx(main.district.atmosphere.sun_angle,.462))
		check("视图存档",main.archive.open_slot("auto").error=="")
	print("LENSES  poses=",orientations," months=",g.s.reports.size()," checks=",checks," errors=",errors)
	quit(1 if errors or orientations!=1728 or checks<13824 else 0)
