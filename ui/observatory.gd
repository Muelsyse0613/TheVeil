extends RefCounted
## A field instrument for the optional river experiment. Model, not paint,
## decides ice, pressure limits, costs and all forecast intervals.
const Elm=preload("res://sim/elm_weather.gd")
const BONE=Color("fff1d0")
const LIGHT=Color("eac386")
const AGED=Color("b0905d")
const HAIR=Color("ab936673")
const OXIDE=Color("98c6c2")
const PALE=Color("cbd0c4")
const RUST=Color("f8a688")
const NIGHT=Color("08171b")

static func deg(t:int)->String:
	return "%.1f°"%(t*.1)

static func span(a:int,b:int)->String:
	return deg(a) if a==b else "%s ～ %s"%[deg(a),deg(b)]

static func place(u,rect,id,word,lit:=false):
	var hot=u.hit(rect,id)
	u.plate(rect,Color("2f4743") if hot else Color("142729"),LIGHT if hot or lit else AGED,5.)
	u.draw_rect(rect.grow(-4),Color("bba9783b"),false,.8)
	u.sunk(rect.grow_individual(-8,-1,-8,-1),word,17,LIGHT if hot or lit else BONE,u.SERIF)

static func strip(u):
	var state=u.g.s.elm
	var heat=u.g.preview().regions.F.heating
	var rect=Rect2(u.size.x*.5-192.,93,384,37)
	var flag="失暖 %d 人"%heat.miss if heat.miss else "供暖正常"
	var hot=u.hit(rect,"weather")
	u.plate(rect,Color("092126ed") if not hot else Color("283834f9"),LIGHT if hot else AGED,8.)
	u.ring(rect.position+Vector2(22,18),9,OXIDE,1.,PI*.8,PI*2.2)
	u.line(rect.position+Vector2(22,18),rect.position+Vector2(27,11),BONE,1.6)
	u.sunk(rect.grow_individual(-36,0,-12,0),"河务局    ·    %s    %s    ·    %s    H"%[deg(state.air),"冰封" if state.ice else "通航",flag],15,RUST if heat.miss else BONE,u.SERIF)

static func glass(u,p,t,word,fluid):
	# Enamel graduated spirit columns, calibrated to tenths of a degree.
	u.sunk(Rect2(p.x-50,p.y-32,100,28),word,16,BONE,u.SERIF)
	var b=p+Vector2(0,132)
	var h=clampf(64.+.18*t,6.,124.)
	u.plate(Rect2(p.x-42,p.y,84,151),Color("0b1a19d9"),Color("b2966476"),6.)
	for j in range(13):
		var y=p.y+14+j*9.
		var major=(j%3)==0
		u.line(Vector2(p.x-18 if major else p.x-12,y),Vector2(p.x-7,y),AGED if major else HAIR,.9)
		u.line(Vector2(p.x+7,y),Vector2(p.x+18 if major else p.x+12,y),AGED if major else HAIR,.9)
		if major:u.sunk(Rect2(p.x-39,y-8,20,15),str(30-j*5),10,PALE,u.DIAL)
	u.line(p+Vector2(0,10),b,Color("938569"),9.)
	u.line(p+Vector2(0,10),b,NIGHT,6.6)
	u.line(b-Vector2(0,h),b,fluid,4.6)
	u.disk(b,9.,LIGHT)
	u.disk(b,7.,fluid)
	u.line(p+Vector2(-2,12),b-Vector2(2,7),Color("f2efce88"),1.)
	u.disk(b-Vector2(2,2),2,Color("fff9e9ba"))
	u.sunk(Rect2(p.x-52,p.y+155,104,29),deg(t),20,fluid,u.DIAL)

