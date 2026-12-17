extends RefCounted
static func trade(u):
	var s=u.s
	var c=u.c
	var g=u.game
	var t=u.report.trade
	u.heading="北汀铁路局"
	u.eyebrow="对外联络  /  "+("电报已通" if s.wire else "失联")
	if not s.wire:
		u.body("北岸没有回讯。只有旧驿道还能通行，曙光工兵团可前往镜山口查线。")
		u.btn("region/D","前往镜山口",true)
		return
	var place={"trade":"北汀车站","exchange":"谷物交易所","silo":"北汀粮栈"}.get(u.detail,"") if u.hud.controller.view=="E" else ""
	if u.detail=="train":place="北线班列"
	if place:
		u.heading=place
		u.eyebrow="北汀铁路局  /  "+(c.contracts[s.contract].name if s.contract else "尚未签约")
		if u.detail in ["trade","train"]:
			u.para("北行煤车在这里卸货，装上粮食后返回灯港。南北两段都通车后才能发运。",16,u.SUBTLE)
		elif u.detail=="exchange":
			u.para("北汀的粮商在这里议定价格与班次。由铁路局签押，最多往返六班。",16,u.SUBTLE)
		else:
			u.para("粮栈属于北汀，可按协议暂时取得经营权。每班回运四批粮，整批交收。",16,u.SUBTLE)
	if not s.contract:
		u.para("「我方可备回程粮车。请告第一班运煤车何时发车。」",20,u.SEPIA,u.POST)
		u.para("签署一份协议即获准修复北段。两段都通车后，次月才可发车。",16,u.SUBTLE)
		for id in c.contracts:
			var offer=c.contracts[id]
			u.rule()
			u.section(offer.name)
			u.row("每班","付 %d 燃料  ·  收 %d 粮"%[offer.price,c.train.grain])
			u.row("签约时支付","%d 建材"%offer.cost if offer.cost else "免付建材")
			u.btn("contract/"+id,"商谈"+offer.name,true,g.validate(id))
		if u.hud.controller.view=="E":u.pair("map","返回大陆图","close","暂缓回复")
		else:u.pair("visit/E","去北汀看看","close","暂缓回复")
		return
	var a=c.contracts[s.contract]
	var left=c.train.max-s.exchanges
	var ended=not s.result.is_empty() or left==0
	if not place:u.heading=a.name
	u.row("已交货 / 约定班次","%d  /  %d"%[s.exchanges,c.train.max],u.BURNT)
	u.gauge(s.exchanges,c.train.max,u.VERDE)
	u.row("每班交换","付 %d 燃料  ·  收 %d 粮"%[a.price,c.train.grain])
	if s.contract=="lease":
		u.row("北汀粮栈","临时经营" if s.lease_active else "经营权已归还",u.VERDE)
	if ended:u.para("协议已结束。北汀主权保持不变。",16,u.BURNT)
	elif t.ok:
		u.para("本月计划发车，回程粮食可用于本月消费。",16,u.VERDE)
	else:u.para("本班顺延。"+t.reason+"。",16,u.RUBY)
	if not ended:
		u.btn("cmd/stop" if s.auto_trade else "cmd/resume","暂停自动交换" if s.auto_trade else "恢复自动交换",not s.auto_trade)
		u.row("燃料保留量","%d 批"%s.reserve,u.BURNT)
		var ids=[]
		var captions=[]
		for amt in c.train.reserves:
			ids.append("reserve/"+str(amt))
			captions.append(str(amt)+" 批")
		u.choices(ids,captions,c.train.reserves.find(s.reserve))
		u.para("本地用煤和外运煤全部扣除后，至少还要剩下这些。粮仓也须装得下整批粮。",15,u.SUBTLE)
	u.rule()
	u.row("电报  /  修路许可","已联络  /  已获准",u.VERDE)
	u.row("南段  /  北段",("通车" if s.south else "损毁")+"  /  "+("通车" if s.north else "损毁"))
	if not s.north and not ended:u.btn("region/D","安排工兵修复北线",true)
	if u.hud.controller.view=="E":u.pair("map","返回大陆图","telegram","重读回电")
	else:u.pair("visit/E","进入北汀","telegram","重读回电")
	u.rule()
	u.section("交货记录")
	var no=true
	for j in range(s.reports.size()-1,-1,-1):
		var r=s.reports[j]
		if not r.trade.ok:continue
		no=false
		u.row(g.date(r.month).short,"粮 +%d   燃料 −%d"%[r.trade.grain,r.trade.fuel],u.VERDE)
	if no:u.para("尚未交货。",16,u.SUBTLE)
	u.row("粮栈所在国","北汀  ·  仅可查阅")

static func contract(u):
	var c=u.c
	var s=u.s
	var a=c.contracts[u.detail]
	u.eyebrow="北汀站  /  双方签押"
	u.heading=a.name
	u.para(a.note,19,u.SEPIA,u.POST)
	u.row("签约建材","%d  →  %d"%[s.materials_a,s.materials_a-a.cost])
	u.row("每班外运煤","%d 批"%a.price)
	u.row("每班回程粮","%d 批"%c.train.grain)
	u.row("最多往返","%d 班  ·  每月一班"%c.train.max)
	u.rule()
	u.body("签约后可修北段，本局不能改签。默认自动交换，随时可停运或调整煤炭保留量。")
	if u.detail=="lease":u.para("第六班交货或剧本结束时归还经营权。",15,u.BURNT)
	u.btn("cmd/"+u.detail,"签署"+a.name,true,u.game.validate(u.detail))
	u.btn("trade","返回谈判")

static func policy(u):
	u.heading="紧急配给"
	var s=u.s
	var c=u.c
	var r=u.report
	u.row("当前状态","配给中" if s.ration else "未启用",u.BURNT)
	u.body("每月少用 %d 粮，民心下降 %d 点，同时暂停自然恢复。以月结时的开关为准。"%[c.economy.ration_saves,c.economy.ration_loss])
	if s.result:
		u.para("本局已结束，可以回看历月记录。",16,u.SUBTLE)
		u.btn("statements","回看历月记录")
		return
	var trial=u.game.preview(not s.ration)
	u.rule()
	u.row("月末试算","当前   →   "+("解除后" if s.ration else "启用后"),u.BURNT)
	for key in ["grain_a","fuel_a","morale","shortage_streak"]:
		var color=u.SEPIA
		if r.end[key]!=trial.end[key]:
			color=u.VERDE if (trial.end[key]>r.end[key])!=(key=="shortage_streak") else u.RUBY
		u.row({"grain_a":"灯港存粮","fuel_a":"灯港存煤","morale":"民心","shortage_streak":"连续断供月数"}[key],"%d  →  %d"%[r.end[key],trial.end[key]],color)
	u.row("缺粮 / 缺煤","%d / %d  →  %d / %d"%[r.lack_grain,r.lack_fuel,trial.lack_grain,trial.lack_fuel])
	if trial.end.morale==0 or trial.end.shortage_streak>=c.economy.collapse_after:u.para("按调整后的计划，本月底将失守。",16,u.RUBY)
	if r.lack_fuel:u.para("配给仅节约粮食。煤炭紧张时可先暂停北线外运。",16,u.RUBY)
	u.btn("cmd/free" if s.ration else "cmd/rat","解除配给" if s.ration else "启用紧急配给",true)
	u.pair("forecast","查预报","trade","北线调度")
