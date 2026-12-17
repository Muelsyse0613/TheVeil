extends Node
const WindowFit=preload("res://scenes/window_fit.gd")
const District = preload("res://scenes/regions/district.gd")
const Game = preload("res://sim/game.gd")
const Hud = preload("res://ui/hud.gd")
const Archive=preload("res://sim/archive.gd")
const Maps=preload("res://scenes/maps.gd")
var game=Game.new()
var archive
var muted=false
var reflections=true
var paper_labels=true
var entries={}
var qa_mode=false
var selected_ledger=0
var test_dir=""
var sound=preload("res://audio/soundscape.gd").new()
var click_origin=Vector2.ZERO
var hud=Hud.new()
var district
var camera := Camera3D.new()
var pivot := Vector3.ZERO
var angle := 0.0
var span := 42.0
var view := ""
var previous := "A"
var poses := {}
var selection := ""
var target := ""
var focus_key := ""
var aside=0.
var target_aside=0.
var moving := false
var scene_click=false
var moved := 0.
var light_mode := "auto"
var curtain := ColorRect.new()
var fade: Tween
var backgrounded:=false
var previous_fps:=-1
var current_page:
	get:return hud.panel.page

func _ready() -> void:
	get_tree().auto_accept_quit=false
	# HUD draws in physical pixels. Keep glyphs from being rasterized twice.
	get_viewport().oversampling_override=1.
	qa_mode=OS.get_cmdline_args().has("--script") or OS.get_cmdline_args().has("-s") or "--verify-package" in OS.get_cmdline_user_args()
	test_dir=("res://.work/playtest" if OS.has_feature("editor") and not "--verify-package" in OS.get_cmdline_user_args() else "user://verification") if qa_mode else "user://"
	WindowFit.prepare(get_window(),not qa_mode or "--fit-window" in OS.get_cmdline_user_args())
	if "--verify-package" in OS.get_cmdline_user_args():get_window().title="天幕 · 离线验收"
	archive=Archive.new(test_dir)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--seed=") and arg.substr(7).is_valid_int():game.start(int(arg.substr(7)))
	add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.far = 260
	camera.current = true
	add_child(curtain)
	curtain.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	curtain.color=Color("19293300")
	curtain.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(hud)
	hud.init(self)
	add_child(sound)
	sound.setup(qa_mode and not "--listen" in OS.get_cmdline_user_args())
	if not qa_mode:apply_options(archive.preferences())
	game.changed.connect(refresh)
	game.new_day.connect(hud.queue_redraw)
	game.settled.connect(on_month)
	switch_scene("A",false)
	get_viewport().size_changed.connect(update_camera)

func save_pose() -> void:
	if view:poses[view]={"x":pivot.x,"y":pivot.y,"z":pivot.z,"angle":angle,"span":span}

func switch_scene(id: String, transition:=true,rebuild:=false):
	if id=="E" and not game.s.wire:
		hud.show_page("region","E")
		return
	if id!=view or rebuild:
		aside=0.
		target_aside=0.
		if not rebuild:save_pose()
		if district:
			remove_child(district)
			district.queue_free()
		if view!="W" and view and not rebuild:previous=view
		target=""
		focus_key=""
		view=id
		district=District.new()
		add_child(district)
		district.setup(id)
		if id=="W":
			district.configure_atlas()
			district.survey_progress.connect(hud.queue_redraw)
		district.optics.setup(camera,district,int(reflections))
		district.prepare_air()
		air(0.,true)
		selection=""
		if poses.has(id):
			var v=poses[id]
			angle=v.angle
			span=v.span
			pivot=Vector3(v.x,v.y,v.z)
		else:reset_camera()
		if transition:
			if fade:fade.kill()
			curtain.color.a=.76
			fade=create_tween()
			fade.tween_property(curtain,"color:a",0.,.23)
	hud.show_page("")
	refresh()
	update_camera()

func reset_camera():
	aside=0.
	target_aside=0.
	var v=Maps.VIEWS[view]
	angle=v[4]
	pivot=Vector3(v[0],v[1],v[2])
	span=v[3]
	update_camera()

func clear_sheet_margin():
	if aside>0.:
		pivot=camera.position-camera.basis.z*(114.0 if view=="W" else 82.0)
	aside=0.
	target_aside=0.

