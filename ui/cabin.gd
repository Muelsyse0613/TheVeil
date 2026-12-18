extends RefCounted
## An orthographic render of five independently machined modules. Moving hands,
## a mechanical speed gate and live counter drums all use the simulation's clock.
const H=preload("res://ui/hall.gd")
const Field=preload("res://ui/field.gd")
const CASE=preload("res://art/instruments/calendar_case.png")
const WEATHER=preload("res://art/instruments/weather_case.png")
const STOCK=preload("res://art/instruments/counters.png")
const COMMANDS=preload("res://art/instruments/dispatch.png")
const THROTTLE=preload("res://art/instruments/regulator.png")
const IVORY=Color("fff0d2")
const BRONZE=Color("d5b67e")
const BRIGHT=Color("ffda8c")
const DARK=Color("261f1c")
const BLACK=Color("141412")
const RUST=Color("972b1a")
const ALERT=Color("ff9277")
const DUST=Color("ad9766")
const GLOW=Color("ecba5c38")
const FROST=Color("dfdecf")
const COLOUR=Color("262315")
const LABELS=["营建","队伍","研究","账簿","要务"]
const KEYS=["build","teams","research","ledger","agenda"]
static var renders={}

static func part(u,img:Texture2D,x:float,y:float):
	var shape=img.get_size()/3.
	var factor=clampf(u.get_viewport().get_screen_transform().get_scale().x,.6,3.)
	var target=Vector2i((shape*factor).round())
	var id=img.resource_path+"@"+str(target.x)
	if not renders.has(id):
		if renders.size()>19:renders.clear()
		var raw=img.get_image()
		raw.clear_mipmaps()
		raw.resize(target.x,target.y,Image.INTERPOLATE_LANCZOS)
		renders[id]=ImageTexture.create_from_image(raw)
	var r=Rect2(Vector2(x,y),shape)
	u.tile(renders[id],Rect2(r.position+Vector2(1,3),r.size),Color("08060285"))
	u.tile(renders[id],r,Color("c7c4be"))

static func draw(u):
	var w=u.size.x
	var h=u.size.y
	u.fade(Rect2(0,0,w,111),Color("051012bb"),Color("070f1300"))
	u.fade(Rect2(0,h-144,w,144),Color("070f1300"),Color("050b0fc8"))
	clock(u)
	stocks(u)
	sky(u)
	keys(u)
	driver(u)

static func clock(u):
	part(u,CASE,0.,0.)
	var g=u.game
	var now=g.date()
	var w=u.controller.view=="W"
	var id=u.controller.view
	u.hit(Rect2(0,0,309,73),"hud")
	var r=Rect2(97,1,165,33)
	var active=u.hit(r,"map" if w else "region/"+id,"返回区域" if w else "查看地区概况")
	var name="南岸复兴" if w else g.c.regions[id].name
	u.sunk(Rect2(r.position+Vector2(0,1.3),r.size)," ".join(name.split("")),22,BRIGHT if active else IVORY,u.title_face(name),1,false)
	var over=u.hit(Rect2(3,1,96,96),"calendar","复兴历  ·  %s"%("供暖季" if now.winter else now.season))
	over=u.hit(Rect2(96,33,164,31),"calendar","查看供暖季与行事历") or over
	var date="%02d 年  %02d 月  %02d 日"%[now.year,now.month,g.s.day]
	u.sunk(Rect2(105,32,149,31),date,15,BRIGHT if over else IVORY,u.SERIF,1,false)
	# Thirty marks for the days. Two arms show day within the month and time
	# elapsed since the start of this scenario. No wall clock is consulted.
	var p=Vector2(53,49)
	var day=g.s.day-1.+g.s.part
	for j in 4:
		var v=Vector2.from_angle(j*PI/2.)*20.3
		u.label(Rect2(p+v-Vector2(11,6),Vector2(22,12)),["III","VI","IX","XII"][j],10,BLACK,u.DIAL,1,false)
	var a=(g.s.month-1+day/30.)/12.*TAU-PI*.5
	var b=day/30.*TAU-PI*.5
	u.line(p-Vector2.from_angle(a)*5,p+Vector2.from_angle(a)*15,BLACK,2.57)
	u.line(p,p+Vector2.from_angle(a)*14,u.GOLD,1.21)
	u.line(p-Vector2.from_angle(b)*7,p+Vector2.from_angle(b)*26,RUST,1.66)
	u.disk(p,2.76,BLACK)
	u.disk(p,1.83,BRIGHT)
	var hot=u.hit(Rect2(261,9,51,52),"view","镜头与时光")
	u.symbol("compass",Vector2(287,36),12,BRIGHT if hot else BRONZE)

