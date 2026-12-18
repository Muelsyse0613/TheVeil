extends RefCounted
## The bureau compares current holdings and the projection, never adding
## civil and state stock into one number the player cannot actually spend.
const H=preload("res://ui/hall.gd")
const Board=preload("res://ui/directorate.gd")
const Dispatch=preload("res://sim/dispatch.gd")
const INK=Color("07141a")
const RULE=Color("acc9c13f")
const MINT=Color("8dd5c6")
const OCHRE=Color("f0c585")

static func warehouses(u,item):
	var r=u.report
	var s=u.s
	var m=u.c.markets
	var goods=m.goods[item]
	var key=m.goods[item].store
	var name=goods.name
	var h=H.area(u,1490.,125.,105.)
	var free=0
	var state=0
	var demand=0
	var output=0
	var lack=0
	var unworked=0
	var overflow=0
	var fullest=""
	var cost=0
	var offices=0
	var order=r.regions.keys()
	for k in order:
		var land=s.regions[k]
		var f=r.regions[k].goods[item]
		free+=land.stock[item]
		state+=land.reserve[item]
		output+=f.produced
		demand+=f.basic+f.factory
		lack+=f.missing
		unworked+=f.stopped
		if f.spoiled:
			overflow+=f.spoiled
			if not fullest or f.spoiled>r.regions[fullest].goods[item].spoiled:fullest=k
		cost+=f.cost
		offices+=int(key in land.built)
	H.heading(u,"国家%s库 %d 座    /    预计收储花费 %d 镑    /    国库 %d 镑"%[goods.short,offices,cost,s.treasury])
	H.slab(u,h)
	var band=Rect2(h.position+Vector2.ONE,h.size-Vector2(2,h.size.y-127.))
	var width=band.size.x
	var edge=band.position.x
	var y=band.position.y
	var stamp=Rect2(edge,y,width*.37,band.size.y)
	H.scene(u,stamp,2 if item=="coal" else 3,.45)
	u.fade(stamp,Color("07141a41"),INK,true)
	u.fade(Rect2(edge+width*.185,y,width*.185,stamp.size.y),H.CLEAR,INK,true)
	var dial=Vector2(edge+64.,y+64)
	H.office(u,dial,40.,1+int(item=="coal"))
	var headers=["民间现存","国家储备","本月生产","本月需求","供给缺口"]
	var cases=[free,state,output,demand,lack+unworked]
	var colors=[H.WHITE,OCHRE,MINT,H.WHITE,H.RUST if lack+unworked else H.WHITE]
	var sx=width*.254
	var step=(width-sx-18.)/5.
	u.sunk(Rect2(edge+121,y+21,sx-138.,47.),name+"调度",25,H.WHITE,u.SERIF,0)
	u.sunk(Rect2(edge+121,y+68,sx-138.,32.),"月末试算   /   单位  批",15,H.WHITE,u.SANS,0)
	for i in headers.size():
		var x=edge+sx+step*i
		var z=x+step*.5
		u.line(Vector2(x,y+31),Vector2(x,y+96),RULE,1.)
		H.centre(u,Vector2(z,y+36),step-12.,39,headers[i],16,H.MIST,u.SERIF)
		H.centre(u,Vector2(z,y+78),step-10.,53,str(cases[i]),31,colors[i],u.DIAL,false)
	y=band.end.y
	u.line(Vector2(edge,y),Vector2(band.end.x,y),H.HAIR,1.)
	var x0=edge+24
	var w=width-48
	var cols=[0.,.123,.216,.289,.385,.476,.557,.648,.737,.831,1.]
	var titles=["地区","估价","生产","基本用量","工场用量","净调入","民间余","国储余","仍缺","储备管理"]
	Board.line(u,Rect2(x0,y+7,w,44),cols,titles,true)
	y+=57.
	H.rule(u,x0,y,w)
	var height=minf(95.,(h.end.y-y-66.)/order.size())
	var show_notes=height>68.
	var critical=[]
	for k in order:
		var land=s.regions[k]
		var f=r.regions[k].goods[item]
		if f.missing or f.stopped:critical.append(k)
	for k in order:
		if k not in critical:critical.append(k)
	for k in critical:
		var f=r.regions[k].goods[item]
		var land=s.regions[k]
		var severity=f.missing+f.stopped
		var scope=Rect2(x0,y,w*cols[9],height)
		var hot=u.hit(scope,"supply/"+k)
		if hot or severity:Board.mark(u,scope,H.GILT if hot else H.RUST if f.missing else OCHRE)
		var name1=u.game.region_name(k)
		var numbers=[name1,m.prices[f.price],f.produced,f.basic,f.factory,"%+d"%(f.inbound-f.outbound),f.stock,f.reserve,severity]
		var tone=[H.WHITE,[MINT,H.MIST,H.RUST][f.price],MINT,H.WHITE,H.MIST,H.WHITE,H.WHITE,OCHRE,H.RUST if severity else H.DIM]
		var rb=Rect2(x0,y,w,height-(33. if show_notes else 0.))
		Board.line(u,rb,cols,numbers,false,tone)
		var slot=Rect2(scope.end.x,y,w*(1.-cols[9]),height)
		var manage="reserves/"+k+"/"+item
		var cap=Dispatch.capacity(s,u.c,k,item)
		var label="建"+goods.short+"库" if not cap else "%d / %d   ·   "%[land.reserve[item],cap]+m.release[land.policy[item].auto]
		if land.policy[item].get("idle",false):label="已封存  ·  启用"
		if land.job.get("id","")==key:label="建设中  ·  %d 月"%land.job.left
		H.link(u,slot.grow_individual(-8.,-2.,-8.,-2.),manage,label,false,16)
		if show_notes:
			var notes="民仓现存 %d / %d 批   ·   国储 %d 批     /     收储 %d 批   ·   开仓 %d 批"%[land.stock[item],f.capacity,land.reserve[item],f.bought,f.released+f.opened]
			if severity:notes+="     /     民生缺 %d 批   ·   工场缺 %d 批"%[f.missing,f.stopped]
			elif f.spoiled:notes+="     /     溢仓 %d 批"%f.spoiled
			elif land.stock[item]>f.capacity:notes+="     /     限收，旧货保留"
			u.sunk(Rect2(x0+10,y+height-42.,scope.size.x-20,33.),notes,14,H.RUST if severity else H.DIM,u.SANS,0)
		y+=height
		u.line(Vector2(x0,y),Vector2(x0+w,y),RULE,.87)
	if h.end.y-y>115.:
		var note="工场断煤会停产。提前在当地备煤，封河后仍可开仓。" if item=="coal" else "收储优先满足民用。市场有余粮、沿途有运力时，才会使用本月的采购预算。"
		u.sunk(Rect2(x0+10,y+6,w-20,h.end.y-y-61),note,16,H.GILT,u.SERIF)
	var footer=Rect2(x0,h.end.y-55,w,40)
	if overflow:
		# This line also fits the twelve-region view where row notes disappear.
		var peak=r.regions[fullest].goods[item].spoiled
		var where=u.game.region_name(fullest)+("民仓容量不足" if peak==overflow else "损失最多，共 %d 批"%peak)
		var split=x0+w*.36
		u.sunk(Rect2(x0,footer.position.y,w*.36,40),"本月预计溢仓损失   %d 批"%overflow,17,OCHRE,u.SERIF)
		u.line(Vector2(split,footer.position.y+8),Vector2(split,footer.end.y-8),H.HAIR,1.)
		u.sunk(Rect2(split,footer.position.y,w*.64,40),where+"    ·    点地区查看收支，可安排收储或扩仓",15,H.MIST,u.SANS)
	else:
		u.sunk(footer,"点地区查阅地方收支    ·    点储备管理建库、设预算或调拨    ·    民间余与国储余均为月末结存",15,H.MIST,u.SANS)
	H.shelf(u,["stock/food","stock/coal","policy","network","ledger"],["粮食","煤炭","民生与配给","运路投资","国家账簿"],int(item=="coal"),1136.)

