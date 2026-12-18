extends RefCounted
## Brass index marks stay at the edges of the view. All working lines are
## projected each time the camera moves; there are no labels above roofs.
const Weather=preload("res://ui/observatory.gd")
const H=preload("res://ui/hall.gd")
const Parcels=preload("res://sim/parcels.gd")
const People=preload("res://sim/people.gd")
const INK=Color("08141a")
const AIR=Color("06131900")
const IVORY=Color("f7f1df")
const PAPER=Color("f7e5ba")
const LIGHT=Color("ffe0a2")
const ASH=Color("b9c7c5")
const COPPER=Color("d5b17a")
const GREEN=Color("9edac0")
const RUST=Color("ffb699")
const RULE=Color("c199606f")
const PENS=[preload("res://art/dies/parcel_house.png"),preload("res://art/dies/parcel_market.png"),
	preload("res://art/dies/parcel_store.png"),preload("res://art/dies/parcel_workshop.png")]
const WARDS=["台地","街市","河岸"]

static func draw(u):
	top(u)
	desk(u)
	if u.detail and u.plan:statement(u)
	if u.shelf:mandate(u)
	if u.k=="F" and u.g.s.get("elm",{}):
		Weather.strip(u)
		if u.weather:Weather.draw(u)

static func link(u,r,id,text,hot=false,fs=16,tone=IVORY):
	var on=u.hit(r,id)
	if on or hot:
		u.fade(r,Color("edc68903"),Color("d1a25a2f" if hot else "d8c89822"))
		u.line(Vector2(r.position.x+6,r.end.y),r.end-Vector2(6,0),LIGHT if hot else RULE,1.32)
		if hot:u.diamond(Vector2(r.get_center().x,r.end.y),2.8,LIGHT)
	u.sunk(r.grow_individual(-5,0,-5,0),text,fs,LIGHT if on or hot else tone,u.SERIF if fs>15 else u.SANS)

static func seam(u,x,y,h):
	u.line(Vector2(x,y),Vector2(x,y+h),RULE,.85)
	u.diamond(Vector2(x,y+h*.5),2.3,COPPER)

static func key(u,r,id,word,primary:=false,off:=false):
	var hot=u.hit(r,id)
	var down=u.pressed==id
	if down:r.position.y+=1.
	var tint=Color(1.07,1.08,1.08) if hot else Color.WHITE
	if primary and not off:
		u.cut(r,u.RAG,tint,down)
		u.draw_rect(r.grow(-4),Color("745534ac"),false,1.)
		for corner in [Vector2(r.position.x+11,r.get_center().y),Vector2(r.end.x-11,r.get_center().y)]:
			u.diamond(corner,2.15,u.BURNT)
		u.label(r.grow_individual(-13,0,-13,0),word,19,u.RUBY if hot else u.SEPIA,u.SERIF,1)
	else:
		u.plate(r,Color("102329da") if not hot else Color("254043"),RULE if off else COPPER,5)
		u.draw_rect(r.grow(-4.4),Color("dac09532"),false,.76)
		u.sunk(r.grow_individual(-9,0,-9,0),word,17,ASH if off else (LIGHT if hot else IVORY),u.SERIF)