static func stocks(u):
	var x=round((u.size.x-716.)*.5)
	var s=u.game.s
	part(u,STOCK,x,0.)
	u.hit(Rect2(x,0,716,77),"hud")
	for j in 4:
		var l=x+18+j*170
		var k=u.StockKeys[j]
		var hot=u.hit(Rect2(l,3,168,70),"stock/"+k,u.stock_hint(j))
		var loss=u.totals[k].risk
		var delta=u.totals[k].diff
		if hot or loss:u.disk(Vector2(l+33,40),22.,Color("732b21e5") if loss else GLOW)
		H.office(u,Vector2(l+33,40),23.,j,hot)
		u.sunk(Rect2(l+63,11,81,22),u.StockNames[j],15,BRIGHT if hot else IVORY,u.SERIF,1,false)
		u.sunk(Rect2(l+58,36,54,30),str(u.totals[k].now),21,ALERT if loss else IVORY,u.DIAL,1,false)
		var fg=u.GOOD if delta>0 else (ALERT if delta<0 else FROST)
		var n="%+d"%delta if delta else "±0"
		u.sunk(Rect2(l+114,36,43,30),n,15,fg,u.SANS,1,false)

static func sky(u):
	var x=u.size.x-326
	var g=u.game
	part(u,WEATHER,x,0.)
	u.hit(Rect2(x+18,0,307,74),"hud")
	var hot=u.hit(Rect2(x+12,11,52,52),"menu","菜单与设置    Esc")
	u.symbol("menu",Vector2(x+39,36),12,BRIGHT if hot else BRONZE)
	hot=u.hit(Rect2(x+64,1,163,68),"forecast","查看天文台的预报与读数")
	hot=u.hit(Rect2(x+226,3,96,95),"forecast","天幕表    15 薄幕    35 浓幕") or hot
	var centre=Vector2(x+273,49)
	var value=g.reading()
	var end=1.5*PI
	for i in 41:
		var angle=-PI*1.25+end*i/40.
		var v=Vector2.from_angle(angle)
		var tint=RUST if i*2>=35 else (u.BURNT if i*2>=15 else u.VERDE)
		u.line(centre+v*31.,centre+v*(24.5 if i%5==0 else 27.8),tint,1.63 if i%5==0 else .89)
	for i in [0,20,40,60,80]:
		var v=Vector2.from_angle(-PI*1.25+end*i/80.)
		u.label(Rect2(centre+v*20.-Vector2(9,6),Vector2(18,12)),str(i),9,BLACK,u.DIAL,1,false)
	u.symbol("emblem",centre+Vector2(0,19),7.,u.BURNT)
	u.emblem(u.NEEDLE,centre,82.,deg_to_rad(-135.+270.*clampf(value/80.,0.,1.)))
	u.sunk(Rect2(x+68,3,151,29),"天幕   %s   %02d"%[g.c.veil.grade[g.grade()],value],15,BRIGHT if hot else IVORY,u.SERIF,1,false)
	u.sunk(Rect2(x+69,34,153,29),"预报未来 %d 个月"%g.c.veil.reach[g.s.forecast],14,FROST,u.SERIF,1,false)


