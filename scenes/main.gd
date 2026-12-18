extends Node
const ResearchDesk=preload("res://ui/academy.gd")
const WindowFit=preload("res://scenes/window_fit.gd")
const Parcels=preload("res://sim/parcels.gd")
const Primer=preload("res://sim/primer.gd")
const District = preload("res://scenes/regions/district.gd")
const Game = preload("res://sim/game.gd")
const Hud = preload("res://ui/hud.gd")
const Archive=preload("res://sim/archive.gd")
const Maps=preload("res://scenes/maps.gd")
var game=Game.new()
var practice={}
var survey=preload("res://ui/survey.gd").new()
var archive
var muted=false
var reflections=true
var paper_labels=true
var entries={}
var survey_return={}
var qa_mode=false
var motion_art=true
var selected_ledger=0
var edition_return=-1
var handbook_return={}
var research_bookmark={}
var test_dir=""
var sound=preload("res://audio/soundscape.gd").new()
var click_origin=Vector2.ZERO
var hud=Hud.new()
var district
var atlas=preload("res://scenes/world/navigation.gd").new()
var draft={}
var plan_options={}
var team_target=""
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
var leaving:=false
var previous_fps:=-1
var current_page:
	get:return hud.panel.page

func _ready() -> void:
	get_tree().auto_accept_quit=false
	# HUD draws in physical pixels. Keep glyphs from being rasterized twice.
	get_viewport().oversampling_override=1.
	qa_mode=OS.get_cmdline_args().has("--script") or OS.get_cmdline_args().has("-s") or "--verify-package" in OS.get_cmdline_user_args()
	motion_art=not qa_mode or "--live-art" in OS.get_cmdline_user_args()
	test_dir=("res://.work/south/tests/game" if OS.has_feature("editor") and not "--verify-package" in OS.get_cmdline_user_args() else "user://verification") if qa_mode else "user://"
	WindowFit.prepare(get_window(),not qa_mode or "--fit-window" in OS.get_cmdline_user_args())
	if "--verify-package" in OS.get_cmdline_user_args():get_window().title="天幕 · 离线验收"
	if qa_mode:
		for opt in OS.get_cmdline_user_args():
			if opt.begins_with("--qa-dir="):test_dir=opt.trim_prefix("--qa-dir=")
	archive=Archive.new(test_dir)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--seed=") and arg.substr(7).is_valid_int():game.start(int(arg.substr(7)))
	add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.far = 260
	camera.current = true
	atlas.init(self)
	add_child(curtain)
	curtain.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	curtain.color=Color("19293300")
	curtain.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(hud)
	hud.init(self)
	add_child(survey)
	survey.setup(self)
	add_child(sound)
	sound.setup(qa_mode and not "--listen" in OS.get_cmdline_user_args())
	if not qa_mode:apply_options(archive.preferences())
	game.changed.connect(refresh)
	game.new_day.connect(hud.queue_redraw)
	game.new_day.connect(work_day)
	game.settled.connect(on_month)
	switch_scene("W",false)
	get_viewport().size_changed.connect(update_camera)
	if "--white-elm" in OS.get_cmdline_user_args():exercise(false)
	elif "--elm-winter" in OS.get_cmdline_user_args():exercise(false,48)
	elif "--elm-fair" in OS.get_cmdline_user_args():exercise(false,44)

func save_pose() -> void:
	if view:poses[view]={"x":pivot.x,"y":pivot.y,"z":pivot.z,"angle":angle,"span":span}

func switch_scene(id: String, transition:=true,rebuild:=false):
	survey_return={}
	if survey.active:survey.close(false)
	if id!="W":
		if not id in game.s.regions:return
		if not game.s.regions[id].known:
			hud.show_page("region",id)
			return
		if not ResourceLoader.exists("res://art/models/region_%s.glb"%id):
			hud.tell("当地场景载入失败，已保留地图。")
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
		district=null
		view=id
		atlas.sheet.visible=id=="W"
		if id!="W":
			district=District.new()
			add_child(district)
			district.setup(id,game.c.parcels.get(id,{}))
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
	var v=Maps.VIEWS[view] if view in Maps.VIEWS else district.layout.props.get("view",[0,2,-3,42,-.38])
	angle=v[4]
	pivot=Vector3(v[0],v[1],v[2])
	span=v[3]
	update_camera()

