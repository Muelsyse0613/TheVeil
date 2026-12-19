extends RefCounted
## Survey desk, restrained: one top row, one full-width build dock, and a card
## attached to the plot being planned. Panes are smoked glass drawn behind this
## layer by ui/glass.gdshader; layout() gives both the same rectangles.
## Kesong carries headings, buttons, tabs and glanced purses; NorthPost the
## date and thin figures; Noto Sans the small labels.
const Plates=preload("res://ui/survey_plates.gd")
const Manual=preload("res://ui/survey_guide.gd")
const Weather=preload("res://ui/observatory.gd")
const Parcels=preload("res://sim/parcels.gd")
const People=preload("res://sim/people.gd")
const INK=Color("0c1215")
const IVORY=Color("eee6d4")
const GREY=Color("969e9c")
const DIM=Color("6c7472")
const EMBER=Color("e2924a")
const WARN=Color("e8b660")
const GREEN=Color("96beaa")
const RUST=Color("ff9a76")
const HAIR=Color(1.,1.,1.,.09)
const RULE=Color(1.,1.,1.,.12)
const PENS=[preload("res://art/dies/parcel_house.png"),preload("res://art/dies/parcel_market.png"),
	preload("res://art/dies/parcel_store.png"),preload("res://art/dies/parcel_workshop.png")]
const DOCK=147.
const CARD_W=262.
static var _glow:GradientTexture2D
static var _title:FontVariation

static func draw(u):
	# Recompute here too: an action can change the layout after _process ran.
	var lay=layout(u)
	u.layout=lay
	u.glass_sync()
	top(u)
	dock(u,lay)
	if lay.has("card"):card(u,lay.card)
	if lay.has("sheet"):statement(u,lay.sheet)
	if lay.has("shelf"):mandate(u,lay.shelf)
	if u.k=="F" and u.g.s.get("elm",{}) and u.weather:Weather.draw(u)
	if u.guide:Manual.draw(u)

# ---------------------------------------------------------------- layout

static func layout(u)->Dictionary:
	var w=u.size.x
	var h=u.size.y
	var out={"dock":Rect2(0,h-DOCK,w,DOCK)}
	var panes=[[out.dock,.76]]
	var info=content(u)
	if info:
		# Beside the plot: buildings rise above it, so above would hide them.
		var cw=CARD_W*maxf(1.,u.text_scale)
		var box=Rect2(0,0,cw,info.height)
		var a=info.anchor
		box.position=Vector2(a.end.x+34.,a.get_center().y-info.height*.6)
		if box.end.x>w-14.:box.position.x=a.position.x-34.-cw
		box.position.x=clampf(box.position.x,14.,w-14.-cw)
		box.position.y=clampf(box.position.y,118.,h-DOCK-18.-info.height)
		info.box=box
		out.card=info
		panes.append([box,.8])
	if u.detail and u.plan and u.bid.has("details"):
		var rows=mini(6,u.bid.details.size()-u.page*6)
		var sheet=Rect2(roundf(w*.5-280.),0,560.,128.+rows*30.)
		sheet.position.y=h-DOCK-16.-sheet.size.y
		out.sheet=sheet
		panes.append([sheet,.82])
	if u.shelf:
		var shelf=Rect2(roundf(w*.5-176.),114.,352.,230. if u.r.civic.mode=="guide" else 196.)
		out.shelf=shelf
		panes.append([shelf,.82])
	if u.message and not u.detail:
		var mw=clampf(u.message.length()*14.*u.text_scale+56.,300.,minf(820.,w-80.))
		out.toast=Rect2(roundf(w*.5-mw*.5),h-DOCK-48.,mw,32.)
		panes.append([out.toast,.7])
	out.panes=panes
	return out

static func screen_box(u,ids:Array)->Rect2:
	var box=Rect2()
	var first=true
	for id in ids:
		if not id in u.plots:continue
		var p=u.m.camera.unproject_position(u.m.district.plot_point(id))
		if first:
			box=Rect2(p,Vector2.ZERO)
			first=false
		else:box=box.expand(p)
	return box.grow(18.)

