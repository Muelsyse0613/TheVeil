extends "res://ui/engraving.gd"
const POST=preload("res://art/fonts/NorthPost.ttf")
const Places=preload("res://ui/places.gd")
const Accounts=preload("res://ui/accounts.gd")
const Diplomacy=preload("res://ui/diplomacy.gd")
const Registry=preload("res://ui/registry.gd")
const Epilogue=preload("res://ui/epilogue.gd")
var hud
var game
var page=""
var detail=""
var scroll=0.
var extent=0.
var y=0.
var x=32.
var w=0.
var heading=""
var eyebrow=""
var art=""
var max_height=700.
const ETCHINGS={
	"station":preload("res://art/engravings/station.png"),
	"works":preload("res://art/engravings/works.png"),
	"scope":preload("res://art/engravings/scope.png"),
	"exchange":preload("res://art/engravings/exchange.png"),
	"dome":preload("res://art/engravings/dome.png"),
	"mill":preload("res://art/engravings/mill.png"),
	"pit":preload("res://art/engravings/pit.png")
}
const CITIES={"A":"station","B":"mill","C":"pit","D":"scope","E":"exchange"}
const PROJECTS={"farm":"mill","town":"pit","home":"works","hub":"station","survey":"scope","ad":"scope","de":"scope","plate":"dome"}
var drag_scroll=false
var drag_gain=""
var disabled={}
var pages={
	"telegram":"电报局","ledger":"月度账本","stock":"物资调度","forecast":"天文台","events":"事件记录",
	"calendar":"行事历","menu":"系统菜单","build":"工程局","corps":"曙光工兵团","policy":"政务厅","help":"调度员手册",
	"confirm":"签发工程令","about":"制作与许可","route":"铁路调度","trade":"北汀车务处","ending":"本局纪事",
	"view":"时光与镜头","new":"更换天幕","save":"存档室","settings":"偏好设置","sound":"声音与试听","contract":"签署协议"
}
var report:
	get:return hud.report
var c:
	get:return game.c
var s:
	get:return game.s

func _ready():
	mouse_filter=Control.MOUSE_FILTER_STOP
	mouse_exited.connect(func(): hover="";pressed="";queue_redraw())