func clear_sheet_margin():
	if view=="W":
		pivot.x+=aside/atlas.scale_px
	elif aside>0.:
		pivot=camera.position-camera.basis.z*(114.0 if view=="W" else 82.0)
	aside=0.
	target_aside=0.

func frame_inspection():
	# The full-page glass and paper surfaces are opaque. Do not shade
	# a district or a second atlas behind them. A crisis report still
	# needs its live inset, and F2 can reveal the world at any point.
	var covered=hud.visible and hud.panel.visible and hud.panel.wide and current_page!="brief"
	if view=="W":
		atlas.sheet.visible=not covered
	elif district and district.visible==covered:
		district.visible=not covered
		district.optics.set_process(not covered)
		if not covered:district.optics.update()
	if view=="W" and (current_page=="brief" or atlas.incident_view):update_camera()
	# Keep the chosen structure in the open part of the map while its sheet is
	# present. This is a composition offset, never a mutation of the saved camera.
	target_aside=0.
	if not view or not selection or not hud.visible or hud.panel.wide:return
	if view=="W":
		if hud.modal or not hud.panel.visible or not selection in atlas.points:return
		var x=atlas.project(atlas.points[selection]).x+aside
		target_aside=clampf(x-hud.panel.position.x+100.,0.,hud.panel.size.x+125.)
		return
	if not district:return
	if not current_page in ["region","place","route","projects","forecast","teams","city","reserves"]:return
	if not district.points.has(selection) and not district.buildings.has(selection):return
	if selection=="train":return
	if current_page=="region" and view=="W" and hud.panel.detail!=selection:return
	var bounds=Maps.bounds(district,selection)
	var axis=camera.basis.x
	var radius=minf(165.,absf(axis.dot(bounds.size*Vector3(signf(axis.x),0.,signf(axis.z))))*.5*hud.size.y/span)
	var x=(bounds.get_center()-pivot).dot(axis)*hud.size.y/span+hud.size.x*.5
	if x>hud.size.x+radius or x<hud.panel.position.x-radius-14.:return
	target_aside=clampf((x+radius+39.-hud.panel.position.x)*span/hud.size.y,0.,span*.83)

func update_camera() -> void:
	if view=="W":
		atlas.update(get_viewport().get_visible_rect().size)
		return
	if not district:return
	var tilt=-38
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
	var limit=59. if view=="W" else 39.
	pivot.x=clampf(pivot.x,maxf(lower.x,-limit),minf(upper.x,limit))
	pivot.z=clampf(pivot.z,maxf(lower.y,-limit),minf(upper.y,limit))
	shift.x=clampf(shift.x,lower.x-pivot.x,upper.x-pivot.x)
	shift.z=clampf(shift.z,lower.y-pivot.z,upper.y-pivot.z)
	var rot:=Basis(Vector3.UP,angle)*Basis(Vector3.RIGHT,deg_to_rad(tilt))
	camera.transform=Transform3D(rot,pivot+shift+rot.z*(114.0 if view=="W" else 82.0))
	camera.size=span
	district.optics.update()
	if survey.active:survey.moved()
	hud.queue_redraw()

