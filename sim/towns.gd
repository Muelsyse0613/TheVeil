extends RefCounted
## City charter, control of land and the two independent construction ledgers.
const Net=preload("res://sim/network.gd")
const Parcels=preload("res://sim/parcels.gd")
const People=preload("res://sim/people.gd")
const ACTIONS=["found","recognize","defer","govern","focus","quay","street","wing","zone","withdraw","hold","unhold"]
const STREETS=Parcels.KINDS

static func register(s,c):
	for k in s.regions:
		var r=s.regions[k]
		r.lots={}
		r.deeds={}
		r.plan={}
		r.sequence=[] # JSON object keys can be sorted, planning priority cannot.
		r.held=[]
		r.reserved=0
		r.private_job={}
		r.civic={"mode":"guide","kind":"","purse":0,"spent":0,"since":0,"settled":0,
			"petition":0,"defer":0,"homes":c.towns.housing.get(k,0),"jobs":c.towns.jobs.get(k,0),"origin":""}
	People.register(s,c)

static func count(s)->int:
	var total=0
	for r in s.regions.values():total+=r.pop
	return total

static func room(c,r)->int:return People.room(c,r)

static func employment(c,r)->int:return People.staff(c,r).jobs

static func shop_limit(c,r)->int:return People.shop_limit(c,r)

static func can_leave(s,c,k)->int:
	var r=s.regions[k]
	return maxi(0,r.pop-r.reserved-c.towns.leave.get(k,1)) if r.city else 0

static func pending(s,k)->bool:
	var r=s.regions[k]
	return r.civic.petition>0 and not r.city and r.civic.defer<=s.month and r.job.get("id","")!="town"

static func quote(s,c,op,k,arg,opt)->Dictionary:
	if k not in c.towns.sites or not s.regions[k].owned:return {"error":"城址须先设营并接通补给。"}
	var r=s.regions[k]
	var civ=r.civic
	var title=c.regions[k].name
	var t=c.towns
	var q={"error":"","scope":title,"at":k,"target":k,"cost":0,"upkeep":0,"months":0,"effect":"","private":false}
	if op in Parcels.ACTIONS:
		if not r.city:return {"error":"须先设镇，再规划用地。"}
		return Parcels.quote(s,c,k,op,arg,opt)
	if op in ["govern","focus"] and not r.city:return {"error":"此地还没有设镇。"}
	match op:
		"govern":
			if not arg in t.modes or arg==civ.mode:return {"error":"管理办法没有变化。"}
			q.title=title+"改为"+t.modes[arg]
			return q
		"focus":
			if civ.mode!="guide" or not arg in t.kinds or arg==civ.kind:return {"error":"请在指导模式下另选发展方向。"}
			q.title=title+"发展"+t.kinds[arg].name
			return q
		"defer":
			if not pending(s,k):return {"error":"没有待办的设镇申请。"}
			q.title=title+"暂缓设镇"
			q.effect="煤井照常出煤。可随时批准，%d 个月后再次提醒。"%t.defer
			return q
	if r.job:return {"error":title+"的承包商正在"+r.job.title+"。"}
	var net=Net.edges(s,c,false)
	var route=Net.search(net,"A",k,"supply")
	if not route.ok:return {"error":"市政工程需要接通大宗补给。"}
	q.path=route.places
	q.routes=route.path
	match op:
		"found":
			if r.city or not k in t.found:return {"error":"此处无法再建一座新城。"}
			var src=opt.get("source","")
			var n=opt.get("n",0)
			var tier=opt.get("tier",-1)
			if not arg in t.kinds:return {"error":"请选择城镇的发展方向。"}
			if not src is String or not src in s.regions or src==k or not s.regions[src].city:return {"error":"请选择移民的原居城市。"}
			if not tier is int or tier<0 or tier>=t.tiers.size():return {"error":"请选择投资规模。"}
			if not n is int or not n in t.settlers:return {"error":"请选择移民人数。"}
			if n>can_leave(s,c,src):return {"error":"%s目前最多可迁出 %d 人。"%[c.regions[src].name,can_leave(s,c,src)]}
			var journey=Net.search(net,src,k,"supply")
			if not journey.ok:return {"error":"移民来源地与新城之间的大宗交通中断。"}
			var grant=t.tiers[tier]
			q.id="town"
			q.cost=c.works.town.cost+grant.cost+ceili(t.per_settler*n/100.0)
			q.months=c.works.town.months+grant.months
			q.title=title+"设市令"
			q.journey=journey.places
			q.extra={"source":src,"n":n,"kind":arg,"homes":n+grant.homes,"capital":grant.capital}
			q.effect="%s将迁出 %d 人，交付当月末入籍。建成时可住 %d 人，地方营建金 %d 镑。%s"%[
				c.regions[src].name,n,n+grant.homes,grant.capital,t.kinds[arg].focus]
		"recognize":
			if r.city or not k in t.applications or not civ.petition:return {"error":"尚未收到设镇申请。"}
			var data=t.applications[k]
			q.id="town"
			q.title="准设"+title+"镇"
			q.months=data.works
			q.cost=data.cost
			q.effect="保留谷底现有居民和山上煤井，增设市政厅、车站与住屋，开放地方自治。"
			q.extra={"source":"","n":0,"kind":"industry","homes":maxi(r.civic.homes,r.pop+100),"capital":t.tiers[1].capital}
		_:return {"error":"未知城务。"}
	q.surcharge=ceili(q.cost*c.markets.poor_surcharge*.01) if r.lack else 0
	q.cost+=q.surcharge
	q.upkeep=c.works[q.id].maint
	return q

