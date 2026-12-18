extends RefCounted
## National docket. Counterfactual amounts always come from a fork of the
## current month, never from UI-side production or supply approximations.
const Towns=preload("res://sim/towns.gd")
const Advice=preload("res://sim/counsel.gd")
const Net=preload("res://sim/network.gd")

const H=preload("res://ui/hall.gd")
const SKETCH={"homes":2,"heating":1,"bridge":0,"ice":1,"petition":2,"stall":2,"survey":4,"study":5}
const GAZETTE={"homes":"市政厅","heating":"河务局","bridge":"路政总局","ice":"河务所","supply":"商会","petition":"地方公署","stall":"工程处","survey":"科考队","study":"研究院","funds":"金库","civil":"民政署"}

static func summary_of(u,d):
	var g=u.game
	var r=u.report
	var loc=g.region_name(d.at)
	match d.kind:
		"bridge":
			var key=d.route
			var e=r.net[key]
			var b=r.net[d.road]
			if d.due>u.s.month:
				return "%s有汛情。若冲断桥梁，铁路将停运 %d 个月。%s现有运力为每月 %d 批。"%[g.date(d.due).short,d.notice.span,u.c.routes[d.road].name,b.cap]
			var known=Net.describe(u.c,d.areas).replace(" → ","、") if d.areas else ""
			var status="便桥每月可运 %d 批"%e.cap if e.temporary else "每月仅能从%s运 %d 批"%[u.c.routes[d.road].name,b.cap]
			return "%s。%s。%s"%[d.notice.reason,status,"受影响地区有"+known+"。" if known else "各地暂能维持供给。"]
		"homes":
			return "%s的空房比有意迁入的人数少 %d 个名额。%s有临路空地，一块住宅用地需 %d 镑。居民还要有工作、粮食和通路才能迁来。"%[loc,d.gap,d.ward,d.cost]
		"heating":
			return "支线压降使 %d 人失暖，另有 %d 人受到锅炉出力限制。远郊住宅更易受寒，补煤无法弥补管线压降。"%[d.heat.pipe,d.heat.boiler]
		"ice":
			var onset="河道已封冻。" if d.due==u.s.month else "河面有封冻风险。" if d.needs.get("possible",false) else "河道即将封冻。"
			return onset+"%s每月预计用煤 %d 至 %d 批，陆路可运 %d 批。当地煤库还存有 %d 批。"%[loc,d.needs.low,d.needs.high,r.net[d.road].cap,u.s.regions[d.at].reserve.coal]
		"petition":
			return "矿井下的谷地已有 %d 人常住。居民联名呈请设镇，若暂缓审批，矿场照常出煤。"%(u.s.regions[d.at].pop)
		"supply":
			var b=r.regions[d.at]
			var v=b.goods[d.good]
			var name=u.c.markets.goods[d.good].short
			if not b.pop:return "%s营地还缺%s %d 批。驻地没有常住居民，供给不足会影响施工和报价。"%[loc,name,v.missing]
			if not b.shortage:return loc+"的居民已获足额补给。工场尚缺 %d 批煤，停产会减少税收。"%b.stopped
			var trouble="、".join(["粮 %d 批"%b.goods.food.missing,"煤 %d 批"%b.goods.coal.missing]) if b.goods.food.missing and b.goods.coal.missing else "%s %d 批"%[name,v.missing]
			return "%s月底民生缺%s。持续短缺，居民可能携家外迁。"%[loc,trouble]
		"study":return "研究院尚未接到新批令。可选用科考资料，先改进天幕预报，或投入交通、工业与仓储。"
		"survey":return "队伍已抵达%s。%s。科考队经过一地，行政边界仍照旧。"%[loc,d.brief]
		"civil":return "民心若降至零，或半数人口所在地区连续断供 %d 个月，南岸将告失守。请尽快安排救济。"%u.c.economy.collapse_after
		"funds":return "按已签发的命令，本月底预计结存 %d 镑。若无余款，自动收储与研究都会受限。"%r.closing
		"stall":return "%s工地未能收到补给。恢复大宗货运后，工程可继续施工，无需再次付款。"%loc
	return d.brief

