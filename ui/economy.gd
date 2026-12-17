extends RefCounted
## All figures, line loads and offers are produced by the monthly solver.
const Borough=preload("res://ui/borough.gd")
const Net=preload("res://sim/network.gd")
const Directorate=preload("res://sim/dispatch.gd")
const Works=preload("res://sim/works.gd")
const FLOW_NAMES={"buy":"收储","household":"口粮供暖","factory":"工场","buffer":"补货","warehouse":"调库","relief":"救济"}

static func paint(u):
	var a=u.detail.split("/")
	var k=a[0]
	match u.page:
		"network":network(u)
		"route":route(u,k)
		"build":directory(u)
		"projects":projects(u,k)
		"supply":supply(u,k)
		"reserves":reserves(u,k,a[1])
		"manifest":manifest(u,k,a[1],a[2] if a.size()>2 else "")
		"ledger":accounts(u)
		"policy":policy(u)
		"stock":
			if k=="treasury":accounts(u)
			elif k=="morale":policy(u)
			else:stock(u,k)

static func offer(u,q):
	u.eyebrow=q.scope+"  /  签发"
	if q.cost or q.months:
		u.row("签发价","%d 镑"%q.cost,u.BURNT)
		u.row("可用国库","%d → %d 镑"%[u.s.treasury,u.s.treasury-q.cost])
	if q.months:
		var due=u.game.date(u.s.month+q.months-1)
		u.row("工期","%d 个月  ·  %s末"%( [q.months,due.short] ))
		u.row("竣工后维护","每月 %d 镑"%q.upkeep)
	if q.get("surcharge",0):u.para("当地供给紧张，报价已含 %d 镑加价。"%q.surcharge,15,u.RUBY)
	if q.get("path",[]).size()>1:
		u.para(("补给经 " if q.months else "预计经 ")+Net.describe(u.c,q.path),16,u.BURNT)
	if q.get("journey",q.get("path",[]))!=q.get("path",[]):u.para("移民经 "+Net.describe(u.c,q.journey),16)
	u.rule()
	u.body(q.effect)
	if q.error:u.para(q.error,16,u.RUBY)
	else:u.btn("send","签署调令" if not q.months else "签发开工令",true)
	u.btn("cancel","返回")

static func local_actions(u,k):
	var r=u.s.regions[k]
	if r.job:
		u.row(r.job.title,r.job.stall if r.job.stall else "在建 · 余 %d 个月"%r.job.left,u.RUBY if r.job.stall else u.BURNT)
	if r.owned:
		Borough.entry(u,k)
		u.pair("projects/"+k,"地方工程","supply/"+k,"市场与仓库",true)
	elif r.known:
		if not r.job:
			var q=u.game.quote("build",k,"camp")
			if not q.error:u.btn("plan/build/"+k+"/camp","设常驻营地   ·   %d 镑"%q.cost,true)
			else:u.para(q.error,15,u.RUBY)
		u.btn("projects/"+k,"查阅可用地块")

static func directory(u):
	var g=u.game
	u.eyebrow="工程局  /  区域与线路"
	u.pair("network","路网投资","policy","运输与配给")
	u.section("已纳管地区")
	for id in g.places("owned"):
		var r=u.s.regions[id]
		var title="城市" if r.city else "矿区" if id=="C" else "据点"
		var phase=r.job.title+"  ·  余 %d 月"%r.job.left if r.job else title
		u.btn("projects/"+id,"%s     %s"%[g.region_name(id),phase],not r.job.is_empty())
	var found=false
	for id in g.places("known"):
		if u.s.regions[id].owned:continue
		if not found:u.section("已勘明城址与营地")
		found=true
		u.btn("projects/"+id,g.region_name(id)+"    ·    "+u.c.regions[id].resource)
	u.rule()
	u.btn("choose/science","派科考队开辟新路")
	u.btn("guide","查看残图与线索")

static func job(u,k):
	var r=u.s.regions[k]
	if not r.job:return
	var j=r.job
	u.row(j.title,"还需 %d 月"%j.left,u.BURNT)
	u.gauge(j.span-j.left,j.span)
	if j.stall:u.para("停工  ·  "+j.stall,16,u.RUBY)
	u.row("已付%s"%("地方款" if j.private else "国库款"),"%d 镑"%j.paid)
	u.rule()

