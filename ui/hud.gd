extends "res://ui/engraving.gd"
const Cabin=preload("res://ui/cabin.gd")
const Field=preload("res://ui/field.gd")
var skin="field"
const Chart=preload("res://ui/chart.gd")
const POST=preload("res://art/fonts/NorthPost.ttf")
const StockKeys=["grain_a","fuel_a","materials_a","morale"]
const StockNames=["粮食","燃料","建材","民心"]
const StockColors=[Color("efcc87"),Color("ec9868"),Color("ccb191"),Color("90c8b8")]
const Inspector=preload("res://ui/inspector.gd")
var controller
var game
var report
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
const MODALS=["confirm","contract","restart","restore","overwrite","quit"]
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
	var w=round((513 if modal else 437)*maxf(1.,text_scale))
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
	warn()
	queue_redraw()
	panel.queue_redraw()

func show_advice()->bool:
	return guide and not skipped and not game.s.result

func pending_mail()->bool:
	return show_advice() and not mail_stowed and not game.s.wire and not game.s.corps

func warn():
	var s=game.s
	heading_warn=""
	next_guide=""
	next_label=""
	subtitle=""
	if s.result:return
	if report.shortage_units:
		heading_warn="预计断供   缺粮 %d   缺煤 %d"%[report.lack_grain,report.lack_fuel]
		if s.shortage_streak:heading_warn+="    本月可能失守"
	elif s.shortage_streak:heading_warn="上月断供    本月预计恢复供应"
	for cell in game.forecast():
		if cell.known and cell.z0==2:
			next_guide="forecast"
			next_label="%d 月浓幕预警"%game.date(cell.month).month
			subtitle="查看产粮与用煤变化"
			return
	if s.wire and not s.contract:
		next_guide="trade"
		next_label="北汀等待回函"
		subtitle="可谈判，铁路仍未通车"
	elif s.contract and not s.north and not s.corps:
		next_guide="region/D"
		next_label="北段许可已签发"
		subtitle="查看镜山口工程"
	elif s.corps or s.civil:
		var job=s.corps if s.corps else s.civil
		next_guide="corps" if s.corps else "build"
		next_label=game.c.projects[job.id].name
		subtitle="在建   ·   还需 %d 个月"%job.left
	elif s.contract and s.exchanges<game.c.train.max:
		next_guide="trade"
		next_label="北线计划发车" if report.trade.ok else "北线本班顺延"
		subtitle="已交货 %d 班   ·   查看调度"%s.exchanges

func show_page(page: String, detail: String=""):
	if panel.page=="sound":
		panel.finish_gain()
		controller.sound.end_preview()
	controller.target=""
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
	preload("res://art/crests/corps.svg"),preload("res://art/crests/policy.svg"),
	preload("res://art/crests/ledger.svg"),preload("res://art/crests/telegram.svg")]
const BUNDLES=[
	preload("res://art/gauges/grain.svg"),preload("res://art/gauges/fuel.svg"),
	preload("res://art/gauges/materials.svg"),preload("res://art/gauges/morale.svg")]
const GAUGE=preload("res://art/gauges/atmospheric.svg")
const NEEDLE=preload("res://art/gauges/needle.svg")

func _envelope(r:Rect2):
	var hot=hit(r,"open_mail","拆阅北方来讯")
	softshadow(r,.42,9.)
	var top=r.position
	var end=r.end
	draw_rect(r.grow(1),Color("523626"))
	tile(RAG,r,Color.WHITE if hot else Color("f1ede4"))
	draw_rect(r.grow(-4),Color("68452a73"),false,1.)
	var seam=Vector2(end.x-44,top.y+35.)
	poly([end-Vector2(88,0),seam,end],Color("67432534"))
	poly([end,Vector2(end.x,top.y),seam],Color("6f482535"))
	path([end-Vector2(88,0),seam,end],Color("a28860"),1.)
	path([Vector2(end.x,top.y),seam,Vector2(end.x-88,top.y)],Color("88553378"),1.)
	sunk_paper(Rect2(top.x+15,top.y+9,192,31),"一 封 缺 字 的 电 报",21,RUBY,LETTERPRESS)
	label(Rect2(top.x+16,top.y+38,192,25),"北方来讯    ·    点击拆阅",16,SUBTLE,POST)
	emblem(INSIGNIA,seam,57. if hot else 52.,-.16)