# ---------------------------------------------------------------- type

static func title_face(u)->Font:
	if not _title:
		_title=FontVariation.new()
		_title.base_font=u.PRESS
		_title.spacing_glyph=6
	return _title

static func width(u,font:Font,fs:float,text:String)->float:
	return font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,roundi(fs*u.text_scale)).x

## Set text on a baseline. align 0 starts at x, 1 centres on x, 2 ends at x.
static func type(u,x:float,base:float,text:String,fs:float,col:Color,font:Font,align:=0,scaled:=true)->float:
	var pt=roundi(fs*(u.text_scale if scaled else 1.))
	var asc=font.get_ascent(pt)
	var desc=font.get_descent(pt)
	var tw=font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,pt).x+4.
	var left=x-(tw*.5 if align==1 else tw if align==2 else 0.)
	u.sunk(Rect2(left,base-asc,tw,asc+desc),text,fs,col,font,align,scaled)
	return tw-4.

static func glow(u,r:Rect2):
	if not _glow:
		var g=Gradient.new()
		g.set_color(0,Color(INK,.82))
		g.set_color(1,Color(INK,0.))
		_glow=GradientTexture2D.new()
		_glow.gradient=g
		_glow.fill=GradientTexture2D.FILL_RADIAL
		_glow.fill_from=Vector2(.5,.5)
		_glow.fill_to=Vector2(1.,.5)
		_glow.width=256
		_glow.height=256
	u.draw_texture_rect(_glow,r,false)

# ---------------------------------------------------------------- controls

static func tab(u,x:float,base:float,id:String,text:String,on:bool,fs:=15.,align:=1,off:=false)->float:
	var tw=width(u,u.PRESS,fs,text)
	var left=x-(tw*.5 if align==1 else 0.)
	var hot=false if off else u.hit(Rect2(left-10,base-fs-8,tw+20,fs+18),id)
	type(u,left,base,text,fs,DIM if off else IVORY if on or hot else GREY,u.PRESS)
	if on:u.draw_rect(Rect2(left,base+7,tw,2),EMBER)
	return tw

static func button(u,r:Rect2,id:String,text:String,kind:="secondary",fs:=16.,off:=false):
	var hot=u.hit(r,id,"",off)
	if u.pressed==id and not off:r.position.y+=1.
	var base=r.get_center().y+fs*.36*u.text_scale
	match kind:
		"primary":
			var fill=Color(EMBER,.35 if off else 1.)
			if hot:fill=fill.lightened(.08)
			u.draw_rect(r,fill)
			u.draw_line(r.position,Vector2(r.end.x,r.position.y),Color(1.,.92,.78,.35),1.)
			u.draw_rect(Rect2(r.position.x,r.end.y-2.5,r.size.x,2.5),Color("96542499"))
			type(u,r.get_center().x,base,text,fs,Color(INK,.55 if off else 1.),u.PRESS,1)
		"secondary":
			u.draw_rect(r,Color(1.,1.,1.,.42 if hot else .25),false,1.)
			if hot:u.draw_rect(r,Color(1.,1.,1.,.05))
			type(u,r.get_center().x,base,text,fs,DIM if off else IVORY,u.PRESS,1)
		_:
			type(u,r.get_center().x,base,text,fs,DIM if off else IVORY if hot else GREY,u.PRESS,1)

# ---------------------------------------------------------------- top

