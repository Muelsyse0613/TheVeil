extends RefCounted
## A docket is derived from the public monthly estimate. No polling of future
## weather. Closures are advance notices, winter is a date on the civil calendar.
const Net=preload("res://sim/network.gd")
const Calendar=preload("res://sim/calendar.gd")
const Towns=preload("res://sim/towns.gd")
const Ledger=preload("res://sim/ledger.gd")
const Dispatch=preload("res://sim/dispatch.gd")

static func add(list,key,at,rank,due,title,brief,extra={}):
	var issue={"key":key,"kind":key.get_slice("-",0),"at":at,"rank":rank,"due":due,"title":title,
		"brief":brief,"route":"","good":"","areas":[]}
	issue.merge(extra,true)
	list.append(issue)
	return issue

static func focus(s,report,k):
	var e=report.regions[k]
	return "food" if e.goods.food.missing>=e.goods.coal.missing and e.goods.food.missing else "coal"

static func winter(s,c,k,n):
	var r=s.regions[k]
	var climate=Calendar.date(s.month+n,c)
	var low=0
	var high=2
	var certain=false
	if n==0:
		low=Calendar.grade(s.sky.dust,c)
		high=low
		certain=true
	else:
		var forecast=Calendar.outlook(s,c)
		if n<=forecast.size():
			low=forecast[n-1].z0
			high=forecast[n-1].z1
			certain=true
	var sample=s
	if r.job.get("id","")=="town" and r.job.left<=n:
		sample=s.duplicate(true)
		var land=sample.regions[k]
		land.city=true
		land.civic.kind=r.job.extra.kind
		land.pop+=r.job.extra.n
	# Gross demand before rationing. In White Elm the warmer edge gives the
	# lower bound. A December reading is not an estimate of March heating.
	var warm=sample
	var cold=sample
	var possible=false
	if n>0 and certain and s.get("elm",{}):
		var band=Net.Elm.outlook(s,c)[n-1]
		possible=band.possible
		if k=="F":
			warm=sample.duplicate()
			cold=sample.duplicate()
			warm.elm=band.high
			cold.elm=band.low
	var a=Ledger.rates(warm,c,k,low,climate)
	var b=Ledger.rates(cold,c,k,high,climate)
	return {"low":a.coal+a.industry,"high":b.coal+b.industry,"visible":certain,"possible":possible}

# A single actionable notice for the town, even if several plots are
# waiting. Respect the public reservation for the separate riverside depot.
static func housing(s,c,k,local,bank):
	var r=s.regions[k]
	if not r.city or local.shortage or not bank.connected:return {}
	if r.job.get("id","")=="house" or r.private_job.get("id","")=="house":return {}
	if bank.work or bank.done:return {}
	var gap=Towns.People.demand(s,c,k)-maxi(0,local.staff.homes-r.pop)
	if gap<=0:return {}
	var best={}
	var plots=c.parcels[k]
	var order=r.sequence.duplicate()
	var available=plots.keys()
	available.sort()
	for id in available:
		if Towns.Parcels.status(r,id)=="free" and id!=c.towns.quay.get(k,""):order.append(id)
	for id in order:
		if r.plan.get(id,"house")!="house" or not Towns.Parcels.connected(plots[id],r):continue
		var price=Towns.Parcels.price(c,r,[id],"house")
		if not best or price.cost<best.cost:best={"site":id,"cost":price.cost,"ward":plots[id].ward}
		if id in r.plan:break
	if not best:return {}
	var needed=maxi(0,best.cost-r.civic.purse)
	if not needed and r.civic.mode!="take":return {}
	if r.private_job and r.civic.mode!="take":return {}
	best.gap=gap
	best.needed=needed
	return best