static func tender(u,k,key):
	var q=u.game.quote("build",k,key)
	var title=u.c.works[key].name
	if not q.error:
		u.btn("plan/build/"+k+"/"+key,"%s     %d 镑   ·   %d 月"%[title,q.cost,q.months],key=="camp")
	elif q.has("cost"):
		u.btn("plan/build/"+k+"/"+key,"%s    ·    需 %d 镑"%[title,q.cost])
	else:
		u.row(title,"暂不可建")
		u.para(q.error,15,u.RUBY)

static func projects(u,k):
	var r=u.s.regions[k]
	u.eyebrow="地方承包  /  "+u.c.regions[k].role
	u.heading=u.game.region_name(k)+"工程"
	u.pair("visit/"+k,"查看实景","locate/"+k,"地图定位")
	Borough.entry(u,k)
	job(u,k)
	if r.owned:
		u.pair("supply/"+k,"地方市场","network","路网投资")
	else:
		u.para("勘查只确认资源。建成常驻营地并接通补给后，才会扩大疆界。",16)
	if not r.job:
		u.section("可投工程")
		var available=0
		for work in Works.available(u.s,u.c,k):
			if work in r.built:continue
			tender(u,k,work)
			available+=1
		if not available:u.body("这里的公共设施已经齐备。")
	if r.built:
		u.rule()
		u.section("已竣工")
		for id in r.built:
			if not u.c.works.has(id):continue
			var p=u.c.works[id]
			u.row(p.name,"月维护 %d 镑"%p.maint,u.BURNT)
			if id in ["granary","bunker"]:u.btn("reserves/"+k+("/coal" if id=="bunker" else "/food"),"管理"+p.name)
	u.btn("build","所有地区")

static func supply(u,k):
	var name=u.game.region_name(k)
	var a=u.s.regions[k]
	var r=u.report.regions[k]
	u.heading=name+"市场"
	u.eyebrow="地方账  /  本月试算"
	u.choices(["reserves/"+k+"/food","reserves/"+k+"/coal"],["国家粮库","国家煤库"],-1)
	if r.shortage:u.para("预计仍缺 %d 批民生用货，居民可能外迁。"%r.shortage,16,u.RUBY)
	elif r.stopped:u.para("工场燃料尚缺 %d 批，预计停产减税。"%r.stopped,16,u.RUBY)
	else:u.row("本月供给","可满足",u.VERDE)
	var f=r.goods.food
	var c=r.goods.coal
	u.table_line(["民间","口粮","煤炭"],u.BURNT)
	u.table_line(["现有",a.stock.food,a.stock.coal])
	u.table_line(["本月将产",f.produced,c.produced])
	u.table_line(["居民所需",f.basic,c.basic])
	u.table_line(["工场所需",f.factory,c.factory])
	u.table_line(["开仓救济",f.released,c.released])
	u.table_line(["两库收储",f.bought,c.bought])
	u.table_line(["月末结余",f.stock,c.stock],u.BURNT)
	u.table_line(["民间仓容",f.capacity,c.capacity])
	u.table_line(["超容损耗",f.spoiled,c.spoiled])
	u.table_line(["市场估价",u.c.markets.prices[f.price],u.c.markets.prices[c.price]])
	u.row("地方税","%d 镑"%r.tax)
	u.pair("projects/"+k,"地方工程","policy","救援与配给")
	u.rule()
	u.section("跨区往来")
	flows(u,u.report,k)
	u.btn("region/"+k,"返回地区")