static func top(u):
	var w=u.size.x
	var x=roundf(w*.5)
	var c=u.g.c
	var r=u.r
	u.fade(Rect2(0,0,w,122),Color(INK,.93),Color(INK,0.))
	glow(u,Rect2(-150,-80,600,240))
	glow(u,Rect2(w-450,-80,600,240))
	u.hit(Rect2(0,0,w,96),"bar")
	# Return and purses.
	var back=Rect2(10,8,140,56)
	var hot=u.hit(back,"close")
	var tip=Vector2(26,33)
	u.path([tip+Vector2(8,-8),tip,tip+Vector2(8,8)],IVORY,1.8)
	type(u,42,41,"大陆图" if u.return_map else "回到城中",20,IVORY if not hot else Color.WHITE,u.PRESS)
	type(u,44,58,"ESC",9,DIM,u.SANS)
	u.draw_line(Vector2(160,22),Vector2(160,64),RULE,1.)
	var trend=u.m.hud.totals.get("treasury",{}).get("diff",0)
	for i in 2:
		var px=183.+i*186.
		type(u,px,24,["国库","地方营建金"][i],11,GREY,u.SANS)
		var vw=type(u,px,60,str([u.g.s.treasury,r.civic.purse][i]),32,IVORY,u.PRESS)
		var bw=type(u,px+vw+5,60,"镑",16,GREY,u.PRESS)
		if i==0 and trend:
			var gw=type(u,px+vw+bw+14,60,"%+d"%trend,14,GREEN if trend>0 else RUST,u.FIGURES)
			type(u,px+vw+bw+18+gw,60,"/ 月",10,GREY,u.SANS)
	# The town, its regime tag, wards, and a chip only when something is wrong.
	var town=u.g.region_name(u.k)
	var tw=type(u,x,44,town,31,IVORY,title_face(u),1)
	var tag=Rect2(x+tw*.5+14,25,58,21)
	var tag_hot=u.hit(tag,"schedule")
	u.draw_rect(tag,Color(1.,1.,1.,.42 if tag_hot or u.shelf else .22),false,1.)
	type(u,tag.position.x+7,tag.end.y-5,c.towns.modes[r.civic.mode],12,IVORY if tag_hot or u.shelf else GREY,u.PRESS)
	var t=tag.position+Vector2(46,9)
	u.draw_colored_polygon(PackedVector2Array([t,t+Vector2(6,0),t+Vector2(3,4)]),GREY)
	for i in 3:
		var region=u.AREAS[i]
		var title_area=["台地","街市","河岸"][i]
		for p in u.plots.values():
			if p.zone==region:
				title_area=p.ward
				break
		tab(u,x+(i-1)*93,74,"ward/"+region,title_area,u.over in u.plots and u.plots[u.over].zone==region,15)
	var alerts=[]
	var staff=People.staff(c,r)
	if staff.shortage>0:alerts.append("缺工 %d 人"%staff.shortage)
	if u.k=="F" and u.g.s.get("elm",{}):
		var heat=u.g.preview().regions.F.heating
		if heat.miss:alerts.insert(0,"失暖 %d 人"%heat.miss)
	if alerts:
		var text=alerts[0]
		var cw=width(u,u.SANS,12,text)+40.
		var chip=Rect2(x-cw*.5,90,cw,22)
		var chip_id="weather" if text.begins_with("失暖") else "schedule"
		var chip_hot=u.hit(chip,chip_id)
		u.draw_rect(chip,Color(INK,.86 if chip_hot else .72))
		u.diamond(Vector2(chip.position.x+14,chip.get_center().y),3.4,WARN)
		type(u,chip.position.x+24,chip.end.y-6,text,12,WARN,u.SANS)
	# Time: practice mark, date, the dial, settlement as a plain secondary.
	var date=u.g.date()
	var dw=type(u,w-262,42,date.short+"  %02d 日"%u.g.s.day,19,IVORY,u.date_face,2)
	if u.m.practice:type(u,w-276-dw,42,"练习",10,DIM,u.SANS,2)
	var a=Vector2(w-200,36)
	var hover=u.hit(Rect2(w-232,4,65,64),"pause")
	Plates.month(u,a,hover,false)
	if u.g.paused:u.poly([a+Vector2(-4,-8),a+Vector2(-4,8),a+Vector2(8,0)],IVORY)
	else:
		for i in [-1,1]:u.draw_rect(Rect2(a+Vector2(i*4-1.5,-7),Vector2(3,14)),IVORY)
	button(u,Rect2(w-148,18,130,38),"next","结算本月","secondary",16)

# ---------------------------------------------------------------- dock