static func collect(s,c,r):
	var list=[]
	if s.result:return list
	var linked=[]
	var lead=c.transport.warning
	var wide=r.streak>0 or r.morale<c.economy.warn_morale
	var affected=[]
	for k in r.regions:
		var t=r.regions[k]
		if t.shortage or t.stopped:affected.append(k)
	for item in c.transport.emergencies:
		if s.get("elm",{}):break
		var remain=item.month-s.month
		var id=item.id
		if remain>lead or -remain>=item.span or s.repairs.get(id,0)>=item.month:continue
		var e=r.net[id]
		var end=item.month+item.span
		var notes="预计 %d 个月后断运"%remain if remain>0 else "交通中断，仍需 %d 月"%(end-s.month)
		if e.temporary:notes="便桥通行    ·    每月 %d 批"%e.cap
		var title=c.routes[id].name+("汛情" if remain>0 else "桥毁")
		var score=83 if remain>0 else (106 if wide else 95 if not e.cap else 72)
		var supplier="coal" if id=="ac" else "food"
		var areas=[]
		if remain<=0:
			var dry=s.duplicate(true)
			dry.repairs[id]=s.month
			var reference=Ledger.close(dry,c)
			for k in affected:
				var a=r.regions[k]
				var b=reference.regions[k]
				if a.shortage+a.stopped>b.shortage+b.stopped or a.goods[supplier].missing>b.goods[supplier].missing:
					areas.append(k)
					linked.append(k)
		var center=r.worst if r.worst in areas else areas[0] if areas else e.b
		add(list,"bridge-"+id,center,score,item.month if remain>0 else s.month,title,notes,
			{"route":id,"areas":areas,"notice":item,"good":supplier,"road":item.road})
	for k in ["F","H"]:
		var land=s.regions[k]
		if not land.owned or (not land.city and land.job.get("id","")!="town" and not land.built.has("ferry")):continue
		var n=0
		while n<=c.transport.ice_lead and not Net.Elm.frozen(s,c,s.month+n):n+=1
		if s.get("elm",{}) and n>c.veil.reach[s.forecast]:continue
		if n>c.transport.ice_lead:continue
		var primary="fb" if k=="F" else "hf"
		var ice=primary+"r"
		var urgent=k in affected and k not in linked and (r.regions[k].goods.coal.missing or (not r.regions[k].shortage and r.regions[k].stopped))
		if n==0 and not urgent:continue
		var needs=winter(s,c,k,n)
		var local=r.regions[k].goods.coal
		if not urgent and (not needs.high or (r.net[primary].cap>=needs.high+1 and not local.stopped) or local.reserve>=needs.high*3):continue
		var why="封冻中    ·    仍缺 %d 批"%[local.missing+local.stopped] if n==0 else "%d 个月后封河    ·    煤储 %d 批"%[n,land.reserve.coal]
		if needs.possible:why="%d 个月后可能封河    ·    煤储 %d 批"%[n,land.reserve.coal]
		add(list,"ice-"+k,k,94 if urgent else 71,s.month+n,c.regions[k].name+("封冻" if n==0 else "越冬"),why,
			{"areas":[k],"route":ice,"road":primary,"good":"coal","needs":needs})
		if urgent and local.missing+local.stopped:linked.append(k)
	for k in affected:
		if k in linked:continue
		var loc=r.regions[k]
		var what=focus(s,r,k)
		var good=c.markets.goods[what].short
		var name=c.regions[k].name
		var problem=name+("缺"+good if loc.shortage else "工场停产")
		var advice="民生缺口 %d 批"%loc.shortage if loc.shortage else "工场缺煤 %d 批"%loc.stopped
		if not loc.pop and loc.shortage:
			problem=name+"营地缺"+good
			advice="营地补给缺 %d 批"%loc.shortage
		if s.regions[k].reserve[what]:advice+="    ·    可开仓"
		add(list,"supply-"+k,k,101 if wide else 90 if loc.shortage else 58,s.month,problem,advice,{"areas":[k],"good":what})
	if r.morale<=c.economy.warn_morale or (s.streak>0 and not affected):
		add(list,"civil","A",107 if r.morale<10 else 82,s.month,"民心及配给","民心 %d   ·   连续断供 %d 月"%[s.morale,s.streak])
	if r.closing<0 or r.lab.hold or (r.closing<2*(r.base+r.maint) and r.tax<r.base+r.maint):
		add(list,"funds","A",76,s.month,"国库周转","月底预计结存 %d 镑"%r.closing)
	for k in r.stalled:
		if k in linked:continue
		if list.any(func(d):return d.key=="stall-"+k):continue
		add(list,"stall-"+k,k,68,s.month,c.regions[k].name+"停工","工地等候大宗补给")
	for k in r.enterprises:
		var local=r.regions[k]
		if local.has("heating") and (local.heating.pipe or local.heating.boiler):
			var heat=local.heating
			add(list,"heating-"+k,k,74,s.month,c.regions[k].name+"供热不足","设施受限    ·    %d 人失暖"%(heat.pipe+heat.boiler),{"heat":heat})
		if k in r.stalled:continue
		var note=housing(s,c,k,local,r.enterprises[k])
		if note:
			var why="地方还缺 %d 镑"%note.needed if s.regions[k].civic.mode!="take" else "等待你投资"
			add(list,"homes-"+k,k,38,0,c.regions[k].name+"需添住房","%s    ·    %s"%[note.ward,why],note)
	for k in c.towns.applications:
		if Towns.pending(s,k):
			add(list,"petition-"+k,k,47,0,c.regions[k].name+"设镇申请","可暂缓，矿井照常出煤")
	var science=s.teams.science
	if not science.job and science.at!="A":
		var at=science.at
		add(list,"survey-"+at,at,51 if not s.regions[at].known else 32,0,"科考队  ·  "+c.regions[at].name,"调查当地遗迹与资源" if not s.regions[at].known else "带回资料，或继续前进")
	if not s.academy.main and s.learned.size()<c.tech.size() and (s.month>1 or s.samples):
		add(list,"study","A",21,0,"研究院待命","科考资料 %d 点    ·    选择主研"%s.samples)
	list.sort_custom(func(a,b):return a.rank>b.rank if a.rank!=b.rank else a.key<b.key)
	return list

