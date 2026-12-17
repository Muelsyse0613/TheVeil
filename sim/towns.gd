extends RefCounted
## Every hundred people has a home. An approved charter holds households in
## their old city until handover. The contractor never creates population.
const Net=preload("res://sim/network.gd")
const ACTIONS=["found","recognize","defer","govern","focus","quay","street","wing"]
const STREETS=["house","market","store"]

static func register(s,c):
	for k in s.regions:
		var r=s.regions[k]
		r.blocks.resize(c.towns.blocks)
		r.blocks.fill("")
		r.reserved=0
		r.private_job={}
		r.civic={"mode":"auto","kind":"","quay":false,"purse":0,"spent":0,"since":0,"settled":0,
			"petition":0,"defer":0,"homes":c.towns.housing.get(k,0),"jobs":c.towns.jobs.get(k,0),"origin":""}

static func count(s)->int:
	var total=0
	for r in s.regions.values():total+=r.pop
	return total

static func room(c,r)->int:
	return r.civic.homes+r.blocks.count("house")*c.towns.house

static func employment(c,r)->int:
	var n=r.civic.jobs
	for tag in c.towns.extra_jobs:
		if r.built.has(tag):n+=c.towns.extra_jobs[tag]
	if r.civic.kind=="industry":n+=c.towns.focus_jobs
	return n+r.blocks.count("market")*c.towns.market+r.blocks.count("store")*c.towns.store-int("wing" in r.built)

static func shop_limit(c,r)->int:
	return ceili(r.pop/float(c.towns.customers))

static func can_leave(s,c,k)->int:
	var r=s.regions[k]
	return maxi(0,r.pop-r.reserved-c.towns.leave.get(k,1)) if r.city else 0

static func available(c,r,k)->int:
	for i in r.blocks.size():
		if r.blocks[i]:continue
		if r.civic.quay and i==c.towns.quay.get(k,-1):continue
		if r.job.get("slot","")=="block"+str(i) or r.private_job.get("slot","")=="block"+str(i):continue
		return i
	return -1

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
	if op in ["govern","focus","quay","street","wing"] and not r.city:return {"error":"此地还没有设镇。"}
	match op:
		"govern":
			if not arg in t.modes or arg==civ.mode:return {"error":"管理办法没有变化。"}
			q.title=title+"改为"+t.modes[arg]
			return q
		"focus":
			if civ.mode!="guide" or not arg in t.kinds or arg==civ.kind:return {"error":"请在指导模式下另选发展方向。"}
			q.title=title+"发展"+t.kinds[arg].name
			return q
		"quay":
			if not k in t.quay or civ.mode!="guide":return {"error":"请在白榆湾的指导模式下划拨用地。"}
			var i=t.quay[k]
			if r.blocks[i] or r.private_job.get("slot","")=="block"+str(i) or r.job.get("slot","")=="block"+str(i):
				return {"error":"临河地块已经动工。"}
			q.title="撤回河岸留地" if civ.quay else "为国家粮库保留河岸"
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
			if n>can_leave(s,c,src):return {"error":"%s目前最多可迁出 %d 人。"%[c.regions[src].name,can_leave(s,c,src)*100]}
			var journey=Net.search(net,src,k,"supply")
			if not journey.ok:return {"error":"移民来源地与新城之间的大宗交通中断。"}
			var grant=t.tiers[tier]
			q.id="town"
			q.cost=c.works.town.cost+grant.cost+t.per_settler*n
			q.months=c.works.town.months+grant.months
			q.title=title+"设市令"
			q.journey=journey.places
			q.extra={"source":src,"n":n,"kind":arg,"homes":n+grant.homes,"capital":grant.capital}
			q.effect="%s将迁出 %d 人，交付当月末入籍。建成时可住 %d 人，地方营建金 %d 镑。%s"%[
				c.regions[src].name,n*100,(n+grant.homes)*100,grant.capital,t.kinds[arg].focus]
		"recognize":
			if r.city or not k in t.applications or not civ.petition:return {"error":"尚未收到设镇申请。"}
			var data=t.applications[k]
			q.id="town"
			q.title="准设"+title+"镇"
			q.months=data.works
			q.cost=data.cost
			q.effect="保留谷底现有居民和山上煤井，增设市政厅、车站与住屋，开放地方自治。"
			q.extra={"source":"","n":0,"kind":"industry","homes":maxi(data.people,r.pop)+1,"capital":t.tiers[1].capital}
		"street","wing":
			var wing=op=="wing"
			var index=available(c,r,k)
			if wing:
				if not civ.quay or not k in t.quay or "wing" in r.built:return {"error":"需先为粮库留出空闲河岸。"}
				if not "granary" in r.built:return {"error":"需先建成国家粮库。"}
				if r.policy.food.get("idle",false):return {"error":"请先启用粮库。"}
				index=t.quay[k]
				arg="wing"
			elif civ.mode!="take" or not arg in STREETS:return {"error":"请先接管街区建设。"}
			if index<0:return {"error":"没有可以动工的地块。"}
			var spec=c.works[arg]
			q.id=arg
			q.title=spec.name
			q.slot="block"+str(index)
			q.months=spec.months
			q.cost=spec.cost
			q.extra={"lot":index}
			q.effect=spec.effect
			if arg=="market" and r.blocks.count("market")>=shop_limit(c,r):
				q.effect+=" 当前居民已不足以支撑更多商税，此处暂只增加岗位。"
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
		"quay":r.civic.quay=not r.civic.quay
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
		r.civic.jobs=maxi(r.pop,c.towns.settlers[0])
		r.civic.purse=x.capital
	else:
		if job.id=="wing":
			r.built.wing=s.month
			r.civic.quay=false
		r.blocks[x.lot]="store" if job.id=="wing" else job.id

