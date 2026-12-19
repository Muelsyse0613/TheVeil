extends "res://ui/engraving.gd"
## Survey is a transient tool on the real district. Only a signed command
## reaches Game. Rotation, a missed click and an abandoned draft are free.
const Parcels=preload("res://sim/parcels.gd")
const People=preload("res://sim/people.gd")
const H=preload("res://ui/hall.gd")
const Paint=preload("res://ui/survey_desk.gd")
const Glass=preload("res://ui/glass.gdshader")
const NAMES={"house":"住宅","market":"商栈","store":"货仓","workshop":"轻工坊","wing":"分仓"}
const TOOLS=["house","market","store","workshop"]
const AREAS=["west","east","river"]
var m
var g
var k=""
var active=false
var ink
var return_map=false
var old_pause=true
var time_changed=false
var clean=false
var borders=true
var plan=[]
var history=[]
var check_id=""
var pen="house"
var pointer=Vector2(-1,-1)
var over=""
var ground=""
const REGULATIONS={
	"road":["公用路廊","道路与桥头需留给往来车马。"],
	"water":["河道","河面留作行船与泄洪，封冻时也不能动土。"],
	"shore":["低岸","这段岸地易受涨水侵袭，须留出河滩。"],
	"slope":["岩坡","山石陡峭，难以安放地基。"],
	"field":["穗谷农田","耕地受保护，须留给当地农户。"],
	"built":["旧城地界","已有建筑或公共工程占用此处。"],
	"outside":["地界以外","此处尚未划入可营建的街区。"]
}
var draw_from=""
var skipped={}
var seen={}
var painting=false
var dragging=false
var pan_button=0
var stroke_point=Vector2.ZERO
var last_sample=Vector2.ZERO
var stamp={}
var bid={}
var accepted=""
var urgent=false
var message=""
var detail=false
var page=0
var shelf=false
var weather=false
var guide=false
var guide_resume=false
var last_sign=-1000
var sign_at=Vector2.ZERO
var signed_stamp=""
var signed_month=0
var signed_block=""
var block={}
## Rectangles shared by the smoked glass behind and the desk drawn on top.
var layout={}
var glass:ColorRect
const PERMITS=["street","zone","hold","withdraw","wing","unhold"]
var r:
	get:return g.s.regions[k]
var plots:
	get:return m.district.plots

func setup(main):
	m=main
	g=m.game
	visible=false
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	resized.connect(moved)
	glass=ColorRect.new()
	glass.show_behind_parent=true
	glass.mouse_filter=Control.MOUSE_FILTER_IGNORE
	glass.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var shade=ShaderMaterial.new()
	shade.shader=Glass
	glass.material=shade
	glass.visible=false
	add_child(glass)

## Lay out before drawing so the glass and the type share one frame.
func _process(_delta):
	if not glass:return
	var shown=visible and active and not clean
	layout=Paint.layout(self) if shown else {}
	glass.visible=shown
	if shown:glass_sync()

func glass_sync():
	if not glass or not layout:return
	var rects=[]
	var depth=[]
	for pane in layout.panes.slice(0,8):
		var b:Rect2=pane[0]
		rects.append(Vector4(b.position.x,b.position.y,b.end.x,b.end.y))
		depth.append(pane[1])
	var count=rects.size()
	while rects.size()<8:
		rects.append(Vector4.ZERO)
		depth.append(0.)
	glass.material.set_shader_parameter("rects",rects)
	glass.material.set_shader_parameter("shade",PackedFloat32Array(depth))
	glass.material.set_shader_parameter("count",count)

func open(region:String,id:String,from_map:bool,centre:bool):
	k=region
	time_changed=false
	old_pause=g.paused
	g.paused=true
	return_map=from_map
	text_scale=m.hud.text_scale
	active=true
	ink=preload("res://scenes/regions/boundaries.gd").new()
	m.district.add_child(ink)
	m.district.survey_ground()
	m.hud.visible=false
	visible=true
	clean=false
	borders=true
	detail=false
	page=0
	pen="house"
	shelf=false
	weather=false
	guide=false
	guide_resume=false
	last_sign=-1000
	hits.clear()
	history.clear()
	plan.clear()
	pointer=Vector2(-1,-1)
	ground=""
	hover=""
	check_id=""
	over=""
	message=""
	if id in plots:
		if centre:focus_lot(id)
		first(id)
		stop_stroke()
	reprice()
	m.update_camera()

