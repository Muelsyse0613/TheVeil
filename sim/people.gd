extends RefCounted
## Local census, staffing and admission of new households. Only completed
## lots have residents, jobs or working storage. Tables never change on quote.
const Calendar=preload("res://sim/calendar.gd")
const Net=preload("res://sim/network.gd")

static func register(s,c):
	for id in s.regions:
		var r=s.regions[id]
		r.id=id
		r.grain_remainder=0
		r.deployed=0
	sync(s,c)

# The teams draw from the capital. A household reserved for a charter still
# lives and works in its home town until the contractor hands over the site.
static func sync(s,c):
	var sent=0
	for key in c.people.deployed:
		var unit=s.teams[key]
		if unit.at!="A" or unit.job:sent+=c.people.deployed[key]
	s.regions.A.deployed=sent

static func benefit(c,zone,kind)->Dictionary:
	var rule=c.people.lots[kind]
	var area=rule.get(zone,{})
	var effect={"homes":0,"need":0,"tax":0,"capacity":0,"coal":0}
	for key in effect:effect[key]=area.get(key,rule.get(key,0))
	return effect

static func room(c,r)->int:
	var n=r.civic.homes
	for id in r.lots:
		if r.lots[id]=="house":n+=benefit(c,c.parcels[r.id][id].zone,"house").homes
	return n

static func shop_limit(c,r)->int:
	return ceili(r.pop/float(c.people.customers))

static func _base(c,r)->int:
	var jobs=r.civic.jobs
	for tag in c.towns.extra_jobs:
		if tag in r.built:jobs+=c.towns.extra_jobs[tag]
	if r.civic.kind=="industry":jobs+=c.towns.focus_jobs
	return jobs

static func _positions(c,r)->int:
	var total=_base(c,r)
	for id in r.lots:
		var rule=c.people.lots[r.lots[id]]
		var zone=c.parcels[r.id][id].zone
		total+=rule.get(zone,{}).get("need",rule.get("need",0))
	return total

static func staff(c,r)->Dictionary:
	var able=floori(r.pop*c.people.labor_percent/100.0)
	var sick=floori(able*c.people.off_sick_percent/100.0) if r.lack else 0
	var workers=maxi(0,able-r.deployed-sick)
	# Existing services and production are staffed before new street contracts.
	var jobs=_base(c,r)
	var out={"workers":workers,"deployed":r.deployed,"sick":sick,"jobs":jobs,"base":jobs,
		"employed":mini(workers,jobs),"lots":{},"stores":0,"fuel":0,"homes":r.civic.homes}
	var newcomers=maxi(0,r.pop-r.civic.homes)
	var shops=shop_limit(c,r)
	var ids=r.lots.keys()
	ids.sort()
	for id in ids:
		var kind=r.lots[id]
		var zone=c.parcels[r.id][id].zone
		var lot=benefit(c,zone,kind)
		lot.kind=kind
		lot.zone=zone
		lot.filled=mini(workers-out.employed,lot.need)
		lot.occupied=mini(newcomers,lot.homes)
		newcomers-=lot.occupied
		out.homes+=lot.homes
		out.jobs+=lot.need
		out.employed+=lot.filled
		lot.max_capacity=lot.capacity
		lot.max_tax=lot.tax
		lot.customers=kind!="market" or shops>0
		if kind=="market":shops-=1
		var size=float(maxi(1,lot.need))
		lot.capacity=floori(lot.capacity*lot.filled/size)
		lot.request=ceili(lot.coal*lot.filled/size)
		out.stores+=lot.capacity
		out.fuel+=lot.request
		out.lots[id]=lot
	out.jobless=workers-out.employed
	out.shortage=out.jobs-out.employed
	# Census callers see the best output of this workforce. Settlement replaces
	# it with the actual output after dispatch, without modifying the census.
	settle(out,out.fuel,false)
	return out

