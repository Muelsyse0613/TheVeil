extends SceneTree
## Art review rig. Captures districts without the HUD at fixed light, season
## and lens so that model and material passes can be compared frame by frame.
## godot --path . --resolution 1440x900 --script res://tools/lookdev.gd -- --out=res://.work/south/lookdev/base A F:12:night C:7:day:16
## Each shot is REGION[:calendar month[:day|dusk|night|dawn[:span[:angle[:x:z]]]]].
## --busy captures streets at full freight and population.
var main
var out="res://.work/south/lookdev/latest"

func _initialize():call_deferred("run")

func frames(n:=1):
	for i in n:await process_frame

## --pair=res://before,res://after[,res://third] NAME... writes a side-by-side
## sheet, one column per folder and one row per shot.
func compare(pair: String,names: Array):
	var dirs=pair.split(",")
	var rows=[]
	for name in names:
		var row=[]
		for dir in dirs:
			var img=Image.load_from_file(dir.path_join(name+".png"))
			if not img:break
			img.resize(img.get_width()/2,img.get_height()/2,Image.INTERPOLATE_LANCZOS)
			row.append(img)
		if row.size()==dirs.size():rows.append(row)
	if not rows:return
	var w=rows[0][0].get_width()
	var h=rows[0][0].get_height()
	var sheet=Image.create((w+6)*dirs.size()-6,(h+6)*rows.size()-6,false,Image.FORMAT_RGB8)
	sheet.fill(Color("10181c"))
	for i in rows.size():
		for j in dirs.size():sheet.blit_rect(rows[i][j],Rect2i(Vector2i.ZERO,Vector2i(w,h)),Vector2i(j*(w+6),i*(h+6)))
	sheet.save_png(out.path_join("compare.png"))
	print("LOOKDEV sheet ",rows.size()," rows ",dirs.size()," columns")

func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--pair="):
			for opt in OS.get_cmdline_user_args():
				if opt.begins_with("--out="):out=opt.trim_prefix("--out=")
			DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
			compare(arg.trim_prefix("--pair="),Array(OS.get_cmdline_user_args()).filter(func(a):return not a.begins_with("--")))
			quit(0)
			return
	var shots=[]
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):out=arg.trim_prefix("--out=")
		elif not arg.begins_with("--"):shots.append(arg)
	if not shots:shots=["A","B","C","F"]
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out))
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await frames(6)
	for id in main.game.s.regions:main.game.s.regions[id].known=true
	for spec in shots:
		var part=spec.split(":")
		var id=part[0]
		var month=int(part[1]) if part.size()>1 else 5
		main.light_mode=part[2] if part.size()>2 else "day"
		# Absolute month 1 is April. Keep the year inside the first civil season.
		main.game.s.month=posmod(month-4,12)+1
		main.game.s.day=15
		main.switch_scene(id,false,true)
		if part.size()>3:main.span=float(part[3])
		if part.size()>4:main.angle=float(part[4])
		if part.size()>6:main.pivot=Vector3(float(part[5]),main.pivot.y,float(part[6]))
		main.hud.visible=false
		# --busy shows a district at full freight and a large population.
		if "--busy" in OS.get_cmdline_user_args() and main.district.traffic:
			main.district.traffic.public.merge({"freight":40,"people":40000},true)
		main.update_camera()
		main.air(0.,true)
		await frames(24)
		main.air(.016,true)
		# --time=a,b,... captures the shot again at each street clock second.
		var clocks=[-1.]
		for opt in OS.get_cmdline_user_args():
			if opt.begins_with("--time="):clocks=Array(opt.trim_prefix("--time=").split(",")).map(func(t):return float(t))
		for clock in clocks:
			var name=spec.replace(":","_")
			if clock>=0. and main.district.traffic:
				main.district.traffic.elapsed=clock
				main.district.traffic.animate(0.,(main.game.s.day-1.+main.game.s.part)/main.game.c.calendar.days,0.)
				name+="_t%d"%int(clock)
			RenderingServer.force_draw(false)
			await frames(2)
			var image=root.get_texture().get_image()
			image.save_png(out.path_join(name+".png"))
			print("LOOKDEV ",name," draws=",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
				" prims=",Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
	quit(0)