static func top(u):
	var w=u.size.x
	var x=roundf(w*.5)
	var c=u.g.c
	var r=u.r
	var brass=u.m.hud.skin=="cabin"
	u.fade(Rect2(0,0,w,154),Color("08131df7"),AIR)
	u.draw_rect(Rect2(0,0,w,64),Color("0b151deb") if not brass else Color("201b16eb"))
	u.tile(u.IRON,Rect2(0,0,w,64),Color(1.,.91,.72,.175 if brass else .1))
	u.hit(Rect2(0,0,w,66),"bar")
	for side in [-1,1]:
		var a=Vector2(x+side*200,64)
		var b=Vector2(x+side*x,64)
		u.line(a,b,Color("1b120dc1"),2.65)
		u.line(a,b,COPPER,.88)
		var band=[a,a+Vector2(-side*17,7),a+Vector2(-side*30,7),a+Vector2(-side*43,13),a+Vector2(-side*58,13)]
		u.path(band,COPPER,1.)
		for pt in [a,band[2]]:u.diamond(pt,2.6,LIGHT)
	# Esc wing and two purses.
	var back=Rect2(11,7,124,46)
	var hot=u.hit(back,"close")
	var tip=Vector2(25,30)
	u.path([tip+Vector2(8,-7),tip,tip+Vector2(8,7)],LIGHT if hot else PAPER,1.8)
	u.sunk(Rect2(42,4,88,31),"大陆图" if u.return_map else "回到城中",17,LIGHT if hot else IVORY,u.SERIF)
	u.sunk(Rect2(41,33,88,21),"Esc",13,ASH,u.DIAL)
	seam(u,147,14,37)
	for i in 2:
		var purse=Rect2(154+i*145,5,138,54)
		u.sunk(Rect2(purse.position.x,5,138,20),["国库","地方营建金"][i],14,COPPER,u.SANS)
		u.sunk(Rect2(purse.position.x,23,138,35),"%d 镑"%[u.g.s.treasury,r.civic.purse][i],21,IVORY,u.SERIF)
		if not i:seam(u,295,14,36)
	# Central hanging index plate.
	var offset=Rect2(x-202,0,404,80)
	u.hit(offset,"bar")
	u.poly([Vector2(x-203,55),Vector2(x+203,55),Vector2(x+180,76),Vector2(x+146,80),
		Vector2(x+135,87),Vector2(x-135,87),Vector2(x-146,80),Vector2(x-180,76)],Color("09171dec"))
	var title=u.g.region_name(u.k)+"   ·   营建"
	u.sunk(Rect2(x-169,3,338,42),title,25,IVORY,u.HEADING)
	for side in [-1,1]:
		var p=Vector2(x+side*126,25)
		u.diamond(p,3.5,COPPER)
		u.line(p+Vector2(side*9,0),p+Vector2(side*65,0),RULE)
	for i in 3:
		var region=u.AREAS[i]
		var title_area=WARDS[i]
		for p in u.plots.values():
			if p.zone==region:
				title_area=p.ward
				break
		link(u,Rect2(x-145+98*i,44,94,35),"ward/"+region,title_area,u.over in u.plots and u.plots[u.over].zone==region,16,PAPER)
	u.line(Vector2(x-135,87),Vector2(x+135,87),COPPER,.9)
	u.diamond(Vector2(x,87),3.,LIGHT)
	var date=u.g.date()
	u.sunk(Rect2(w-428,3,184,30),date.short+"  %02d 日"%u.g.s.day,17,IVORY,u.SERIF)
	u.sunk(Rect2(w-426,31,180,24),("练习    ·    " if u.m.practice else "")+("已暂停" if u.g.paused else "运行中"),14,GREEN if not u.g.paused else ASH,u.SANS)
	seam(u,w-239,13,38)
	var a=Vector2(w-197,32)
	var hover=u.hit(Rect2(w-229,0,65,64),"pause")
	u.disk(a,22.,INK)
	u.ring(a,21.,LIGHT if hover else COPPER,1.18)
	u.ring(a,18.5,RULE,.95)
	if u.g.paused:u.poly([a+Vector2(-4,-8),a+Vector2(-4,8),a+Vector2(8,0)],IVORY)
	else:
		for i in [-1,1]:u.draw_rect(Rect2(a+Vector2(i*4-1.5,-7),Vector2(3,14)),IVORY)
	key(u,Rect2(w-151,12,134,40),"next","结算本月")
	# A short left rail keeps authorization visible without opening a panel.
	var mode=Rect2(8,76,293,40)
	u.fade(mode,Color("07151cf2"),Color("07151cd3"),true)
	u.hit(mode,"bar")
	for i in 3:
		var code=["auto","guide","take"][i]
		link(u,Rect2(11+i*72,78,71,35),"govern/"+code,c.towns.modes[code],r.civic.mode==code)
	link(u,Rect2(228,78,70,35),"schedule","城务",u.shelf,15,COPPER)
	var tools=Rect2(w-239,76,231,40)
	u.fade(tools,Color("07151cd3"),Color("07151cf2"),true)
	u.hit(tools,"bar")
	link(u,Rect2(w-238,77,115,36),"borders","隐藏地界" if u.borders else "显示地界",false,15)
	link(u,Rect2(w-123,77,113,36),"works","公共工程",false,15)