static func cover(u,r,d):
	var g=u.game
	var key="brief/"+d.key if d else "guide"
	var hot=u.hit(r,key)
	H.slab(u,r,Color("09151bf5"))
	var x=r.position.x
	var w=r.size.x
	var title=d.title if d else "测绘局的残图"
	var seal=GAZETTE[d.kind]+"   /   "+g.region_name(d.at) if d else "灯港   /   首席测绘师"
	var img=SKETCH.get(d.kind,3) if d else 4
	var sign="查看处置方案" if d else "查阅旧路线索"
	var ink=H.RUST if d and d.rank>=80 else H.GILT
	var body=summary_of(u,d) if d else "南岸各处的测量已中断多年。白榆湾的旧渡、镜山口的观测站、赤岩台的矿层，都值得派科考队一探。"
	var notes=roundf(17.*u.text_scale*1.55)
	var rows=mini(4,u.wrap_lines(body,u.SANS,roundi(17.*u.text_scale),w-82.).size())
	var h=clampf(r.size.y-150.-notes*rows,245.,r.size.y-224.)
	var display=Rect2(x+1,r.position.y+1,w-2,h)
	H.scene(u,display,img,.37 if img==2 else .51)
	u.fade(Rect2(x,display.end.y-158,w,160),H.CLEAR,Color("09151bff"))
	u.draw_rect(display.grow(-8),Color("e2c68274"),false,.88)
	for i in [-1,1]:
		var k=display.position+Vector2(8 if i==1 else w-10,8)
		u.line(k,k+Vector2(42*i,0),H.GILT,1.53)
		u.line(k,k+Vector2(0,28),H.GILT,1.49)
	u.sunk(Rect2(x+38,display.end.y-64,w-76,35),seal,16,H.WHITE,u.SERIF,0)
	u.sunk(Rect2(x+38,display.end.y-16,w-76,51),title,28,ink,u.title_face(title),0)
	H.prose(u,Vector2(x+39,display.end.y+43),w-80,body,17,H.MIST,null,4)
	H.button(u,Rect2(x+40,r.end.y-78,w-80,53),key,sign,true,18)
	if hot:u.draw_rect(r.grow(1),H.HAIR,false,1.2)

