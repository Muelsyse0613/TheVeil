extends RefCounted
## Monthly statements and forecasts receive current public rates and completed ledgers only.
static func value_span(a,b):
	return str(a) if a==b else "%d–%d"%[a,b]

static func forecast(u):
	var g=u.game
	var c=u.c
	var s=u.s
	var v=c.veil
	var cells=g.forecast()
	u.eyebrow="灯港天文台  /  "+v.forecast[s.forecast]
	u.heading="天幕预报"
	u.row("当月实测   "+g.date().short,"%s   %d"%[v.grade[g.grade()],g.reading()],u.BURNT)
	u.row("穗谷产粮  /  灯港用煤","%d  /  %d"%[u.report.rates.grain,u.report.rates.heat])
	if not cells:
		u.body("已至剧本的最后一个月。")
	elif not s.result:
		u.rule()
		chart(u,cells)
		var warning=""
		for cell in cells:
			if cell.known and cell.z0==2:
				warning=g.date(cell.month).short+"将有浓幕。配给能为冬天留下粮食，也会损失民心。"
				break
		if warning:u.para(warning,16,u.RUBY)
		u.pair("ledger","查看受影响线路","policy","试算配给",true)
		for cell in cells:
			if not cell.known:break
			var date=g.date(cell.month)
			u.rule()
			u.row(date.short+(" · 供暖" if date.winter else ""),"%d–%d   "%[cell.low,cell.high]+"或".join(v.grade.slice(cell.z0,cell.z1+1)),u.RUBY if cell.z0==2 else u.BURNT)
			u.row("产粮  /  用煤",value_span(cell.min_grain,cell.max_grain)+"  /  "+value_span(cell.min_heat,cell.max_heat))
		u.rule()
		u.para("区间按已完工设施和各月供暖需求推算，不含在建工程。灰格尚无观测。",15,u.SUBTLE)
	u.section("观测能力")
	u.row("目前可预报","%d 个月  ·  区间宽度 %d"%[v.reach[s.forecast],v.width[s.forecast]])
	if not s.finished.has("plate"):
		u.body("旧观测站留有一套底片。工兵带回后可复原星历，提前三个月预报。")
		u.btn("region/D","派工兵去镜山口")
	elif s.forecast<2:
		u.body("北汀会随回程粮车送来记录。累计交货 %d 班并复原星历，可联合预报六个月。"%v.joint_after)
		u.btn("trade","查看北汀交货进度")
	else:u.para("两地已交换记录。联测提高预报精度，天幕本身不受观测影响。",16,u.VERDE)
	u.rule()
	u.section("尘带与光照")
	u.para("恒星周围的尘带时聚时散。尘流重叠时，日照衰减，收成减少，城里需要更多燃料。读数表示额外遮光程度。",16)
	u.table_line(["读数","等级","产粮","耗煤"],u.BURNT)
	for i in 3:
		u.table_line([["0–14","15–34","35 以上"][i],v.grade[i],"%+d"%-v.loss[i],"%+d"%v.fuel[i]])

static func chart(u,cells):
	var h=round(93*u.text_scale)
	var w=u.w/cells.size()
	var max_read=58.
	for a in cells:
		if a.known:max_read=maxf(max_read,a.high+3)
	var bottom=u.y+h
	u.draw_rect(Rect2(u.x,u.y,u.w,h),u.BAR)
	for k in [15,35]:
		var yy=bottom-k*h/max_read
		u.line(Vector2(u.x,yy),Vector2(u.x+u.w,yy),u.ETCH)
	for i in cells.size():
		var a=cells[i]
		var x=u.x+w*i
		var center=x+w*.5
		var color=u.SUBTLE
		if a.known:
			var hi=bottom-a.high*h/max_read
			var lo=bottom-a.low*h/max_read
			color=[u.VERDE,u.BURNT,u.RUBY][a.z1]
			var b=minf(32.,w*.56)
			u.draw_rect(Rect2(center-b*.5,hi,b,lo-hi),Color(color,.22))
			for j in [lo,hi]:u.line(Vector2(center-b*.5,j),Vector2(center+b*.5,j),color,2)
			u.line(Vector2(center,lo),Vector2(center,hi),color,2)
			u.diamond(Vector2(center,(hi+lo)*.5),3.3,color)
		else:
			u.label(Rect2(x,u.y,w,h),"未知",14,u.SUBTLE,u.SANS,1)
		u.label(Rect2(x,bottom+1,w,30),"%d月"%u.game.date(a.month).month,15,color,u.SANS,1)
	u.y=bottom+34
	if cells.any(func(a):return not a.known):u.para("灰格尚无观测。竖线两端为读数区间。",14,u.SUBTLE)

