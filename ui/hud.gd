extends "res://ui/engraving.gd"
const H=preload("res://ui/hall.gd")
const Cabin=preload("res://ui/cabin.gd")
const Field=preload("res://ui/field.gd")
var skin="field"
const Chart=preload("res://ui/chart.gd")
const POST=preload("res://art/fonts/NorthPost.ttf")
const StockKeys=["treasury","food","coal","morale"]
const StockNames=["国库","民粮","民煤","民心"]
const StockColors=[Color("efcc87"),Color("ec9868"),Color("ccb191"),Color("90c8b8")]
const Inspector=preload("res://ui/inspector.gd")
var controller
var game
var report
var totals={}
var panel=Inspector.new()
var modal=false
var toast=""
var toast_time=0.0
var cursor=Vector2.ZERO
var hover_clock=0.0
var gate=1.
var drag_gate=false
var preview_name=""
var map_labels=[]
var guide=true
var skipped=false
var mail_stowed=false
var hidden_map=false
const MODALS=["warrant","confirm","restart","restore","overwrite","quit"]
var heading_warn=""
var next_guide=""
var next_label=""
var subtitle=""

func init(main) -> void:
	controller=main
	game=main.game
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_PASS
	add_child(panel)
	panel.hud=self
	panel.game=game
	panel.visible=false
	panel.clip_contents=true
	panel.mouse_entered.connect(func():controller.target="")
	mouse_exited.connect(func():controller.target="")
	resized.connect(layout)
	layout()
	update_data()

func gear_index()->float:
	for i in game.c.calendar.speeds.size():
		if is_equal_approx(game.speed,game.c.calendar.speeds[i]):return float(i)
	return 1.

func layout():
	drag_gate=false
	gate=gear_index() if game else 1.
	var w=round((534 if modal else 454)*maxf(1.,text_scale))
	var inset=80 if skin=="field" else 105
	panel.max_height=size.y-(inset+109 if skin=="field" else (196 if modal else 224))
	panel.size=Vector2(w,panel.max_height)
	panel.position=Vector2(round((size.x-w)/2.) if modal else size.x-w-15,round((size.y-panel.max_height)*.5) if modal else inset)
	panel.text_scale=text_scale
	if panel.wide:
		panel.size=size
		panel.position=Vector2.ZERO
	panel.Hall.resize(panel)
	controller.frame_inspection()
	panel.queue_redraw()
	queue_redraw()

func update_data():
	report=game.preview()
	totals=report.totals
	warn()
	queue_redraw()
	panel.queue_redraw()

func show_advice()->bool:
	return guide and not skipped and not game.s.result

func pending_mail()->bool:
	return next_guide!=""

func workload(index:int)->float:
	var total=0
	var progress=0
	if index==0:
		for r in game.s.regions.values():
			for j in [r.job,r.private_job]:
				if not j:continue
				total+=j.span
				progress+=j.span-j.left
	elif index==1:
		for unit in game.s.teams.values():
			if not unit.job:continue
			var duration=1
			if unit.job.type=="move":
				duration=0
				for leg in unit.job.legs:duration+=leg.time
			total+=duration
			progress+=duration-unit.job.left
	elif index==2 and game.s.academy.main:
		var key=game.s.academy.main
		total=game.Academy.target(game.s,game.c,key)
		progress=game.s.academy.progress[key]
	return clampf(float(progress)/total,0.,1.) if total else -1.

func busy(index:int):
	return workload(index)>=0.

func warn():
	var s=game.s
	heading_warn=""
	next_guide=""
	next_label=""
	subtitle=""
	if s.result:return
	var t=s.teams.science
	var actionable=game.issues()
	if actionable and (actionable[0].rank>=45 or not t.job and show_advice()):
		var d=actionable[0]
		next_label=d.title
		next_guide="brief/"+d.key
		subtitle=d.brief
		if d.rank>=70:heading_warn=d.key
	elif not t.job and t.at!="A":
		next_guide="teams/science"
		next_label="科考队  ·  "+game.region_name(t.at)
		subtitle="调查当地遗迹与资源" if not s.regions[t.at].known else "带回资料，或继续前进"
	elif t.job:
		next_guide="teams/science"
		next_label=t.job.title
		subtitle=t.job.stall if t.job.stall else "还需 %d 个月    ·    查看行程"%t.job.left
	elif show_advice() and not mail_stowed and not s.samples and not s.academy.used:
		next_guide="guide"
		next_label="测绘局的残图"
		subtitle="在三条旧路中选择一条"