static func docket(u):
	var g=u.game
	var list=g.issues()
	var severe=list.filter(func(d):return d.rank>=70)
	H.heading(u,"限期处理  %d    /    其余来电  %d"%[severe.size(),list.size()-severe.size()] if list else "各处已报平安")
	var full=H.area(u,1374.)
	var w=roundf(full.size.x*.456)
	var sep=45.
	var side=full.grow_individual(-w-sep,0,0,0)
	var size_of_row=94.*maxf(1.,u.text_scale*.92)
	var per=maxi(3,floori((side.size.y-116.)/size_of_row))
	var page_count=maxi(1,ceili(float(list.size())/per))
	var index=clampi(int(u.detail),0,page_count-1)
	var current=index*per
	var item=list[current] if list else {}
	for notice in list:
		if u.hover=="brief/"+notice.key:item=notice
	cover(u,Rect2(full.position,Vector2(w,full.size.y)),item)
	H.slab(u,side)
	var x=side.position.x+27.
	var sw=side.size.x-54.
	var y=side.position.y+17.
	u.sunk(Rect2(x,y,sw*.54,44),"电 报 登 记 簿",21,H.WHITE,u.SERIF,0)
	u.sunk(Rect2(x+sw*.5,y,sw*.5,44),"本月    %d 件"%list.size(),16,H.GILT,u.SERIF,2)
	y+=55.
	H.rule(u,x,y,sw)
	var shown=0
	for j in range(current,mini(current+per,list.size())):
		var d=list[j]
		var r=Rect2(x,y,sw,size_of_row)
		var hot=u.hit(r,"brief/"+d.key)
		var accent=H.RUST if d.rank>=70 else H.GILT if d.due else H.COOL
		if hot or d==item:
			u.fade(r,Color(accent,.14),H.CLEAR,true)
			u.line(r.position,r.position+Vector2(0,r.size.y),accent,2.2)
		var hh=r.get_center().y
		var ico=Rect2(x+13,hh-30,60,60)
		H.scene(u,ico,SKETCH.get(d.kind,3),.51,Color.WHITE if hot or d==item else Color("c4c3ba"))
		u.draw_rect(ico.grow(1),H.GILT if hot else H.HAIR,false,1.)
		u.sunk(Rect2(x+95,hh-33.,sw-202.,33),d.title,20,H.LEMON if hot else H.WHITE,u.SERIF,0)
		u.sunk(Rect2(x+95,hh+3.,sw-100.,29),d.brief,15,H.MIST,u.SANS,0)
		var date="本月" if d.due==u.s.month else "余 %d 月"%(d.due-u.s.month) if d.due else "待批"
		u.sunk(Rect2(x+sw-108,hh-31.,98,31),date,16,accent,u.SERIF,2)
		y+=size_of_row
		u.line(Vector2(x,y),Vector2(x+sw,y),Color("a790633e"),.95)
		shown+=1
	if page_count>1:H.pager(u,Rect2(x+sw*.5-134,side.end.y-53,268,43),"agenda/",index,page_count)
	elif side.end.y-y>150.:
		if not shown:
			u.sunk(Rect2(x,y+18,sw,46),"暂无待办，例行交易已记入月报。",18,H.MIST,u.SERIF,0)
			y+=60.
		y=side.end.y-minf(side.end.y-y-20.,244.)
		H.rule(u,x,y,sw)
		u.sunk(Rect2(x,y+11,sw*.5,41),"近期纪事",18,H.GILT,u.SERIF,0)
		H.link(u,Rect2(x+sw-131,y+11,131,41),"events","翻阅全部",false,15)
		y+=56.
		for j in range(g.events.size()-1,maxi(-1,g.events.size()-5),-1):
			if y+40>side.end.y-7:break
			var event=g.events[j]
			var box=Rect2(x,y,sw,40)
			var loc=event.at
			var hot=loc and u.hit(box,"locate/"+loc)
			u.sunk(Rect2(x,y,114,40),g.date(event.month).short,15,H.DIM,u.SERIF,0)
			u.sunk(Rect2(x+121,y,sw-123,40),event.text,16,H.LEMON if hot else H.MIST,u.SANS,0)
			y+=42.
		if not g.events:
			H.prose(u,Vector2(x,y+4),sw,"测绘局重新开门，旧铁路线恢复通车。西岸、东岬与北山尚无消息。",17,H.MIST,u.SERIF)
	H.shelf(u,["events","build","network","research","teams","policy"],["署中纪事","营建与城务","运路调度","研究院","科考与驻防","民生与配给"])

static func history(u):
	var g=u.game
	var all=g.events
	H.heading(u,"签发与回报    /    共 %d 条"%all.size())
	var page=H.area(u,1220.)
	H.slab(u,page)
	var x=page.position.x+45.
	var w=page.size.x-90.
	var y=page.position.y+18.
	var h=clampf(46.*u.text_scale,43.,56.)
	var per=maxi(1,floori((page.size.y-132.)/h))
	var pages=maxi(1,ceili(all.size()/float(per)))
	var index=clampi(int(u.detail),0,pages-1)
	var offsets=[0,242,439,w-161]
	var sizes=[198,173,w-645,161]
	for j in 4:
		u.sunk(Rect2(x+offsets[j],y,sizes[j],39),["复兴历","来处","纪事","查阅"][j],17,H.GILT,u.SERIF,1 if j==3 else 0)
	y+=51
	H.rule(u,x,y,w)
	for i in range(index*per,mini(all.size(),(index+1)*per)):
		var a=all[all.size()-1-i]
		var loc=a.at
		var row=Rect2(x,y,w,h)
		var hot=loc and u.hit(row,"locate/"+loc)
		if hot:u.draw_rect(row,Color("aa937129"))
		var cell=[g.date(a.month).short+"  %02d 日"%a.day,g.region_name(loc) if loc else "行政署",a.text,"前往" if loc else ""]
		for j in 4:
			u.sunk(Rect2(x+offsets[j],y,sizes[j],h),cell[j],17,H.LEMON if hot else [H.MIST,H.WHITE,H.WHITE,H.COOL][j],u.SERIF if j!=2 else u.SANS,1 if j==3 else 0)
		y+=h
		u.line(Vector2(x,y),Vector2(x+w,y),Color("a9936a47"),.89)
	if not all:H.centre(u,page.get_center(),w,60,"暂无纪事。地方回报与签发命令会按日期归档。",19,H.MIST,u.SERIF)
	H.pager(u,Rect2(page.get_center().x-167.,page.end.y-56.,334.,42.),"events/",index,pages)
	H.shelf(u,["agenda","ledger","research","guide"],["待决事项","国家账簿","研究院","测绘局残图"])