static func desk(u):
	var w=u.size.x
	var h=u.size.y
	var mid=roundf(w*.5)
	var left=maxf(0,mid-740.)
	var width=w-left*2.
	var y=h-136.
	var brass=u.m.hud.skin=="cabin"
	u.fade(Rect2(0,h-211,w,211),AIR,Color("050d11fc"))
	u.fade(Rect2(0,y-48,w,110),AIR,Color("071318d9"))
	u.draw_rect(Rect2(0,y,w,137),Color("0b171ed4") if not brass else Color("221c16d6"))
	u.tile(u.IRON,Rect2(0,y,w,137),Color(.9,.86,.78,.13 if brass else .076))
	u.line(Vector2(0,y),Vector2(w,y),Color("151412fa"),3.)
	u.line(Vector2(0,y),Vector2(w,y),Color("b7976095"),1.)
	u.hit(Rect2(0,y,w,h-y),"bar")
	# Cast the four seals from the same models as the streets.
	var pitch=clampf(width*.071,90.,106.)
	for i in 4:
		var kind=u.TOOLS[i]
		var at=Vector2(left+pitch*(i+.5)+16,y+51)
		var r=Rect2(at-Vector2(pitch*.48,48),Vector2(pitch*.96,123))
		var hot=u.hit(r,"tool/"+kind)
		var selected=kind==u.pen and not u.check_id
		if selected or hot:
			u.fade(r,AIR,Color("d39e461d"))
			u.line(Vector2(at.x-34,y+.2),Vector2(at.x+34,y+.2),LIGHT,1.4)
			u.diamond(Vector2(at.x,y),4.1,PAPER)
		var radius=38. if hot or selected else 35.
		var p=at+Vector2(0,1 if u.pressed=="tool/"+kind else -1 if selected else 0)
		u.disk(p+Vector2(0,3),radius+2,Color("02070bcc"))
		u.disk(p,radius,Color("183739") if selected else Color("0a1419"))
		u.ring(p,radius,COPPER if selected else Color("998567"),1.25)
		u.ring(p,radius-3.,Color("c79957ac") if selected else Color("bfac7f55"),.83)
		u.ring(p,radius,LIGHT if selected else Color("dfca9fbc"),1.1,PI*.98,PI*1.56)
		if selected:
			u.ring(p,radius+3.4,Color("e7c583bc"),.91)
			u.ring(p,radius+2.,Color("c6843bb0"),1.52,PI*.89,PI*1.64)
		u.emblem(PENS[i],p,radius*1.62,0.,Color(1.38,1.33,1.2) if selected or hot else Color(1.13,1.11,1.05))
		var bead=at+Vector2(-29.,27.)
		u.disk(bead,10.,INK)
		u.ring(bead,9.6,COPPER,.9)
		u.sunk(Rect2(bead-Vector2(10,11),Vector2(20,22)),str(i+1),13,PAPER,u.DIAL,1,false)
		u.sunk(Rect2(at.x-pitch*.5,y+92,pitch,34),u.NAMES[kind],17,LIGHT if selected or hot else IVORY,u.SERIF)
	var a=left+pitch*4.+42.
	var b=left+width-401.
	seam(u,a-8,y+17,101)
	seam(u,b-12,y+17,101)
	describe(u,Rect2(a+15,y+10,b-a-49,117))
	actions(u,Rect2(b+4,y+9,379,118))
	if u.message and not u.detail:
		var mw=clampf(u.message.length()*17.*u.text_scale+68.,375.,minf(966.,w-80))
		var bar=Rect2(mid-mw*.5,y-54,mw,38)
		u.draw_rect(bar,Color("0c191ee8"))
		for p in [bar.position.x+12,bar.end.x-12]:u.diamond(Vector2(p,bar.get_center().y),2.75,COPPER)
		u.sunk(bar.grow_individual(-22,0,-22,0),u.message,16,RUST if u.urgent else PAPER,u.SANS)
	elif not u.detail and not u.shelf:
		u.sunk(Rect2(mid-430,y-42,860,36),"拖动划地      Shift + 拖动平移      Q / E 旋转      右键撤回      G 地界",14,ASH,u.SANS)