func _draw():
	if not hud or not visible or not game:return
	w=size.x-2*x
	hits.clear()
	var r=Rect2(Vector2.ZERO,size)
	tile(IRON,r)
	tile(BRASS,r.grow(-2.))
	rim(r.grow(-2.))
	draw_rect(r.grow(-5.),Color("332419"))
	tile(RAG,r.grow(-7.))
	for a in [9,size.x-9]:
		fade(Rect2(a if a==9 else a-13.,9,13.,size.y-18.),Color("55311646") if a==9 else Color("55311600"),Color("55311600") if a==9 else Color("55311646"),true)
	draw_rect(r.grow(-15),Color("8c69458f"),false,.8)
	y=100-scroll
	heading=pages.get(page,"调度室")
	eyebrow="灯港  /  行政署"
	art=""
	if page=="region" and (detail!="E" or s.wire):art=CITIES.get(detail,"")
	if page=="confirm":art=PROJECTS.get(detail,"")
	if page=="build":art="works"
	if page=="place":
		art={"street":"station","factory":"works","stove":"works","pit":"pit","tipple":"pit",
			"barn":"mill","market":"exchange","warehouse":"exchange","bridge":"station","road":"scope"}.get(detail,"")
	if page=="corps":art="scope"
	if page=="contract" or (page=="trade" and s.wire and not s.contract):art="exchange"
	if page=="calendar" or page=="menu" or page=="help":art="station"
	if page=="view" or page=="forecast":art="dome"
	if page=="stock":art={"grain_a":"mill","fuel_a":"pit","materials_a":"works","morale":"station"}.get(detail,"")
	if page=="ending" and s.result!="reconnected":art="works" if s.result=="collapse" else "station"
	if art:
		var width=minf(w,420.)
		var ht=width*384./1400.
		if y+ht>83:tile(ETCHINGS[art],Rect2((size.x-width)*.5,y-5,width,ht),Color("ffffffef"))
		y+=ht+8
	match page:
		"place":Places.paint(self)
		"telegram":mail()
		"region":region_page()
		"confirm":confirm_page()
		"ledger","stock","route":Accounts.ledger(self)
		"statements":Accounts.history(self)
		"trade":Diplomacy.trade(self)
		"contract":Diplomacy.contract(self)
		"ending":Epilogue.paint(self)
		"corps","build":works()
		"forecast":Accounts.forecast(self)
		"policy":Diplomacy.policy(self)
		"events":
			for i in range(s.events.size()-1,-1,-1):
				var event=s.events[i]
				row("%s %02d 日"%[game.date(event.month).short,event.day],event.source,BURNT)
				body(event.text)
				btn("record/"+event.target,"查看"+c.regions[event.target].name if c.regions.has(event.target) else "前往"+pages.get(event.target,"记录"))
				rule()
		"calendar":
			para("复兴历 %s  %02d 日"%[game.date().short,s.day],22,BURNT,SERIF)
			body("从四月到次年九月，共十八个月。每月三十天，月末统一生产、运货和消费。")
			body("每年十一月至次年三月为供暖季，穗谷少产 5 粮，灯港多用 5 燃料。")
			btn("forecast","查看天文台预报",true)
		_:Registry.paint(self)
	var full_height=y+scroll+35
	extent=0. if full_height-size.y<1.5 else full_height-size.y
	if scroll>extent:
		scroll=extent
		call_deferred("queue_redraw")
	var snug=ceilf(clampf(full_height,237. if hud.modal else 306.,max_height))
	if absf(size.y-snug)>1.:call_deferred("fit_sheet",snug,page,detail)
	# Printed title stays clear of the scroll even while the body travels behind it.
	var inner=r.grow(-7)
	draw_texture_rect_region(RAG,Rect2(7,7,inner.size.x,82),Rect2(0,0,1024,1024.*82/inner.size.y))
	var edge=Color("322116bc")
	line(Vector2(15,15),Vector2(size.x-15,15),edge,.93)
	line(Vector2(15,15),Vector2(15,94),edge,.87)
	line(Vector2(size.x-15,15),Vector2(size.x-15,94),edge,.87)
	tile(SCROLL,Rect2(13,13,53,53),Color("ffffffbf"))
	var mid=size.x*.5
	sunk_paper(Rect2(55,19,size.x-110.,22),eyebrow,14,SUBTLE,SANS,1)
	var face=title_face(heading)
	var words=" ".join(heading.split("")) if face==LETTERPRESS else heading
	sunk_paper(Rect2(46,39,size.x-92.,42),words,30 if face==LETTERPRESS else 28,SEPIA,face,1)
	divider(x,84.,w,BURNT)
	line(Vector2(x,87),Vector2(x+w,87),Color("5938125c"),.84)
	for sgn in [-1,1]:
		var sign=1 if sgn<0 else -1
		smallcap(Vector2(mid+sgn*w*.5,84.),sign,BURNT)
	var close=Rect2(size.x-59,20,41,41)
	var hot=hit(close,"close","收起    Esc")
	emblem(DRIVE,close.get_center(),39. if hot else 35.)
	symbol("close",close.get_center(),12,IVORY if hot else GOLD)
	draw_texture_rect_region(RAG,Rect2(7,size.y-23,inner.size.x,16),Rect2(0,1024.-1024.*16/inner.size.y,1024,1024.*16/inner.size.y))
	line(Vector2(15,size.y-15),Vector2(size.x-15,size.y-15),edge,.87)
	if extent>0.:
		if scroll>4.:fade(Rect2(x,89,w,13),Color("43291556"),Color("43291500"))
		if scroll<extent-2:fade(Rect2(x,size.y-55,w,32),Color("e4d4b500"),Color("e4d4b5ec"))
		var vh=size.y-115
		var length=maxf(34.,vh*vh/(vh+extent))
		var thumb=Rect2(size.x-23.,92.+(vh-length)*scroll/extent,6.,length)
		draw_rect(Rect2(size.x-21,92,2,vh),Color("7959326f"))
		draw_rect(thumb,Color("493323"))
		line(thumb.position+Vector2(2.,2.),thumb.end-Vector2(4.,2.),GOLD,.78)
		for j in [-1,0,1]:
			var p=thumb.get_center()+Vector2(0,j*2.4)
			line(p-Vector2(2,0),p+Vector2(2,0),GOLD,.64)
		hit(Rect2(size.x-31,89,24,vh+5),"scrollbar")
		if scroll<extent-8:
			var pt=Vector2(mid,size.y-23)
			path([pt+Vector2(-6,-3),pt+Vector2(0,2),pt+Vector2(6,-3)],BURNT,1.6)
	else:
		for j in [-1.,1.]:
			draw_set_transform(Vector2(14. if j<0. else size.x-14.,size.y-14.),0,Vector2(-j,-1))
			tile(SCROLL,Rect2(-1,-1,39,39),Color("ffffffa1"))
			draw_set_transform(Vector2.ZERO)
		divider(mid-42.,size.y-21.,84.,BURNT)