## A dispatch is laid across the drawing table. The upper left quarter is
## the live national map, composed around both ends of the affected route.
static func report_strip(u,d):
	var g=u.game
	var r=u.report
	var x=u.size.x*.49
	var y=u.size.y*.36
	var w=u.size.x-x
	var a=Rect2(x,0,w,y+2)
	u.fade(Rect2(x-93,0,94,y+2),H.CLEAR,Color("0a171eec"),true)
	u.fade(Rect2(0,y-65,x,66),H.CLEAR,Color("06151da8"))
	u.tile(u.IRON,a)
	u.draw_rect(a,Color("0a171ee1"))
	if d:
		var strip=Rect2(x+w*.3,0,w*.7,y)
		H.scene(u,strip,SKETCH.get(d.kind,3),.43,Color(.69,.69,.63,.55))
		u.fade(strip,Color("09161dff"),Color("06121916"),true)
		u.fade(strip,Color("07131a3d"),Color("071218ec"))
	var pad=40.
	var dx=x+pad
	var width=w-2*pad
	var close=Rect2(u.size.x-125.,14.,106.,47.)
	var over=u.hit(close,"close")
	u.sunk(Rect2(close.position,Vector2(55,47)),"返回",16,H.LEMON if over else H.WHITE,u.SERIF)
	var pin=close.get_center()+Vector2(27,0)
	u.ring(pin,17.,H.LEMON if over else H.GILT,1.1)
	u.symbol("close",pin,10,H.LEMON if over else H.GILT)
	var tape=Rect2(16.,16.,x-44.,y-31.)
	u.draw_rect(tape,Color("4a301d91"),false,1.66)
	u.draw_rect(tape.grow(-2),Color("f9edbba1"),false,1.02)
	if not d:
		u.heading="要务已更新"
		u.sunk(Rect2(dx,48,width,57),u.heading,29,H.WHITE,u.SERIF,0)
		H.prose(u,Vector2(dx,122),width,"该项已不再需要处理。下方可查看新来电、查阅月报或回到地图。",18,H.MIST)
		return
	var code=d.at
	var name=g.region_name(code)
	var limit=u.c.economy.collapse_after
	var critical=r.streak>=limit or r.morale<=0
	var time="本月急件" if d.due==u.s.month else "期限  "+g.date(d.due).short if d.due else "待批"
	var pending=time+"       /       "+name+"       /       "+GAZETTE[d.kind]
	u.heading=d.title
	u.sunk(Rect2(dx,20,width-91,32),pending,15,H.LEMON,u.SERIF,0)
	u.sunk(Rect2(dx,58,width,54),d.title,29,H.WHITE,u.title_face(d.title),0)
	H.prose(u,Vector2(dx,121),width,summary_of(u,d),17,Color("eee5d4"),null,3)
	var info="本月民心  %d    ·    国库  %d 镑"%[u.s.morale,u.s.treasury]
	if critical:info="最后救援月    ·    按当前安排，月底南岸将失守"
	elif r.streak or u.s.streak:info="半数人口所在地区断供   %d → %d / %d 月    ·    民心 %d"%[u.s.streak,r.streak,limit,r.morale]
	elif d.kind=="bridge":
		var e=r.net[d.route]
		var alt=r.net[d.road]
		info="%s   %d / %d 批       ·       %s   %d / %d 批"%[u.c.routes[d.route].name,e.used,e.cap,u.c.routes[d.road].name,alt.used,alt.cap]
		if e.temporary:info+="    ·    至"+g.date(u.s.pontoons[d.route]).short
	elif d.kind in ["supply","ice"]:
		var choke=Advice.constraints(g,code,d.good)
		if choke:info="满载路段    "+Net.route_names(u.c,choke)
	elif d.kind=="petition":info="地方自筹普通街区，国库只支付设镇令的报价。"
	H.rule(u,dx,y-64.,width)
	u.sunk(Rect2(dx,y-55.,width,39),info,16,H.RUST if critical or r.streak else H.GILT,u.SERIF,0)