func refresh():
	hud.update_data()
	atlas.refresh(hud.report)
	if view=="W":
		atlas.focus(self)
		return
	if not district:return
	var info=game.s.regions[view]
	var built=info.built.duplicate()
	var jobs=[]
	if info.job:jobs.append(info.job.get("slot",info.job.id))
	if info.private_job:jobs.append(info.private_job.slot)
	if info.city:built.town=true
	if built.has("depot"):built.hub=true
	if "depot" in jobs:jobs.append("hub")
	if view=="D":
		if info.known:built.survey=true
		if game.s.plates or "D" in game.s.teams.science.cargo:built.plate=true
		if "gdx" in game.s.links:built.ad=true
		if "djx" in game.s.links:built.de=true
	if view=="G" and not built.has("bridge") and game.s.pontoons.get("gd",0)>=game.s.month:built.temp=true
	var planned=false
	var freight=0
	for line in hud.report.net.values():
		if view in [line.a,line.b] and line.mode=="rail" and line.sent:planned=true
		if view in [line.a,line.b]:freight+=line.get("sent",0)
	if view=="D" and not (built.has("ad") and built.has("de")):planned=false
	var status=hud.report.regions.get(view,{})
	var idle=status.get("stopped",0)>0 or status.get("heating",{}).get("curtail",false)
	district.refresh({"lots":Parcels.scene(game,view,view in hud.report.stalled),"staff_lots":hud.report.regions.get(view,{}).get("staff",{}).get("lots",{}),
		"heating":status.get("heating",{}),"idle":idle,"finished":built,"jobs":jobs,"planned":planned and not game.s.result,"frozen":game.date().ice,"people":info.pop,"freight":freight})
	if survey.active:survey.changed()
	if district.traffic:district.traffic.animate(0.,(game.s.day-1.+game.s.part)/game.c.calendar.days,game.speed)

func work_day():
	if not district or view=="W" or game.s.day==1 or not district.quarters:return
	var info=game.s.regions[view]
	if not Parcels.ids(info.job) and not Parcels.ids(info.private_job):return
	# Only re-batch the visible sites when they cross a framing threshold.
	district.lots=Parcels.scene(game,view,view in hud.report.stalled)
	district.quarters.refresh(district.lots,district.preview)
	if survey.active:survey.queue_redraw()

func on_month(report):
	if survey.active:
		if game.s.result or game.notice:survey.close(false)
		else:survey.month(report)
	research_bookmark.clear()
	selected_ledger=0
	sound.events(game.s,true)
	hud.toast_time=0.
	if not game.s.result:
		var err=archive.save("auto",game,view_data(),options())
		if err:hud.tell(err)
		if current_page=="save":
			refresh_slots()
			hud.panel.queue_redraw()
	if district:air(0.,true)
	if game.s.result:
		hud.visible=true
		selection=""
		hud.show_page("ending")
	elif game.notice:
		hud.visible=true
		hud.show_page(game.notice)
		game.notice=""
	elif report.news:hud.tell(report.news[0].text)
	elif hud.toast_time<=0.:hud.tell("%s已结账    国库 %+d 镑"%[game.date(report.month).short,report.delta])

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
		"skipped":hud.skipped,"mail_stowed":hud.mail_stowed,"layer":atlas.layer}

func refresh_slots():
	entries.clear()
	for slot in ["manual","auto"]:
		var record=archive.slot_info(slot)
		if record.error:
			entries[slot]={"error":record.error}
		else:
			var obj=record.data.state
			entries[slot]={"error":"","warning":record.get("warning",""),"msg":game.date(obj.month).short+" %02d 日   ·   天幕 %d"%[obj.day,obj.seed]}

func slot_list():
	refresh_slots()
	hud.show_page("save")

func save_here(confirmed:=false):
	var err=archive.save("manual",game,view_data(),options(),confirmed)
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
	team_target=""
	plan_options.clear()
	atlas.layer=p.view.get("layer","lands")
	sound.reset(game.s)
	poses=p.view.poses
	previous=p.view.previous
	hud.skipped=p.view.get("skipped",false)
	hud.mail_stowed=p.view.get("mail_stowed",false)
	# Headphones and mute belong to this session, even when loading an older slot.
	apply_options(p.options,false)
	selected_ledger=0
	switch_scene(p.view.area,true,true)
	research_bookmark.clear()
	selection=p.view.selection
	hud.tell(read.get("warning","")+"恢复至 "+game.date().short+" %02d 日，时间已暂停。"%game.s.day)
	if game.s.result:hud.show_page("ending")