static func describe(u,box):
	var x=box.position.x
	var y=box.position.y
	var w=box.size.x
	var id=u.check_id if u.check_id else u.over
	var title=""
	var top=""
	var text=""
	var note=""
	var tone=ASH
	if u.plan and u.bid.has("total"):
		var q=u.bid
		var wards=[]
		for part in u.plan:
			var ward=u.plots[part].ward
			if ward not in wards:wards.append(ward)
		var near=wards[0] if wards.size()==1 else "跨区"
		title="%s   %s × %d"%[near,u.NAMES[u.pen],u.plan.size()]
		top="%d 个月"%q.months
		text=q.effect
		if q.saved:text+="    ·    连片省 %d 镑"%q.saved
		if q.surcharge:text+="    ·    紧缺加 %d 镑"%q.surcharge
		if q.error:
			note=q.error
			tone=RUST
		else:
			note=risk(u)
			tone=GREEN if u.pen=="house" else ASH
	elif id:
		var tag=Parcels.status(u.r,id)
		var local=u.m.hud.report.regions.get(u.k,{})
		var data=u.plots[id]
		var shares=Parcels.contract(u.r,id)
		title=u.label_of(id)
		if shares:
			title+="    "+u.NAMES[shares.id]
			top="停工" if shares.stall else "施工中"
			text="%s已付 %d 镑    ·    余 %d 个月"%["地方" if shares.private else "国库",shares.paid,shares.left]
			note=shares.stall if shares.stall else "本批共 %d 块，竣工后统一交付。"%shares.extra.lots.size()
			tone=RUST if shares.stall else ASH
		elif tag=="built":
			var use=u.r.lots[id]
			var deed=u.r.deeds.get(id,{})
			title+="    "+u.g.c.works[use].name
			top="已交付"
			var working=local.get("staff",{}).get("lots",{}).get(id,{})
			if not working:working=People.staff(u.g.c,u.r).lots[id]
			match use:
				"house":text="入住 %d / %d 人"%[working.occupied,working.homes]
				"market":text="到岗 %d / %d 人   ·   月税 %d 镑"%[working.filled,working.need,working.tax]
				"workshop":text="到岗 %d / %d 人   ·   耗煤 %d 批   ·   月税 %d 镑"%[working.filled,working.need,working.worked,working.tax]
				"store":text="到岗 %d / %d 人   ·   民仓各增 %d 批"%[working.filled,working.need,working.capacity]
				"wing":text="国家粮库增加 %d 批仓容"%u.g.c.towns.wing
			if deed:
				note="%s  ·  %s出资  ·  本批 %d 块共 %d 镑"%[u.g.date(deed.month).short,"地方" if deed.private else "国库",deed.count,deed.cost]
		elif tag=="reserved":
			top="公共留地"
			if id==u.g.c.towns.quay.get(u.k,""):
				text="临河粮库分仓    ·    国储增加 %d 批"%u.g.c.towns.wing
				note=u.bid.get("error","") if u.bid.get("error","") else "不会占用民营仓容。"
			else:
				text="地方不会在此开工"
				note="释放后可重新安排用途。"
		else:
			top="已规划" if tag=="plan" else "临路" if Parcels.connected(data,u.r) else "待接路"
			var kind=u.r.plan.get(id,u.pen)
			var q=Parcels.price(u.g.c,u.r,[id],kind)
			text="%s    ·    %d 镑    ·    %s"%[u.NAMES[kind],q.cost,q.effect]
			if q.missing:note=Parcels.link_label(u.g.c,u.k,id)
			elif id==u.g.c.towns.quay.get(u.k,""):note="此处可留给国家粮库分仓。"
			else:note="可与同批相邻地合用支路，每段省 %d 镑。"%u.g.c.towns.shared_road
			if tag=="plan":
				var bank=u.m.hud.report.enterprises.get(u.k,{})
				note=bank.get("skipped",{}).get(id,"接管中，等待你投资或恢复地方建设。" if u.r.civic.mode=="take" else "地方按划定顺序承接。")
	else:
		var staff=People.staff(u.g.c,u.r)
		title=u.g.region_name(u.k)+"   ·   "+("选择用地" if u.borders else "实景")
		top="%d 处已建"%u.r.lots.size()
		text="居民 %d    ·    住房 %d    ·    缺工 %d"%[u.r.pop,staff.homes,staff.shortage]
		note="自治中，可保留地块或切换到指导。" if u.r.civic.mode=="auto" else "选临路地块，或连同临路地一起向外延伸。"
	if not u.plan and id and u.k=="F" and u.g.s.get("elm",{}):
		var dist=Weather.Elm.distance(u.g.c,id)
		var limit=Weather.deg(u.g.c.elm.base_heat-Weather.Elm.pressure(u.g.s,u.g.c,id))
		if u.r.lots.get(id,"")=="house":
			var loss=u.g.preview().regions.F.heating.sites.get(id,0)
			note="距锅炉 %d 米    ·    本月压降失暖 %d 人"%[dist,loss]
			tone=RUST if loss else GREEN
		elif u.pen=="house" and Parcels.status(u.r,id)=="free" and Parcels.connected(u.plots[id],u.r):
			note="距锅炉 %d 米，气温低于 %s 时住宅有失暖风险。"%[dist,limit]
	u.sunk(Rect2(x,y+1,w-119,39),title,23,IVORY,u.HEADING,0)
	u.sunk(Rect2(x+w-123,y+2,123,38),top,18,COPPER,u.SERIF,2)
	u.line(Vector2(x,y+43),Vector2(x+w,y+43),RULE,.8)
	u.sunk(Rect2(x,y+47,w,34),text,17,PAPER,u.SANS,0)
	u.sunk(Rect2(x,y+82,w,32),note,16,tone,u.SANS,0)