## Trace the whole supply path. The congested link need not be adjacent
## to the shortage, and emergency orders must name the correct link.
static func constraints(g,k,good):
	var report=g.preview()
	var busy=[]
	for src in report.regions:
		if src==k:continue
		var items=report.regions[src].goods[good]
		if items.produced<=items.basic+items.factory and items.stock<=items.buffer:continue
		var path=Net.search(report.net,src,k,"supply")
		for key in path.get("path",[]):
			var e=report.net[key]
			if e.used==e.cap and key not in busy:busy.append(key)
	return busy

static func options(g,d):
	var k=d.at
	var s=g.s
	var r=s.regions[k]
	var good=d.good
	var ways=[]
	match d.kind:
		"bridge":
			var key=d.route
			var incident=d.notice
			var near=s.teams.army.at in [g.c.routes[key].a,g.c.routes[key].b]
			if s.month>=incident.month:
				if not g.preview().net[key].temporary and near:ways.append("pontoon/"+key)
				ways.append("build/"+key+"/repair")
				ways.append("hire/"+d.road)
			if not near:ways.append("move/A/army")
			if not d.road in s.links:ways.append("build/"+d.road+"/pave")
			var store=g.c.markets.goods[good].store
			if not store in r.built:ways.append("build/"+k+"/"+store)
			elif r.policy[good].target<12:ways.append("target/"+k+"/"+good+"/12")
			if s.first!=good:ways.append("commodity/"+good)
		"ice":
			if not "bunker" in r.built:ways.append("build/"+k+"/bunker")
			elif r.policy.coal.target<12:ways.append("target/"+k+"/coal/12")
			if not d.road in s.links:ways.append("build/"+d.road+"/pave")
			if d.due==s.month:ways.append("hire/"+d.road)
		"supply":
			for edge in s.halts:
				if k in [g.c.routes[edge].a,g.c.routes[edge].b]:ways.append("halt/"+edge)
		"funds":
			# Offer cuts that leave traffic alone before suspended links.
			for loc in g.places("owned"):
				for item in Dispatch.GOODS:
					var bill=g.preview().regions[loc].goods[item]
					if bill.bought:ways.append("budget/"+loc+"/"+item+"/0")
					if bill.bank or not Dispatch.capacity(s,g.c,loc,item):continue
					if g.quote("mothball",loc,item).get("maint_delta",0)<0:
						ways.append("mothball/"+loc+"/"+item)
			if s.academy.main:ways.append("shelve")
			if not "gauge" in s.learned and not s.academy.main and s.treasury>=g.c.academy.budget[s.academy.grant].price:
				ways.append("study/gauge")
			for edge in s.links:
				if edge in s.halts:continue
				if g.quote("halt",edge).get("maint_delta",0)<0:ways.append("halt/"+edge)
		"heating":
			if "heating" not in r.built:ways.append("build/F/heating")
		"civil":ways.append("ration")
		"petition":ways.append_array(["recognize/"+k,"defer/"+k])
		"survey":
			if not r.known:ways.append("survey/"+k)
			ways.append("return/A")
		"stall":
			for key in s.halts:ways.append("halt/"+key)
	if good:
		var tag=k+"/"+good
		if r.policy[good].get("idle",false):ways.append("mothball/"+tag)
		var current=g.preview().regions[k].goods[good]
		var needed=current.missing+current.stopped
		if needed and d.kind in ["supply","ice"]:
			for edge in constraints(g,k,good):
				if edge not in s.hires:ways.append("hire/"+edge)
				var road=g.c.routes[edge]
				if road.mode=="road" and not edge in s.links:ways.append("build/"+edge+"/pave")
				if road.mode=="rail" and s.links.get(edge,"")!="signal" and "block" in s.learned:
					ways.append("build/"+edge+"/signal")
			var local="farm" if good=="food" else "mine"
			if local in g.c.regions[k].sites and local not in r.built:ways.append("build/"+k+"/"+local)
		var free=r.reserve[good]-Dispatch.requested(s,k,good)
		if needed:
			if free>0:ways.push_front("open/"+tag+"/"+str(mini(free,needed)))
			elif d.kind!="ice":
				for src in g.places("owned"):
					var amount=s.regions[src].reserve[good]-Dispatch.requested(s,src,good)
					if src!=k and amount>0:
						ways.append("transfer/%s/%s/%d/%s/relief"%[src,good,mini(needed,amount),k])
						break
			if s.priority!=k:ways.append("priority/"+k)
			if s.first!=good:ways.append("commodity/"+good)
		if r.reserve[good]>0 and r.policy[good].auto!=2:
			ways.append("release/"+tag+"/2")
		if not s.ration and (good=="food" or g.preview().streak>0):ways.append("ration")
	var distinct=[]
	for code in ways:
		if code not in distinct:distinct.append(code)
	return distinct
