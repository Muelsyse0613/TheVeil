extends RefCounted
## The map table. Information travels clockwise from stocks to place, calendar
## and time. The two edges have open centres for the approach to the station.
const BONE=Color("f3eddc")
const PALE=Color("d4d3c3")
const GOLD=Color("d8bc84")
const AMBER=Color("ffd58b")
const NOTE=Color("a5d3b9")
const ALERT=Color("ff9873")
const GLASS=Color("101b20db")
const INK=Color("101a21")
const WASH=Color("09131ade")
const HAIR=Color("d9c28b69")
const AIR=Color("111a2200")
const PARCHMENT=Color("e5cf99")

static func draw(u):
	var w=u.size.x
	var h=u.size.y
	u.fade(Rect2(0,0,w,118),Color("051018ec"),AIR)
	u.fade(Rect2(0,h-134,w,134),AIR,Color("061017ed"))
	resource_bar(u)
	title(u)
	timepiece(u)
	commands(u)
	navigation(u)
	speeds(u)

static func resource_bar(u):
	var s=u.game.s
	var w=137.
	var x=20.
	for i in 4:
		var left=x+w*i
		var k=u.StockKeys[i]
		var r=Rect2(left-7,4,w-4,61)
		var d=u.report.end[k]-(u.report.opening[k] if s.result else s[k])
		var risk=(not i and u.report.lack_grain) or (i==1 and u.report.lack_fuel)
		var hot=u.hit(r,"stock/"+k,u.stock_hint(i))
		if hot or risk:
			u.fade(r,Color("782e1acc") if risk else Color("f2ca8038"),AIR)
			u.line(r.position,r.position+Vector2(r.size.x,0),ALERT if risk else AMBER,2.2)
		var p=Vector2(left+17,34)
		u.emblem(u.BUNDLES[i],p,37. if hot else 34.,0.,Color("fff7eb"))
		u.sunk(Rect2(left+42,7,78,21),u.StockNames[i],14,GOLD if not hot else AMBER,u.SERIF,0)
		u.sunk(Rect2(left+41,25,37,34),str(s[k]),22,BONE,u.DIAL,0)
		u.sunk(Rect2(left+80,28,39,29),"%+d"%d if d!=0 else "±0",15,u.GOOD if d>0 else (ALERT if d<0 else PALE),u.SANS,0)
		if i!=3:
			var a=Vector2(left+120,16)
			u.line(a,a+Vector2(0,35),Color("d8c39957"),.82)
	u.fade(Rect2(0,63,549,1),HAIR,Color("e7d8b300"),true)

static func title(u):
	var m=u.controller
	var centre=round(u.size.x*.5)
	var world=m.view=="W"
	var name="北线全图" if world else u.game.c.regions[m.view].name
	var caption="大陆铁路测绘局" if world else u.game.c.regions[m.view].role
	var target=Rect2(centre-123,0,246,71)
	var hot=u.hit(target,"map" if world else "region/"+m.view,"返回区域    Tab" if world else "查阅"+name+"档案")
	var text=" ".join(name.split(""))
	var cut=u._size(u.LETTERPRESS,28,text).x*.5+16.
	for k in [-1,1]:
		var anchor=Vector2(centre+k*cut,25)
		u.diamond(anchor,3.2,GOLD)
		u.line(anchor+Vector2(k*6,0),anchor+Vector2(k*42,0),HAIR,.92)
		u.line(anchor+Vector2(k*9,3),anchor+Vector2(k*28,3),HAIR,.71)
	u.sunk(Rect2(centre-107,5,214,36),text,28,AMBER if hot else BONE,u.LETTERPRESS,1,false)
	u.sunk(Rect2(centre-104,40,208,22),caption,14,PALE,u.SERIF,1,false)

static func timepiece(u):
	var w=u.size.x
	var g=u.game
	var d=g.date()
	var s=g.s
	var origin=w-447
	var f=Rect2(origin,5,166,57)
	var hot=u.hit(f,"forecast","天文台预报与生产影响")
	var tint=[AMBER,BONE,Color("bad3ea")][g.grade()]
	var a=Vector2(f.position.x+20,32)
	u.symbol("sun",a,15,tint)
	if g.grade():
		u.disk(a+Vector2(5,0),6+g.grade()*2,INK)
	u.ring(a,21,Color("e4d1a573"),1.,PI*.67,PI*2.27)
	u.sunk(Rect2(origin+52,8,112,29),"%s   %02d"%[g.c.veil.grade[g.grade()],g.reading()],18,tint if not hot else AMBER,u.SERIF,0)
	u.sunk(Rect2(origin+52,35,119,21),"预报 %d 个月"%g.c.veil.reach[s.forecast],14,PALE,u.SANS,0)
	u.line(Vector2(w-288,13),Vector2(w-288,54),HAIR)
	hot=u.hit(Rect2(w-281,4,210,59),"calendar","供暖日历与季度")
	var season="供暖季" if d.winter else d.season
	u.sunk(Rect2(w-274,7,188,22),"复兴历 %d 年   ·   %s"%[d.year,season],14,GOLD,u.SERIF)
	u.sunk(Rect2(w-274,25,188,33),"%02d 月  %02d 日"%[d.month,s.day],21,AMBER if hot else BONE,u.SERIF)
	var menu=Vector2(w-38,32)
	var btn=Rect2(menu-Vector2.ONE*23,Vector2.ONE*46)
	hot=u.hit(btn,"menu","菜单与界面设置    Esc")
	u.ring(menu,18,Color("e6c48b9c"),.94)
	for j in [-1,0,1]:
		u.line(menu+Vector2(-7.,j*4.7),menu+Vector2(7.,j*4.7),AMBER if hot else BONE,1.5)
	u.fade(Rect2(w-448,63,448,1),Color("e7d8b300"),HAIR,true)