static func name_for(u,cmd,q):
	match cmd.op:
		"hire":return "征用"+u.c.routes[cmd.id].name
		"halt":return ("启用" if cmd.id in u.s.halts else "封存")+u.c.routes[cmd.id].name
		"build":return q.scope+"  ·  "+q.title if cmd.arg!="repair" else q.title
		"transfer":return u.game.region_name(cmd.id)+"  ·  "+q.title
		"mothball":return u.game.region_name(cmd.id)+"  ·  "+q.title
		"budget":return u.game.region_name(cmd.id)+"暂停收储"+u.c.markets.goods[cmd.arg].name
	return q.title

static func when(u,cmd,q):
	if cmd.op=="study":return "本月起拨款"
	if cmd.op=="defer":return "半年后再议"
	if cmd.op=="hire":return "仅限本月"
	if cmd.op=="pontoon":return "下月起共 %d 月"%q.duration
	if q.months:return "%d 月后完成"%q.months
	if cmd.op in ["halt","mothball"] and q.get("maint_delta",0):return "月维护 %+d"%q.maint_delta
	return "本月生效"

static func cases(u,d):
	var yes=[]
	var no=[]
	if not d:return yes
	for code in Advice.options(u.game,d):
		var preview=u.game.trial(code)
		var q=preview.quote
		var cmd=u.game.read_code(code)
		if q.error:
			if cmd.op in ["build","pontoon","recognize","move"]:
				var name=u.c.works[cmd.arg].name if cmd.op=="build" else "架设便桥" if cmd.op=="pontoon" else "批准设镇" if cmd.op=="recognize" else "调动陆军"
				no.append({"error":q.error,"title":name})
			continue
		var item={"error":"","title":name_for(u,cmd,q),"term":when(u,cmd,q),"data":preview.after,"code":code,
			"price":q.cost,"note":q.effect,"benefit":false}
		if cmd.op=="study":item.note=u.c.tech[cmd.id].effect
		elif cmd.op=="target":
			var line=preview.after.regions[cmd.id].goods[cmd.arg]
			item.note="按现有预算，可收储 %d 批，支付 %d 镑。"%[line.bought,line.cost]
		elif cmd.arg=="repair":item.note="委托当地承包商永久修桥。施工期间仍需安排救援。"
		elif cmd.op=="commodity":item.note="先安排该货物。工场在基本民生之后受配。"
		elif cmd.op=="priority":item.note="同类货物优先运往此地，其他地区供给可能减少。"
		var r=preview.after
		item.benefit=r.missing.food+r.missing.coal<u.report.missing.food+u.report.missing.coal or r.streak<u.report.streak
		yes.append(item)
	return yes+no

static func row(u,rect,columns,data,colors):
	for i in data.size():
		var col=rect.size.x*columns[i]
		var w=rect.size.x*columns[i+1]-col
		var box=Rect2(rect.position+Vector2(col+9,0),Vector2(w-18.,rect.size.y))
		u.sunk(box,str(data[i]),17 if not i else 16,colors[mini(i,colors.size()-1)],u.SERIF if i<2 or i==7 else u.SANS,0 if not i else 1)

