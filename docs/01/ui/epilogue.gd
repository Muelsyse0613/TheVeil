extends RefCounted
## Every figure in the epilogue traces back to a closed month.
static func clocks(u):
	var center=Vector2(u.x+u.w*.5,u.y+50)
	for i in [-1,1]:
		var pos=center+Vector2(i*u.w*.243,0)
		u.line(center,pos,u.BURNT,1.2)
		u.disk(pos,46,u.BAR)
		u.disk(pos,40,Color("dfcfab"))
		u.ring(pos,45,u.BURNT,2)
		u.ring(pos,41,u.STROKE,1)
		for j in 60:
			var v=Vector2.from_angle(j*TAU/60.)
			u.line(pos+v*38,pos+v*(32 if j%5==0 else 35),u.TYPE,1.7 if j%5==0 else .65)
		u.line(pos,pos+Vector2.from_angle(-2.94)*20,u.TYPE,3.6)
		u.line(pos,pos+Vector2.from_angle(-.46)*31,u.TYPE,2.1)
		u.disk(pos,3.5,u.TYPE)
		u.label(Rect2(pos.x-55,pos.y+46,110,33),"灯港站" if i<0 else "北汀站",16,u.BURNT,u.SERIF,1)
	u.diamond(center,5,u.BURNT)
	u.y+=139

static func paint(u):
	var s=u.s
	var c=u.c
	var g=u.game
	var result=s.result
	if not result:return
	u.eyebrow="天幕 %d  /  %s末  ·  第 %d 月"%[s.seed,g.date().short,s.month]
	u.heading=c.results[result]
	var lost=result=="collapse"
	var win=result=="reconnected"
	var a={"ab":0,"ac":0,"grain":0,"fuel":0,"bad":0,"rat":0,"stored":0,"idle":0,"b":0,"c":0,"busy":0}
	var first={}
	for r in s.reports:
		if r.shortage_units:
			a.bad+=1
			if first.is_empty():first=r
		a.grain+=r.trade.grain
		a.fuel+=r.trade.fuel
		a.rat+=int(r.ration)
		a.b+=r.ab.shipped
		a.c+=r.ac.shipped
		a.busy+=int(r.busy)
		a.stored+=r.ab.lost+r.ac.lost
		for k in ["ab","ac"]:
			if r[k].reason=="铁路运力已用尽":a[k]+=1
	if win:
		clocks(u)
		u.para("北汀站来电。两地站钟已照同一份时刻表校准。",19,u.SEPIA,u.POST)
	elif lost:
		u.para("民心耗尽，最后一班值勤人员离开了车站。" if not s.morale else "连续两个月无法满足居民需求，灯港移交了调度权。",19,u.RUBY,u.POST)
	else:
		u.para("又是一年收获季。北线没有形成常态往来，灯港依旧亮着灯。",19,u.SEPIA,u.POST)
	u.row("北线交货","%d 班    粮 +%d   燃料 −%d"%[s.exchanges,a.grain,a.fuel],u.BURNT)
	u.row("民心  /  断供","%d  /  %d 个月"%[s.morale,a.bad])
	u.row("期末粮 / 燃料 / 建材","%d  /  %d  /  %d"%[s.grain_a,s.fuel_a,s.materials_a])
	u.pair("close","回看地图","statements","逐月复盘",true)
	u.pair("restart/"+str(s.seed),"原天幕重试","new","更换天幕")
	u.btn("save","读取存档")
	u.rule()
	if first:
		u.section("第一次断供")
		u.row(g.date(first.month).short,"缺粮 %d  ·  缺燃料 %d"%[first.lack_grain,first.lack_fuel],u.RUBY)
		if first.lack_grain:
			if not first.ration:u.body("提前启用配给每月可留 %d 粮，代价是民心下降。"%c.economy.ration_saves)
			elif first.ab.reason=="铁路运力已用尽":u.body("穗谷有粮滞留。下次可优先扩建货站，在入冬前把粮运到灯港。")
			else:u.body("配给仍不足以消除缺口。可在照度较好的月份增加净产粮，或为北线班列预留燃料。")
		if first.lack_fuel:
			if first.busy:u.body("那时工兵占用了煤运车皮，调整出勤月份能为灯港留出运力。")
			else:u.body("可提早修缮供热管网，或者提高北线外贸的燃料保留量。")
		u.btn("report/"+str(first.month),"回看首次断供的月报")
		u.rule()
	u.section("谁承担了代价")
	u.row("穗谷在国内供粮","%d 批"%a.b)
	u.row("铁松岭在国内供煤","%d 批"%a.c)
	u.row("工兵占用煤运","%d 批次运力"%(a.busy*c.economy.corps_cost))
	u.row("产地满仓损失","%d 批"%a.stored)
	u.row("灯港执行配给","%d 月   扣除 %d 民心"%[a.rat,a.rat*c.economy.ration_loss])
	var line="ab" if a.ab>=a.ac else "ac"
	if a.ab==a.ac:
		u.para("两条国内线路各有 %d 个月满载且仍有货滞留。"%a.ab,16)
	else:
		u.para("最紧张的是%s。%d 个月运力用尽，产地仍有余货。"%[c.routes[line].name,a[line]],16,u.BURNT)
	if s.contract=="lease":u.para("北汀粮栈经营权已经归还。",16,u.VERDE)
	u.rule()
	u.section("观测与工程")
	u.row("最终观测能力",c.veil.forecast[s.forecast])
	for ev in s.events:
		if ev.source=="天文台":u.para(g.date(ev.month).short+"  "+ev.text,15,u.SEPIA)
	for id in c.projects:
		var k=s.finished.get(id,0)
		var left=s[c.projects[id].crew]
		u.row(c.projects[id].name,g.date(k).short+"竣工" if k else ("未完工" if left.get("id")==id else "未动工"),u.VERDE if k else u.SUBTLE)
	u.rule()
	u.section("下一次")
	if win:
		u.body("也可以把工兵占用的车皮留给运煤，依靠温室、货站和供热改造独立过冬。")
	elif not s.north:u.body("查线后先回收底片，再根据预报告警安排修路或本地投资。北线尚需双方许可和两段通车。")
	else:u.body("下一次浓幕前，比较暂停外运、保留更多煤和短期配给的不同代价。")
	u.btn("restart/"+str(s.seed),"用同一片天幕再试",true)