static func stock(u,k):
	var m=u.c.markets
	u.heading=m.goods[k].name+"调度"
	u.eyebrow="全境盘点  /  民间与国家分库"
	u.choices(["stock/food","stock/coal"],["粮食","煤炭"],int(k=="coal"))
	u.table_line(["地区","民间","国储","月缺","估价"],u.BURNT)
	for id in u.report.regions:
		var a=u.s.regions[id]
		var b=u.report.regions[id].goods[k]
		u.table_line([u.game.region_name(id),a.stock[k],a.reserve[k],b.missing+b.stopped,m.prices[b.price]],u.RUBY if b.missing else u.SEPIA)
	u.btn("policy","供给优先与紧急配给")
	u.section("选址储备")
	for id in u.report.regions:
		var a=u.s.regions[id]
		var cap=Directorate.capacity(u.s,u.c,id,k)
		var txt="建库" if not cap else "%d / %d 批  ·  "%[a.reserve[k],cap]+m.release[a.policy[k].auto]
		u.btn("reserves/"+id+"/"+k,u.game.region_name(id)+"    "+txt)
	u.para("民间库存由商人调配。国家仓库的物资需要开仓或签发调令，调往外地仍要有运力。",16)
	u.btn("ledger","查阅总账")

static func reserves(u,k,item):
	var m=u.c.markets
	var good=m.goods[item]
	var a=u.s.regions[k]
	var b=u.report.regions[k].goods[item]
	var cur=a.policy[item]
	var total=Directorate.capacity(u.s,u.c,k,item)
	var remaining=a.reserve[item]-Directorate.requested(u.s,k,item)
	var token=k+"/"+item
	u.eyebrow=u.game.region_name(k)+"  /  国家储备"
	u.heading=u.c.works[good.store].name
	u.choices(["reserves/"+k+"/food","reserves/"+k+"/coal"],["粮库","煤库"],int(item=="coal"))
	if not total:
		u.para("还没有设立国储。当地有 %d 批民间%s，按市价交易。"%[a.stock[item],good.name],17)
		if a.job:job(u,k)
		else:tender(u,k,good.store)
		u.btn("projects/"+k,"查看其他工程")
		u.btn("stock/"+item,"查看其他地区")
		return
	u.row("在库 / 库容","%d / %d 批"%[a.reserve[item],total],u.BURNT)
	u.gauge(a.reserve[item],total)
	u.row("预计收储","%d 批   ·   %d 镑"%[b.bought,b.cost])
	u.row("预计自动开仓","%d 批"%b.released,u.BURNT if b.released else u.SEPIA)
	u.row("预计月末结存","%d 批"%b.reserve)
	if remaining:
		var count=mini(remaining,Directorate.civil_capacity(u.s,u.c,k,item)-a.stock[item])
		if count>0:u.pair("plan/open/"+token+"/"+str(mini(count,3)),"开仓 %d 批"%mini(count,3),"manifest/"+token,"异地调拨")
		else:u.btn("manifest/"+token,"异地调拨")
	if remaining!=a.reserve[item]:u.btn("do/revoke/"+token,"撤回已签发的调拨单")
	u.row("收储目标","%d 批"%cur.target)
	var ids=[]
	var labels=[]
	for n in m.targets:
		if n>total:continue
		ids.append("do/target/"+token+"/"+str(n))
		labels.append(str(n))
	u.choices(ids,labels,m.targets.find(cur.target))
	u.row("每月预算","%d 镑"%cur.budget)
	ids=[]
	labels=[]
	for n in m.limits:
		ids.append("do/budget/"+token+"/"+str(n))
		labels.append(str(n))
	u.choices(ids,labels,m.limits.find(cur.budget))
	u.row("自动开仓",m.release[cur.auto])
	ids=[]
	for n in 3:ids.append("do/release/"+token+"/"+str(n))
	u.choices(ids,m.release,cur.auto)
	u.para("先保居民和工场，再按预算收储可售余量。开仓当月不会买回。保生产包含居民优先救济。",15,u.SUBTLE)
	u.pair("supply/"+k,"本地市场","stock/"+item,"各地库存")