static func option(u,rect,columns,proposal):
	var base=not proposal
	var rejected=not base and not proposal.error.is_empty()
	if rejected:
		var name=Rect2(rect.position+Vector2(9,0),Vector2(rect.size.x*.238-18.,rect.size.y))
		u.sunk(name,proposal.title,17,H.DIM,u.SERIF,0)
		var label=rect.grow_individual(-rect.size.x*.244,0,-88,0)
		u.sunk(label,proposal.error,15,H.MIST,u.SANS,0)
		u.sunk(Rect2(rect.end-Vector2(115,rect.size.y),Vector2(115,rect.size.y)),"受限",15,H.DIM,u.SANS)
		return ""
	var info=u.report if base else proposal.data
	var title="维持现状" if base else proposal.title
	var term="本月试算" if base else proposal.term
	var payment="—" if base or not proposal.price else str(proposal.price)
	var value=[title,term,payment,info.missing.food,info.missing.coal,info.stopped,info.closing,info.morale]
	var colors=[H.WHITE,H.MIST,H.WHITE,H.WHITE,H.WHITE,H.WHITE,H.WHITE,H.WHITE]
	var selected=not base and u.hit(rect,"plan/"+proposal.code)
	var tint=H.RUST if info.streak>=u.c.economy.collapse_after or info.morale<=0 else H.GILT
	if base:
		u.draw_rect(rect,Color(tint,.126))
		u.line(rect.position,rect.position+Vector2(0,rect.size.y),tint,2.3)
		colors[0]=tint
	else:
		if selected:
			u.fade(rect,Color(H.GILT,.21),Color(H.GILT,.07),true)
			colors[0]=H.LEMON
		var action_col=H.LEMON if selected else H.COOL if proposal.benefit else H.GILT
		var open=Rect2(rect.position+Vector2(columns[8]*rect.size.x+8.,5.),Vector2(rect.size.x*(1.-columns[8])-14.,rect.size.y-10))
		u.draw_rect(open.grow(-2),Color(action_col,.09 if not selected else .22))
		u.sunk(open,"核对",16,action_col,u.SERIF)
	for idx in [3,4,5]:
		var original=[u.report.missing.food,u.report.missing.coal,u.report.stopped][idx-3]
		if value[idx]<original:colors[idx]=H.COOL
		elif value[idx]:colors[idx]=H.RUST if idx!=5 else H.GILT
	if info.closing<0:colors[6]=H.RUST
	if info.morale<u.report.morale or info.morale<=u.c.economy.warn_morale:colors[7]=H.RUST
	elif info.morale>u.report.morale:colors[7]=H.COOL
	row(u,rect,columns,value,colors)
	return proposal.note if selected else ""