static func issue(s,c,op,k,arg,q):
	var r=s.regions[k]
	match op:
		"govern":r.civic.mode=arg
		"focus":r.civic.kind=arg
		"zone","withdraw","hold","unhold","quay","street","wing":Parcels.issue(r,arg,q)
		"defer":r.civic.defer=s.month+c.towns.defer
		"found":s.regions[q.extra.source].reserved+=q.extra.n

static func move(s,report,a,b,n,reason):
	s.regions[a].pop-=n
	s.regions[b].pop+=n
	report.migration.append({"from":a,"to":b,"amount":n,"reason":reason})

static func complete(s,c,k,job,report):
	var r=s.regions[k]
	var x=job.extra
	if job.id=="town":
		if x.source:
			s.regions[x.source].reserved-=x.n
			move(s,report,x.source,k,x.n,"建城")
		r.city=true
		if not s.flags.has("founded"):s.flags.founded=s.month
		r.built.town=s.month
		r.civic.since=s.month
		r.civic.petition=0
		r.civic.kind=x.kind
		r.civic.origin=x.source
		r.civic.homes=x.homes
		r.civic.purse=x.capital
		if x.source:
			r.civic.jobs=ceili(r.pop*c.people.labor_percent/100.0)+c.towns.founder_jobs
	else:Parcels.finish(s,r,job)

# Information is evaluated once for a whole town, after both handovers and
# migration. No member of the council can promise labor twice.
static func needs(s,c,k,local,prospects:=0)->Dictionary:
	var r=s.regions[k]
	var staff=People.staff(c,r)
	var homes=staff.homes-r.pop
	var idle=staff.jobless+prospects
	var shops=r.lots.values().count("market")
	var stores=r.lots.values().count("store")
	var fuel=r.stock.coal
	for job in [r.private_job,r.job]:
		for id in Parcels.ids(job):
			var b=People.benefit(c,c.parcels[k][id].zone,job.id)
			homes+=b.homes
			idle-=b.need
			fuel-=b.coal
			shops+=int(job.id=="market")
			stores+=int(job.id=="store")
	var result={}
	if homes>=People.demand(s,c,k) and homes>=0:result.house="空屋和在建住宅够用，尚无更多迁入需求"
	if shops>=shop_limit(c,r):result.market="本地客源不足以支撑更多商栈"
	var full=false
	var traffic=0
	for bill in local.goods.values():
		full=full or bill.get("spoiled",0)>0 or bill.start>=bill.capacity-1
		traffic+=bill.inbound+bill.outbound
	if stores>=3 or (not full and traffic<8+stores*8):result.store="仓容与转运量尚有余裕"
	if local.stopped or fuel<c.people.lots.workshop.coal:result.workshop="现有供煤不足以另开工坊"
	for tag in ["market","store","workshop"]:
		if idle*2<c.people.lots[tag].need:result[tag]="可雇工人不足所需的一半"
	return result