static func risk(u):
	var q=u.bid
	var staff=People.staff(u.g.c,u.r)
	if u.g.c.towns.quay.get(u.k,"") in u.plan:return "此地是粮库分仓唯一专址。投资后将无法加建分仓。"
	if u.pen=="house" and u.k=="F" and u.g.s.get("elm",{}):
		var far=0
		var head=1000
		for id in u.plan:
			far=maxi(far,Weather.Elm.distance(u.g.c,id))
			head=mini(head,Weather.Elm.pressure(u.g.s,u.g.c,id))
		return "最远 %d 米，低于 %s 后管网难保全户供暖。"%[far,Weather.deg(u.g.c.elm.base_heat-head)]
	if u.pen=="house":
		var offer=People.offer(u.g.s,u.g.c,u.k)
		if offer.willing:
			return "%s有 %d 人愿迁，还需粮源、岗位和运力。"%[u.g.region_name(offer.source),offer.willing]
		return "暂无愿迁家庭，空房不会自行增加人口。"
	if q.total.need>staff.jobless:return "本地仅 %d 人待业，缺工会压低收益。"%staff.jobless
	if u.pen=="market" and u.plan.size()+u.r.lots.values().count("market")>People.shop_limit(u.g.c,u.r):return "当地客源有限，部分商栈暂时收不到商税。"
	if u.pen=="workshop":return "满产每月需煤 %d 批，煤和用工不足都会减产。"%q.total.coal
	if u.pen=="store":return "地方按到岗人数收货，保留已有库存。"
	return "营业收入还取决于民生供应。"

static func actions(u,box):
	var x=box.position.x
	var y=box.position.y
	var w=box.size.x
	var half=w*.5
	if u.plan:
		var existing=true
		for id in u.plan:
			if id not in u.r.plan:existing=false
		var cost=u.bid.get("cost",0)
		var price="投资 %d 镑"%cost if cost else "投资开工"
		key(u,Rect2(x,y+9,half-9,53),"zone","仅划用途",false,u.r.civic.mode=="auto")
		key(u,Rect2(x+half,y+9,half,53),"street",price,true,u.bid.error!="")
		var ops=["undo","withdraw" if existing else "hold","details","cancel"]
		var names=["撤销","撤回用途" if existing else "留地","明细","取消"]
		for i in 4:link(u,Rect2(x+w*i*.25,y+70,w*.25,40),ops[i],names[i],u.detail and i==2,15,ASH)
	elif u.check_id:
		if u.check_id in u.r.held:
			var wing=u.check_id==u.g.c.towns.quay.get(u.k,"")
			key(u,Rect2(x,y+11,half-8 if wing else w,51),"unhold","释放留地")
			if wing:key(u,Rect2(x+half,y+11,half,51),"wing","分仓 %d 镑"%u.bid.get("cost",0),true,u.bid.get("error","")!="")
		else:key(u,Rect2(x,y+11,w,51),"city","查看市政厅")
		link(u,Rect2(x,y+70,w,40),"cancel","继续选地",false,16,PAPER)
	else:
		var available=0
		for id in u.plots:
			if Parcels.status(u.r,id) in ["free","plan"] and Parcels.connected(u.plots[id],u.r):available+=1
		u.sunk(Rect2(x,y+2,w,35),"%d 块已通路   ·   %d 块已规划"%[available,u.r.plan.size()],17,IVORY,u.SERIF)
		u.line(Vector2(x+8,y+43),Vector2(x+w-8,y+43),RULE,.8)
		u.sunk(Rect2(x,y+47,w,29),"细实线可建    四角标记需先接路",15,ASH,u.SANS)
		link(u,Rect2(x,y+77,w*.5,35),"city","市政厅",false,16,PAPER)
		link(u,Rect2(x+half,y+77,half,35),"atlas","大陆图    Tab",false,16,PAPER)

