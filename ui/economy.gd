extends RefCounted
## All figures, line loads and offers are produced by the monthly solver.
const Relief=preload("res://ui/relief.gd")
const Office=preload("res://ui/directorate.gd")
const Borough=preload("res://ui/borough.gd")
const Net=preload("res://sim/network.gd")
const Directorate=preload("res://sim/dispatch.gd")
const Works=preload("res://sim/works.gd")
const FLOW_NAMES={"buy":"收储","household":"口粮供暖","factory":"工场","buffer":"补货","warehouse":"调库","relief":"救济"}

static func paint(u):
	var a=u.detail.split("/")
	var k=a[0]
	match u.page:
		"network":Office.network(u)
		"route":route(u,k)
		"build":Office.active_assets(u)
		"projects":projects(u,k)
		"supply":supply(u,k)
		"reserves":reserves(u,k,a[1])
		"manifest":manifest(u,k,a[1],a[2] if a.size()>2 else "")
		"policy":Relief.policy(u)
		"stock":Relief.warehouses(u,"coal" if k=="coal" else "food")

static func offer(u,q):
	u.eyebrow=q.scope+"  /  签发"
	if q.has("route"):
		for i in q.route.stages.size():
			var stage=q.route.stages[i]
			u.row(u.Hall.roman(i+1)+"    "+u.c.tech[stage.key].name,"%d 个月  ·  %d 镑"%[stage.months,stage.cost])
		u.row("按现有科考资料估算","共 %d 个月  ·  %d 镑"%[q.route.months,q.route.cost],u.BURNT)
		if u.s.academy.main and u.s.academy.main!=q.route.path[0]:
			u.para("现有课题暂停，原研究安排将由这条路线替代。",16,u.RUBY)
		elif u.s.academy.queue and not u.s.academy.queue.all(func(id):return id in q.route.path):
			u.para("这份批令将替换原有的后续课题。",16,u.RUBY)
		u.body(q.effect)
		u.btn("send","批准这条研究路线",true)
		u.btn("cancel","再想一想")
		return
	var order=u.hud.controller.draft
	if not q.error and order.op in ["halt","mothball"]:
		var v=u.game.trial(order.op+"/"+order.id+"/"+order.arg).after
		u.row("月底国库","%d → %d 镑"%[u.report.closing,v.closing],u.BURNT)
		u.row("民生缺粮","%d → %d 批"%[u.report.missing.food,v.missing.food])
		u.row("民生缺煤","%d → %d 批"%[u.report.missing.coal,v.missing.coal])
		u.row("工业停工","%d → %d 批"%[u.report.stopped,v.stopped])
	if q.get("slot","").begins_with("block"):u.row("动工地块",u.Hall.roman(q.extra.lot+1)+" 号街区")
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
		var need=u.c.works[key].get("requires","")
		if need and need not in u.s.learned:
			u.btn("research/"+need,title+"     ·     研究"+u.c.tech[need].name)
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
	if cur.get("idle",false):
		u.para("仓库封存期间不收储。原定目标 %d 批，每月预算 %d 镑。"%[cur.target,cur.budget],17,u.BURNT)
		u.btn("plan/mothball/"+token,"启用仓库",true)
		u.pair("supply/"+k,"本地市场","stock/"+item,"各地库存")
		return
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
	if not a.reserve[item]:
		var idle=u.game.quote("mothball",k,item)
		if not idle.error:u.btn("plan/mothball/"+token,"封存空库    ·    每月省 %d 镑"%(-idle.maint_delta))
		else:u.para(idle.error,15,u.SUBTLE)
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
		var closure=g.quote("halt",k)
		if closure.get("maint_delta",0):u.row("恢复月维护" if k in s.halts else "停运减免维护","%d 镑"%absi(closure.maint_delta))
		u.btn("plan/halt/"+k,"恢复本线货运" if k in s.halts else "暂停本线货运")
		u.rule()
		u.section("已排货物")
		flows(u,u.report,"",k)
	u.btn("network","全部线路")