func show_page(page: String, detail: String=""):
	if panel.page=="sound":
		panel.finish_gain()
		controller.sound.end_preview()
	controller.target=""
	drag_gate=false
	panel.drag_scroll=false
	modal=page in MODALS
	if modal or panel.Hall.has(page):
		game.paused=true
		controller.moving=false
	var changed_map=page=="brief" or panel.page=="brief"
	if page=="brief" and panel.detail!=detail:panel.choice_page=0
	panel.page=page
	controller.sound.office(page)
	panel.detail=detail
	panel.scroll=0
	panel.visible=not page.is_empty()
	panel.hover=""
	panel.pressed=""
	hover=""
	pressed=""
	layout()
	if changed_map and controller.view=="W":controller.update_camera()
	panel.queue_redraw()
	queue_redraw()

func tell(msg: String):
	toast=msg
	toast_time=3.8
	queue_redraw()

var signal_phase=0.
var specimen_time=1.
func _process(delta: float):
	if visible and panel.page in ["research","warrant"] and controller.motion_art:
		specimen_time=minf(1.,specimen_time+delta)
		signal_phase+=delta
		if signal_phase>=.041 or specimen_time<.2:
			signal_phase=fmod(signal_phase,.041)
			panel.queue_redraw()
	if panel.page=="sound" and preview_name!=controller.sound.audition:
		preview_name=controller.sound.audition
		panel.queue_redraw()
	if skin=="cabin" and not drag_gate:
		var goal=gear_index()
		if not is_equal_approx(gate,goal):
			gate=lerpf(gate,goal,1.-exp(-delta*30.))
			if absf(gate-goal)<.006:gate=goal
			queue_redraw()
	if toast_time>0:
		toast_time-=delta
		if toast_time<.31:queue_redraw()
	if hover:
		hover_clock+=delta
		if hover_clock>=.46 and hover_clock-delta<.46:queue_redraw()

func _draw():
	if not game or not report:return
	hits.clear()
	if panel.visible and panel.wide:
		if panel.page=="brief":_draw_pins()
		return
	_draw_pins()
	if skin=="field":Field.draw(self)
	else:Cabin.draw(self)
	_draw_side()
	if panel.visible:softshadow(panel.get_rect(),.62,15.)
	if modal:
		draw_rect(Rect2(Vector2.ZERO,size),Color("100e0c99"))
		return
	if toast_time>0:
		var space=panel.position.x if panel.visible else size.x
		var w=minf(minf(536,space-55.),_size(SANS,roundi(16*text_scale),toast).x+53)
		var r=Rect2(15,size.y-165.-round(27*text_scale)-(10. if skin=="cabin" else 0.),w,39)
		var a=clampf(toast_time*3.5,0.,1.)
		fade(r,Color(.06,.09,.097,.86*a),Color(.08,.11,.115,.79*a),true)
		line(r.position+Vector2(0,2),r.position+Vector2(0,r.size.y-2),GOLD,1.5)
		label(r.grow_individual(-14,0,-14,0),toast,16,Color(LETTER,a),SERIF,0)
	if hover_clock>=.46 and hover:
		for h in hits:
			if h.id==hover and h.tip:
				var w=clampf(_size(SANS,15,h.tip).x+28,90,470)
				var rtl=h.rect.position.y>size.y*.5
				var p=Vector2(clampf(h.rect.get_center().x-w*.5,5,size.x-w-5),h.rect.position.y-43 if rtl else h.rect.end.y+7)
				plate(Rect2(p,Vector2(w,36)),DARK,GOLD,3)
				label(Rect2(p+Vector2(8,0),Vector2(w-16,36)),h.tip,15,PAPER,SANS,1,false)
				break