static func statement(u):
	var q=u.bid
	if not q.has("details"):return
	var sheets=ceili(q.details.size()/6.)
	var lines=q.details.slice(u.page*6,u.page*6+6)
	var height=154.+lines.size()*38.
	var box=Rect2(roundf(u.size.x*.5-348),u.size.y-height-151,696,height)
	var x=box.position.x+23.
	var y=box.position.y+7.
	u.hit(box,"bar")
	u.softshadow(box)
	u.cut(box,u.RAG)
	u.label(Rect2(x,y,510,42),"营建估价单     ·     "+q.title,21,u.SEPIA,u.SERIF)
	u.label(Rect2(box.end.x-150,y,121,42),"共 %d 镑"%q.cost,20,u.RUBY,u.SERIF,2)
	y+=46.
	u.divider(x,y,650,u.ETCH)
	for entry in lines:
		var a=entry.effect
		var value="住房 %d 人"%a.homes if a.homes else "岗位 %d   ·   仓容各 %d 批"%[a.need,a.capacity] if a.capacity else "岗位 %d   ·   月税上限 %d 镑"%[a.need,a.tax]
		u.label(Rect2(x,y+3,165,34),u.label_of(entry.lot),16,u.SEPIA,u.SERIF)
		u.label(Rect2(x+165,y+3,361,34),value,16,u.SEPIA,u.SANS)
		u.label(Rect2(x+520,y+3,130,34),"%d 镑"%entry.cost,17,u.BURNT,u.SERIF,2)
		y+=38.
		u.line(Vector2(x,y),Vector2(x+650,y),Color("6f522245"),.8)
	u.label(Rect2(x,y+1,650,37),"分块 %d 镑     合用支路 −%d 镑     紧缺 +%d 镑     工期 %d 月"%[q.raw,q.saved,q.surcharge,q.months],16,u.BURNT,u.SANS)
	if u.page:u.action(Rect2(x,y+43,122,41),"sheet/-1","上一页")
	if u.page+1<sheets:u.action(Rect2(x+528,y+43,122,41),"sheet/1","下一页")
	u.action(Rect2(x+230,y+43,190,41),"details","合上估价单",true)

static func mandate(u):
	var x=12.
	var y=126.
	var box=Rect2(x,y,378,231)
	u.hit(box,"bar")
	u.plate(box,Color("09181df4"),COPPER,7)
	var r=u.r
	var staff=People.staff(u.g.c,r)
	u.sunk(Rect2(x+10,y+9,358,34),u.g.region_name(u.k)+"    ·    "+u.g.c.towns.modes[r.civic.mode],20,IVORY,u.SERIF)
	u.divider(x+18,y+49,342,COPPER)
	var rows=["常住 %d    ·    空房 %d 人"%[r.pop,maxi(0,staff.homes-r.pop)],"在岗 %d    ·    待业 %d    ·    缺工 %d"%[staff.employed,staff.jobless,staff.shortage],
		"营建金 %d 镑    ·    已支出 %d 镑"%[r.civic.purse,r.civic.spent]]
	for i in rows.size():u.sunk(Rect2(x+14,y+54+i*29,350,29),rows[i],16,ASH,u.SANS)
	if r.civic.mode=="guide":
		for i in 3:
			var tag=["farm","industry","transfer"][i]
			link(u,Rect2(x+11+i*119,y+143,117,37),"focus/"+tag,u.g.c.towns.kinds[tag].name,tag==r.civic.kind)
	else:u.sunk(Rect2(x+14,y+145,350,33),"地方暂停新单，已签照常。" if r.civic.mode=="take" else "地方自行安排营建。",15,COPPER,u.SANS)
	link(u,Rect2(x+19,y+185,340,35),"city","查阅市政厅",false,16,PAPER)