func close(resume:=true):
	if not active:return
	if guide:toggle_guide()
	active=false
	Input.set_default_cursor_shape(Input.CURSOR_ARROW)
	if is_instance_valid(ink):
		ink.visible=false
		ink.queue_free()
	ink=null
	stop_stroke()
	plan.clear()
	history.clear()
	check_id=""
	visible=false
	if m.district:m.district.show_lots({})
	m.hud.visible=true
	m.hud.pressed=""
	m.hud.hover=""
	m.hud.toast_time=0.
	m.hud.queue_redraw()
	if resume and not time_changed and not g.s.result:g.paused=old_pause

func tell(text:String,alert:=false):
	message=text
	urgent=alert
	queue_redraw()

func label_of(id:String)->String:
	return plots[id].ward+" "+H.roman(int(id.substr(1))) if id in plots else ""

func focus_lot(id:String,span:=19.):
	if not id in plots:return
	m.pivot=m.district.plot_point(id)
	m.span=span
	m.update_camera()

func focus_ward(zone:String):
	var batch=plots.keys().filter(func(id):return plots[id].zone==zone)
	if not batch:return
	batch.sort()
	var centre=Vector3.ZERO
	for id in batch.slice(0,6):centre+=m.district.plot_point(id)
	m.pivot=centre/mini(6,batch.size())
	m.span=22.0
	m.update_camera()

func moved():
	if not active:return
	if not dragging and not painting:read_pointer(pointer)
	queue_redraw()

func refresh_preview():
	var ghosts={}
	if not clean and borders:
		for id in plan:ghosts[id]=pen
	m.district.show_lots(ghosts)
	queue_redraw()

func reprice():
	stamp.clear()
	block.clear()
	bid={}
	page=0
	if plan:
		bid=g.quote("street",k,pen,{"lots":plan})
		for action in ["street","zone","hold","withdraw"]:
			var q=bid if action=="street" else g.quote(action,k,pen,{"lots":plan})
			stamp[action]=q.get("stamp","")
			block[action]=q.error
	elif check_id and check_id in r.held:
		for action in ["wing","unhold"]:
			var q=g.quote(action,k,"",{"lots":[check_id]})
			stamp[action]=q.get("stamp","")
			block[action]=q.error
			if action=="wing":bid=q
	refresh_preview()

func changed():
	if not active:return
	var prior=stamp.duplicate()
	reprice()
	# Expire a held press even if another order restores the same terms
	# before mouse-up. The engine still re-quotes every accepted permit.
	if pressed in PERMITS and (signed_stamp!=stamp.get(pressed,"") or signed_block!=block.get(pressed,"")):
		signed_month=0
	if prior and prior!=stamp and (plan or check_id in r.held):
		tell("地块、补给、授权或报价已变。请核对后再次确认。",true)
	queue_redraw()

func month(report):
	time_changed=true
	var news=[]
	var bank=report.enterprises.get(k,{})
	if k in report.deliveries:news.append(report.deliveries[k].name+"竣工")
	if bank.get("done",""):news.append("地方交付"+bank.done)
	if bank.get("work",""):news.append("地方开建"+bank.work)
	for row in report.news:
		if row.at==k or row.id=="risk":news.append(row.text)
	for row in report.migration:
		if row.to==k:news.append("迁入 %d 人"%row.amount)
		if row.from==k:news.append("迁出 %d 人"%row.amount)
	if k in report.stalled:news.append("补给中断，工期保留")
	if k=="F" and report.regions.F.has("heating"):
		var heat=report.regions.F.heating
		if heat.miss:news.push_front("失暖 %d 人，请查看河务局"%heat.miss)
	if not news and report.news:news.append(report.news[0].text)
	tell("    ·    ".join(news.slice(0,2)) if news else "%s已结账，国库 %+d 镑"%[g.date(report.month).short,report.delta],k in report.stalled)

func stop_stroke():
	painting=false
	dragging=false
	pan_button=0
	seen.clear()
	skipped.clear()
	draw_from=""
	pressed=""
	signed_stamp=""
	signed_block=""
	signed_month=0
	queue_redraw()

func clear_plan():
	stop_stroke()
	plan.clear()
	history.clear()
	check_id=""
	detail=false
	message=""
	reprice()

func cancel():
	if detail or shelf or weather:
		weather=false
		detail=false
		shelf=false
		queue_redraw()
	elif plan or check_id:clear_plan()
	else:leave_survey()

func leave_survey():
	close()
	if return_map:m.switch_scene("W")
	m.sound.action("paper")