func frame_inspection():
	# Keep the chosen structure in the open part of the map while its sheet is
	# present. This is a composition offset, never a mutation of the saved camera.
	target_aside=0.
	if not district or not view or not selection or not hud.visible:return
	if not current_page in ["region","place","route","trade","forecast","corps"]:return
	if not district.points.has(selection) and not district.buildings.has(selection):return
	if selection=="train" or selection in Maps.RAILS:return
	if current_page=="region" and view=="W" and hud.panel.detail!=selection:return
	var bounds=Maps.bounds(district,selection)
	var axis=camera.basis.x
	var radius=minf(165.,absf(axis.dot(bounds.size*Vector3(signf(axis.x),0.,signf(axis.z))))*.5*hud.size.y/span)
	var x=(bounds.get_center()-pivot).dot(axis)*hud.size.y/span+hud.size.x*.5
	if x>hud.size.x+radius or x<hud.panel.position.x-radius-14.:return
	target_aside=clampf((x+radius+39.-hud.panel.position.x)*span/hud.size.y,0.,span*.83)

func update_camera() -> void:
	var tilt=-56 if view=="W" else -38
	var shift=Basis(Vector3.UP,angle).x*aside
	# Calculate the size of the entire rotated ground footprint. A constant
	# pan radius exposes square edges when the lens is wide or the player turns.
	var win=get_viewport().get_visible_rect().size
	var aspect=win.x/maxf(win.y,1.)
	var half=Vector2(aspect,1./sin(deg_to_rad(-tilt)))*.5
	var dx=Vector2(absf(cos(angle)),absf(sin(angle)))
	var reach=Vector2(half.dot(dx),half.dot(Vector2(dx.y,dx.x)))
	var field=district.meshes["site"].get_aabb()
	var bounds=Vector2(field.size.x,field.size.z)*.5-Vector2(1.8,1.8)
	var anchor=Vector2(field.get_center().x,field.get_center().z)
	var offset=(pivot.y-district.layout.water)/tan(deg_to_rad(-tilt))
	anchor+=Vector2(sin(angle),cos(angle))*offset
	var max_span=minf((bounds.x-1.)/reach.x,(bounds.y-1.)/reach.y)
	span=minf(span,max_span)
	var margin=bounds-span*reach
	var lower=anchor-margin
	var upper=anchor+margin
	var limit=59. if view=="W" else 23.
	pivot.x=clampf(pivot.x,maxf(lower.x,-limit),minf(upper.x,limit))
	pivot.z=clampf(pivot.z,maxf(lower.y,-limit),minf(upper.y,limit))
	shift.x=clampf(shift.x,lower.x-pivot.x,upper.x-pivot.x)
	shift.z=clampf(shift.z,lower.y-pivot.z,upper.y-pivot.z)
	var rot:=Basis(Vector3.UP,angle)*Basis(Vector3.RIGHT,deg_to_rad(tilt))
	camera.transform=Transform3D(rot,pivot+shift+rot.z*(114.0 if view=="W" else 82.0))
	camera.size=span
	district.optics.update()
	hud.queue_redraw()

func refresh():
	var s=game.s
	hud.update_data()
	var r=hud.report
	var planned=(r.ab.shipped>0 if view=="B" else (r.ac.shipped>0 if view in ["A","C"] else r.trade.ok))
	district.refresh({"south":s.south,"north":s.north,"wire":s.wire,"finished":s.finished,
		"jobs":[s.corps.get("id",""),s.civil.get("id","")],"planned":planned and not s.result,
		"deliveries":s.exchanges,"report":r,"month":s.month,"ended":not s.result.is_empty(),
		"last":(s.reports.back() if s.reports else {})})
	if district.traffic:district.traffic.animate(0.,(s.day-1.+s.part)/game.c.calendar.days,game.speed)

func on_month(report):
	selected_ledger=0
	sound.events(game.s,true)
	hud.toast_time=0.
	if not game.s.result:
		var err=archive.save("auto",game,view_data(),options())
		if err:hud.tell(err)
	if district.atmosphere:air(0.,true)
	if game.s.result:
		hud.visible=true
		selection=""
		hud.show_page("ending")
	elif game.notice:show_notice()
	else:
		hud.tell("%s结算完成    存粮 %d   燃料 %d   民心 %d"%[game.date(report.month).short,game.s.grain_a,game.s.fuel_a,game.s.morale])

func show_notice():
	hud.visible=true
	var p={"risk":"ledger","reply":"telegram","arrival":"trade"}
	var key=game.notice
	game.notice=""
	hud.show_page(p[key])
	if key=="risk":hud.tell("调度室预警    本月预计断供")
	if key=="arrival":hud.tell("首班北线列车抵达    回程粮车已入库")