static func manifest(u,k,item,dest):
	var m=u.c.markets
	var free=u.s.regions[k].reserve[item]-Directorate.requested(u.s,k,item)
	var token=k+"/"+item
	u.eyebrow="调拨令  /  "+m.goods[item].name
	u.row("出库",u.game.region_name(k)+"  ·  可调 %d 批"%free)
	if dest:
		u.row("目的地",u.game.region_name(dest))
		var via=Net.search(u.report.net,k,dest)
		if via.ok:u.para("常规交易后余量最多 %d 批。调令将优先占用运力。"%Net.room(via.path,u.report.net),15,u.BURNT)
		var labels=[]
		var ids=[]
		for mode in ["relief","reserve"]:
			if mode=="reserve" and not Directorate.capacity(u.s,u.c,dest,item):continue
			u.section("直送民用" if mode=="relief" else "转入国储")
			ids=[]
			labels=[]
			for n in [1,3,6,12,free]:
				if n>free or n==0 or str(n) in labels:continue
				ids.append("plan/transfer/"+token+"/"+str(n)+"/"+dest+"/"+mode)
				labels.append(str(n))
			if ids:u.choices(ids,labels,-1)
		u.btn("manifest/"+token,"更换目的地")
	else:
		for id in u.report.regions:
			if k==id:continue
			u.btn("manifest/"+token+"/"+id,"发往"+u.game.region_name(id))
	u.btn("reserves/"+token,"返回出库地")

static func flows(u,r,k="",key=""):
	var found=false
	for e in r.flows:
		if k and k!=e.src and k!=e.dest:continue
		if key and key not in e.path:continue
		found=true
		var desc=u.game.region_name(e.src)+(" → "+u.game.region_name(e.dest) if e.src!=e.dest else " · 本地")
		var cargo="%d 批%s"%[e.amount,u.c.markets.goods[e.good].short]
		u.row(desc,cargo+"   "+FLOW_NAMES[e.mode],u.BURNT)
		var road=Net.route_names(u.c,e.path)
		if e.cost:road+="  ·  支出 %d 镑"%e.cost
		if road:u.para(road,15,u.SUBTLE)
	if not found:u.para("本月没有调货。",16,u.SUBTLE)

static func network(u):
	u.eyebrow="运输署  /  共享运力"
	u.pair("policy","优先级与配给","layers","在图上查看")
	u.para("每段的两个方向共用运力。居民与产业用货、国储调拨、陆军调动都会占用同一条路。",16)
	for type in ["rail","river","road"]:
		u.section({"rail":"铁路","river":"内河","road":"陆路"}[type])
		for key in u.report.net:
			var e=u.report.net[key]
			if u.c.routes[key].mode!=type:continue
			if not e.held and not (e.charted or key=="gd"):continue
			var msg=e.reason if e.reason else "%d / %d"%[e.used,e.cap]
			u.btn("route/"+key,u.c.routes[key].name+"     "+msg,e.held and not e.cap)
	u.btn("build","各地工程")

static func route(u,k):
	var g=u.game
	var s=g.s
	var e=u.report.net[k]
	var a=g.region_name(e.a)
	var b=g.region_name(e.b)
	var name=u.c.routes[k].name
	u.heading=name
	u.eyebrow=a+"  /  "+b
	u.row("通行方式","便桥" if e.temporary else "公路" if s.links.get(k)=="pave" else u.c.modes[e.mode])
	u.row("人员","可通过" if e.foot else "中断")
	if e.reason:u.para(e.reason,16,u.RUBY)
	if e.charted:
		u.row("已用 / 总运力","%d / %d 批"%[e.used,e.cap])
		if e.cap:u.gauge(e.used,e.cap)
		if e.army:u.row("其中陆军征用","%d 批"%e.army)
		if e.temporary:u.row("便桥有效至",g.date(s.pontoons[k]).short+"末")
	else:u.para("沿路调查尚未完成，暂不安排常规货运。",16)
	var hazard=Net.incident(s,g.c,k)
	if hazard or (k=="gd" and not s.regions.G.built.has("bridge")):
		if not e.temporary:
			if s.teams.army.job:u.btn("teams/army","查看陆军调动")
			elif s.teams.army.at in [e.a,e.b]:u.btn("plan/pontoon/"+k,"架设便桥",true)
			else:
				var bank="G" if k=="gd" else e.b
				u.btn("plan/move/"+bank+"/army","派陆军进驻"+g.region_name(bank),true)
		if k=="gd":
			if s.regions.G.known:u.btn("projects/G","长桥坪永久桥工程")
			else:u.btn("locate/G","前往长桥坪")
		elif hazard:
			u.row("最迟恢复",g.date(hazard.month+hazard.span).short)
			tender(u,k,"repair")
	u.pair("locate/"+e.a,"前往"+a,"locate/"+e.b,"前往"+b)
	if e.held:
		if e.cap and not s.hires.has(k):u.btn("plan/hire/"+k,"应急征用   ·   本月增加 %d 批"%u.c.markets.boost)
		if e.mode=="road" and not e.temporary:
			if not k in s.links:tender(u,k,"pave")
			if k+"x" in u.c.routes and not k+"x" in s.links:tender(u,k,"rail")
		if e.mode=="rail" and s.links.get(k)!="signal":tender(u,k,"signal")
		u.btn("plan/halt/"+k,"恢复本线货运" if k in s.halts else "暂停本线货运")
		u.rule()
		u.section("已排货物")
		flows(u,u.report,"",k)
	u.btn("network","全部线路")