func undo():
	if not history:return
	stop_stroke()
	plan=history.pop_back()
	check_id=""
	detail=false
	message=""
	reprice()

func tool(kind:String):
	if kind not in TOOLS:return
	pen=kind
	check_id=""
	message=""
	detail=false
	shelf=false
	reprice()

func first(id:String):
	if not id or not id in plots:return
	if id not in plan and Parcels.status(r,id) in ["reserved","work","stalled","built"]:
		if plan:
			tell(Parcels.reason(r,id,"street"),true)
			return
		check_id=id
		message=""
		reprice()
		return
	if not plan and id in r.plan:pen=r.plan[id]
	apply_id(id)

func apply_id(id:String)->bool:
	if not id or id in seen or not id in plots:return false
	seen[id]=true
	# A newly occupied plot can only be erased from a pre-existing draft.
	# Its actual contract remains intact even if undo restores the draft.
	var erase_stale=id in plan and draw_from!="add"
	if not erase_stale and Parcels.status(r,id) not in ["free","plan"]:
		skipped[id]=Parcels.reason(r,id,"street")
		return false
	if not draw_from:
		draw_from="erase" if id in plan else "add"
		history.append(plan.duplicate())
		if history.size()>100:history.pop_front()
	check_id=""
	message=""
	detail=false
	if draw_from=="add" and id not in plan:
		plan.append(id)
		return true
	if draw_from=="erase" and id in plan:
		plan.erase(id)
		return true
	return false

func stroke(to:Vector2):
	var delta=to-last_sample
	var steps=clampi(ceili(delta.length()/6.),1,512)
	var altered=false
	for i in range(1,steps+1):
		var screen=last_sample+delta*(float(i)/steps)
		if control_at(screen):continue
		if apply_id(m.district.parcel_at(screen,m.camera,false)):altered=true
	last_sample=to
	if altered:reprice()
	if skipped:
		var first_id=skipped.keys().front()
		var extra="等 %d 块"%skipped.size() if skipped.size()>1 else ""
		tell("略过"+label_of(first_id)+extra+"。"+skipped[first_id])

func submit(action:String):
	var chosen=[check_id] if action in ["unhold","wing"] else plan.duplicate()
	if not chosen:return
	var tag="" if action in ["unhold","wing"] else pen
	var opt={"lots":chosen,"stamp":stamp.get(action,"")}
	var q=g.quote(action,k,tag,opt)
	if q.error:
		reprice()
		tell(q.error,true)
		return
	var err=g.order(action,k,tag,opt)
	if err:
		reprice()
		tell(err,true)
		return
	clear_plan()
	match action:
		"zone":tell("已划定用途。"+("等待你投资或恢复地方建设。" if r.civic.mode=="take" else "地方将按顺序选择可行地块。"))
		"hold":tell("已保留公共用地，地方会绕开此处。")
		"unhold":tell("已释放公共留地。")
		"withdraw":tell("已撤回用途，地面保留原貌。")
		_:
			check_id=chosen.front()
			reprice()
			tell("国库已付 %d 镑。%s将在 %d 个月后交付。"%[q.cost,q.title,q.months])
	last_sign=Time.get_ticks_msec()
	sign_at=pointer
	m.sound.action("seal")

func control_at(point:Vector2)->String:
	if clean:return ""
	for i in range(hits.size()-1,-1,-1):
		if hits[i].rect.has_point(point):return hits[i].id
	return ""

func read_pointer(point:Vector2):
	pointer=point
	hover=control_at(point)
	var in_scene=not (hover or guide or weather or clean or dragging or not borders) and Rect2(Vector2.ZERO,size).has_point(point)
	over=m.district.parcel_at(point,m.camera) if in_scene else ""
	ground=classify() if in_scene and not over and not painting and not plan else ""
	var shape=Input.CURSOR_ARROW
	if dragging:shape=Input.CURSOR_MOVE
	elif hover and hover!="bar":shape=Input.CURSOR_POINTING_HAND
	elif over:shape=Input.CURSOR_CROSS
	Input.set_default_cursor_shape(shape)
	queue_redraw()

# A trip to the archive can interrupt a draft. Keep it in memory only, never
# in view_data or a save envelope. A load, scene change or new game drops it.
func visit_archive():
	if plan:
		m.survey_return={"region":k,"from_map":return_map,"plan":plan.duplicate(),"history":history.duplicate(true),
			"pen":pen,"borders":borders}
	close(false)
	m.dispatch("save")