static func keys(u):
	var y=u.size.y-110
	part(u,COMMANDS,0.,y)
	u.hit(Rect2(0,y+3,606,107),"hud")
	var map=u.hit(Rect2(3,y+3,106,107),"map","切换区域和大陆图   Tab")
	H.nautical(u,Vector2(58,y+52),39. if map else 37.,0,u.controller.angle if u.controller.view!="W" else 0.)
	u.sunk(Rect2(20,y+89.,76,22),"返回" if u.controller.view=="W" else "大陆图",13,BRIGHT if map else IVORY,u.SERIF,1,false)
	for j in 5:
		var x=158+j*95
		var key=KEYS[j]
		if j==0 and u.controller.view!="W" and u.game.s.regions[u.controller.view].city:key="survey/"+u.controller.view
		var r=Rect2(x-43,y+16,86,80)
		var lit=u.hit(r,key,Field.HINTS[j])
		var on=u.panel.visible and (u.panel.page==key or (j==4 and u.panel.page=="events"))
		if on or lit:
			u.fade(Rect2(x-36,y+25,72,38),Color("eacc9100"),Color("ffdd9340"))
		var p=Vector2(x,y+46+(2 if key==u.pressed else -1 if lit else 0))
		H.office(u,p-Vector2(0,2),22.2,4+j,lit or on)
		u.sunk(Rect2(x-39.,y+65,78,30),LABELS[j],16,BRIGHT if lit or on else IVORY,u.SERIF,1)
		if lit or on or u.busy(j):
			u.disk(Vector2(x-30,y+80),2.1,u.GOOD if not lit else BRIGHT)
		if j==4:Field.postmark(u,p+Vector2(23,-15))

static func driver(u):
	var x=u.size.x-570.
	var y=u.size.y-111.
	part(u,THROTTLE,x,y)
	var g=u.game
	var end=not g.s.result.is_empty()
	u.hit(Rect2(x+5,y+6,565,105),"hud")
	var p=Vector2(x+56,y+59)
	var over=u.hit(Rect2(p-Vector2.ONE*37,Vector2.ONE*74),"pause","暂停或开表   空格",end)
	if over:u.disk(p,20,GLOW)
	u.symbol("play" if g.paused else "pause",p,16,BRIGHT if over else IVORY)
	for i in 5:
		var v=g.c.calendar.speeds[i]
		var centre=Vector2(x+133+i*51,y+66)
		var hot=u.hit(Rect2(centre-Vector2(25,40),Vector2(50,61)),"speed/"+str(i),"以 %s 倍速运行"%str(v),end)
		var active=is_equal_approx(g.speed,v)
		u.sunk(Rect2(centre-Vector2(25,39),Vector2(50,25)),str(v)+"×",15,BRIGHT if active or hot else IVORY,u.SANS,1,false)
		if hot and not active:u.ring(centre,8.,BRIGHT,1.5)
	var knob=Vector2(x+133+51.*u.gate,y+66.)
	u.disk(knob+Vector2(1,1),11.8,Color("000000b7"))
	u.disk(knob,11.,u.BURNT)
	u.ring(knob,10.2,BRIGHT if u.drag_gate else BRONZE,1.2)
	u.disk(knob+Vector2(0,-.7),8.6,Color("a05627"))
	u.emblem(u.DRIVE,knob,21.,(u.gate-1.)*.24)
	u.disk(knob,3.4,BRIGHT)
	var groove=Vector2(-1,-3).rotated((u.gate-1.)*.24)
	u.line(knob+groove,knob-groove,u.BURNT,1.2)
	var r=Rect2(x+371,y+25,176,67)
	var id="show_end" if end else "next"
	var lit=u.hit(r,id,"查看本局记录" if end else "结算本月并暂停")
	if lit:u.fade(r.grow(-7),Color("ffbf6b47"),Color("de834909"))
	if u.pressed==id:r.position.y+=1.3
	u.sunk(r.grow(-12),"查 看 结 局" if end else "推进至月末",21,BRIGHT if lit else IVORY,u.SERIF,1)
	var label=("已结束" if end else "已暂停" if g.paused else "运行中")+"    ·    "+Field.season(g)
	u.sunk(Rect2(611,y+53,x-612,39),label,15,IVORY,u.SERIF,1)