func labels() -> Array:
	return Maps.labels(self)

func options():
	return {"muted":muted,"light":light_mode,"scale":hud.text_scale,"auto_pause":game.auto_pause,
		"labels":paper_labels,"reflections":reflections,"guide":hud.guide,"skin":hud.skin,
		"audio_levels":sound.levels.duplicate()}

func apply_options(p,restore_audio:=true):
	if not p:return
	if restore_audio:
		muted=p.muted
		sound.apply_levels(p.get("audio_levels",{}))
		sound.quiet(muted)
	light_mode=p.light
	game.auto_pause=p.auto_pause
	paper_labels=p.labels
	hud.hidden_map=not p.labels
	reflections=p.reflections
	hud.skin=p.get("skin",hud.skin)
	hud.text_scale=float(p.scale)
	hud.guide=p.guide
	hud.layout()

func write_options():
	if qa_mode:return
	var err=archive.settings(options())
	if err:hud.tell(err)

func view_data():
	save_pose()
	return {"area":view,"previous":previous,"selection":selection,"poses":poses,
		"skipped":hud.skipped,"mail_stowed":hud.mail_stowed}

func slot_list():
	entries.clear()
	for slot in ["manual","auto"]:
		var record=archive.open_slot(slot)
		if record.error:
			entries[slot]={"error":record.error}
		else:
			var obj=record.data.state
			entries[slot]={"error":"","msg":game.date(obj.month).short+" %02d 日   ·   天幕 %d"%[obj.day,obj.seed]}
	hud.show_page("save")

func save_here():
	var err=archive.save("manual",game,view_data(),options())
	if err:hud.tell(err)
	else:
		sound.action("seal")
		hud.tell("手动存档已写入。")
		slot_list()

func load_here(slot: String):
	var read=archive.restore(slot,game)
	if read.error:
		hud.tell(read.error)
		return
	var p=read.data
	sound.reset(game.s)
	poses=p.view.poses
	previous=p.view.previous
	hud.skipped=p.view.get("skipped",false)
	hud.mail_stowed=p.view.get("mail_stowed",false)
	# Headphones and mute belong to this session, even when loading an older slot.
	apply_options(p.options,false)
	selected_ledger=0
	switch_scene(p.view.area,true,true)
	selection=p.view.selection
	hud.tell("恢复至 "+game.date().short+" %02d 日，时间已暂停。"%game.s.day)
	if game.s.result:hud.show_page("ending")

func new_game(seed_value):
	if not game.start(seed_value):
		hud.tell("天幕编号应介于 1 与 2147483646 之间。")
		return
	poses={}
	hud.skipped=false
	hud.mail_stowed=false
	sound.reset(game.s)
	previous="A"
	selected_ledger=0
	switch_scene("A",true,true)
	hud.tell("新一局    天幕 %d    复兴历 %s"%( [seed_value,game.date().short] ))

func option(key):
	match key:
		"pause":game.auto_pause=not game.auto_pause
		"mute":
			muted=not muted
			sound.quiet(muted)
			hud.tell("声音已关闭" if muted else "声音已开启")
		"guide":
			hud.guide=not hud.guide
			if hud.guide:
				hud.skipped=false
				hud.mail_stowed=false
		"labels":
			paper_labels=not paper_labels
			hud.hidden_map=not paper_labels
		"quality":
			reflections=not reflections
			save_pose()
			switch_scene(view,false,true)
			hud.show_page("settings")
	write_options()
	hud.queue_redraw()
	hud.panel.queue_redraw()

func issue(key: String,site: String="",value:=0):
	var previous_reserve=game.s.reserve
	var reason=game.command(key,site,value)
	if reason:
		hud.tell(reason)
		return
	var before=sound.cues
	sound.events(game.s,false)
	if before==sound.cues:
		if key=="reserve":
			if previous_reserve!=value:sound.action("notch")
		elif key in ["stop","resume"]:sound.action("latch" if key=="stop" else "lever")
		else:sound.action("seal")
	if game.notice:
		show_notice()
		return
	if game.c.projects.has(key):
		var project=game.c.projects[key]
		selection=key if project.region==view else (project.region if view=="W" else "")
		hud.show_page("region",project.region)
		hud.tell(project.name+"已开工，预计 "+game.date(game.s.month+project.months-1).short+"末完成。")
	elif key in ["rat","free"]:hud.show_page("policy")
	else:hud.show_page("trade")