func recall(draft):
	return_map=draft.from_map
	plan=draft.plan
	history=draft.history
	pen=draft.pen
	borders=draft.borders
	reprice()
	tell("草案已保留在桌面，未写入存档。请核对当前报价。")

func toggle_guide():
	stop_stroke()
	if guide:
		guide=false
		if guide_resume and not g.s.result:g.paused=false
		guide_resume=false
	else:
		if clean:
			clean=false
			refresh_preview()
		guide_resume=not g.paused
		g.paused=true
		guide=true
	hover=""
	over=""
	hits.clear()
	m.sound.action("paper")
	queue_redraw()

func act(id:String):
	if not id or id=="bar":return
	if id in PERMITS:
		submit(id)
		return
	var arg=id.get_slice("/",1)
	match id.get_slice("/",0):
		"guide":toggle_guide()
		"tool":tool(arg)
		"ward":focus_ward(arg)
		"orient":
			m.angle+=PI*.125*float(arg)
			m.update_camera()
		"zoom":m.zoom(float(arg))
		"govern","focus":
			var code=id.get_slice("/",0)
			if r.civic["mode" if code=="govern" else "kind"]==arg:return
			var err=g.order(code,k,arg)
			# Choosing a regime closes the shelf it was picked from.
			if code=="govern":shelf=false
			if err:tell(err,true)
			elif code=="govern":tell({"auto":"地方自行选址。你仍可保留或释放公地。","take":"接管后，地方暂停新单，已签工程照常。","guide":"指导可划用途，也可逐笔投资。"}[arg])
			else:tell(g.c.towns.kinds[arg].focus)
		"weather":
			if k!="F" or not g.s.get("elm",{}):return
			weather=not weather
			if clean:
				clean=false
				refresh_preview()
			detail=false
			shelf=false
		"pipes":
			weather=false
			focus_lot("W07" if arg=="near" else "W01",19.)
			tell("选择相邻的两处西台住宅，观察本月与严冬的压降。")
		"heating":
			close(false)
			m.dispatch("plan/build/F/heating")
			return
		"schedule":shelf=not shelf
		"close":leave_survey()
		"atlas":
			close()
			m.switch_scene("W")
		"undo":undo()
		"cancel":clear_plan()
		"borders":
			borders=not borders
			refresh_preview()
			read_pointer(pointer)
		"details":
			detail=not detail
			page=0
		"sheet":page=maxi(0,page+int(arg))
		"works":
			close()
			m.dispatch("projects/"+k)
		"city":
			close()
			m.dispatch("city/"+k)
		"next","pause":
			time_changed=true
			m.dispatch(id)
			queue_redraw()
			return
		_:return
	m.sound.action("notch")
	queue_redraw()