static func dock(u,lay):
	var box=lay.dock
	var w=u.size.x
	var y0=box.position.y
	u.draw_line(box.position,Vector2(box.end.x,y0),HAIR,1.)
	u.hit(box,"bar")
	# Category tabs from the left, tools after a rule, views at the right.
	var base=y0+25.
	var x=33.
	x+=tab(u,x,base,"bar","地块",true,15,0)+34.
	x+=tab(u,x,base,"works","公共工程",false,15,0)+34.
	if u.k=="F" and u.g.s.get("elm",{}):
		x+=tab(u,x,base,"weather","河务局",u.weather,15,0)+34.
	u.draw_line(Vector2(x-17,base-14),Vector2(x-17,base+3),RULE,1.)
	var existing=u.plan.size()>0
	for id in u.plan:
		if id not in u.r.plan:existing=false
	if u.plan:tab(u,x,base,"withdraw" if existing else "hold","撤回用途" if existing else "留地",false,14,0)
	else:tab(u,x,base,"hold","留地",false,14,0,true)
	var vx=w-33.
	for item in [["atlas","大陆图   Tab"],["borders","地界   G"],["guide","手册   F1"]]:
		var vw=width(u,u.SANS,12,item[1])
		var on=u.hit(Rect2(vx-vw-8,base-18,vw+16,26),item[0])
		var lit=on or (item[0]=="borders" and u.borders) or (item[0]=="guide" and u.guide)
		type(u,vx,base,item[1],12,IVORY if lit else GREY,u.SANS,2)
		vx-=vw+30.
	u.draw_line(Vector2(33,y0+37),Vector2(w-33,y0+37),RULE,1.)
	# Items of the chosen category, square cards from the left edge.
	var size=81.
	var row_top=y0+49.
	for i in 4:
		var kind=u.TOOLS[i]
		var cell=Rect2(33.+i*(size+10.),row_top,size,size)
		var hot=u.hit(cell,"tool/"+kind)
		var selected=kind==u.pen and not u.check_id
		u.draw_rect(cell,Color(1.,1.,1.,.085 if selected else .05 if hot else .03))
		var lift=-1. if selected else 1. if u.pressed=="tool/"+kind else 0.
		u.draw_texture_rect(PENS[i],Rect2(cell.position+Vector2(7,1+lift),Vector2(size-14,size-20)),false,Color(1,1,1,1. if selected or hot else .62))
		type(u,cell.get_center().x,cell.end.y-6,u.NAMES[kind],13,IVORY if selected or hot else GREY,u.PRESS,1)
		type(u,cell.position.x+6,cell.position.y+12,str(i+1),9,DIM,u.SANS)
		if selected:u.draw_rect(Rect2(cell.position.x,cell.end.y,size,2),EMBER)
	if lay.has("toast"):
		var t=lay.toast
		u.hit(t,"bar")
		type(u,t.get_center().x,t.get_center().y+5,u.message,13,RUST if u.urgent else IVORY,u.SANS,1)

# ---------------------------------------------------------------- card