static func draw(u):
	var s=u.g.s
	var c=u.g.c
	var state=s.elm
	var heat=u.g.preview().regions.F.heating
	var met=state.total
	var fm=Elm.outlook(s,c)
	var outer=Rect2((u.size-Vector2(1084,626))*.5,Vector2(1084,626))
	outer.position=outer.position.round()
	var x=outer.position.x
	var y=outer.position.y
	u.hit(Rect2(Vector2.ZERO,u.size),"weather")
	u.draw_rect(Rect2(Vector2.ZERO,u.size),Color("020c14a1"))
	u.hit(outer,"bar")
	u.softshadow(outer,.87,24.)
	u.cut(outer,u.IRON,Color(.61,.73,.71))
	u.draw_rect(outer.grow(-4.),Color("071518da"))
	u.tile(u.TEAL,outer.grow(-7),Color(1.,.91,.75,.23))
	u.draw_rect(outer.grow(-12.),HAIR,false,1.)
	for i in [-1,1]:
		for j in [-1,1]:
			var corner=outer.get_center()+Vector2(i*(outer.size.x*.5-16),j*(outer.size.y*.5-16))
			u.screw(corner)
	u.sunk(Rect2(x+36,y+19,280,30),"河 务 局     /     白 榆 湾",16,LIGHT,u.SERIF,0)
	u.sunk(Rect2(x+36,y+47,280,24),u.g.date().short+"    ·    天幕 %d"%s.seed,15,PALE,u.SANS,0)
	u.sunk(Rect2(x+327,y+15,430,56),"水 文 与 供 热",29,BONE,u.HEADING)
	for i in [-1,1]:
		var a=Vector2(x+542+i*138,y+44)
		u.diamond(a,3.,LIGHT)
		u.line(a+Vector2(6*i,0),a+Vector2(70*i,0),HAIR)
	place(u,Rect2(x+768,y+29,122,39),"next","结算本月")
	place(u,Rect2(x+903,y+29,144,39),"weather","返回营建    H")
	u.divider(x+32,y+82,1020,AGED)
	var instruments=Rect2(x+34,y+103,340,273)
	u.plate(instruments,Color("0d1c1dcb"),HAIR,10.)
	for i in 3:glass(u,Vector2(x+94+i*110,y+146),[state.air,state.soil,state.water][i],["气温","地温","河冰" if state.ice else "河水"][i],[LIGHT,Color("f3ac89"),OXIDE][i])
	u.sunk(Rect2(x+50,y+336,308,31),"摄氏    ·    可见日照  %d%%"%state.sun,15,PALE,u.SERIF)
	var crop={"wait":"待播","lost":"错过播种，夏秋绝收","sown":"已播种"}[state.crop]
	var channel="冰封" if state.ice else "通航"
	var col=x+402
	u.sunk(Rect2(col,y+98,210,37),"航 道    ·    "+channel,20,OXIDE if state.ice else BONE,u.SERIF,0)
	u.sunk(Rect2(col+230,y+98,416,37),"农 时    ·    "+crop,19,RUST if state.crop=="lost" else BONE,u.SERIF,2)
	u.sunk(Rect2(col,y+139,646,27),"河冰回暖至 0.8° 解冻。4 至 5 月地温需达 3° 才能播种。",15,PALE,u.SANS,0)
	u.line(Vector2(col,y+175),Vector2(col+646,y+175),HAIR)
	var tabs=[0,101,305,505,648]
	for i in 4:u.sunk(Rect2(col+tabs[i],y+178,tabs[i+1]-tabs[i],26),["月份","冰水温度","地温范围","河面"][i],14,LIGHT,u.SANS)
	for n in fm.size():
		var step=fm[n]
		var a=step.low
		var b=step.high
		var words=[str(Elm.Clock.date(step.month,c).month)+" 月",span(a.water,b.water),span(a.soil,b.soil),"可通航" if step.open else "冰封" if step.closed else "可能封冻"]
		for i in 4:u.sunk(Rect2(col+tabs[i],y+206+n*27,tabs[i+1]-tabs[i],27),words[i],15,OXIDE if step.closed else BONE,u.SANS)
	if fm.size()<5:
		u.sunk(Rect2(col+8,y+212+fm.size()*27,634,32),c.veil.forecast[s.forecast]+"    ·    可预见 %d 个月"%fm.size(),16,LIGHT,u.SERIF,0)
		u.sunk(Rect2(col+8,y+245+fm.size()*27,634,26),"尘幕散去后，积冷仍会延迟融冰。提高观测精度可提早调度。",15,PALE,u.SANS,0)
	u.divider(x+32,y+390,1020,AGED)
	var tx=x+43
	u.sunk(Rect2(tx,y+400,460,35),"本月供热    %d / %d 人"%[heat.served,heat.population],20,RUST if heat.miss else BONE,u.SERIF,0)
	var plant="已改造" if "heating" in u.r.built else "原有锅炉"
	u.sunk(Rect2(x+531,y+400,510,36),plant+"    ·    "+("工业停汽" if heat.curtail else "工业蒸汽正常" if not heat.stopped else "工厂停工"),18,RUST if heat.stopped else LIGHT,u.SERIF,2)
	u.sunk(Rect2(tx,y+442,995,33),"供暖煤 %d / %d 批      失暖 %d 人    ·    支管压降 %d    锅炉不足 %d    煤量不足 %d"%[heat.available,heat.requested,heat.miss,heat.pipe,heat.boiler,heat.fuel],16,PALE,u.SANS,0)
	var back=Elm.Clock.date(met.restored,c).short+"恢复" if met.restored else "尚未恢复" if met.first else "供热无中断"
	u.sunk(Rect2(tx,y+478,995,32),"已结算    ·    失暖 %d 人月    ·    停工 %d 个月    ·    %s    ·    改造支出 %d 镑"%[met.missing,met.stopped,back,met.spent],16,LIGHT,u.SANS,0)
	u.line(Vector2(tx,y+518),Vector2(x+1041,y+518),HAIR)
	u.sunk(Rect2(tx,y+531,478,33),"比较西台两处相邻住宅的供热。",16,BONE,u.SERIF,0)
	u.sunk(Rect2(tx,y+564,478,32),"首月加派车队。煤炭再多，也补不了管线压降。",15,PALE,u.SANS,0)
	place(u,Rect2(x+535,y+545,130,47),"pipes/near","近郊")
	place(u,Rect2(x+676,y+545,130,47),"pipes/far","远郊")
	var q=u.g.quote("build","F","heating")
	if not q.error:place(u,Rect2(x+817,y+545,222,47),"heating","供热改造   %d 镑"%q.cost,true)
	else:u.sunk(Rect2(x+817,y+540,222,57),"供热已改造" if "heating" in u.r.built else "承包商施工中" if u.r.job else q.error,15,LIGHT,u.SERIF)