static func next_street(c,r,k,local)->String:
	if not r.city or r.civic.mode=="take" or local.shortage or r.private_job or available(c,r,k)<0:return ""
	var houses=r.blocks.count("house")
	var stores=r.blocks.count("store")-int("wing" in r.built)
	var shops=r.blocks.count("market")
	var kind=r.civic.kind
	if r.pop>=room(c,r) and (r.pop<employment(c,r) or houses==0):return "house"
	if r.pop>=employment(c,r) or shops==0 and kind in ["transfer","industry"]:return "market"
	if not stores and (kind=="farm" or local.goods.food.spoiled+local.goods.coal.spoiled>0 or local.stopped):return "store"
	if shops==0:return "market"
	if not stores:return "store"
	if room(c,r)-r.pop<2 or (houses==0 and r.pop>=3):return "house"
	if shops<2 and r.pop>=3 and not local.stopped:return "market"
	if stores<2 and (kind in ["transfer","farm"] or local.goods.food.spoiled+local.goods.coal.spoiled>0):return "store"
	if r.pop>=4 and houses<2:return "house"
	return ""

static func enterprise(s,c,report,k):
	var r=s.regions[k]
	var civ=r.civic
	var local=report.regions[k]
	var connected=Net.search(report.net,"A",k,"supply").ok
	var bank={"opening":civ.purse,"income":0,"paid":0,"work":"","done":"","reason":""}
	report.enterprises[k]=bank
	if not local.shortage:
		var wages=mini(r.pop,employment(c,r))+int(local.stopped==0)
		bank.income=mini(c.towns.income_limit-civ.purse,mini(c.towns.income_cap,wages))
		civ.purse+=bank.income
	if r.private_job:
		var job=r.private_job
		if not connected:
			job.stall="地方工地等候来料"
			report.stalled.append(k)
		else:
			job.stall=""
			job.left-=1
			if not job.left:
				complete(s,c,k,job,report)
				bank.done=job.title
				r.private_job={}
	elif civ.mode=="take":bank.reason="由你主持下一项建设"
	elif not connected:bank.reason="等待接通补给"
	elif local.shortage:bank.reason="先恢复民生供应"
	elif s.month-civ.since<c.towns.local_delay:bank.reason="市政厅正在登记住户"
	else:
		var id=next_street(c,r,k,local)
		if not id:
			bank.reason="市街已经建满" if available(c,r,k)<0 else "就业、住房与仓储暂时够用"
		elif civ.purse<c.works[id].cost:
			bank.reason="筹办"+c.works[id].name+"，需 %d 镑"%c.works[id].cost
		else:
			var i=available(c,r,k)
			var spec=c.works[id]
			r.private_job={"id":id,"left":spec.months,"span":spec.months,"paid":spec.cost,"private":true,
				"title":spec.name,"slot":"block"+str(i),"extra":{"lot":i},"stall":""}
			civ.purse-=spec.cost
			civ.spent+=spec.cost
			bank.work=spec.name
			bank.paid=spec.cost
	bank.closing=civ.purse