## What the card says. Returns {} when nothing is under consideration.
static func content(u)->Dictionary:
	var info={"rows":[],"buttons":[],"side":"","status":""}
	if u.painting or u.detail:return {}
	if u.plan and u.bid.has("total"):
		var q=u.bid
		var wards=[]
		for part in u.plan:
			var ward=u.plots[part].ward
			if ward not in wards:wards.append(ward)
		info.title="%s  ×  %d"%[u.NAMES[u.pen],u.plan.size()]
		info.side=wards[0] if wards.size()==1 else "跨区"
		info.rows.append([q.effect,IVORY,"%d 个月"%q.months])
		var extra=[]
		if q.saved:extra.append("连片省 %d 镑"%q.saved)
		if q.surcharge:extra.append("紧缺加 %d 镑"%q.surcharge)
		if extra:info.rows.append(["    ".join(extra),GREY,""])
		var note=[q.error,RUST] if q.error else risk(u)
		if note[0]:info.warn=note
		var cost=q.get("cost",0)
		info.buttons=[["street","投资开工   %d 镑"%cost if cost else "投资开工","primary",q.error!=""],
			["zone","交给地方建造","text",u.r.civic.mode=="auto"],["details","明细","text",false],["cancel","取消","text",false]]
		info.foot="右键撤回    Esc 取消"
		info.anchor=screen_box(u,u.plan)
		info.height=112.+(20. if extra else 0.)+(22. if info.has("warn") else 0.)+66.
		return info
	var id=u.check_id if u.check_id else u.over
	if id and id in u.plots:
		describe(u,id,info)
		if u.check_id:
			if u.check_id in u.r.held:
				info.buttons.append(["unhold","释放留地","secondary",false])
				if u.check_id==u.g.c.towns.quay.get(u.k,""):
					info.buttons.append(["wing","分仓  %d 镑"%u.bid.get("cost",0),"primary",u.bid.get("error","")!=""])
			else:info.buttons.append(["city","查看市政厅","secondary",false])
			info.buttons.append(["cancel","继续选地","text",false])
		info.anchor=screen_box(u,[id])
		info.height=60.+info.rows.size()*24.+(22. if info.has("warn") else 0.)+(86. if info.buttons else 0.)
		return info
	if u.ground and u.borders and not u.plan:
		info.title=u.REGULATIONS[u.ground][0]
		info.status="不可建"
		info.rows.append([u.REGULATIONS[u.ground][1],GREY,""])
		info.anchor=Rect2(u.pointer,Vector2.ZERO).grow(10.)
		info.height=86.
		return info
	return {}

static func describe(u,id:String,info:Dictionary):
	var tag=Parcels.status(u.r,id)
	var local=u.m.hud.report.regions.get(u.k,{})
	var shares=Parcels.contract(u.r,id)
	info.title=u.label_of(id)
	if shares:
		info.side=u.NAMES[shares.id]
		info.status="停工" if shares.stall else ["开槽","砌筑","上梁"][u.m.district.quarters.phase(u.m.district.lots[id].ratio)]
		info.rows.append(["余 %d 个月"%shares.left,IVORY,"地方出资" if shares.private else "国库出资"])
		if shares.stall:info.warn=[shares.stall,RUST]
	elif tag=="built":
		var use=u.r.lots[id]
		info.side=u.g.c.works[use].name
		info.status="已交付"
		var working=local.get("staff",{}).get("lots",{}).get(id,{})
		if not working:working=People.staff(u.g.c,u.r).lots[id]
		match use:
			"house":info.rows.append(["入住 %d / %d 人"%[working.occupied,working.homes],IVORY,""])
			"market":info.rows.append(["到岗 %d / %d 人"%[working.filled,working.need],IVORY,"月税 %d 镑"%working.tax])
			"workshop":info.rows.append(["到岗 %d / %d 人"%[working.filled,working.need],IVORY,"月税 %d 镑"%working.tax])
			"store":info.rows.append(["到岗 %d / %d 人"%[working.filled,working.need],IVORY,"民仓 +%d 批"%working.capacity])
			"wing":info.rows.append(["国家粮库 +%d 批仓容"%u.g.c.towns.wing,IVORY,""])
	elif tag=="reserved":
		info.status="公共留地"
		if id==u.g.c.towns.quay.get(u.k,""):
			info.rows.append(["临河粮库分仓",IVORY,"国储 +%d 批"%u.g.c.towns.wing])
			if u.bid.get("error",""):info.warn=[u.bid.error,RUST]
	else:
		info.status="已规划" if tag=="plan" else "临路" if Parcels.connected(u.plots[id],u.r) else "待接路"
		var kind=u.r.plan.get(id,u.pen)
		var q=Parcels.price(u.g.c,u.r,[id],kind)
		info.side=u.NAMES[kind]
		info.rows.append([q.effect,IVORY,"%d 镑"%q.cost])
		if q.missing:info.warn=[Parcels.link_label(u.g.c,u.k,id),WARN]
		elif tag=="plan":
			var skipped=u.m.hud.report.enterprises.get(u.k,{}).get("skipped",{})
			if id in skipped:info.warn=[skipped[id],WARN]
	if u.k=="F" and u.g.s.get("elm",{}) and u.r.lots.get(id,"")=="house":
		var loss=u.g.preview().regions.F.heating.sites.get(id,0)
		if loss:info.warn=["失暖 %d 人"%loss,RUST]