static func next_plot(s,c,k,local,bank,report)->Dictionary:
	var r=s.regions[k]
	var plots=c.parcels.get(k,{})
	var waiting=needs(s,c,k,local)
	var guided=waiting
	if r.sequence and r.plan.values().any(func(t):return t!="house"):
		var forecast=People.prospects(s,c,k,c.people.lots.workshop.need,report)
		if forecast:guided=needs(s,c,k,local,forecast)
	var purse=r.civic.purse
	var wish={}
	for id in r.sequence:
		var tag=r.plan[id]
		if not Parcels.connected(plots[id],r):
			bank.skipped[id]=Parcels.link_label(c,k,id)
		elif tag in guided:bank.skipped[id]=guided[tag]
		else:
			var q=Parcels.price(c,r,[id],tag)
			if purse>=q.cost:return q
			bank.skipped[id]="营建金还缺 %d 镑"%(q.cost-purse)
		if not bank.reason:bank.reason=bank.skipped[id]
	var focus=r.civic.kind if r.civic.kind else c.regions[k].kind
	var best=-10000
	var free=0
	var order=plots.keys()
	order.sort()
	for id in order:
		if Parcels.status(r,id)!="free":continue
		free+=1
		var plot=plots[id]
		if not Parcels.connected(plot,r):continue
		for tag in STREETS:
			if tag in waiting:continue
			var cost=c.works[tag].cost+c.towns.district_fee[plot.zone]
			if cost>purse:
				if not bank.reason:bank.reason="筹办%s，还缺 %d 镑"%[c.works[tag].name,cost-purse]
				continue
			var score={"house":60,"market":36,"store":29,"workshop":23}[tag]-cost
			if tag=={"farm":"store","industry":"workshop","transfer":"market"}[focus]:score+=13
			if plot.zone=={"house":"west","market":"east","store":"river","workshop":"east"}[tag]:score+=9
			if id==c.towns.quay.get(k,""):score-=6
			for near in plot.adj:
				if near in r.lots:score+=2
			if score>best:
				best=score
				wish={"id":id,"kind":tag}
	if wish:return Parcels.price(c,r,[wish.id],wish.kind)
	if not bank.reason:bank.reason="用地已满或全数保留" if not free else "本地住房、就业与周转暂时够用"
	return {}

static func private_finish(s,c,report,k):
	var r=s.regions[k]
	var civ=r.civic
	var local=report.regions[k]
	var connected=Net.search(report.net,"A",k,"supply").ok
	var bank={"opening":civ.purse,"income":0,"paid":0,"work":"","done":"","reason":"","skipped":{},
		"connected":connected,"lots":[]}
	report.enterprises[k]=bank
	if not local.shortage:
		var earned=ceili(local.staff.employed/1500.0)+int(local.stopped==0)
		bank.income=clampi(earned,0,maxi(0,mini(c.towns.income_limit-civ.purse,c.towns.income_cap)))
		civ.purse+=bank.income
	if r.private_job:
		var job=r.private_job
		if not connected:
			job.stall="地方工地等候来料"
			if k not in report.stalled:report.stalled.append(k)
		else:
			job.stall=""
			job.left-=1
			if not job.left:
				complete(s,c,k,job,report)
				bank.done=job.title
				bank.delivered=job.extra.lots
				r.private_job={}

static func enterprise(s,c,report,k):
	var r=s.regions[k]
	var civ=r.civic
	var local=report.regions[k]
	var bank=report.enterprises[k]
	if r.private_job:bank.reason=r.private_job.stall if r.private_job.stall else "地方承包商正在"+r.private_job.title
	elif civ.mode=="take":bank.reason="等待你投资或恢复地方建设"
	elif not bank.connected:bank.reason="等待接通补给"
	elif local.shortage:bank.reason="先恢复民生供应"
	elif s.month-civ.since<c.towns.local_delay:bank.reason="市政厅正在登记住户"
	else:
		var q=next_plot(s,c,k,local,bank,report)
		if q:
			for id in q.extra.lots:Parcels.unplan(r,id)
			r.private_job={"id":q.id,"left":q.months,"span":q.months,"paid":q.cost,"private":true,
				"title":q.title,"slot":q.slot,"extra":q.extra,"stall":""}
			civ.purse-=q.cost
			civ.spent+=q.cost
			bank.work=q.title
			bank.lots=q.extra.lots
			bank.paid=q.cost
			bank.reason=""
	bank.closing=civ.purse

static func grow(s,c,report):
	for k in report.regions:
		var r=s.regions[k]
		if r.city and r.civic.since!=s.month:private_finish(s,c,report,k)
	People.wander(s,c,report)
	for k in report.regions:
		var r=s.regions[k]
		if k in report.enterprises:enterprise(s,c,report,k)
		elif not r.city and k in c.towns.applications:
			var policy=c.towns.applications[k]
			r.civic.settled=r.civic.settled+1 if not r.lack else 0
			if not r.civic.petition and r.pop>=policy.people and employment(c,r)>=policy.jobs and r.civic.settled>=policy.months:
				r.civic.petition=s.month
				report.news.append({"at":k,"id":"petition","text":c.regions[k].name+"谷地居民申请设镇"})