static func commands(u):
	var y=u.size.y
	var mid=round(u.size.x*.5)
	var left=mid-231
	var btns=["build","corps","policy","ledger","telegram"]
	var names=["工程","工兵团","政令","月报","电报"]
	var p=Vector2(mid,y-88)
	for d in [-1,1]:
		u.line(p+Vector2(8*d,0),p+Vector2(201*d,0),HAIR,1.)
		u.diamond(p+Vector2(205*d,0),2.3,GOLD)
	u.diamond(p,3.7,GOLD)
	for i in 5:
		var x=left+46+i*92
		var r=Rect2(x-42,y-85,84,81)
		var hot=u.hit(r,btns[i],["民用建设与改造","部署曙光工兵团","调整居民配给","试算月末收支","读北岸来电"][i])
		var on=hot or u.panel.visible and u.panel.page==btns[i]
		if on:
			u.fade(r,Color("ffe8b000"),Color("e9bd6359"))
			u.line(Vector2(x-26,y-4),Vector2(x+26,y-4),AMBER,2.1)
		var icon=Vector2(x,y-56-(2 if on else 0))
		u.emblem(u.SEALS[i+1],icon,37. if on else 34.,0.,Color("fffffff5") if on else Color("ddd5c9"))
		u.sunk(Rect2(x-41,y-35,82,26),names[i],16,AMBER if on else BONE,u.SERIF)
		if i in [0,1]:
			var job=u.game.s.civil if i==0 else u.game.s.corps
			if job:u.diamond(icon+Vector2(22,-9),3.5,NOTE)
		if i==4 and u.pending_mail():u.disk(icon+Vector2(21,-10),3.1,ALERT)

static func navigation(u):
	var h=u.size.y
	var m=u.controller
	var world=m.view=="W"
	var centre=Vector2(65,h-62)
	var rect=Rect2(14,h-114,188,109)
	var bright=u.hit(rect,"map","在大陆与区域地图之间切换    Tab")
	u.disk(centre,49,Color("0814169b"))
	u.ring(centre,49,HAIR,1.)
	u.ring(centre,43,Color("c5b88d64"),.72)
	u.emblem(u.ROSE,centre,90. if bright else 86.,m.angle)
	u.sunk(Rect2(123,h-78,87,39),"返回" if world else "大陆图",19,AMBER if bright else BONE,u.SERIF,0)
	u.sunk(Rect2(124,h-44,72,20),"T A B",12,PALE,u.DIAL,0,false)
	var tip=Vector2(218,h-48)
	for i in 2:
		var id=["view","help"][i]
		var p=tip+Vector2(i*51,0)
		var over=u.hit(Rect2(p-Vector2(21,23),Vector2(42,46)),id,["镜头与时光","调度员手册"][i])
		u.ring(p,16,GOLD if over else HAIR,1.)
		if not i:u.symbol("compass",p,11,AMBER if over else PALE)
		else:u.sunk(Rect2(p-Vector2(12,15),Vector2(24,30)),"?",17,AMBER if over else PALE,u.SERIF)

static func speeds(u):
	var w=u.size.x
	var y=u.size.y
	var g=u.game
	var end=not g.s.result.is_empty()
	var now=g.date()
	var start=w-459
	var accent=Vector2(start+30,y-46)
	var selected=u.hit(Rect2(accent-Vector2.ONE*26,Vector2.ONE*52),"pause","开表或暂停    空格",end)
	u.disk(accent,23.,Color("c6a16929") if not selected else Color("e4c89956"))
	u.ring(accent,23.,AMBER if selected else GOLD,1.25)
	u.symbol("play" if g.paused else "pause",accent,13,BONE)
	var key="show_end" if end else "next"
	var button=Rect2(w-164,y-68,141,47)
	var lit=u.hit(button,key,"查看本局记录" if end else "结算本月并暂停")
	var fill=Color("f3d297") if lit else Color("d3bc91")
	if u.pressed==key:fill=Color("b99861")
	var l=button.position
	var r=button.end
	u.poly([l+Vector2(9.,0),Vector2(r.x-9.,l.y),Vector2(r.x,button.get_center().y),r-Vector2(9.,0),Vector2(l.x+9,r.y),Vector2(l.x,button.get_center().y)],fill)
	u.line(l+Vector2(10,2),Vector2(r.x-10,l.y+2),Color("fff2d7be"),.82)
	u.line(Vector2(l.x+10,r.y-2),Vector2(r.x-10,r.y-2),Color("694b239d"),.92)
	u.label(button.grow(-9),"查看结局" if end else "推进至月末",17,u.SEPIA,u.SERIF,1)
	var status="已结束" if end else ("已暂停" if g.paused else "运行中")
	u.sunk(Rect2(start+63,y-81,215,26),status+"    ·    第 %02d / %02d 月"%[g.s.month,g.c.calendar.months],14,GOLD,u.SERIF)
	for i in 5:
		var v=g.c.calendar.speeds[i]
		var r1=Rect2(start+57.+i*45,y-53.,44.,36.)
		var over=u.hit(r1,"speed/"+str(i),"以 %s 倍速运行"%str(v),end)
		var active=is_equal_approx(v,g.speed)
		u.sunk(r1,str(v)+"×",15,AMBER if active or over else PALE,u.SANS)
		if active:
			var q=r1.get_center()
			u.line(q+Vector2(-12.,14),q+Vector2(12.,14),AMBER,1.21)