static func settle(roster,available,shortage):
	roster.tax=0
	roster.worked=0
	for lot in roster.lots.values():
		lot.worked=0 if shortage else mini(lot.request,available)
		available-=lot.worked
		roster.worked+=lot.worked
		var supplied=lot.filled
		var total=maxi(1,lot.need)
		if lot.coal and lot.worked*total<lot.coal*supplied:
			supplied=lot.worked
			total=lot.coal
		if shortage or not lot.customers:supplied=0
		lot.output=floori(100.0*supplied/total)
		lot.tax=floori(lot.max_tax*supplied/float(total))
		roster.tax+=lot.tax

static func _available(c,r)->int:
	if not r.city or r.lack:return 0
	var keep=ceili((_positions(c,r)+r.deployed)*100.0/c.people.labor_percent)
	keep=maxi(keep,c.towns.stable.get(r.id,0))
	keep=maxi(keep,c.towns.leave.get(r.id,0))
	return maxi(0,r.pop-r.reserved-keep)

# Interest in settling is independent of vacant housing. In particular the
# municipal builder needs to see this figure before deciding to build houses.
static func offer(s,c,k,skip:=[])->Dictionary:
	var dest=s.regions[k]
	var result={"source":"","willing":0}
	if not dest.city or dest.lack:return result
	var gap=ceili(_positions(c,dest)*100.0/c.people.labor_percent)-dest.pop
	if gap<=0:return result
	for src in c.towns.sites:
		if src==k or src in skip:continue
		var n=mini(_available(c,s.regions[src]),mini(gap,c.people.willing))
		if n>result.willing:
			result.source=src
			result.willing=n
			if n==mini(gap,c.people.willing):break
	return result

static func demand(s,c,k)->int:
	return offer(s,c,k).willing

# Reserve the ordinary freight required to feed the existing population before
# admitting anyone. Replacing actual food loads with recurring ones filters out
# government stores, old surpluses, temporary crossings and one-month hires.
# This simulation has its own network. It never alters the month's cargo log.
static func _supply(s,c,report,month:=0)->Dictionary:
	var sample=s
	if month:
		sample=s.duplicate()
		sample.month=month
	var bank={"net":report.net.duplicate(true),"surplus":{},"served":{}}
	for key in bank.net:
		var leg=bank.net[key]
		# Projections change only the public ice calendar, never future hazards.
		if month and leg.mode=="river":
			var seasonal=Net.edge(sample,c,key)
			leg.cap=seasonal.cap
			leg.foot=seasonal.foot
		if leg.temporary:leg.cap=0
		elif key in s.hires:leg.cap=maxi(0,leg.cap-c.markets.boost)
		leg.foot=leg.foot and leg.held and leg.charted
	for flow in report.flows:
		if flow.good=="food" and flow.mode in ["household","buffer"]:
			for key in flow.path:bank.net[key].used-=flow.amount
	var needs={}
	for key in report.regions:
		var r=s.regions[key]
		var production=report.regions[key].goods.food.produced
		var need=ceili(r.pop/float(c.markets.grain_people)) if r.pop else c.markets.camp_food
		bank.surplus[key]=maxi(0,production-need)
		bank.served[key]=mini(need,production)
		needs[key]=need
	var order=needs.keys()
	if s.priority in order:
		order.erase(s.priority)
		order.push_front(s.priority)
	for key in order:_allocate(bank,key,needs[key])
	return bank

static func _allocate(bank,dest,target):
	if bank.served[dest]>=target:return
	var nearby=mini(target-bank.served[dest],bank.surplus[dest])
	bank.served[dest]+=nearby
	bank.surplus[dest]-=nearby
	if bank.served[dest]>=target:return
	for src in bank.surplus:
		while bank.surplus[src]>0:
			var path=Net.search(bank.net,src,dest)
			if not path.ok:break
			var n=mini(target-bank.served[dest],mini(bank.surplus[src],Net.room(path.path,bank.net)))
			bank.served[dest]+=n
			bank.surplus[src]-=n
			Net.use(path.path,bank.net,n)
			if bank.served[dest]>=target:return