static func risk(u)->Array:
	var q=u.bid
	var staff=People.staff(u.g.c,u.r)
	if u.g.c.towns.quay.get(u.k,"") in u.plan:return ["占用粮库分仓的唯一专址",WARN]
	if u.pen=="house" and u.k=="F" and u.g.s.get("elm",{}):
		var far=0
		var head=1000
		for id in u.plan:
			far=maxi(far,Weather.Elm.distance(u.g.c,id))
			head=mini(head,Weather.Elm.pressure(u.g.s,u.g.c,id))
		return ["低于 %s 时难保供暖"%Weather.deg(u.g.c.elm.base_heat-head),WARN]
	if u.pen=="house":
		var offer=People.offer(u.g.s,u.g.c,u.k)
		if offer.willing:return ["%s %d 人愿迁"%[u.g.region_name(offer.source),offer.willing],GREEN]
		return ["暂无愿迁家庭，空房不会自增人口",WARN]
	if q.total.need>staff.jobless:return ["本地仅 %d 人待业"%staff.jobless,WARN]
	if u.pen=="market" and u.plan.size()+u.r.lots.values().count("market")>People.shop_limit(u.g.c,u.r):return ["客源有限，部分商栈收不到税",WARN]
	if u.pen=="workshop":return ["满产每月耗煤 %d 批"%q.total.coal,GREY]
	return ["",GREY]

static func card(u,info:Dictionary):
	var box=info.box
	var x=box.position.x
	var y=box.position.y
	var x1=box.end.x
	# The card does not catch the pointer; only its buttons do, so a lot
	# under it can still be painted. A short leader ties it to the plot.
	var a=info.anchor
	var from
	var to
	if box.end.y<=a.position.y:
		from=Vector2(clampf(a.get_center().x,x+14,x1-14),a.position.y+14.)
		to=Vector2(from.x,box.end.y)
	else:
		from=Vector2(a.end.x-18. if x>a.get_center().x else a.position.x+18.,a.get_center().y)
		to=Vector2(x if x>a.get_center().x else x1,clampf(from.y,y+14,box.end.y-14))
	u.draw_line(from,to,Color(1,1,1,.42),1.2)
	u.disk(from,3.,Color(1,1,1,.8))
	u.draw_line(box.position,Vector2(x1,y),HAIR,1.)
	type(u,x+18,y+32,info.title,20,IVORY,u.PRESS)
	var side=info.side if not info.status else info.status
	if side:type(u,x1-18,y+30,side,11,EMBER if info.status in ["停工"] else GREY,u.SANS,2)
	if info.status and info.side:type(u,x1-18,y+46,info.side,11,GREY,u.SANS,2)
	var row=y+64.
	for item in info.rows:
		type(u,x+18,row,item[0],14,item[1],u.SANS)
		if item[2]:type(u,x1-18,row,item[2],15,IVORY,u.date_face,2)
		row+=24.
	if info.has("warn") and info.warn[0]:
		u.diamond(Vector2(x+22,row-5),3.4,info.warn[1])
		type(u,x+32,row,info.warn[0],13,info.warn[1],u.SANS)
		row+=22.
	if info.buttons:
		row+=6.
		var texts=[]
		for b in info.buttons:
			if b[2]=="text":texts.append(b)
			else:
				button(u,Rect2(x+18,row,box.size.x-36,36),b[0],b[1],b[2],16,b[3])
				row+=42.
		if texts:
			var cw=(box.size.x-36.)/texts.size()
			for i in texts.size():
				var b=texts[i]
				button(u,Rect2(x+18+cw*i,row,cw,26),b[0],b[1],"text",13,b[3])
	if info.has("foot"):type(u,x+18,box.end.y+18,info.foot,10,GREY,u.SANS)