static func brief(u):
	var g=u.game
	var d=g.issue(u.detail)
	var w=u.size.x
	var h=u.size.y
	report_strip(u,d)
	var top=h*.36
	var body=Rect2(0,top,w,h-top)
	u.tile(u.IRON,body)
	u.draw_rect(body,Color("031018de"))
	u.fade(body,Color("0b1c2266"),Color("021017dc"))
	u.gold_rule(0.,top,w)
	var x=maxf(56.,(w-1450.)*.5)
	var inner=w-2*x
	var actions=cases(u,d)
	var title="本月全国试算"
	var sign="粮煤与工场缺口按批计，钱款按镑计"
	if d and d.kind in ["survey","petition","study"]:sign="各项独立试算    ·    月末扣款以实际签发为准"
	var by=top+12
	u.sunk(Rect2(x,by,inner*.28,41),title,21,H.WHITE,u.SERIF,0)
	u.sunk(Rect2(x+inner*.25,by,inner*.47,41),sign,15,H.MIST,u.SANS)
	if not u.s.result:H.link(u,Rect2(w-x-211,by,191,44),"next","推进至月末",false,16)
	var y=top+65
	var widths=[0.,.235,.387,.48,.56,.64,.731,.835,.91,1.]
	row(u,Rect2(x,y,inner,35),widths,["处置方案","时效","签发价","缺粮","缺煤","停产缺煤","国库余","民心",""],[H.GILT])
	y+=42
	H.rule(u,x,y,inner)
	var room=h-y-135
	var fit=clampi(floori(room/(47.*maxf(1.,.9*u.text_scale)))-1,4,8)
	var step=minf(63.,room/float(fit+1))
	var pages=maxi(1,ceili(actions.size()/float(fit)))
	var index=clampi(u.choice_page,0,pages-1)
	var explanation="各行单独试算，先核对再签发。工期中的工程尚不能补足当月缺口。"
	option(u,Rect2(x,y,inner,step),widths,{})
	y+=step
	for j in range(index*fit,mini((index+1)*fit,actions.size())):
		var note=option(u,Rect2(x,y,inner,step),widths,actions[j])
		if note:explanation=note
		y+=step
		u.line(Vector2(x,y),Vector2(x+inner,y),Color("a8b9ae47"),.9)
	if h-y>226:
		var path="agenda"
		var caption="返回待决事项"
		if d:
			match d.kind:
				"bridge":
					caption="查阅"+u.c.routes[d.road].name
					path="route/"+d.road
				"survey":
					caption="安排科考"
					path="teams/science"
				"petition":
					caption="查阅设镇来信"
					path="city/"+d.at
				"study":
					caption="前往研究院"
					path="research"
				"homes":
					caption="查看"+d.ward+"空地"
					path="survey/"+d.at+"/"+d.site
				"heating":
					caption="前往河务局"
					path="observations"
				"stall":
					caption="查看工程"
					path="projects/"+d.at
				"ice","supply":
					caption="盘点储备"
					path="stock/"+d.good
				"funds":
					caption="查看国家账簿"
					path="ledger"
				"civil":
					caption="供给与调度"
					path="policy"
		H.button(u,Rect2(w*.5-166,y+(h-y-173)*.5,332,54),path,caption)
	if not d:explanation="命令已生效，最新试算已列在上方。"
	var footer=h-128
	var control=296. if pages>1 else 0.
	u.sunk(Rect2(x,footer,inner-control,44),explanation,15,H.MIST,u.SANS,0 if pages>1 else 1)
	if pages>1:H.pager(u,Rect2(w-x-278,footer,278,44),"compare/",index,pages)
	var ids=["agenda"]
	var words=["待决事项"]
	if d:
		if d.kind=="homes":
			ids.append("survey/"+d.at+"/"+d.site)
			words.append("查看"+d.ward+"用地")
		elif d.kind=="heating":
			ids.append("observations")
			words.append("查阅河务局")
		elif u.s.regions[d.at].city and d.kind in ["supply","stall","ice"]:
			var region=u.s.regions[d.at]
			var ids_in_work=Towns.Parcels.ids(region.job)+Towns.Parcels.ids(region.private_job)
			ids.append("survey/"+d.at+("/"+ids_in_work.front() if d.kind=="stall" and ids_in_work else ""))
			words.append("查看工地" if d.kind=="stall" and ids_in_work else "当地营建")
		if d.route:
			ids.append("route/"+d.route)
			words.append(u.c.routes[d.route].name)
		if u.s.regions[d.at].owned and d.good:
			ids.append_array(["supply/"+d.at,"reserves/"+d.at+"/"+d.good])
			words.append_array(["当地库存","收储与调拨"])
		if d.kind in ["bridge","ice","supply","civil","funds","stall"]:
			ids.append_array(["network","policy"])
			words.append_array(["路网详情","民生与配给"])
		if d.kind=="survey":
			ids.append("choose/science")
			words.append("选择下一站")
			ids.append("projects/"+d.at if u.s.regions[d.at].known else "teams/science")
			words.append("地方工程" if u.s.regions[d.at].known else "科考队")
	else:
		ids.append("ledger")
		words.append("查阅月报")
	ids.append("locate/"+u.hud.controller.selection if u.hud.controller.selection in u.c.regions else "close")
	words.append("查看当地" if ids[-1]!="close" else "返回地图")
	H.shelf(u,ids,words,-1,minf(1280.,ids.size()*209.))