func new_game(seed_value):
	if practice:
		archive=practice.archive
		practice={}
	if not game.start(seed_value):
		hud.tell("天幕编号应介于 1 与 2147483646 之间。")
		return
	poses={}
	team_target=""
	plan_options.clear()
	atlas.layer="lands"
	hud.skipped=false
	hud.mail_stowed=false
	sound.reset(game.s)
	previous="A"
	selected_ledger=0
	switch_scene("W",true,true)
	research_bookmark.clear()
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

func make_order(code: String,confirm: bool):
	var order=game.read_code(code)
	order.merge({"prev":current_page,"detail":hud.panel.detail,"scroll":hud.panel.scroll})
	if confirm:
		draft=order
		if order.prev=="research" and order.op in ["program","append"]:
			hud.show_page("warrant",order.id)
		else:hud.show_page("confirm")
	else:issue(order)

func review_draft():
	return game.quote(draft.op,draft.id,draft.arg,draft.opts)

func back_order():
	var src=draft.get("prev","")
	hud.show_page(src,draft.get("detail",""))
	hud.panel.scroll=draft.get("scroll",0.)

func issue(cmd: Dictionary):
	var q=game.quote(cmd.op,cmd.id,cmd.arg,cmd.opts)
	if q.error:
		hud.tell(q.error)
		return
	var error=game.order(cmd.op,cmd.id,cmd.arg,cmd.opts)
	if error:
		hud.tell(error)
		return
	team_target=""
	plan_options.clear()
	var before=sound.cues
	sound.events(game.s,false)
	if before==sound.cues:sound.action("seal" if q.cost or q.months else "notch")
	hud.tell(q.title+("   ·   %d 个月"%q.months if q.months else ""))
	if cmd.op in ["move","return","survey","pontoon"]:
		hud.show_page("teams",q.team)
	elif cmd.op in ["found","recognize","street","wing"]:hud.show_page("city",cmd.id)
	else:
		draft=cmd
		back_order()

func locate(id: String):
	if not id in atlas.points:return
	if view!="W":switch_scene("W")
	pivot=Vector3(atlas.points[id].x,0.,atlas.points[id].y)
	span=clampf(span,184.,319.)
	aside=0.
	update_camera()
	pin(id)