static func policy(u):
	var g=u.game
	var s=u.s
	u.eyebrow="调度署  /  民生与征运"
	u.heading="供给与配给"
	u.row("民心","%d / 100"%s.morale)
	u.gauge(s.morale,100,u.VERDE)
	u.para("半数及以上人口所在地区连续三个月民生断供，或民心归零，南岸将失守。工场停产单独记账。",15,u.RUBY)
	u.row("全国连续断供","%d / %d 月"%[s.streak,u.c.economy.collapse_after])
	u.btn("plan/ration","解除紧急配给" if s.ration else "紧急配给   ·   每月民心 −%d"%u.c.economy.ration_loss,true)
	u.section("优先运输的货物")
	u.choices(["do/commodity/food","do/commodity/coal"],["粮食优先","煤炭优先"],int(s.first=="coal"))
	u.section("优先供给地区")
	u.btn("do/priority/","恢复常规顺序",not s.priority)
	var ids=[]
	var labels=[]
	for id in g.places("owned"):
		ids.append("do/priority/"+id)
		labels.append(g.region_name(id))
		if ids.size()==3:
			u.choices(ids,labels,ids.find("do/priority/"+s.priority))
			ids=[]
			labels=[]
	if ids:u.choices(ids,labels,ids.find("do/priority/"+s.priority))
	u.pair("network","线路征用","ledger","查阅总账")

static func accounts(u):
	var main=u.hud.controller
	var g=main.game
	var cursor=main.selected_ledger if u.page=="ledger" else 0
	var past=cursor>=1 and cursor<=g.reports.size()
	var r=g.reports[cursor-1] if past else u.report
	u.heading="国家账簿"
	u.eyebrow=g.date(r.month).short+"  /  "+("已结账" if past or g.s.result else "月末试算")
	if g.reports:
		var last=g.reports.size()
		var prev=maxi(1,cursor-1) if past else last
		var following=cursor+1 if past and cursor<last else 0
		u.choices(["report/"+str(prev),"report/0","report/"+str(following)],["上月","本月","下月" if following else "最新"],1 if not past else -1)
	u.table_line(["国库","月初","增减","月末"],u.BURNT)
	u.table_line(["镑",r.opening,"%+d"%r.delta,r.closing])
	u.row("地方税收","+%d 镑"%r.tax,u.VERDE)
	u.row("本月签发","−%d 镑"%r.cost)
	u.row("行政、驻军与旧铁路","−%d 镑"%r.base)
	u.row("新增设施维护","−%d 镑"%r.maint)
	u.row("科研拨款","−%d 镑"%r.research)
	u.row("国家收储","−%d 镑"%r.purchase)
	u.pair("stock/food","现有粮食","stock/coal","现有煤炭")
	u.pair("network","线路与运力","policy","调度与配给")
	u.section("地方分账")
	u.table_line(["地区","税","缺粮","缺煤","停产"],u.BURNT)
	for k in r.regions:
		var a=r.regions[k]
		u.table_line([g.region_name(k),a.tax,a.goods.food.missing,a.goods.coal.missing,a.stopped],u.RUBY if a.shortage else u.SEPIA)
	for k in r.regions:u.btn("supply/"+k,"查阅"+g.region_name(k)+"当前市场")
	if r.expenses:
		u.rule()
		u.section("签发记录")
		for line in r.expenses:u.row(line.text,"−%d 镑"%line.cost)
	u.rule()
	u.section("本月货单")
	flows(u,r)
	u.btn("events","查阅署中纪事")
