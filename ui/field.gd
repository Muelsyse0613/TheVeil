extends RefCounted
## The survey desk. The instrument at twelve o'clock displays a public sky
## reading. A brass bead travels around its lower arc as the month passes.
const H=preload("res://ui/hall.gd")
const BONE=Color("f7f1e4")
const PALE=Color("cacfc8")
const GOLD=Color("d6b87e")
const AMBER=Color("ffdf9f")
const NOTE=Color("99d7bd")
const ALERT=Color("ffa186")
const GROUND=Color("08141a")
const HAIR=Color("d1b48181")
const AIR=Color("09141a00")
const KEYS=["build","teams","research","ledger","agenda"]
const TITLES=["营建","队伍","研究","账簿","要务"]
const HINTS=["营建、城务与路网","科考队与陆军","南岸研究院    R","国库与各地月报","待决事项与署中纪事"]

static func draw(u):
	var w=u.size.x
	var h=u.size.y
	var mid=roundf(w*.5)
	u.fade(Rect2(0,0,w,135),Color("071319fc"),AIR)
	u.fade(Rect2(0,h-169,w,169),AIR,Color("020b10ff"))
	u.fade(Rect2(0,h-107,w,107),AIR,Color("09141ae4"))
	u.draw_rect(Rect2(0,0,w,64),Color("0c1921ab"))
	u.tile(u.IRON,Rect2(0,0,w,64),Color(1.,1.,.93,.155))
	u.fade(Rect2(0,0,w,29),Color("06111899"),AIR)
	u.hit(Rect2(0,0,w,64),"hud")
	for i in [-1,1]:
		var start=mid+98.*i
		var tip=mid*2. if i>0 else 0.
		var p=Vector2(start,64.)
		var q=Vector2(tip,64.)
		u.line(p,q,Color("413121"),2.7)
		u.line(p-Vector2(0,.5),q-Vector2(0,.5),HAIR,1.)
		u.line(p-Vector2(0,3.),p+Vector2(i*129,-3.),Color("e6c39552"),.91)
		u.path([p+Vector2(2*i,-.45),p+Vector2(-16*i,5),p+Vector2(-31*i,5),p+Vector2(-47*i,17),p+Vector2(-65*i,17)],Color("977853d9"),1.22)
		u.diamond(p+Vector2(4.*i,-.2),2.74,GOLD)
		u.diamond(p+Vector2(-24.*i,5),2.19,HAIR)
		u.diamond(p+Vector2(-36.*i,9),1.9,HAIR)
	resource_bar(u)
	calendar(u)
	orrery(u)
	commands(u)
	navigation(u)
	speeds(u)

static func resource_bar(u):
	var w=roundf(minf(185.,(u.size.x*.5-103.)/4.))
	var start=20.
	for i in 4:
		var x=start+w*i
		var k=u.StockKeys[i]
		var r=Rect2(x-10,0,w,63)
		var data=u.totals[k]
		var d=data.diff
		var risk=data.risk
		var hot=u.hit(r,"stock/"+k,u.stock_hint(i))
		if hot or risk:
			u.fade(r,AIR,Color("9d391b9a") if risk else Color("cdad7140"))
			u.line(Vector2(x-10,63),Vector2(x+w-10,63),ALERT if risk else AMBER,1.7)
		var p=Vector2(x+20,32)
		H.office(u,p,21.,i,hot)
		var ink=ALERT if risk else AMBER if hot else BONE
		var width=w-59.
		u.sunk(Rect2(x+52,5,width,21),u.StockNames[i],14,GOLD if not hot else AMBER,u.SERIF,0)
		var val=str(data.now)
		var pts=minf(u._size(u.DIAL,roundi(23*u.text_scale),val).x+5,width*.59)
		u.sunk(Rect2(x+51,24,pts,33),val,23,ink,u.DIAL,0)
		var trend="%+d"%d if d else "±0"
		u.sunk(Rect2(x+53+pts,28,width-pts-6,27),trend,15,NOTE if d>0 else (ALERT if d<0 else PALE),u.SANS,0)
		if i!=3:
			var a=Vector2(x+w-11,14)
			u.line(a,a+Vector2(0,34),Color("cdb68866"),.84)
			u.diamond(a+Vector2(0,17),1.71,HAIR)