func dispatch(action: String):
	if not action or action=="hud":return
	if hud.toast_time>0. and not action.begins_with("cam/"):
		hud.toast_time=0.
		hud.queue_redraw()
	var pair=action.split("/",false,1)
	var id=pair[0]
	var arg=pair[1] if pair.size()>1 else ""
	var s=game.s
	if current_page=="research" and hud.panel.detail in game.c.tech:
		research_bookmark={"month":s.month,"key":hud.panel.detail}
	# Clicking the active research in the footer focuses it even when
	# it is already selected. R itself always toggles the chart.
	if id=="research" and current_page=="research":
		if not arg:dispatch("close")
		else:dispatch("topic/"+arg)
		return
	if id=="research" and not arg and research_bookmark.get("month",-1)==s.month:
		arg=research_bookmark.key
	if id in ["help","leaf"] or (current_page=="help" and id=="close"):pass
	elif current_page=="ending" and id in ["ledger","report"]:
		edition_return=int(hud.panel.detail) if hud.panel.detail.is_valid_int() else 0
	elif current_page!="ledger" or id not in ["report","chapter","close","ledger","mute"]:
		edition_return=-1
	var opening=current_page!=id or hud.panel.detail!=arg
	match id:
		"guide":
			if opening:sound.action("mail")
		"map","visit","locate","all","choose":
			if view!="W" and id!="visit":sound.action("atlas")
			elif id=="visit" and arg!=view:sound.action("paper")
		"stock","route","place","policy","region","build","teams","forecast","plan","events","calendar","help","research","syllabus","agenda","reserves","city","network","projects","ledger","report":
			if opening:sound.action("paper")
		"option":
			if arg!="mute":sound.action("notch")
		"mode":
			if arg!=light_mode:sound.action("notch")
		"skin":
			if arg!=hud.skin:sound.action("notch")
		"scale":
			if Archive.TEXT[int(arg)]!=hud.text_scale:sound.action("notch")
	match id:
		"exercise":exercise(arg=="return",int(arg) if arg in ["44","48"] else 0)
		"observations":
			if s.get("elm",{}):
				enter_survey("F")
				if survey.active:survey.act("weather")
		"survey":enter_survey(arg.get_slice("/",0),arg.get_slice("/",1))
		"help":
			if current_page=="help":
				dispatch("close")
			else:
				var sheet=hud.panel
				handbook_return={"page":current_page,"detail":sheet.detail,"scroll":sheet.scroll}
				hud.show_page("help",str(sheet.Council.Handbook.section_for(current_page)))
		"leaf":
			if current_page=="help" and hud.panel.detail!=arg:
				sound.action("paper")
				hud.show_page("help",arg)
		"close":
			if current_page=="save" and survey_return and survey_return.region==view and not game.s.result:
				var draft=survey_return
				survey_return={}
				enter_survey(view,"",false)
				if survey.active:survey.recall(draft)
			elif current_page in ["overwrite","restore"] and survey_return:slot_list()
			elif current_page=="help" and handbook_return:
				hud.show_page(handbook_return.page,handbook_return.detail)
				hud.panel.scroll=handbook_return.scroll
				handbook_return={}
			elif current_page in ["confirm","warrant"]:back_order()
			elif current_page=="syllabus":hud.show_page("research",hud.panel.detail)
			elif current_page=="ledger" and edition_return>=0:
				hud.show_page("ending",str(edition_return))
				edition_return=-1
			else:hud.show_page("")
		"save":
			game.paused=true
			slot_list()
		"store":
			if entries.manual.error=="暂无存档":save_here()
			else:hud.show_page("overwrite")
		"overwrite_yes":save_here(true)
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
		"chapter":
			hud.show_page("ledger",arg)
			sound.action("paper")
		"report":
			selected_ledger=int(arg)
			hud.show_page("ledger",hud.panel.detail.get_slice("/",0) if current_page=="ledger" else "")
		"stock":
			if arg=="treasury":
				selected_ledger=0
				hud.show_page("ledger")
			elif arg=="morale":hud.show_page("policy")
			else:hud.show_page("stock",arg)
		"ledger":
			selected_ledger=0
			hud.show_page("" if current_page=="ledger" else "ledger")
		"skip_guide":
			hud.skipped=true
			hud.tell("已收起本局引导，仍可从手册查阅残图。")
			hud.show_page("")
		"show_end":hud.show_page("ending")
		"edition":
			if current_page=="ending" and hud.panel.detail!=arg:
				sound.action("paper")
				hud.show_page("ending",arg)
		"resume_guide":
			hud.skipped=false
			hud.mail_stowed=false
			hud.show_page("guide")
		"dismiss":
			hud.mail_stowed=true
			hud.show_page("")
		"map":
			team_target=""
			switch_scene("W" if view!="W" else previous)
		"visit":
			team_target=""
			switch_scene(arg)
		"locate":locate(arg)
		"pin":pin(arg)
		"all":
			if view!="W":switch_scene("W")
			hud.show_page("")
			reset_camera()
			span=atlas.frame_size(hud.size)
			pivot=Vector3(600,0,380)
			update_camera()
		"home":
			if view!="W":switch_scene("W")
			hud.show_page("")
			reset_camera()
		"layers":
			switch_scene("W")
			atlas.layer="lines"
			hud.queue_redraw()
		"layer":
			atlas.layer=arg
			hud.queue_redraw()
		"choose":
			if view!="W":switch_scene("W")
			team_target=arg
			hud.show_page("")
			if arg:hud.tell("点击目的地查阅行程。按 Esc 取消。")
		"brief":
			var trouble=game.issue(arg)
			if trouble:
				game.paused=true
				locate(trouble.at)
				if trouble.route:atlas.layer="lines"
				elif trouble.good:atlas.layer="goods"
				hud.show_page("brief",arg)
				sound.action("mail")
			else:hud.show_page("agenda")
		"compare":
			hud.panel.choice_page=maxi(0,int(arg))
			hud.panel.hover=""
			hud.panel.queue_redraw()
			sound.action("paper")
		"field":
			var branch=game.c.academy.branches[int(arg)]
			var key=branch.second if hud.panel.detail==branch.first or (branch.first in s.learned and hud.panel.detail!=branch.second) else branch.first
			dispatch("topic/"+key)
		"topic":
			if arg==hud.panel.detail:return
			hud.specimen_time=0.
			hud.panel.detail=arg
			hud.panel.queue_redraw()
			sound.action("notch")
		"cityset":
			var fields=arg.split("/")
			var form=plan_options.get_or_add(fields[0],{})
			form[fields[1]]=int(fields[2]) if fields[1] in ["tier","n"] else fields[2]
			hud.panel.queue_redraw()
			sound.action("notch")
		"plan":make_order(arg,true)
		"do":make_order(arg,false)
		"send":issue(draft)
		"cancel":back_order()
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
				"left":
					if view!="W":angle+=PI*.125
					else:pan(Vector2(168,0))
				"right":
					if view!="W":angle-=PI*.125
					else:pan(Vector2(-168,0))
				"compass":reset_camera()
			update_camera()
		_:
			if current_page==id and hud.panel.detail==arg:hud.show_page("")
			else:hud.show_page(id,arg)