func dispatch(action: String):
	if not action or action=="hud":return
	if hud.toast_time>0. and not action.begins_with("cam/"):
		hud.toast_time=0.
		hud.queue_redraw()
	var pair=action.split("/",false,1)
	var id=pair[0]
	var arg=pair[1] if pair.size()>1 else ""
	var s=game.s
	# Only an intentional change gets a voice. Reopening a letter is not a delivery.
	var opening=current_page!=id or hud.panel.detail!=arg
	match id:
		"open_mail","telegram":
			if current_page!="telegram":sound.action("mail")
		"map","visit","locate","destination":
			if (id=="map" and view!="W") or (id in ["locate","destination"] and view!="W"):sound.action("atlas")
			elif id=="visit" and arg!=view:sound.action("paper")
		"stock","route","place","policy","region","build","corps","forecast","order","events","calendar","trade","contract","help","statements","record":
			if opening:sound.action("paper")
		"ledger","report":
			if current_page!="ledger" or selected_ledger!=int(arg):sound.action("paper")
		"option":
			if arg!="mute":sound.action("notch")
		"mode":
			if arg!=light_mode:sound.action("notch")
		"skin":
			if arg!=hud.skin:sound.action("notch")
		"scale":
			if Archive.TEXT[int(arg)]!=hud.text_scale:sound.action("notch")
	match id:
		"close":hud.show_page("")
		"save":
			game.paused=true
			slot_list()
		"store":
			if entries.manual.error=="暂无存档":save_here()
			else:hud.show_page("overwrite")
		"overwrite_yes":save_here()
		"load":hud.show_page("restore",arg)
		"restore_yes":load_here(arg)
		"new":
			game.paused=true
			hud.show_page("new")
		"restart":hud.show_page("restart",arg)
		"start":new_game(int(arg))
		"option":option(arg)
		"preview":
			if muted:hud.tell("已静音。按 M 或关闭静音后试听。")
			elif sound.levels[sound.lane(arg)]==0:hud.tell("此项音量为零。拖动刻度后再试听。")
			else:sound.preview(arg)
			hud.panel.queue_redraw()
		"audio_reset":
			sound.apply_levels(sound.DEFAULTS)
			write_options()
			hud.panel.queue_redraw()
		"mode":
			light_mode=arg
			air(0.,true)
			write_options()
			hud.panel.queue_redraw()
		"skin":
			if arg in ["field","cabin"]:
				hud.skin=arg
				hud.layout()
				write_options()
		"scale":
			hud.text_scale=Archive.TEXT[int(arg)]
			hud.layout()
			write_options()
		"report":
			selected_ledger=int(arg)
			hud.show_page("ledger")
		"ledger":
			if current_page==id and selected_ledger==0:hud.show_page("")
			else:hud.show_page("ledger")
			selected_ledger=0
		"contract":
			game.paused=true
			hud.show_page("contract",arg)
		"reserve":issue("reserve","",int(arg))
		"destination":
			switch_scene("W")
			pin("D")
		"record":
			if game.c.regions.has(arg):hud.show_page("region",arg)
			else:hud.show_page(arg)
		"skip_guide":
			hud.skipped=true
			hud.tell("已收起引导。电报和调度员手册可随时查阅。")
			hud.show_page("")
		"show_end":hud.show_page("ending")
		"open_mail":hud.show_page("telegram")
		"resume_guide":
			hud.skipped=false
			hud.mail_stowed=false
			hud.show_page("settings")
		"dismiss":
			hud.mail_stowed=true
			hud.tell("电报已暂存，可在底栏「电报」中重读。")
			hud.show_page("")
		"map":switch_scene("W" if view!="W" else previous)
		"visit":
			switch_scene(arg)
		"locate":
			switch_scene("W")
			pin(arg)
		"pin":pin(arg)
		"order":
			game.paused=true
			hud.show_page("confirm",arg)
		"confirm":issue(arg,game.c.sites[arg])
		"cmd":issue(arg)
		"pause":
			if not s.result:
				game.paused=not game.paused
				sound.action("latch" if game.paused else "lever")
				hud.queue_redraw()
		"speed":
			if not s.result:
				if game.paused or game.speed!=game.c.calendar.speeds[int(arg)]:
					sound.action("notch" if hud.skin=="cabin" else "lever")
				game.speed=game.c.calendar.speeds[int(arg)]
				game.paused=false
				hud.queue_redraw()
		"next":
			if not s.result:game.skip_month()
		"menu":
			game.paused=true
			hud.show_page("menu")
		"quit":hud.show_page("quit")
		"exit_now":leave()
		"cam":
			match arg:
				"minus":zoom(1.18)
				"plus":zoom(.84)
				"left":angle+=PI*.125
				"right":angle-=PI*.125
				"compass":reset_camera()
			update_camera()
		_:
			if current_page==id and hud.panel.detail==arg:hud.show_page("")
			else:hud.show_page(id,arg)