static func orrery(u):
	var x=roundf(u.size.x*.5)
	var center=Vector2(x,50)
	var g=u.game
	var s=g.s
	var f=Rect2(x-73,0,149,105)
	var hot=u.hit(f,"forecast","天幕读数    薄幕 15    浓幕 35    外环为月内日期")
	var level=g.grade()
	var ink=[AMBER,Color("e1d6bc"),Color("bad3ea")][level]
	u.disk(center+Vector2(0,1),56.,Color("041114e3"))
	u.ring(center,54.6,Color("96693c"),1.4)
	u.ring(center,55.5,AMBER if hot else HAIR,1.11,PI*.04,PI*.96)
	H.nautical(u,center,50.7,1)
	var fall=clampf(g.reading()/70.,0.,1.)
	for dir in [-1.,1.]:
		var p=center+Vector2(dir*54,0)
		u.diamond(p,4.,GOLD)
		u.diamond(p,2.,GROUND)
		u.line(p+Vector2(6*dir,0),p+Vector2(18*dir,0),HAIR,.9)
	# Occlusion follows dust only. The lunar indicator measures the day.
	H.nautical(u,center-Vector2(0,17),15.,2,0.,Color.WHITE.lerp(Color("9ba7b6"),fall),.94)
	if level>0:u.disk(center+Vector2(14.-10.*fall,-18),10.8+2.*fall,Color("061023ef"))
	u.sunk(Rect2(x-32,40,64,33),"%02d"%g.reading(),23,ink,u.DIAL,1,false)
	var phase=clampf((s.day-1.+s.part)/g.c.calendar.days,0.,1.)
	var a=PI*(.98-phase*.96)
	u.ring(center,54.,Color("f7c97c"),1.8,a,.981*PI)
	var p=center+Vector2.from_angle(a)*54.
	u.disk(p,4.4,GROUND)
	u.disk(p,2.8,AMBER)

static func calendar(u):
	var w=u.size.x
	var g=u.game
	var s=g.s
	var d=g.date()
	var origin=w*.5+84.
	var delta=w*.5-400.
	var hot=u.hit(Rect2(origin,0,delta,64),"forecast","预报未来 %d 个月    点击查阅天幕观测"%g.c.veil.reach[s.forecast])
	var next=g.forecast()[0]
	var status=g.c.veil.grade[g.grade()]
	var amber=[GOLD,PALE,Color("a7cbe6")][g.grade()]
	u.sunk(Rect2(origin+16,5,120,27),"天幕   "+status,18,AMBER if hot else amber,u.SERIF,0)
	u.sunk(Rect2(origin+16,32,134,24),"预报 %d 个月"%g.c.veil.reach[s.forecast],15,PALE,u.SANS,0)
	var x=origin+delta*.5-12
	u.sunk(Rect2(x,6,137,23),"下月尘值",14,GOLD,u.SERIF)
	u.sunk(Rect2(x,28,137,29),"%d – %d"%[next.low,next.high],18,BONE,u.DIAL)
	var start=w-307.
	var r=Rect2(start,0,215,62)
	hot=u.hit(r,"calendar","查看供暖日历与五冬记录")
	var mode="河道封冻" if d.ice else "供暖季" if d.winter else d.season
	u.sunk(Rect2(start+3,4,210,23),"复兴历 %d 年    ·    %s"%[d.year,mode],14,GOLD,u.SERIF)
	u.sunk(Rect2(start+4,24,208,33),"%02d 月   %02d 日"%[d.month,s.day],22,AMBER if hot else BONE,u.SERIF)
	for a in [start,start+215]:
		u.line(Vector2(a,13),Vector2(a,50),HAIR,.8)
		u.diamond(Vector2(a,31),2.,HAIR)
	var p=Vector2(w-47,32)
	hot=u.hit(Rect2(p-Vector2.ONE*25,Vector2.ONE*50),"menu","菜单与偏好设置    Esc")
	u.ring(p,18.,AMBER if hot else HAIR,1.1)
	u.ring(p,21.,HAIR,.82,PI*.02,PI*.48)
	u.ring(p,21.,HAIR,.82,PI*1.02,PI*1.48)
	for j in [-1,0,1]:u.line(p+Vector2(-7.,j*4.7),p+Vector2(7.,j*4.7),AMBER if hot else BONE,1.5)

static func commands(u):
	var w=u.size.x
	var y=u.size.y
	var mid=roundf(w*.5)-14
	var base=Vector2(mid,y-65)
	var xsize=clampf(roundf((w-1010.)/5.),88.,107.)
	var left=mid-2.*xsize
	var right=mid+2.*xsize
	for side in [-1.,1.]:
		var p=Vector2(left if side<0 else right,y-65)
		H.flourish(u,p+Vector2(36.*side,0),side,HAIR)
	u.line(Vector2(left,y-65),Vector2(right,y-65),HAIR,.98)
	var s=u.game.s
	for i in 5:
		var p=Vector2(left+i*xsize,y-65.)
		var r=Rect2(p-Vector2(xsize*.47,35.),Vector2(xsize*.94,98))
		var hint=HINTS[i]
		if i==2 and s.academy.main:
			var tech=s.academy.main
			hint+="    ·    "+u.game.c.tech[tech].name
		var id=KEYS[i]
		if i==0 and u.controller.view!="W" and s.regions[u.controller.view].city:
			id="survey/"+u.controller.view
			hint="选择用地与投资    B"
		var hot=u.hit(r,id,hint)
		var on=hot or u.panel.visible and u.panel.page==id
		var pressed=hot and u.pressed==id
		if on:u.fade(r,AIR,Color("d7af602b"))
		p.y+=1.5 if pressed else -2. if on else 0.
		var radius=29. if on and not pressed else 27.5
		u.disk(p,radius+4.5,Color("101a1eee"))
		u.ring(p,radius+4,Color("ddbd8187"),.84)
		H.office(u,p,radius,i+4,on)
		var progress=u.workload(i)
		if progress>0.:u.ring(p,radius+4,NOTE,2.42,-PI*.5,-PI*.5+progress*TAU)
		elif progress==0.:u.diamond(p-Vector2(0,radius+4),4.,NOTE)
		if i==4:postmark(u,p+Vector2(23,-21))
		if i<4:u.diamond(p+Vector2(xsize*.5,0),2.58,HAIR)
		u.sunk(Rect2(p.x-xsize*.5,y-33,xsize,29)," ".join(TITLES[i].split("")),16,AMBER if on else BONE,u.SERIF)