func handle(event):
	if guide:
		if event is InputEventKey and event.pressed and not event.echo and event.keycode in [KEY_F1,KEY_ESCAPE]:
			toggle_guide()
		elif event is InputEventMouseMotion:
			read_pointer(event.position)
		elif event is InputEventMouseButton:
			read_pointer(event.position)
			if event.button_index==MOUSE_BUTTON_RIGHT and event.pressed:toggle_guide()
			elif event.button_index==MOUSE_BUTTON_LEFT:
				if event.pressed:pressed=hover
				elif pressed=="guide" and hover==pressed:toggle_guide()
				else:pressed=""
				queue_redraw()
		return
	if event is InputEventKey:
		if not event.pressed or event.echo:return
		if event.keycode==KEY_F1:
			toggle_guide()
			return
		if weather and event.keycode not in [KEY_SPACE,KEY_N,KEY_H,KEY_ESCAPE,KEY_B,KEY_M]:
			return
		if event.keycode==KEY_Z and (event.meta_pressed or event.ctrl_pressed):
			undo()
			return
		if event.keycode==KEY_F2:
			clean=not clean
			stop_stroke()
			read_pointer(pointer)
			refresh_preview()
			return
		if clean and event.keycode in [KEY_ESCAPE,KEY_B]:
			clean=false
			refresh_preview()
			return
		match event.keycode:
			KEY_ESCAPE:cancel()
			KEY_B:leave_survey()
			KEY_H:act("weather")
			KEY_TAB:act("atlas")
			KEY_SPACE:act("pause")
			KEY_N:act("next")
			KEY_1,KEY_2,KEY_3,KEY_4:act("tool/"+TOOLS[event.keycode-KEY_1])
			KEY_M:m.option("mute")
			KEY_G:act("borders")
			KEY_F3:
				m.dispatch("skin/field" if m.hud.skin=="cabin" else "skin/cabin")
				queue_redraw()
			KEY_F5:visit_archive()
			KEY_MINUS:m.zoom(1.18)
			KEY_EQUAL:m.zoom(.84)
		return
	if event is InputEventMouseMotion:
		read_pointer(event.position)
		if weather:return
		if dragging:
			m.pan(event.relative)
		elif painting and event.button_mask & MOUSE_BUTTON_MASK_LEFT and event.position.distance_to(stroke_point)>2.:
			stroke(event.position)
		return
	if weather and event is InputEventGesture:return
	if event is InputEventMagnifyGesture:
		m.zoom(1./maxf(.01,event.factor),event.position)
		return
	if event is InputEventPanGesture:
		m.zoom(pow(1.03,event.delta.y),event.position)
		return
	if not event is InputEventMouseButton:return
	read_pointer(event.position)
	# The signed receipt replaces the tender keys. A second click on the
	# disappearing key must not open whatever lies under it now.
	if event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
		var repeat=hover not in PERMITS and event.position.distance_to(sign_at)<8. and Time.get_ticks_msec()-last_sign<(650 if event.double_click else 340)
		last_sign=-1000
		if repeat:
			stop_stroke()
			return
	if not event.pressed:
		if dragging and event.button_index==pan_button:
			stop_stroke()
			read_pointer(event.position)
			return
		if event.button_index!=MOUSE_BUTTON_LEFT:return
		var action=pressed if pressed==hover else ""
		var invalid=action in PERMITS and (signed_month!=g.s.month or signed_stamp!=stamp.get(action,"") or signed_block!=block.get(action,""))
		var refused=signed_block if action in PERMITS else ""
		if painting and not hover and stroke_point.distance_to(event.position)>2.:stroke(event.position)
		stop_stroke()
		if invalid:tell("报价已更新。请核对后再次确认。",true)
		elif refused:tell(refused,true)
		elif action:act(action)
		return
	match event.button_index:
		MOUSE_BUTTON_RIGHT:
			stop_stroke()
			if clean:
				clean=false
				refresh_preview()
			else:cancel()
		MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN:
			if weather:return
			var steps=clampf(event.factor,.06,2.5)*(1 if event.button_index==MOUSE_BUTTON_WHEEL_UP else -1)
			if detail and hover:page=clampi(page-signi(int(steps*100)),0,maxi(0,ceili(plan.size()/6.)-1))
			else:m.zoom(pow(.91,steps),event.position)
		MOUSE_BUTTON_MIDDLE,MOUSE_BUTTON_LEFT:
			stop_stroke()
			if hover and event.button_index==MOUSE_BUTTON_LEFT:
				pressed=hover
				signed_stamp=stamp.get(hover,"")
				signed_month=g.s.month
				signed_block=block.get(hover,"")
				return
			if weather:return
			if event.button_index==MOUSE_BUTTON_MIDDLE or event.shift_pressed or clean or not borders:
				dragging=true
				pan_button=event.button_index
				return
			if detail or shelf:
				detail=false
				shelf=false
				return
			stroke_point=event.position
			last_sample=stroke_point
			painting=true
			if over:
				first(over)
				if not draw_from:painting=false
				if painting:
					m.sound.action("touch")
					reprice()
			else:
				if check_id:check_id=""
				tell(restriction(),true)
	queue_redraw()

func restriction()->String:
	return REGULATIONS[ground if ground else classify()][1]

func classify()->String:
	var landmark=m.Maps.pick(pointer,m.district,m.camera)
	if landmark in ["train","station","road","ferry","bridge"]:return "road"
	if landmark=="slope":return "slope"
	if landmark=="farm" and k=="B":return "field"
	if landmark:return "built"
	return m.district.survey_ground().sample(m.district,pointer,m.camera)

func _draw():
	hits.clear()
	if active and ink:
		ink.visible=borders and not clean
		if ink.visible:
			var styles={}
			var rr=r
			for id in plots:
				var state=Parcels.status(rr,id)
				if id in plan:styles[id]="error" if state not in ["free","plan"] or id in bid.get("missing",[]) else "choice"
				elif id==check_id:styles[id]="inspect"
				elif id==over:styles[id]="hot"
				elif state=="free":styles[id]="free" if Parcels.connected(plots[id],rr) else "future"
				elif state!="built":styles[id]=state
			ink.set_scale_px(m.span/size.y)
			ink.render(plots,styles)
	if active and not clean:Paint.draw(self)