func pin(key: String):
	if not key:return
	if team_target and view=="W" and key in game.c.regions:
		selection=key
		var team=team_target
		team_target=""
		make_order("move/"+key+"/"+team,true)
		return
	if key!=selection or not current_page:sound.action("touch")
	selection=key
	if key in game.c.regions:hud.show_page("region",key)
	elif key.begins_with("unit/"):hud.show_page("teams",key.get_slice("/",1))
	elif key in game.c.routes and view=="W":hud.show_page("route",key)
	elif district:
		var place=district.buildings[key].kind if key in district.buildings else key
		hud.show_page("place",place)
	hud.queue_redraw()

func air(delta: float,snap:=false):
	if not district:return
	var f=(game.s.day-1.+game.s.part)/game.c.calendar.days
	if district.traffic:district.traffic.animate(delta,f,game.speed)
	if district.atmosphere:
		district.atmosphere.animate(delta,game.date().month,f,game.grade(),light_mode,not game.paused,game.speed,snap,
			game.s.get("elm",{}) if view=="F" else {})

func aim(at:Vector2,button:String=""):
	var k=""
	if not hud.modal and hud.visible and not moving and not (hud.panel.visible and hud.panel.get_global_rect().has_point(at)):
		if button.begins_with("pin/"):k=button.get_slice("/",1)
		elif button.is_empty() and at.x>0 and at.y>0:k=atlas.pick(at) if view=="W" else Maps.pick(at,district,camera)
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
	if view=="W":
		atlas.focus(self)
		return
	if not district:return
	var mat=district.optics.grading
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
	if leaving:return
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
	if turn and not hud.modal and not hud.panel.wide and view!="W":
		clear_sheet_margin()
		angle+=turn*1.4*delta
		update_camera()

func pan(delta: Vector2):
	clear_sheet_margin()
	var dist=span/get_viewport().get_visible_rect().size.y
	if view=="W":
		pivot-=Vector3(delta.x,0.,delta.y)*dist
		update_camera()
		return
	var axis=camera.basis.z.slide(Vector3.UP).normalized()
	pivot-=(camera.basis.x*delta.x+axis*delta.y/absf(camera.basis.z.y))*dist
	var limit=59 if view=="W" else 39
	pivot.x=clampf(pivot.x,-limit,limit)
	pivot.z=clampf(pivot.z,-limit,limit)
	update_camera()