static func dispatch_route(u,key,r,live):
	var s=u.s
	var c=u.c
	var fuel=key=="ac"
	var st="fuel_c" if fuel else "grain_b"
	var zone="铁松岭" if fuel else "穗谷"
	var unit="煤" if fuel else "粮"
	var line=r[key]
	var produced=r.rates.fuel if fuel else r.rates.grain
	var color=u.RUBY if line.reason=="铁路运力已用尽" else u.BURNT
	u.section(c.routes[key].name)
	u.row("本月计划 / 上限" if live else "实际运量 / 上限","%d  /  %d  批%s"%[line.shipped,line.cap,unit],color)
	u.gauge(line.shipped,line.cap,color)
	u.para(line.reason,16,color)
	u.row(zone+"期初库存","%d / %d"%[r.opening[st],c.economy.max_local])
	u.row("净产  /  仓满未入库","%d  /  %d"%[produced,line.lost])
	u.row("发运前可用","%d 批"%line.available)
	u.row("运往灯港  /  留在产地","%d  /  %d"%[line.shipped,r.end[st]])
	if fuel:
		if r.busy:u.body("工兵本月占用 %d 点煤运。返站后释放车皮，竣工当月仍按出勤计。"%c.economy.corps_cost)
		if not s.finished.has("town"):u.para("在谷底设镇能增产并扩建货场，灯港要负担居民的口粮。",16,u.SUBTLE)
	else:
		if not s.finished.has("hub"):u.para("扩建穗谷货站可提高粮运上限。若穗谷没有余粮，先看产量与天幕预报。",16,u.SUBTLE)
	if live and line.reason=="灯港仓容已满":u.body("国内到货先于本地消费，多出的货物留在产地。")
	if live and not s.result:u.pair("region/"+("C" if fuel else "B"),"前往"+zone,"forecast","看天幕预报")

static func north(u,r,live):
	var s=u.s
	var t=r.trade
	var thru=u.c.routes.ad.capacity
	u.section("北线往返")
	if t.ok:u.row("去程燃料  /  回程粮食","%d  /  %d"%[t.fuel,t.grain],u.VERDE)
	else:u.para(t.reason+"。",16,u.RUBY if s.contract and s.exchanges<u.c.train.max else u.SUBTLE)
	for key in ["ad","de"]:
		var p=u.c.projects[key]
		var open_at=s.finished.get(key,999)
		var passed=open_at<r.month
		u.row(p.name.substr(2)+"  ·  "+("去 / 回" if passed else "本月未通"),"%d / %d   ·   %d / %d"%[t.fuel,thru,t.grain,thru] if passed else "—")
	if live:u.btn("trade","查看协议与交货记录")