func fit_sheet(new_height,old_page,old_detail):
	if not visible or old_page!=page or old_detail!=detail:return
	size.y=minf(max_height,new_height)
	if hud.modal:position.y=round((hud.size.y-size.y)*.5)
	hud.queue_redraw()

func wrap_lines(msg: String, font: Font, pt: int, aw: float) -> Array:
	var result=[]
	var current=""
	for ch in msg:
		if ch=="\n":
			result.append(current)
			current=""
			continue
		if _size(font,pt,current+ch).x>aw and current.length()>0:
			result.append(current)
			current=""
		current+=ch
	if current:result.append(current)
	return result

func para(msg: String,fs: int=17,color: Color=SEPIA,font: Font=SANS):
	var ht=round(fs*text_scale*1.56)
	for a in wrap_lines(msg,font,roundi(fs*text_scale),w):
		if y+ht>81 and y<size.y:label(Rect2(x,y,w,ht),a,fs,color,font)
		y+=ht
	y+=9

func body(msg: String):
	para(msg)

func row(a: String,b: String="",color: Color=SEPIA):
	var ht=round(31*text_scale)
	var width=clampf(_size(SANS,roundi(17*text_scale),b).x+4,5,w*.68)
	label(Rect2(x,y,w-width-3,ht),a,16,SUBTLE)
	if b:label(Rect2(x+w-width,y,width,ht),b,17,color,SANS,2)
	y+=ht

func rule():
	divider(x,y+8,w,Color("5b5443"))
	y+=21

func btn(id: String,msg: String,primary: bool=false,reason: String=""):
	var h=round(43*text_scale)
	if y+h>80 and y<size.y:action(Rect2(x,y+3,w,h),id,msg,primary,reason)
	y+=h+12

func section(msg):
	para(msg,19,BURNT,SERIF)

func choices(ids: Array,names: Array,index: int):
	var count=ids.size()
	var each=(w-6*(count-1))/count
	var h=round(42*text_scale)
	if y+h>81 and y<size.y:
		for j in count:
			action(Rect2(x+j*(each+6),y,each,h),ids[j],str(names[j]),j==index)
	y+=h+12

func pair(id1,msg1,id2,msg2,primary=false):
	choices([id1,id2],[msg1,msg2],0 if primary else -1)

func switcher(id: String,caption: String,value: bool):
	var h=round(45*text_scale)
	if y+h>81 and y<size.y:
		var r=Rect2(x,y,w,h)
		var hot=hit(r,id)
		if hot:draw_rect(r,Color("67391a15"))
		label(Rect2(x+4,y,w-100,h),caption,16,SEPIA)
		var tail=Rect2(x+w-90,y+5,86,h-10)
		cut(tail,TEAL if value else IRON)
		sunk(tail,"开启" if value else "关闭",16,IVORY if value else GREY,SERIF,1)
	y+=h+3