func zoom(factor: float,about:=Vector2(-1,-1)):
	clear_sheet_margin()
	if view=="W":
		var h=hud.size
		var before=span
		span=clampf(span*factor,h.y/7.55,atlas.frame_size(h))
		if about.x>=0.:
			var shift=(about-h*.5+Vector2(0,6))*(before-span)/h.y
			pivot+=Vector3(shift.x,0.,shift.y)
	else:
		var old=span
		span=clampf(span*factor,6.,62.)
		if about.x>=0.:
			var offset=(about-hud.size*.5)*(old-span)/hud.size.y
			pivot+=camera.basis.x*offset.x+camera.basis.z.slide(Vector3.UP).normalized()*offset.y/absf(camera.basis.z.y)
	update_camera()

func _input(event: InputEvent):
	if leaving:
		get_viewport().set_input_as_handled()
		return
	if survey.active:
		survey.handle(event)
		get_viewport().set_input_as_handled()
		return
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_RIGHT and event.pressed:
		if hud.visible and current_page and not moving and not hud.panel.drag_gain and not hud.drag_gate:
			dispatch("close")
			get_viewport().set_input_as_handled()
			return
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
		if (hud.modal and not event.keycode in [KEY_ESCAPE,KEY_M]) or (hud.panel.wide and hud.visible and event.keycode in [KEY_SPACE,KEY_1,KEY_2,KEY_3]):
			get_viewport().set_input_as_handled()
			return
		match event.keycode:
			KEY_LEFT,KEY_RIGHT,KEY_UP,KEY_DOWN:
				if not hud.visible:return
				if current_page=="research":
					hud.panel.hover=""
					dispatch(ResearchDesk.move(hud.panel,event.keycode))
				elif not hud.panel.turn_page(-1 if event.keycode in [KEY_LEFT,KEY_UP] else 1):return
			KEY_B:
				if view!="W" and game.s.regions[view].city:enter_survey(view)
				else:dispatch("build")
			KEY_SPACE:dispatch("pause")
			KEY_TAB:dispatch("close" if hud.panel.wide else "map")
			KEY_ESCAPE:
				if not hud.visible:
					hud.visible=true
					frame_inspection()
				elif current_page:dispatch("close")
				elif team_target:
					team_target=""
					hud.toast_time=0.
					hud.queue_redraw()
				elif selection:
					selection=""
					hud.queue_redraw()
				else:dispatch("menu")
			KEY_1:dispatch("layer/lands")
			KEY_2:dispatch("layer/lines")
			KEY_3:dispatch("layer/goods")
			KEY_R:
				var reveal=not hud.visible and current_page=="research"
				hud.visible=true
				if reveal:frame_inspection()
				else:dispatch("research")
			KEY_N:
				if current_page!="help":dispatch("next")
			KEY_F1:
				hud.visible=true
				dispatch("help")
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
	if survey.active:return
	if hud.modal or (hud.panel.wide and hud.visible):return
	if event is InputEventMouseButton:
		if event.button_index==MOUSE_BUTTON_LEFT:
			if event.pressed:
				moving=true
				click_origin=event.position
				moved=0.0
			elif scene_click and moved<5 and event.position.distance_to(click_origin)<5:
				if hud.visible and district and game.s.regions[view].city and not game.s.result:
					var id=district.parcel_at(event.position,camera)
					if id:
						enter_survey(view,id,false)
						return
				var found=(atlas.pick(event.position) if view=="W" else Maps.pick(event.position,district,camera)) if hud.visible else ""
				if found:pin(found)
				else:
					selection=""
					hud.show_page("")
		elif event.pressed:
			if event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
				zoom(pow(.91,clampf(event.factor,.06,2.5)*(1 if event.button_index==MOUSE_BUTTON_WHEEL_UP else -1)),event.position)
	if event is InputEventMouseMotion and moving and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		moved+=event.relative.length()
		if moved>=5:pan(event.relative)
	if event is InputEventMagnifyGesture:zoom(1./maxf(.01,event.factor),event.position)
	if event is InputEventPanGesture:zoom(pow(1.03,event.delta.y),event.position)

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
		if survey.active:survey.stop_stroke()
		hud.drag_gate=false
		hud.panel.drag_scroll=false
		hud.panel.finish_gain()
		sound.end_preview()
		hud.pressed=""
		hud.panel.pressed=""
		hud.queue_redraw()
	if what==NOTIFICATION_WM_CLOSE_REQUEST and is_node_ready():
		if survey.active:survey.close(false)
		if qa_mode:leave()
		else:
			game.paused=true
			hud.visible=true
			hud.show_page("quit")