static func _fed(c,bank,dest,pop,n)->int:
	_allocate(bank,dest,ceili((pop+n)/float(c.markets.grain_people)))
	return clampi(bank.served[dest]*c.markets.grain_people-pop,0,n)

# A council may price a planned business against likely hires. Count only net
# new workers after the old vacancies have been filled. Reuse the current food
# ledger and known freeze dates. No speculative project may create a vacancy,
# reserve population or change actual cargo bookings while doing this estimate.
static func prospects(s,c,k,need,report)->int:
	var dest=s.regions[k]
	if need<=0 or not dest.city or dest.lack or k not in report.regions or report.regions[k].stopped:return 0
	var vacant=room(c,dest)-dest.pop
	if vacant<=0:return 0
	var horizon=c.people.horizon
	var limit=mini(vacant,horizon*c.people.monthly)
	var old=_positions(c,dest)
	var present=floori(dest.pop*c.people.labor_percent/100.0)-dest.deployed
	var first=maxi(old,present)
	if floori((dest.pop+limit)*c.people.labor_percent/100.0)-dest.deployed<=first:return 0
	var willing={}
	for src in c.towns.sites:
		if src==k:continue
		var count=_available(c,s.regions[src])
		if count>0:willing[src]=count
	if not willing:return 0
	var seasons={}
	var future=0
	for i in range(1,horizon+1):
		var ice=Calendar.date(s.month+i,c).ice
		if ice not in seasons:
			var bank=_supply(s,c,report,s.month+i)
			var supported=_fed(c,bank,k,dest.pop,limit)
			var sources=[]
			for src in willing:
				if Net.search(bank.net,src,k,"supply").ok:sources.append(src)
			seasons[ice]={"seats":supported,"sources":sources}
		var season=seasons[ice]
		var cap=mini(c.people.monthly,season.seats-future)
		if cap<=0:continue
		var best=""
		for src in season.sources:
			if willing[src]>willing.get(best,0):best=src
		if not best:continue
		var group=mini(cap,willing[best])
		willing[best]-=group
		future+=group
		if future>=limit:break
	var workers=floori((dest.pop+future)*c.people.labor_percent/100.0)-dest.deployed
	return clampi(workers-first,0,need)

static func _transfer(s,c,report,bank,moved,src,dest,n,reason)->int:
	var r=s.regions[dest]
	n=mini(n,mini(c.people.monthly,room(c,r)-r.pop))
	if n<=0:return 0
	var path=Net.search(bank.net,src,dest,"foot" if reason=="外迁" else "supply")
	if not path.ok:return 0
	n=_fed(c,bank,dest,r.pop,n)
	if n<=0:return 0
	s.regions[src].pop-=n
	r.pop+=n
	report.migration.append({"from":src,"to":dest,"amount":n,"reason":reason})
	moved.append_array([src,dest])
	return n

static func wander(s,c,report):
	var moved=[]
	for row in report.migration:moved.append_array([row.from,row.to])
	var bank={}
	for src in report.regions:
		var r=s.regions[src]
		if src in moved or r.lack<c.towns.absent:continue
		var n=r.pop-r.reserved-c.towns.leave.get(src,0)
		if n<=0:continue
		if not bank:bank=_supply(s,c,report)
		for dest in report.regions:
			var goal=s.regions[dest]
			if src==dest or dest in moved or goal.lack or not goal.city:continue
			if _transfer(s,c,report,bank,moved,src,dest,n,"外迁"):break
	for dest in c.towns.sites:
		var r=s.regions[dest]
		if not r.city or dest in moved or r.lack or dest not in report.regions:continue
		if r.pop>=room(c,r) or report.regions[dest].stopped:continue
		if r.civic.since and s.month-r.civic.since<c.towns.local_delay:continue
		var skip=moved.duplicate()
		var bid=offer(s,c,dest,skip)
		while bid.willing:
			if not bank:bank=_supply(s,c,report)
			if _transfer(s,c,report,bank,moved,bid.source,dest,bid.willing,"招工"):break
			skip.append(bid.source)
			bid=offer(s,c,dest,skip)