func gain_control(key:String,caption:String):
	var h=round(42*text_scale)
	if y+h>81 and y<size.y:
		var r=Rect2(x,y,w,h)
		var hot=hit(r.grow_individual(-81.*text_scale,0.,-49.*text_scale,0.),"gain/"+key) or drag_gain==key
		var v=hud.controller.sound.levels[key]
		var start=x+94.*text_scale
		var end=x+w-62.*text_scale
		var middle=r.get_center().y+2.
		var c=Vector2(lerpf(start,end,v*.01),middle)
		var fill=Color("1e4245") if v else Color("373330")
		if hot:draw_rect(r,Color("78441112"))
		label(Rect2(x+4,y,77*text_scale,h),caption,16,SEPIA)
		label(Rect2(end+8,y,x+w-end-9,h),"%d%%"%v,16,BURNT if hot else SEPIA,SANS,2)
		# A slot in the plate, ten engraved divisions, and a chamfered brass stop.
		for j in 21:
			var pt=Vector2(lerpf(start,end,j*.05),middle-5.)
			line(pt,pt-Vector2(0,6 if j%5==0 else (3.5 if j%2==0 else 1.9)),Color("5d4027a3"),.89)
		var slot=Rect2(start-4,middle-3,end-start+8,6)
		draw_rect(slot.grow(1.2),Color("f4dfb7"))
		draw_rect(slot,Color("433328"))
		draw_rect(slot.grow(-1.2),Color("241f1a"))
		draw_rect(Rect2(start-2,middle-1.6,c.x-start+2,3.2),Color("558381") if v else GREY)
		line(Vector2(start-1,middle+4),Vector2(end+1,middle+4),Color("9c795467"),.85)
		disk(c+Vector2(1.4,2.7),11.,Color("251c1668"))
		disk(c,11.,Color("342716"))
		disk(c,10.1,Color("b6894c"))
		ring(c,9.4,BRIGHT if hot else GOLD,1.25,PI,TAU)
		disk(c,7.55,fill)
		ring(c,7.55,Color("2a1a0c"),1.)
		line(c-Vector2(0,5),c+Vector2(0,5),BRIGHT if hot else GOLD,1.95)
	y+=h

func change_gain(at_x:float):
	if hud.toast_time>0.:
		hud.toast_time=0.
		hud.queue_redraw()
	var start=x+94.*text_scale
	var end=x+w-62.*text_scale
	var amount=roundi(100.*clampf((at_x-start)/maxf(1.,end-start),0.,1.))
	hud.controller.sound.set_level(drag_gain,amount)
	queue_redraw()

func finish_gain():
	if not drag_gain:return
	drag_gain=""
	pressed=""
	hud.controller.write_options()
	queue_redraw()

func table_line(values:Array,col=SEPIA):
	var height=round(31*text_scale)
	if y+height>81 and y<size.y:
		if col==BURNT:draw_rect(Rect2(x,y,w,height),Color("8c5e292e"))
		line(Vector2(x,y+height-.5),Vector2(x+w,y+height-.5),Color("5e392043"),.75)
		var left=round(w*.34)
		var number=(w-left)/(values.size()-1)
		label(Rect2(x+3,y,left-3,height),str(values[0]),16,col)
		for i in range(1,values.size()):
			label(Rect2(x+left+number*(i-1),y,number-5,height),str(values[i]),16,col,SANS,2)
	y+=height

func gauge(current,cap,color=BURNT):
	var r=Rect2(x+2,y+3,w-4,7)
	draw_rect(r,BAR)
	draw_rect(Rect2(r.position,Vector2(r.size.x*clampf(float(current)/maxf(cap,1.),0,1),r.size.y)),color)
	if cap<=36:
		for i in range(1,cap):
			var p=r.position+Vector2(r.size.x*i/cap,0)
			line(p,p+Vector2(0,7),BAR,1.4)
	y+=21