# ---------------------------------------------------------------- sheets

static func statement(u,box:Rect2):
	var q=u.bid
	var sheets=ceili(q.details.size()/6.)
	var lines=q.details.slice(u.page*6,u.page*6+6)
	var x=box.position.x+24.
	var x1=box.end.x-24.
	var y=box.position.y
	u.hit(box,"bar")
	u.draw_line(box.position,Vector2(box.end.x,y),HAIR,1.)
	type(u,x,y+34,"估价单   ·   "+q.title,17,IVORY,u.PRESS)
	type(u,x1,y+34,"%d 镑"%q.cost,18,IVORY,u.PRESS,2)
	y+=48.
	u.draw_line(Vector2(x,y),Vector2(x1,y),RULE,1.)
	for entry in lines:
		var e=entry.effect
		var value="住房 %d 人"%e.homes if e.homes else "岗位 %d   仓容 %d 批"%[e.need,e.capacity] if e.capacity else "岗位 %d   月税至多 %d 镑"%[e.need,e.tax]
		y+=30.
		type(u,x,y-8,u.label_of(entry.lot),14,IVORY,u.PRESS)
		type(u,x+120,y-8,value,13,GREY,u.SANS)
		type(u,x1,y-8,"%d 镑"%entry.cost,15,IVORY,u.FIGURES,2)
	y+=10.
	u.draw_line(Vector2(x,y),Vector2(x1,y),RULE,1.)
	var sums=["分块 %d 镑"%q.raw]
	if q.saved:sums.append("合用支路 −%d 镑"%q.saved)
	if q.surcharge:sums.append("紧缺 +%d 镑"%q.surcharge)
	sums.append("工期 %d 月"%q.months)
	type(u,x,y+24,"      ".join(sums),13,GREY,u.SANS)
	var by=box.end.y-36.
	if u.page:button(u,Rect2(x,by,90,28),"sheet/-1","上一页","text",13)
	if u.page+1<sheets:button(u,Rect2(x1-90,by,90,28),"sheet/1","下一页","text",13)
	button(u,Rect2(box.get_center().x-70,by,140,28),"details","合上","secondary",14)

## The town shelf behind the regime tag: governance, what the town has, focus.
static func mandate(u,box:Rect2):
	var r=u.r
	var x=box.position.x+22.
	var x1=box.end.x-22.
	var y=box.position.y
	u.hit(box,"bar")
	u.draw_line(box.position,Vector2(box.end.x,y),HAIR,1.)
	type(u,x,y+24,"治理",11,GREY,u.SANS)
	var tx=x
	for code in ["auto","guide","take"]:
		tx+=tab(u,tx,y+54,"govern/"+code,u.g.c.towns.modes[code],r.civic.mode==code,16,0)+30.
	u.draw_line(Vector2(x,y+72),Vector2(x1,y+72),RULE,1.)
	var staff=People.staff(u.g.c,r)
	var rows=[["常住 %d 人"%r.pop,"空房 %d"%maxi(0,staff.homes-r.pop)],["在岗 %d 人"%staff.employed,"待业 %d"%staff.jobless],["营建金 %d 镑"%r.civic.purse,""]]
	if staff.shortage:rows[1][1]="缺工 %d"%staff.shortage
	var ry=y+98.
	for row in rows:
		type(u,x,ry,row[0],14,IVORY,u.SANS)
		if row[1]:type(u,x1,ry,row[1],13,WARN if row[1].begins_with("缺工") else GREY,u.SANS,2)
		ry+=24.
	if r.civic.mode=="guide":
		type(u,x,ry+8,"地方专注",11,GREY,u.SANS)
		var fx=x+70.
		for tag in ["farm","industry","transfer"]:
			fx+=tab(u,fx,ry+10,"focus/"+tag,u.g.c.towns.kinds[tag].name,tag==r.civic.kind,14,0)+24.
		ry+=34.
	button(u,Rect2(x,box.end.y-34,x1-x,26),"city","查阅市政厅","text",13)