static func policy(u):
	var g=u.game
	var s=u.s
	var r=u.report
	var wide=H.area(u,1440.,136.,103.)
	var limit=u.c.economy.collapse_after
	var critical=r.streak>=limit or not r.morale
	var where=g.region_name(s.priority) if s.priority else "常规顺序"
	H.heading(u,"优先供给   "+where+"     /     "+u.c.markets.goods[s.first].name+"优先     /     "+("配给生效中" if s.ration else "正常口粮"))
	var divide=roundf(wide.size.x*.454)
	var a=wide.grow_individual(0,0,-divide-26,0)
	var b=wide.grow_individual(-wide.size.x+divide,0,0,0)
	H.slab(u,a)
	H.slab(u,b,Color("09151cf5"))
	var x=a.position.x+30
	var w=a.size.x-60
	var y=a.position.y+21
	u.sunk(Rect2(x,y,w*.4,42),"供给顺序",22,H.WHITE,u.SERIF,0)
	choice(u,Rect2(x+w*.4,y,w*.6,44),["do/commodity/food","do/commodity/coal"],["粮食优先","煤炭优先"],int(s.first=="coal"))
	y+=69.
	var offset=[0.,.23,.443,.61,.788,1.]
	Board.line(u,Rect2(x,y,w,32),offset,["点击优先","常住人口","缺粮","缺煤","停产缺口"],true)
	y+=39
	H.rule(u,x,y,w)
	var places=g.places("owned")
	var height=minf(76.,(a.end.y-y-102.)/places.size())
	for k in places:
		var bill=r.regions[k]
		var priority=s.priority==k
		var area=Rect2(x,y,w,height)
		var id="do/priority/"+k
		var hot=u.hit(area,id,"",priority)
		if hot or priority:Board.mark(u,area,OCHRE if priority else MINT)
		var cells=[g.region_name(k),str(s.regions[k].pop),bill.goods.food.missing,bill.goods.coal.missing,bill.stopped]
		var colors=[H.LEMON if priority or hot else H.WHITE,H.MIST,H.RUST if cells[2] else H.MIST,H.RUST if cells[3] else H.MIST,OCHRE if cells[4] else H.MIST]
		Board.line(u,area,offset,cells,false,colors)
		if priority:
			var point=Vector2(x+w*.198,y+height*.5)
			u.path([point+Vector2(-6,0),point+Vector2(-2,5),point+Vector2(6,-5)],OCHRE,2.)
		y+=height
		u.line(Vector2(x,y),Vector2(x+w,y),RULE,1.)
	var restore=Rect2(x,a.end.y-82,w,51)
	if s.priority:H.button(u,restore,"do/priority/","恢复常规顺序",false,17)
	else:
		u.hit(restore,"do/priority/","已按常规顺序调度",true)
		u.sunk(restore,"点地区优先供应，试算随之更新",15,H.MIST,u.SANS)
	if restore.position.y-y>105:
		var msg="商人先满足各地居民，再为工场运煤。同一轮中，优先地区先调货。国家异地调拨会先占用运力。"
		H.prose(u,Vector2(x+6,y+25),w-12,msg,16,H.MIST)
	var hover=u.hover.trim_prefix("do/")
	var live=g.trial(hover).after if u.hover.begins_with("do/priority/") or u.hover.begins_with("do/commodity/") else {}
	if u.hover=="plan/ration" and not s.result:live=g.trial("ration").after
	var peek=live if live else r
	var color=H.RUST if critical else H.LEMON
	x=b.position.x+31.
	w=b.size.x-62.
	y=b.position.y+20.
	var h=b.size.y
	H.office(u,Vector2(x+41.,y+46.),38,3)
	u.sunk(Rect2(x+104,y+2,w-106,45),"民心   %d  →  %d"%[s.morale,peek.morale],25,color,u.SERIF,0)
	u.sunk(Rect2(x+104,y+48,w-106,35),"悬停试算    ·    尚未签发" if live else ("断供地区人口    ·    %d 人"%(peek.exposed) if peek.exposed else "本月居民供给充足"),15,MINT if live else H.MIST,u.SANS,0)
	y+=99
	for i in 50:
		var p=Vector2(x+(w-4.)*i/49.,y)
		var v=H.RUST if i*2<u.c.economy.warn_morale else MINT
		u.draw_rect(Rect2(p,Vector2(w/73.,17 if i%5==0 else 11)),v if i*2<peek.morale else Color("34464b"))
	y+=47
	u.sunk(Rect2(x,y,w,42),"大范围断供     %d → %d    /    %d 月"%[s.streak,peek.streak,limit],19,H.RUST if peek.streak else H.WHITE,u.SERIF,0)
	y+=51
	var msg="半数人口所在地区连续 %d 个月民生断供，或民心归零，南岸将失守。工场停产单独记账。"%limit
	H.prose(u,Vector2(x,y),w,msg,16,H.RUST if critical else H.MIST,u.SANS)
	var div=b.position.y+h*.508
	H.rule(u,x,div,w)
	var after=g.trial("ration").after
	u.sunk(Rect2(x,div+10,w,47),"紧急配给    ·    "+("执行中" if s.ration else "未启用"),20,H.GILT,u.SERIF,0)
	if after:
		for j in 3:
			var slot=Rect2(x+j*w/3.,div+67,w/3.,40)
			var name=["粮食短缺","煤炭短缺","月底民心"][j]
			var now=[r.missing.food,r.missing.coal,r.morale][j]
			var then=[after.missing.food,after.missing.coal,after.morale][j]
			u.sunk(slot,name,15,H.MIST,u.SANS)
			var caption=Rect2(slot.position+Vector2(0,39),Vector2(slot.size.x,39))
			u.sunk(caption,"%d → %d"%[now,then],20,H.WHITE if now==then else H.RUST if (then<now)==(j==2) else MINT,u.SERIF)
		H.prose(u,Vector2(x,div+163.),w,"每月民心减少 %d 点。配给减少居民口粮，不能直接减免用煤。"%u.c.economy.ration_loss,15,H.MIST,u.SANS)
		H.button(u,Rect2(x,b.end.y-83,w,52),"plan/ration","解除紧急配给" if s.ration else "核对紧急配给令")
	H.shelf(u,["agenda","stock/food","stock/coal","network","ledger"],["待决事项","粮食盘点","煤炭盘点","线路征用","国家账簿"])

static func choice(u,r,ids,names,current):
	var w=r.size.x/ids.size()
	for j in ids.size():
		var rect=Rect2(r.position+Vector2(w*j,0),Vector2(w,r.size.y))
		if current==j:
			u.hit(rect,ids[j],"已选择",true)
			u.fade(rect,H.CLEAR,Color(H.GILT,.14))
			u.line(rect.end-Vector2(w,0),rect.end,H.GILT,1.)
			u.sunk(rect,names[j],16,H.LEMON,u.SERIF)
		else:H.link(u,rect,ids[j],names[j],false,16)