func _draw_pins():
	map_labels.clear()
	Chart.draw(self)

func _gui_input(event):
	if modal:
		accept_event()
		return
	if controller.moving and event is InputEventMouseMotion:return
	if event is InputEventMouseMotion or event is InputEventMouseButton:
		cursor=event.position
		if drag_gate:
			var start=size.x-437.
			var travel=Rect2(start-32,size.y-96,268,85)
			if event is InputEventMouseMotion and event.button_mask&MOUSE_BUTTON_MASK_LEFT:
				gate=clampf((cursor.x-start)/51.,0.,4.)
				hover="speed/"+str(roundi(gate))
				hover_clock=0.
			elif event is InputEventMouseButton and not event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
				drag_gate=false
				pressed=""
				hover=""
				if travel.has_point(cursor):controller.dispatch("speed/"+str(roundi(clampf((cursor.x-start)/51.,0.,4.))))
			# Ignore unrelated scroll events and synthetic hover while held.
			queue_redraw()
			accept_event()
			return
		var found=""
		for i in range(hits.size()-1,-1,-1):
			if hits[i].rect.has_point(cursor):
				found="hud" if hits[i].disabled else hits[i].id
				break
		if found!=hover:
			hover=found
			hover_clock=0
			queue_redraw()
		controller.aim(cursor,found)
		if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT:
			if event.pressed:
				pressed=found
				drag_gate=skin=="cabin" and found.begins_with("speed/") and not game.s.result
			else:
				var clicked=pressed
				pressed=""
				if clicked and clicked==found and clicked!="hud":controller.dispatch(found)
			queue_redraw()
		if found or pressed:accept_event()

const NEEDLE=preload("res://art/gauges/needle.svg")


func advice_rect()->Rect2:
	return Rect2(size.x-352,109 if skin=="cabin" else 84,352,79)

func _dispatch(hot,rect):
	var x=rect.position.x
	var y=rect.position.y
	var issue=game.issue(next_guide.trim_prefix("brief/")) if next_guide.begins_with("brief/") else {}
	var urgent=not heading_warn.is_empty()
	var tint=Color("441e1af7") if urgent else Color("0d1e26f3")
	var edge=H.RUST if urgent else H.GILT
	var bright=Color("ffe6b5") if hot else Color("ffb394") if urgent else H.WHITE
	fade(Rect2(x-55,y,126,rect.size.y),H.CLEAR,tint,true)
	draw_rect(rect.grow_individual(-71,0,0,0),tint)
	fade(Rect2(x+71,y,rect.size.x-71,rect.size.y),Color(edge,.13 if hot else .045),H.CLEAR,true)
	for corner in [y,rect.end.y]:
		var p=Vector2(x+78,corner)
		line(p,Vector2(rect.end.x,corner),Color(edge,.79 if hot else .5),.87)
		diamond(p,2.6,edge)
	var art=Rect2(x+4,y+4,71,71)
	var ip=art.get_center()
	var guide_mark=next_guide=="guide"
	var idx={"homes":2,"heating":1,"bridge":0,"ice":1,"petition":2,"stall":2,"survey":4,"study":5}.get(issue.get("kind",""),3 if issue else 4)
	# A small circular contact print is paired to the same dispatch plate as the full copy.
	disk(ip,38.,Color("101516e7"))
	H.cameo(self,ip,34.,idx,Color.WHITE if hot else Color("ddd7c9"))
	ring(ip,34.8,edge,1.09)
	ring(ip,38.4,Color(edge,.58),.9,PI*.56,PI*1.44)
	var label_area=Rect2(x+91,y+9,236,31)
	sunk(label_area,next_label,19,bright,title_face(next_label) if guide_mark else SERIF,0)
	sunk(Rect2(x+91,y+41,238,28),subtitle,15,H.MIST if not urgent else H.WHITE,SANS,0)
	if urgent:
		var tip=ip+Vector2(25,-23)
		disk(tip,11.,Color("973829"))
		ring(tip,11.,edge,.85)
		sunk(Rect2(tip-Vector2(10,13),Vector2(20,26)),"!",15,H.WHITE,SERIF)
	elif guide_mark:emblem(INSIGNIA,ip+Vector2(25,22),30.,-.16)

