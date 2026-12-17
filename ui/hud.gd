extends "res://ui/engraving.gd"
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
const MODALS=["confirm","restart","restore","overwrite","quit"]
var heading_warn=""
var next_guide=""
var next_label=""
var subtitle=""

func init(main) -> void:
	controller=main
	game=main.game
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR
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
	var inset=78 if skin=="field" else 105
	panel.max_height=size.y-(inset*2 if skin=="field" else (196 if modal else 224))
	panel.size=Vector2(w,panel.max_height)
	panel.position=Vector2(round((size.x-w)/2.) if modal else size.x-w-15,round((size.y-panel.max_height)*.5) if modal else inset)
	panel.text_scale=text_scale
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

func busy(index:int):
	if index==0:
		for r in game.s.regions.values():
			if r.job:return true
	if index==1:
		for unit in game.s.teams.values():
			if unit.job:return true
	return false

func warn():
	var s=game.s
	heading_warn=""
	next_guide=""
	next_label=""
	subtitle=""
	if s.result:return
	var t=s.teams.science
	if not t.job and t.at!="A":
		next_guide="teams/science"
		next_label="科考队  ·  "+game.region_name(t.at)
		subtitle="调查当地遗迹与资源" if not s.regions[t.at].known else "带回资料，或继续前进"
	elif t.job:
		next_guide="teams/science"
		next_label=t.job.title
		subtitle=t.job.stall if t.job.stall else "还需 %d 个月    ·    查看行程"%t.job.left
	elif show_advice() and not mail_stowed and not s.samples:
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
	if modal:
		game.paused=true
		controller.moving=false
	panel.page=page
	panel.detail=detail
	panel.scroll=0
	panel.visible=not page.is_empty()
	panel.hover=""
	panel.pressed=""
	hover=""
	pressed=""
	layout()
	panel.queue_redraw()
	queue_redraw()

func tell(msg: String):
	toast=msg
	toast_time=3.8
	queue_redraw()

func _process(delta: float):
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

const SEALS=[preload("res://art/insignia/compass.svg"),preload("res://art/crests/build.svg"),
	preload("res://art/crests/corps.svg"),preload("res://art/crests/observations.svg"),
	preload("res://art/crests/ledger.svg"),preload("res://art/crests/telegram.svg")]
const BUNDLES=[
	preload("res://art/gauges/treasury.svg"),preload("res://art/gauges/grain.svg"),
	preload("res://art/gauges/fuel.svg"),preload("res://art/gauges/morale.svg")]
const GAUGE=preload("res://art/gauges/atmospheric.svg")
const NEEDLE=preload("res://art/gauges/needle.svg")


func advice_rect()->Rect2:
	return Rect2(size.x-312,108 if skin=="cabin" else 86,294,74)

func _draw_side():
	var m=controller
	if m.view=="W":draw_legend()
	if not panel.visible and next_guide and not m.team_target and not (m.view=="W" and m.atlas.scale_px<1.39):
		var r=advice_rect()
		var bright=hit(r,next_guide,"查阅与处理")
		softshadow(r,.46,9.)
		var a=r.position
		if next_guide=="guide":
			draw_rect(r.grow(1),Color("574122"))
			tile(RAG,r,Color.WHITE if bright else Color("f3ebd9"))
			draw_rect(r.grow(-4),Color("68452a73"),false,1.)
			for j in 4:
				var y=a.y+14+j*15
				line(Vector2(r.end.x-80,y),Vector2(r.end.x-4,y),Color("70482729"),.82)
			sunk_paper(Rect2(a+Vector2(16,8),Vector2(195,32)),next_label,22,RUBY,title_face(next_label))
			label(Rect2(a+Vector2(16,39),Vector2(209,24)),subtitle,16,SUBTLE,POST)
			emblem(INSIGNIA,a+Vector2(246,37),57. if bright else 53.,-.16)
		else:
			cut(r,LACQUER if heading_warn else TEAL,Color(1.25,1.17,1.1) if bright else Color.WHITE)
			emblem(DRIVE,a+Vector2(36,37),46.)
			symbol("telegram" if heading_warn else "compass",a+Vector2(36,37),12,GOLD)
			sunk(Rect2(a+Vector2(67,8),Vector2(213,31)),next_label,19,IVORY,SERIF,0)
			label(Rect2(a+Vector2(67,38),Vector2(211,23)),subtitle,14,LETTER)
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
	var y=87 if skin=="field" else 111
	var x=16.
	var whole=n.scale_px<1.4
	var r=Rect2(x,y,165,36)
	var bright=hit(r,"home" if whole else "all","缩放至南岸" if whole else "拉远查看大陆全貌")
	cut(r,TEAL,Color(1.22,1.17,1.1) if bright else Color.WHITE)
	symbol("minus" if not whole else "plus",Vector2(x+21,y+18),11,GOLD)
	sunk(r.grow_individual(-24,0,-4,0),"回到南岸" if whole else "大陆全貌",16,IVORY,SERIF)
	var keys=["lands","lines","goods"]
	var labels=["疆域","运路","供给"]
	for j in 3:
		var box=Rect2(x+56*j,y+42,53,33)
		var active=n.layer==keys[j]
		bright=hit(box,"layer/"+keys[j],["查看国界与旧驿道   1","查看转运和瓶颈   2","查看粮煤余缺   3"][j])
		tile(TEAL if active else RAG,box)
		draw_rect(box,BRIGHT if bright else Color("604a31"),false,1.)
		label(box,labels[j],15,IVORY if active else SEPIA,SERIF,1)
	if not whole and n.layer!="lands":
		var caption="用量 / 运力   ·   满载标红" if n.layer=="lines" else "月末民存   ·   缺额含停工"
		var hint=Rect2(x,y+82,195*text_scale,31)
		fade(hint,Color("101c20e2"),Color("101c20bb"),true)
		label(hint,caption,14,IVORY,SERIF,1)