func pin(key: String):
	if key!=selection or not current_page:sound.action("touch")
	selection=key
	if game.c.regions.has(key):hud.show_page("region",key)
	elif key=="corps":hud.show_page("corps")
	elif district.buildings.has(key):hud.show_page("place",district.buildings[key].kind)
	elif key=="train":
		if view in ["D","E"]:hud.show_page("trade","train")
		else:hud.show_page("route","ab" if view=="B" else "ac")
	elif view=="E":hud.show_page("trade",key)
	elif game.c.routes.has(key) and view=="W":hud.show_page("route",key)
	elif game.c.projects.has(key):
		var project=game.c.projects[key]
		if game.s.finished.has(key) or game.s[project.crew].get("id")==key:hud.show_page("region",project.region)
		else:dispatch("order/"+key)
	elif key=="observatory":hud.show_page("forecast")
	elif key in ["station","windmill","mill"]:hud.show_page("region",view)
	elif key=="grain":hud.show_page("route","ab")
	elif key in ["slope","mine"]:
		var why=game.validate("town","slope")
		selection="town"
		hud.show_page("region","C")
		hud.tell(why+"    谷底台地已标出" if not game.s.finished.has("town") else "矿镇已在谷底落成。")
	hud.queue_redraw()

func air(delta: float,snap:=false):
	var f=(game.s.day-1.+game.s.part)/game.c.calendar.days
	if district.traffic:district.traffic.animate(delta,f,game.speed)
	if district.atmosphere:
		district.atmosphere.animate(delta,game.date().month,f,game.grade(),light_mode,not game.paused,game.speed,snap)

func aim(at:Vector2,button:String=""):
	var k=""
	if not hud.modal and hud.visible and not moving and not (hud.panel.visible and hud.panel.get_global_rect().has_point(at)):
		if button.begins_with("pin/"):k=button.get_slice("/",1)
		elif button.is_empty() and at.x>0 and at.y>0:k=Maps.pick(at,district,camera)
	if target!=k:
		target=k
		if view=="W":hud.queue_redraw()
	hud.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND if k or (button and button!="hud") else Control.CURSOR_ARROW

func focus():
	var hovered=target if not hud.modal and not moving and hud.visible else ""
	var pick=selection if hud.visible else ""
	var key=hovered+"|"+pick
	if key==focus_key and pick!="train" and hovered!="train":return
	focus_key=key
	var mat=district.optics.grading
	if view=="W":
		mat.set_shader_parameter("hover_area",float(maxi(0,Maps.PROVINCES.find(hovered))))
		mat.set_shader_parameter("chosen_area",float(maxi(0,Maps.PROVINCES.find(pick))))
		mat.set_shader_parameter("target_line",float(maxi(0,Maps.RAILS.find(hovered if hovered in Maps.RAILS and hovered else pick))))
		return
	var item=hovered if hovered else pick
	if item and (district.points.has(item) or district.buildings.has(item)) and (item!="train" or district.train.visible):
		var box=Maps.bounds(district,item)
		mat.set_shader_parameter("focus_centre",box.get_center())
		mat.set_shader_parameter("focus_extent",box.size*.5)
		mat.set_shader_parameter("focus",1. if not hovered else .71)
	else:mat.set_shader_parameter("focus",0.)

# Preserve the player's foreground cap and simulation rate. Only the paused,
# unfocused window needs fewer updates for idle smoke, ripples and lamps.
func sync_frame_rate():
	if backgrounded and game.paused:
		if previous_fps<0 and (Engine.max_fps==0 or Engine.max_fps>12):
			previous_fps=Engine.max_fps
			Engine.max_fps=12
	elif previous_fps>=0:
		Engine.max_fps=previous_fps
		previous_fps=-1

func _exit_tree():
	backgrounded=false
	sync_frame_rate()