func mail():
	heading="北汀回电" if s.wire else "一封缺字的电报"
	eyebrow="灯港电报局  /  北线收件"
	var msg="贵方询问北岸可有活人。北汀站一百一十七名职员，今日全数到岗。若南段尚能修复，请告第一班运煤车何时发车。本站可备回程粮车。" if s.wire else "……北汀……存粮……\n……缺煤……镜山旧线……"
	var ht=round(31*text_scale)
	var lines=wrap_lines(msg,POST,roundi(21*text_scale),w-36)
	var h=ht*lines.size()+103
	plate(Rect2(x,y,w,h),Color("e9dcbb"),BURNT,3)
	label(Rect2(x+18,y+13,w-36,27),"北  岸  铁  路  局",21,TYPE,POST,1)
	line(Vector2(x+14,y+46),Vector2(x+w-14,y+46),RUST,1.5)
	var iy=y+54
	for a in lines:
		label(Rect2(x+18,iy,w-36,ht),a,21,TYPE,POST)
		iy+=ht
	label(Rect2(x+18,iy+7,w-36,32),"北汀站  ·  译电完毕" if s.wire else "收讯不全  ·  待查线",16,RUST,POST,2)
	y+=h+18
	if s.wire:
		body("电报已通，只有签约并修好两段铁路，回程粮车才能抵达。")
		btn("trade","查阅北汀来函与协议",true)
		btn("locate/D","前往镜山口")
	else:
		body("旧驿道还能通行。派曙光工兵团查线，需要从运煤的车皮里腾出两个位置。")
		btn("locate/D","在大陆图上找到镜山口",true)
		btn("dismiss","暂存，先经营本地")
		btn("skip_guide","本局跳过引导")

func region_page():
	var k=detail
	heading=c.regions[k].name
	eyebrow=c.regions[k].role
	if k=="E" and not s.wire:eyebrow="北岸  /  失联"
	if k==hud.controller.view:
		var sel=hud.controller.selection
		var old={"windmill":"穗谷风磨","mill":"水力磨坊","station":"中央车站" if k=="A" else heading+"站"}
		if sel in old:
			eyebrow=heading+"  /  "+eyebrow
			heading=old[sel]
	if k!="E" or s.wire:
		if hud.controller.view!=k:btn("visit/"+k,"进入"+heading)
		else:btn("map","查看大陆图")
	if k=="A":
		row("灯港可用库存","粮 %d  燃 %d  材 %d"%[s.grain_a,s.fuel_a,s.materials_a])
		btn("ledger","查阅月度账本")
		btn("forecast","天文台预报")
	if k=="B":
		row("存粮 / 仓容","%d / %d"%[s.grain_b,c.economy.max_local])
		btn("route/ab","查看粮运")
	if k=="C":
		if hud.controller.selection=="town" and not s.finished.has("town"):para("坡地仅能采矿。谷底台地可设镇。",16,BURNT)
		row("存煤 / 仓容","%d / %d"%[s.fuel_c,c.economy.max_local])
		btn("route/ac","查看煤运")
	if k=="D":
		row("驿道","可通行" if s.can_reach else "损毁",VERDE)
		row("电报","已联络" if s.wire else "失联",VERDE if s.wire else RUBY)
		row("北线铁路","全线通车" if s.north else ("只通南段" if s.south else "南北两段损毁"))
		if s.wire:btn("region/E","联系北汀")
	if k=="E":
		if s.wire:
			body("北汀需要供暖和列车用煤，愿以粮食换取燃料。这里由北汀自治，无法直接建设。")
			row("电报","已联络",VERDE)
			row("协议",c.contracts[s.contract].name if s.contract else "尚未签约")
			row("北线运货","已通车" if s.north else "未通车",VERDE if s.north else RUBY)
			btn("trade","查看北汀协议与交货",true)
		else:
			body("这张旧图上只印着一个地名。先沿驿道查线，才能知道北岸的近况。")
			btn("locate/D","定位镜山口",true)
		return
	rule()
	for id in c.projects:
		if c.projects[id].region==k:project(id)

func project(id):
	var p=c.projects[id]
	var job=s[p.crew]
	if s.finished.has(id):
		row(p.name,"已完成",VERDE)
		para(p.effect,15,SUBTLE)
	elif job.get("id")==id:
		row(p.name,"还需 %d 个月"%job.left,BURNT)
		gauge(p.months-job.left,p.months)
	else:
		var reason=game.validate(id,c.sites[id])
		if reason:
			btn("order/"+id,p.name,false,p.name+"  ·  "+reason)
		else:
			btn("order/"+id,"%s    %d 建材  ·  %d 月"%[p.name,p.cost,p.months],id=="survey")

