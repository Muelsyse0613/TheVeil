extends "res://ui/engraving.gd"
## Survey is a transient tool on the real district. Only a signed command
## reaches Game. Rotation, a missed click and an abandoned draft are free.
const Parcels=preload("res://sim/parcels.gd")
const People=preload("res://sim/people.gd")
const H=preload("res://ui/hall.gd")
const Paint=preload("res://ui/survey_desk.gd")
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
var signed_stamp=""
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
	m.hud.visible=false
	visible=true
	clean=false
	borders=true
	detail=false
	page=0
	pen="house"
	shelf=false
	weather=false
	hits.clear()
	history.clear()
	plan.clear()
	pointer=Vector2(-1,-1)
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
	active=false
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
	bid={}
	page=0
	if plan:
		bid=g.quote("street",k,pen,{"lots":plan})
		for action in ["street","zone","hold","withdraw"]:
			var q=bid if action=="street" else g.quote(action,k,pen,{"lots":plan})
			stamp[action]=q.get("stamp","")
	elif check_id and check_id in r.held:
		for action in ["wing","unhold"]:
			var q=g.quote(action,k,"",{"lots":[check_id]})
			stamp[action]=q.get("stamp","")
			if action=="wing":bid=q
	refresh_preview()

func changed():
	if not active:return
	var prior=stamp.duplicate()
	reprice()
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
	if Parcels.status(r,id) in ["reserved","work","stalled","built"]:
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
	if Parcels.status(r,id) not in ["free","plan"]:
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
	m.sound.action("seal")

func control_at(point:Vector2)->String:
	if clean:return ""
	for i in range(hits.size()-1,-1,-1):
		if hits[i].rect.has_point(point):return hits[i].id
	return ""

func read_pointer(point:Vector2):
	pointer=point
	hover=control_at(point)
	over="" if hover or clean or dragging or not borders else m.district.parcel_at(point,m.camera)
	queue_redraw()

func act(id:String):
	if not id or id=="bar":return
	if id in ["zone","hold","unhold","withdraw","street","wing"]:
		submit(id)
		return
	var arg=id.get_slice("/",1)
	match id.get_slice("/",0):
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
			if err:tell(err,true)
			elif code=="govern":tell({"auto":"地方自行选址。你仍可保留或释放公地。","take":"接管后，地方暂停新单，已签工程照常。","guide":"指导可划用途，也可逐笔投资。"}[arg])
			else:tell(g.c.towns.kinds[arg].focus)
		"weather":
			if k!="F" or not g.s.get("elm",{}):return
			weather=not weather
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
	if event is InputEventKey:
		if not event.pressed or event.echo:return
		if weather and event.keycode not in [KEY_SPACE,KEY_N,KEY_H,KEY_ESCAPE,KEY_B,KEY_M]:
			return
		if event.keycode==KEY_Z and (event.meta_pressed or event.ctrl_pressed):
			undo()
			return
		if event.keycode==KEY_F2:
			clean=not clean
			stop_stroke()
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
			KEY_F5:
				close(false)
				m.dispatch("save")
			KEY_F1:
				close(false)
				m.dispatch("leaf/2")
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
	if not event.pressed:
		if dragging and event.button_index==pan_button:
			stop_stroke()
			return
		if event.button_index!=MOUSE_BUTTON_LEFT:return
		var action=pressed if pressed==hover else ""
		var invalid=action in ["street","zone","hold","withdraw","wing","unhold"] and signed_stamp!=stamp.get(action,"")
		if painting and not hover and stroke_point.distance_to(event.position)>2.:stroke(event.position)
		stop_stroke()
		if invalid:tell("报价已更新。请核对后再次确认。",true)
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
	var landmark=m.Maps.pick(pointer,m.district,m.camera)
	if landmark in ["train","station","road","ferry","bridge"]:return "公共交通走廊，不能划地。"
	if landmark:
		if k=="B" and landmark=="farm":return "穗谷保留耕地，不能占用。"
		return "此处已有建筑或公共工程专址。"
	return "超出地界。河道、陡坡、主路与保留地不可建。"

func _draw():
	hits.clear()
	if active and ink:
		ink.visible=borders and not clean
		if ink.visible:
			var styles={}
			var rr=r
			for id in plots:
				var state=Parcels.status(rr,id)
				if id in plan:styles[id]="error" if id in bid.get("missing",[]) else "choice"
				elif id==check_id:styles[id]="inspect"
				elif id==over:styles[id]="hot"
				elif state=="free":styles[id]="free" if Parcels.connected(plots[id],rr) else "future"
				elif state!="built":styles[id]=state
			ink.set_scale_px(m.span/size.y)
			ink.render(plots,styles)
	if active and not clean:Paint.draw(self)