# Establish a sustainable ration before inviting a new group. Additions
# require local production or an actual surplus and spare monthly freight.
# A public stock release or a one-off requisition is not a permanent source.
static func could_feed(s,c,report,dest):
	var food=report.regions[dest].goods.food
	var next=s.regions[dest].pop+1
	if food.produced>=next:return true
	# Re-route food to this district on the remaining ordinary capacity.
	# Restore its own recurrent food shipments so full but adequate routes count.
	var net=report.net.duplicate(true)
	var room_in={}
	for k in report.regions:
		if k==dest:continue
		var bill=report.regions[k].goods.food
		room_in[k]=bill.produced-bill.basic-bill.outbound
	for flow in report.flows:
		if flow.dest!=dest or flow.good!="food" or flow.mode not in ["household","buffer"]:continue
		for edge in flow.path:net[edge].used-=flow.amount
		room_in[flow.src]+=flow.amount
	for key in net:
		var leg=net[key]
		if leg.temporary:leg.cap=0
		elif key in s.hires:leg.cap=maxi(0,leg.cap-c.markets.boost)
	var demand=next-food.produced
	for k in room_in:
		while room_in[k]>0:
			var route=Net.search(net,k,dest)
			if not route.ok:break
			var amount=mini(room_in[k],Net.room(route.path,net))
			if amount<=0:break
			demand-=amount
			if demand<=0:return true
			room_in[k]-=amount
			Net.use(route.path,net,amount)
	return false

static func wander(s,c,report):
	# Move at most one group per region. A charter keeps its own migrants.
	var moved=[]
	for row in report.migration:moved.append_array([row.from,row.to])
	for k in report.regions:
		var src=s.regions[k]
		if k in moved or src.lack<c.towns.absent or src.pop-src.reserved<=1:continue
		for dest in report.regions:
			var goal=s.regions[dest]
			if k==dest or dest in moved or goal.lack or not goal.city or goal.pop>=room(c,goal):continue
			if not Net.search(report.net,k,dest,"foot").ok:continue
			move(s,report,k,dest,1,"外迁")
			moved.append_array([k,dest])
			break
	if s.month%c.towns.cycle!=0:return
	for dest in ["C","F","K"]:
		var goal=s.regions[dest]
		if not goal.owned or dest in moved or goal.lack or report.regions.get(dest,{}).get("stopped",1):continue
		if not goal.city and not dest in c.towns.applications:continue
		if goal.pop>=room(c,goal) or goal.pop>=employment(c,goal):continue
		if goal.city and s.month-goal.civic.since<c.towns.local_delay:continue
		if not could_feed(s,c,report,dest):continue
		for k in ["A","B"]:
			var src=s.regions[k]
			if k in moved or src.pop-src.reserved<=c.towns.stable[k]:continue
			if Net.search(report.net,k,dest,"supply").ok:
				move(s,report,k,dest,1,"招工")
				moved.append_array([k,dest])
				break

static func grow(s,c,report):
	wander(s,c,report)
	for k in report.regions:
		var r=s.regions[k]
		if r.city and r.civic.since!=s.month:
			enterprise(s,c,report,k)
		elif not r.city and k in c.towns.applications:
			var policy=c.towns.applications[k]
			r.civic.settled=r.civic.settled+1 if not r.lack else 0
			if not r.civic.petition and r.pop>=policy.people and employment(c,r)>=policy.people and r.civic.settled>=policy.months:
				r.civic.petition=s.month
				report.news.append({"at":k,"id":"petition","text":c.regions[k].name+"谷地居民申请设镇"})