func confirm_page():
	var id=detail
	var p=c.projects[id]
	heading=p.name
	eyebrow=c.regions[p.region].name+"  /  "+("曙光工兵团" if p.crew=="corps" else "民用施工队")
	var due=s.month+p.months-1
	row("立即支付","%d 建材"%p.cost)
	row("可用建材","%d → %d"%[s.materials_a,s.materials_a-p.cost])
	row("工期","%d 个月"%p.months)
	row("预计竣工",game.date(due).short+"末",BURNT)
	rule()
	body(p.effect)
	if p.crew=="corps":
		var cap=report.ac.cap+(c.economy.corps_cost if s.corps else 0)
		para("本月煤运上限   %d → %d"%[cap,cap-c.economy.corps_cost],20,RUBY,SERIF)
		para("包括竣工当月，工兵出勤每月占用 %d 点运力。"%c.economy.corps_cost,15,SUBTLE)
	else:row("施工期间煤运","不占用")
	if due>c.calendar.months:para("本局结束前无法完工。",16,RUBY)
	btn("confirm/"+id,"确认派遣" if p.crew=="corps" else "签发开工令",true,game.validate(id,c.sites[id]))
	btn("region/"+p.region,"返回"+c.regions[p.region].name)

func works():
	var corps=page=="corps"
	var job=s.corps if corps else s.civil
	eyebrow="镜山旧驿  /  工兵" if corps else "民用施工队  /  工程一览"
	if corps:row("驻地","镜山口" if s.wire or s.corps else "灯港")
	row("当前任务",c.projects[job.id].name if job else "待命",BURNT)
	if job:row("剩余工期","%d 个月"%job.left)
	if corps:
		row("煤运占用","%d 点"%c.economy.corps_cost if job else "无")
		btn("locate/D","选择目的地  ·  镜山口",true)
		rule()
		section("履历")
		if not s.history:para("尚无远征记录。",16,SUBTLE)
		for e in s.history:body(game.date(e.month).short+"  "+e.text)
	else:
		for id in c.projects:
			var p=c.projects[id]
			if p.crew!="civil":continue
			rule()
			row(c.regions[p.region].name,p.name,BURNT)
			project(id)

func _gui_input(event):
	if drag_gain:
		if event is InputEventMouseMotion:
			# A cursor refresh can arrive without a mask between down and up.
			# Keep capture until release, lost focus or a change of panel.
			if event.button_mask&MOUSE_BUTTON_MASK_LEFT:change_gain(event.position.x)
		elif event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT and not event.pressed:
			change_gain(event.position.x)
			finish_gain()
		accept_event()
		return
	if event is InputEventPanGesture:
		scroll=clampf(scroll+event.delta.y*29,0,extent)
		queue_redraw()
		accept_event()
		return
	if not (event is InputEventMouseMotion or event is InputEventMouseButton):return
	var p=event.position
	var found=""
	var off=""
	for i in range(hits.size()-1,-1,-1):
		var h=hits[i]
		if h.rect.has_point(p) and (p.y>=89 and p.y<size.y-22 or h.id=="close"):
			found=h.id
			if h.disabled:off=h.tip
			break
	if hover!=found:
		hover=found
		queue_redraw()
	mouse_default_cursor_shape=CURSOR_POINTING_HAND if hover and not off else CURSOR_ARROW
	if event is InputEventMouseButton:
		if event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			scroll=clampf(scroll+(-1 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1)*42*event.factor,0,extent)
		if event.button_index==MOUSE_BUTTON_LEFT:
			if event.pressed:
				pressed=found
				drag_scroll=pressed=="scrollbar"
				if pressed.begins_with("gain/"):
					drag_gain=pressed.get_slice("/",1)
					change_gain(p.x)
			else:
				var was=pressed
				drag_scroll=false
				pressed=""
				if found and found==was and not off and found!="scrollbar":hud.controller.dispatch(found)
		queue_redraw()
	if drag_scroll:
		scroll=clampf((p.y-95)/(size.y-111),0,1)*extent
		queue_redraw()
	accept_event()