func _draw_side():
	var w=size.x
	var h=size.y
	if controller.view=="W":draw_legend()
	if not panel.visible and show_advice():
		var r=Rect2(w-306,108 if skin=="cabin" else 91,286,72)
		if next_guide:
			var over=hit(r,next_guide,"查看详情")
			var danger=next_guide=="forecast"
			softshadow(r,.48,8)
			tile(LACQUER if danger else TEAL,r,Color(1.19,1.18,1.1) if over else Color.WHITE)
			draw_rect(r.grow(-3),Color("d9b97892"),false,.8)
			var pt=r.position+Vector2(35,36)
			emblem(DRIVE,pt,49.)
			symbol("sun" if danger else ("telegram" if next_guide=="trade" else "build"),pt,12,GOLD)
			sunk(Rect2(r.position+Vector2(67,7),Vector2(208,32)),next_label,19,IVORY,SERIF,0)
			label(Rect2(r.position+Vector2(67,37),Vector2(201,24)),subtitle,14,LETTER)
		elif pending_mail():_envelope(r)
	if heading_warn:
		var warning=warning_rect()
		cut(warning,LACQUER)
		sunk(warning.grow(-4),heading_warn,17,IVORY,SERIF,1)
		hit(warning,"report/0","查看缺口及应对方法")
	if modal:return
	var n=mini(2,game.s.events.size())
	var extra=10 if skin=="cabin" else 0
	var y=h-(119.+extra)
	var height=round(27*text_scale)
	var clip=Rect2(9,y-2*height-5,405,2*height+16.)
	if controller.view=="W" and controller.target in ["ab","ac","ad","de"] and not panel.visible and toast_time<=0:
		route_readout(controller.target,clip)
	elif n:
		var bright=hit(clip,"events","打开完整事件记录")
		shade_corner(clip.grow_individual(9,24,38,12),.91 if bright else .76,false)
		for i in n:
			var event=game.s.events[game.s.events.size()-n+i]
			var top=y-height*(n-i)
			if toast_time>0 and top<y-1.3*height:continue
			diamond(Vector2(23,top+height*.5),3.1,GOLD)
			sunk(Rect2(36,top,85,height),event.source,15,ROYAL,SERIF,0)
			sunk(Rect2(120,top,308,height),event.text,15,LETTER,SANS,0)


func stock_hint(i:int):
	var s=game.s
	var msg="灯港"+StockNames[i]+("   本月实际净额" if s.result else "   至月末预计净额")
	if i==0:msg+="   ·   穗谷存粮 %d"%s.grain_b
	if i==1:msg+="   ·   铁松岭存煤 %d"%s.fuel_c
	return msg

func route_readout(k:String,r:Rect2):
	var lines=game.c.routes
	var msg=""
	var reason=""
	var rec=game.s.reports
	if k in ["ab","ac"]:
		msg="本月计划 %d / %d"%[report[k].shipped,report[k].cap]
		if game.s.result:msg="本月实运 %d / %d"%[report[k].shipped,report[k].cap]
		elif rec:msg+="   上月实运 %d / %d"%[rec.back()[k].shipped,rec.back()[k].cap]
		reason=report[k].reason
	else:
		msg="煤 %d / 4   回粮 %d / 4"%[report.trade.fuel,report.trade.grain]
		reason=report.trade.reason
	fade(r.grow(3),Color("081717ee"),Color("0a1918ba"),true)
	label(Rect2(r.position+Vector2(12,0),Vector2(188,31)),lines[k].name,15,GOLD,SERIF)
	label(Rect2(r.position+Vector2(163,0),Vector2(r.size.x-167,31)),msg,15,LETTER,SANS,2)
	label(Rect2(r.position+Vector2(12,30),Vector2(r.size.x-23,27)),reason,15,PALE_TEXT)
const PALE_TEXT=Color("d6cbae")

func warning_rect()->Rect2:
	var edge=panel.position.x-8 if panel.visible and not modal else size.x
	var mid=clampf(edge*.5,441.,size.x-532.)
	return Rect2(mid-193,102 if skin=="cabin" else 87,386,43)

func draw_legend():
	if hidden_map:return
	var r=Rect2(15,84 if skin=="field" else 111,193,84)
	shade_corner(Rect2(0,r.position.y-26,235,142),.72,false)
	hit(r,"ledger","铁路运量与月度账本")
	for i in 3:
		var p=r.position+Vector2(12,17+25*i)
		var tag=["通车铁路","损毁铁路","电报线" if game.s.wire else "电报中断"][i]
		if i==1:
			for j in 4:
				line(p+Vector2(j*11,0),p+Vector2(j*11+7,0),DARK,4.4)
				line(p+Vector2(j*11,0),p+Vector2(j*11+7,0),GREY,2.3)
		else:
			line(p,p+Vector2(40,0),SHADE,4.8 if not i else 3.)
			line(p,p+Vector2(40,0),ROYAL if not i else LETTER,2.6 if not i else 1.)
			if i==2:
				for j in 3:diamond(p+Vector2(j*19,0),2.4,LETTER)
		sunk(Rect2(p.x+53,p.y-12,123,23),tag,15,LETTER,SERIF,0)