func _process(delta: float) -> void:
	if backgrounded:sync_frame_rate()
	if not is_equal_approx(aside,target_aside):
		aside=lerpf(aside,target_aside,1.-exp(-delta*24.))
		if absf(aside-target_aside)<.012:aside=target_aside
		update_camera()
	focus()
	game.advance(delta)
	air(delta)
	sound.tick(delta,district,camera,game)
	var turn:=int(Input.is_key_pressed(KEY_Q))-int(Input.is_key_pressed(KEY_E))
	if turn and not hud.modal:
		clear_sheet_margin()
		angle+=turn*1.4*delta
		update_camera()

func pan(delta: Vector2):
	clear_sheet_margin()
	var dist=span/get_viewport().get_visible_rect().size.y
	var axis=camera.basis.z.slide(Vector3.UP).normalized()
	pivot-=(camera.basis.x*delta.x+axis*delta.y/absf(camera.basis.z.y))*dist
	var limit=59 if view=="W" else 23
	pivot.x=clampf(pivot.x,-limit,limit)
	pivot.z=clampf(pivot.z,-limit,limit)
	update_camera()

func zoom(factor: float):
	clear_sheet_margin()
	span=clampf(span*factor,18 if view=="W" else 12,103 if view=="W" else 62)
	update_camera()

func _input(event: InputEvent):
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT:
		if event.pressed:
			# Repair an interrupted drag before hit testing a fresh press.
			scene_click=false
			if hud.panel.drag_gain:hud.panel.finish_gain()
			hud.drag_gate=false
		else:
			scene_click=moving
			moving=false
	if event is InputEventKey and event.pressed and not event.echo:
		if hud.modal and not event.keycode in [KEY_ESCAPE,KEY_M]:
			get_viewport().set_input_as_handled()
			return
		match event.keycode:
			KEY_SPACE:dispatch("pause")
			KEY_TAB:dispatch("map")
			KEY_ESCAPE:
				if not hud.visible:
					hud.visible=true
					frame_inspection()
				elif current_page:hud.show_page("")
				elif selection:
					selection=""
					hud.queue_redraw()
				else:dispatch("menu")
			KEY_F2:
				hud.visible=not hud.visible
				hud.hover=""
				hud.pressed=""
				hud.drag_gate=false
				hud.panel.drag_scroll=false
				hud.panel.finish_gain()
				sound.end_preview()
				frame_inspection()
				target=""
				focus_key=""
			KEY_F3:dispatch("skin/field" if hud.skin=="cabin" else "skin/cabin")
			KEY_F5:
				hud.visible=true
				game.paused=true
				slot_list()
			KEY_M:option("mute")
			_:return
		get_viewport().set_input_as_handled()

func _unhandled_input(event: InputEvent) -> void:
	if hud.modal:return
	if event is InputEventMouseButton:
		if event.button_index==MOUSE_BUTTON_LEFT:
			if event.pressed:
				moving=true
				click_origin=event.position
				moved=0.0
			elif scene_click and moved<5 and event.position.distance_to(click_origin)<5:
				var found=Maps.pick(event.position,district,camera) if hud.visible else ""
				if found:pin(found)
				else:
					selection=""
					hud.show_page("")
		elif event.pressed:
			if event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
				zoom(pow(.91,clampf(event.factor,.06,2.5)*(1 if event.button_index==MOUSE_BUTTON_WHEEL_UP else -1)))
	if event is InputEventMouseMotion and moving and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		moved+=event.relative.length()
		if moved>=5:pan(event.relative)
	if event is InputEventMagnifyGesture:zoom(1./event.factor)
	if event is InputEventPanGesture:zoom(pow(1.03,event.delta.y))

func _notification(what):
	if what==NOTIFICATION_WM_WINDOW_FOCUS_IN and is_node_ready():
		backgrounded=false
		sync_frame_rate()
	if what==NOTIFICATION_WM_WINDOW_FOCUS_OUT and is_node_ready():
		# Capture and replay jobs use their own frame clocks.
		backgrounded=not qa_mode or "--test-background" in OS.get_cmdline_user_args()
		sync_frame_rate()
		moving=false
		scene_click=false
		hud.drag_gate=false
		hud.panel.drag_scroll=false
		hud.panel.finish_gain()
		sound.end_preview()
		hud.pressed=""
		hud.panel.pressed=""
		hud.queue_redraw()
	if what==NOTIFICATION_WM_CLOSE_REQUEST and is_node_ready():
		if qa_mode:leave()
		else:
			game.paused=true
			hud.visible=true
			hud.show_page("quit")

func leave():
	game.paused=true
	sound.stop_all()
	await get_tree().create_timer(.16).timeout
	get_tree().quit()