static func ledger(u):
	var main=u.hud.controller
	var s=u.s
	var g=u.game
	var c=u.c
	var r=u.report
	var live=not s.result
	if u.page=="route":
		var key=u.detail
		u.eyebrow="铁路调度  /  "+g.date().short
		u.heading=c.routes[key].name
		if key=="ac" and main.selection=="train":u.eyebrow="运煤列车  /  "+g.date().short
		if key=="ab" and main.selection=="train":u.eyebrow="运粮列车  /  "+g.date().short
		if key=="ab" and main.selection=="grain":u.eyebrow=("穗谷粮仓" if main.view=="B" else "灯港粮仓")+"  /  "+g.date().short
		if key in ["ab","ac"]:dispatch_route(u,key,r,live)
		else:
			north(u,r,live)
			u.btn("region/D","查看分段修复")
		if s.reports:
			u.rule()
			var prev=s.reports.back()
			u.section("最近实绩  ·  "+g.date(prev.month).short)
			if key in ["ab","ac"]:u.row("实运  /  上限","%d  /  %d"%[prev[key].shipped,prev[key].cap])
			else:u.row("去程煤  /  回程粮","%d  /  %d"%[prev.trade.fuel,prev.trade.grain])
			u.btn("report/"+str(prev.month),"查阅这份月报")
		return
	if u.page=="stock":
		stock(u,r,live)
		return
	var selected=main.selected_ledger
	if selected>0 and selected<=s.reports.size():
		r=s.reports[selected-1]
		live=false
	u.eyebrow="灯港  /  "+g.date(r.month).short+"  ·  "+c.veil.grade[r.grade]
	u.heading="月末试算" if live else "已结月报"
	if live:
		if s.reports:u.pair("report/"+str(s.reports.size()),"上月实绩","statements","历月账册")
		else:u.para("月末先收国内货，再交换和消费。",15,u.SUBTLE)
	else:u.pair("statements","历月账册","report/0","本月试算" if not s.result else "期末账本")
	if r.shortage_units:
		u.para(("预计断供" if live else "发生断供")+"   缺粮 %d   缺燃料 %d"%[r.lack_grain,r.lack_fuel],19,u.RUBY,u.SERIF)
		u.row("连续断供","%d 个月"%r.end.shortage_streak,u.RUBY)
		if live:u.pair("policy","试算配给","trade","检查北线",true)
	elif r.end.grain_a==0 or r.end.fuel_a==0:u.para("本月恰好够用，未计断供。",16,u.BURNT)
	else:u.row("居民供应","需求全部满足",u.VERDE)
	u.table_line(["灯港","粮食","燃料","建材"],u.BURNT)
	var o=r.opening
	var e=r.end
	u.table_line(["期初",o.grain_a,o.fuel_a,o.materials_a])
	u.table_line(["已付支出","—","—","%+d"%-r.spent])
	u.table_line(["国内到货","+%d"%r.ab.shipped,"+%d"%r.ac.shipped,"—"])
	u.table_line(["对外交换","%+d"%r.trade.grain,"%+d"%-r.trade.fuel,"—"])
	u.table_line(["实际消费","%+d"%(r.lack_grain-r.rates.food),"%+d"%(r.lack_fuel-r.rates.heat),"—"])
	u.table_line(["工厂产出","—","—","+%d"%r.factory])
	u.table_line(["缺口",r.lack_grain,r.lack_fuel,"—"],u.RUBY if r.shortage_units else u.SUBTLE)
	u.table_line(["期末",e.grain_a,e.fuel_a,e.materials_a],u.BURNT)
	u.row("民心   "+("配给中" if r.ration else "正常供给"),"%d  →  %d"%[o.morale,e.morale],u.RUBY if o.morale>e.morale else u.VERDE)
	u.rule()
	u.section("公共负担")
	u.row("需粮  /  需燃料","%d  /  %d"%[r.rates.food,r.rates.heat])
	if g.date(r.month).winter:u.row("供暖季","产粮 −%d   燃料 +%d"%[c.economy.winter_loss,c.economy.winter_fuel])
	u.row("天幕修正","产粮 −%d   燃料 +%d"%[c.veil.loss[r.grade],c.veil.fuel[r.grade]])
	for id in ["farm","town","home"]:
		if s.finished.get(id,999)<r.month:
			var p=c.projects[id]
			u.row(p.name,{"farm":"燃料 +1","town":"粮食 +1","home":"燃料 −2"}[id])
	if r.ration:u.row("紧急配给","粮食 −%d   民心 −%d"%[c.economy.ration_saves,c.economy.ration_loss])
	if r.shortage_units:u.row("断供损失","工厂停产   民心 −%d"%c.economy.morale_loss,u.RUBY)
	for id in r.work:
		if id:u.row("本月施工",c.projects[id].name)
	for key in ["ab","ac"]:
		u.rule()
		dispatch_route(u,key,r,live)
	u.rule()
	north(u,r,live)
	u.btn("statements","回看历月账册")

static func history(u):
	u.heading="历月账册"
	for i in range(u.s.reports.size()-1,-1,-1):
		var r=u.s.reports[i]
		var tx="断供" if r.shortage_units else ("北线到货" if r.trade.ok else "正常供应")
		u.btn("report/"+str(i+1),u.game.date(i+1).short+"   "+tx+"   粮 %d   燃 %d"%[r.end.grain_a,r.end.fuel_a])
	if not u.s.reports:u.body("首份实绩将在四月末生成。")
	u.btn("report/0","回到本月")

static func stock(u,r,live):
	var id=u.detail
	var s=u.s
	var c=u.c
	var name=u.hud.StockNames[u.hud.StockKeys.find(id)]
	u.heading=name+"明细"
	u.eyebrow="灯港可用  /  "+u.game.date().short
	u.row("当前"+name,str(s[id]),u.BURNT)
	if id!="materials_a":u.gauge(s[id],c.economy.max_morale if id=="morale" else c.economy.max_a,u.BURNT)
	u.row("本月期初  /  "+("预计期末" if live else "期末"),"%d  /  %d"%[r.opening[id],r.end[id]])
	if id in ["grain_a","fuel_a"]:
		var fuel=id=="fuel_a"
		var key="ac" if fuel else "ab"
		var lack=r.lack_fuel if fuel else r.lack_grain
		u.row("国内到货","%d 批"%r[key].shipped)
		u.row("北线交换","%+d 批"%(-r.trade.fuel if fuel else r.trade.grain))
		u.row("全城需求","%d 批"%(r.rates.heat if fuel else r.rates.food))
		u.row("本月缺口","%d 批"%lack,u.RUBY if lack else u.VERDE)
		u.rule()
		dispatch_route(u,key,r,live)
	elif id=="materials_a":
		u.row("当月已付工程及签约",str(r.spent))
		u.row("工厂产量",str(r.factory))
		u.body("建材在下令时一次付清。灯港当月无断供，工厂才产出建材。")
		u.btn("build","查看民用工程")
		u.btn("corps","查看工兵任务")
	else:
		u.body("正常供应时民心每月恢复 1。发生断供扣 12。紧急配给每月另扣 4，期间停止自然恢复。")
		u.row("连月断供","%d 个月"%s.shortage_streak)
		u.btn("policy","查看紧急配给")
	u.btn("ledger","查阅整个账本")