func _draw_side():
	var m=controller
	if m.view=="W":draw_legend()
	if not panel.visible and next_guide and not m.team_target and not (m.view=="W" and m.atlas.scale_px<1.39):
		var r=advice_rect()
		_dispatch(hit(r,next_guide,"查阅与处理"),r)
	if modal:return
	if m.team_target:
		var r=Rect2(size.x*.5-154,88 if skin=="field" else 112,308,43)
		cut(r,TEAL)
		sunk(r,"为"+game.Expedition.NAMES[m.team_target]+"选择目的地    ×",16,IVORY,SERIF)
		hit(r,"choose/","取消行程选择")
	if m.view=="W" and m.target in game.c.routes and not panel.visible and toast_time<=0:
		var k=m.target
		var line_data=report.net[k]
		var msg="沿线待勘" if not line_data.charted else (line_data.reason if line_data.reason else "运量 %d / %d"%[line_data.used,line_data.cap])
		var r=Rect2(13,size.y-161,351,39)
		fade(r,Color("101f23ef"),Color("101f23c8"),true)
		sunk(r,game.c.routes[k].name+"     ·     "+msg,16,IVORY,SERIF)
	elif not panel.visible and toast_time<=0. and game.events:
		var line_data=game.events.back()
		var r=Rect2(13,size.y-161,366,39)
		var hot=hit(r,"events","查阅要务记录")
		fade(r,Color("111d21f3"),Color("111d2193"),true)
		diamond(r.position+Vector2(15,19),3.4,ROYAL)
		sunk(r.grow_individual(-29,0,-11,0),line_data.text,16,ROYAL if hot else IVORY,SERIF,0)

func stock_hint(i:int):
	return ["国库现银和预计月末增减，点击查看账簿","民间存粮，国家粮库另列","地方煤栈合计，国储煤另列","全国民心，点击查看民生与配给"][i]

func draw_legend():
	var n=controller.atlas
	var y=86. if skin=="field" else 111.
	var whole=n.scale_px<1.4
	var active=n.layer
	var w=240.
	var high=119. if not whole and active!="lands" else 78.
	var tint=Color("091a22ed")
	draw_rect(Rect2(0,y,w-40.,high),tint)
	fade(Rect2(w-40.,y,77.,high),tint,H.CLEAR,true)
	for alt in [y,y+high]:
		fade(Rect2(0,alt,w,1),Color("cfaf78be"),H.CLEAR,true)
		diamond(Vector2(187.,alt),2.2,H.HAIR)
	var action="home" if whole else "all"
	var bright=hit(Rect2(0,y,w-23,40),action,"缩放至南岸" if whole else "拉远查看大陆全貌")
	var ico=Vector2(33,y+22)
	ring(ico,10.,H.GILT if bright else H.HAIR,.91)
	symbol("plus" if whole else "minus",ico,8,H.LEMON if bright else H.GILT)
	sunk(Rect2(57,y+2,148,37),"回 到 南 岸" if whole else "大 陆 全 貌",17,H.LEMON if bright else H.WHITE,SERIF,0)
	var keys=["lands","lines","goods"]
	for j in 3:
		var box=Rect2(11.+64*j,y+40,62,37)
		var on=active==keys[j]
		bright=hit(box,"layer/"+keys[j],["查看国界与旧驿道   1","查看转运和瓶颈   2","查看粮煤余缺   3"][j])
		if on or bright:
			fade(box,H.CLEAR,Color(H.GILT,.19))
			var p=box.get_center()+Vector2(0,18.5)
			line(p-Vector2(27,0),p+Vector2(27,0),H.GILT,1.24)
			diamond(p,3.3,H.LEMON)
		sunk(box,["疆域","运路","供给"][j],15,H.LEMON if on or bright else H.MIST,SERIF)
	if not whole and active!="lands":
		var caption="运量 / 运力    满载标红" if active=="lines" else "月末民存    缺额含停工"
		sunk(Rect2(18,y+80,w-37,35),caption,14,H.MIST,SANS,0)