func leave():
	if leaving:return
	leaving=true
	game.paused=true
	sound.stop_all()
	# A SceneTreeTimer counts the frame that requested the exit. A slow
	# frame can exhaust it before the mixer sees the queued stops. Give
	# the audio thread real time and allow deferred releases to run.
	var start=Time.get_ticks_msec()
	var first=Engine.get_process_frames()
	while Time.get_ticks_msec()-start<180 or Engine.get_process_frames()-first<3:
		await get_tree().process_frame
	get_tree().quit()

func enter_survey(k:String,id:="",centre:=true):
	survey_return={}
	if game.s.result or k not in game.s.regions or not game.s.regions[k].city:return
	if not game.c.parcels.get(k,{}):
		hud.tell("尚无地方测绘记录。")
		return
	var from_map=view=="W"
	if k!=view:switch_scene(k)
	if view!=k:return
	clear_sheet_margin()
	team_target=""
	target=""
	selection=""
	hud.show_page("")
	hud.hover=""
	hud.pressed=""
	hud.drag_gate=false
	moving=false
	scene_click=false
	survey.open(k,id,from_map,centre)
	sound.action("paper")

# The original session is preserved in memory, including replay history.
# Practice has its own autosave, manual slot and independent verifier.
func exercise(returning:bool,climate:=0):
	if survey.active:survey.close(false)
	if returning and not practice:return
	if not returning and practice:return
	game.paused=true
	if not returning:
		var fresh=Game.new()
		var err=Primer.exercise(fresh,climate)
		if err:
			hud.tell(err)
			return
		practice={"archive":archive,"view":view_data().duplicate(true),"plans":plan_options,"game":{},
			"speed":game.speed}
		for key in ["s","decisions","reports","events","_registered","notice"]:
			practice.game[key]=game.get(key)
			game.set(key,fresh.get(key))
		archive=Archive.new(test_dir.path_join("WinterLab"+str(climate) if climate else "WhiteElm"))
		game.speed=1.
		poses={}
		plan_options={}
		hud.skipped=true
		hud.mail_stowed=true
		previous="F"
		atlas.layer="lands"
	else:
		for key in practice.game:game.set(key,practice.game[key])
		game.speed=practice.speed
		archive=practice.archive
		plan_options=practice.plans
		poses=practice.view.poses
		previous=practice.view.previous
		hud.skipped=practice.view.skipped
		hud.mail_stowed=practice.view.mail_stowed
		atlas.layer=practice.view.layer
	game.clear_cache()
	research_bookmark.clear()
	team_target=""
	selected_ledger=0
	sound.reset(game.s)
	if returning:
		switch_scene(practice.view.area,false,true)
		selection=practice.view.selection
		practice={}
		if game.s.result:hud.show_page("ending")
		else:hud.tell("已返回进入练习前的进度。")
	else:
		switch_scene("F",false,true)
		enter_survey("F")
		survey.focus_ward("west")
		if climate:
			survey.act("weather")
		else:survey.tell("在西台选相邻两块住宅，投资 14 镑。按 N 逐月推进。")