static func postmark(u,p):
	var count=u.game.issues().size()
	if not count:return
	u.disk(p,12.8,GROUND)
	u.disk(p,11.3,Color("923527") if u.heading_warn else Color("29474b"))
	u.ring(p,11.3,ALERT if u.heading_warn else GOLD,.92)
	u.sunk(Rect2(p-Vector2(10,11),Vector2(20,22)),str(count),14,BONE,u.DIAL,1,false)

static func navigation(u):
	var h=u.size.y
	var m=u.controller
	var world=m.view=="W"
	var p=Vector2(65,h-61)
	var r=Rect2(13,h-113,105,103)
	var bright=u.hit(r,"map","返回"+u.game.region_name(m.previous)+"    Tab" if world else "返回大陆图    Tab")
	u.disk(p+Vector2(0,2),50,Color("040a0edc"))
	H.nautical(u,p,46.,0,m.angle if not world else 0.)
	u.ring(p,46.,AMBER if bright else HAIR,1.)
	u.ring(p,50.,Color(GOLD,.73 if bright else .4),1.,PI*.56,PI*2.44)
	var name="南岸复兴" if world else u.game.region_name(m.view)
	var id="map" if world else "region/"+m.view
	var over=u.hit(Rect2(120,h-100,168,85 if world else 52),id,"返回"+u.game.region_name(m.previous)+"    Tab" if world else "查阅地方概况")
	u.sunk(Rect2(129,h-87,169,39)," ".join(name.split("")),28,AMBER if over else BONE,u.title_face(name),0,false)
	if not world:u.hit(Rect2(120,h-48,168,36),"map","返回大陆图    Tab")
	u.sunk(Rect2(130,h-48,157,27),("返回"+u.game.region_name(m.previous) if world else "大陆图")+"   ·   Tab",15,GOLD,u.SERIF,0)
	for i in 2:
		var q=Vector2(313+i*53,h-57)
		var hot=u.hit(Rect2(q-Vector2.ONE*23,Vector2.ONE*46),["view","help"][i],["镜头与时光","调度员手册    F1"][i])
		u.disk(q,18.5,Color("0310185c"))
		u.ring(q,18.5,AMBER if hot else HAIR,1.)
		if not i:u.symbol("compass",q,11,AMBER if hot else PALE)
		else:u.sunk(Rect2(q-Vector2(12,15),Vector2(24,30)),"?",18,AMBER if hot else PALE,u.SERIF)

static func speeds(u):
	var w=u.size.x
	var y=u.size.y
	var g=u.game
	var end=not g.s.result.is_empty()
	var x=w-449
	var p=Vector2(x+26,y-53)
	var hot=u.hit(Rect2(p-Vector2.ONE*27,Vector2.ONE*54),"pause","继续时间或暂停    空格",end)
	u.disk(p,24.,Color("0b1b22f1") if not hot else Color("504738de"))
	u.ring(p,24.,AMBER if hot else GOLD,1.13)
	u.ring(p,27.5,HAIR,.87,PI*.07,PI*1.93)
	u.symbol("play" if g.paused else "pause",p,13,AMBER if hot else BONE)
	var status="本局结束" if end else ("暂停" if g.paused else "运行中")
	u.sunk(Rect2(x+63,y-87,202,28),status+"    ·    "+season(g),15,GOLD,u.SERIF)
	for i in 5:
		var v=g.c.calendar.speeds[i]
		var r=Rect2(x+58.+i*43.,y-59.,42.,39.)
		var over=u.hit(r,"speed/"+str(i),"以 %s 倍速运行"%str(v),end)
		var active=is_equal_approx(v,g.speed)
		u.sunk(r,str(v)+"×",15,AMBER if active or over else PALE,u.SANS)
		if active:
			var q=r.get_center()
			u.line(q+Vector2(-12.,17),q+Vector2(12.,17),AMBER,1.3)
			u.diamond(q+Vector2(0,17),2.74,AMBER)
	var key="show_end" if end else "next"
	var go=Rect2(w-164,y-80,143,54)
	var on=H.button(u,go,key,"查看复盘" if end else "结算本月",true,18)
	if on:u.hits.back().tip="查看本局记录" if end else "推进至月末并暂停"

static func season(g):
	if g.s.result:return "历经 %d 冬"%g.s.winters
	if not g.s.winters and not g.date().winter:return "首冬前"
	return "供暖季 "+H.roman(g.s.winters+1) if g.date().winter else "历经 %d 冬"%g.s.winters
