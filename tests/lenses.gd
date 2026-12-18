extends SceneTree
## Stress the real orbit limits, screen picking and map typesetting.
## Known terrain in this isolated rig is for camera coverage only.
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
	check("typed names",labels==main.atlas.names)
	chart_views+=1
	visible_names+=labels.size()
	for j in labels.size():
		var r=labels[j].rect
		check("top",r.position.y>=81.)
		check("bottom",r.end.y<=h.size.y-112.)
		check("picking",main.atlas.pick(r.get_center())==labels[j].id)
		if h.panel.visible:check("sheet",not r.intersects(h.panel.get_rect()))
		for elem in h.hits:
			check("label "+labels[j].id+" under "+elem.id,not r.intersects(elem.rect))
		for k in range(j+1,labels.size()):
			check("label collision",not r.intersects(labels[k].rect))
		for symbol in main.atlas.symbols:
			check("overlap "+symbol.id,not r.intersects(symbol.rect))

func run():
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	if not main.qa_mode or DisplayServer.get_name()=="headless":quit(2);return
	var g=main.game
	for r in g.s.regions.values():r.known=true
	g.clear_cache()
	for id in g.s.regions:
		main.switch_scene(id,false)
		await process_frame
		check("region",main.view==id)
		var state=g.s.duplicate(true)
		for mark in 24:
			main.angle=TAU*mark/24.
			for pos in [Vector2(1,1),Vector2(-1,-1),Vector2(-1,1),Vector2(1,-1)]:
				for span in [6.,12.,42.,62.]:
					main.pivot.x=pos.x*95.
					main.pivot.z=pos.y*95.
					main.span=span
					main.update_camera()
					check_ground()
		main.reset_camera()
		check("unchanged",g.s==state)
		await process_frame
		RenderingServer.force_draw(false)
		check("no signage",main.hud.map_labels.is_empty())
	main.new_game(41)
	var state=g.s.duplicate(true)
	for style in ["field","cabin"]:
		main.dispatch("skin/"+style)
		for idx in [1,3]:
			main.dispatch("scale/"+str(idx))
			for layer in ["lands","lines","goods"]:
				main.dispatch("layer/"+layer)
				for k in range(5):
					main.pivot=Vector3(592+85*(k%3-1),0,450+53*(k%2))
					main.span=[194.,321.,480.,753.,937.][k]
					main.update_camera()
					await process_frame
					RenderingServer.force_draw(false)
					check_labels()
					main.pin("C")
					await process_frame
					RenderingServer.force_draw(false)
					check_labels()
					main.dispatch("close")
					main.selection=""
					main.reset_camera()
	check("still paused",g.s==state)
	check("chart frames",chart_views==120)
	check("visible names",visible_names>=250)
	check("orbit sweep",orientations==12*24*4*4)
	print("LENSES poses=",orientations," names=",visible_names," charts=",chart_views," checks=",checks," errors=",errors)
	quit(1 if errors else 0)
