extends RefCounted
const Net=preload("res://sim/network.gd")

const Academy=preload("res://sim/academy.gd")
const People=preload("res://sim/people.gd")
const Calendar=preload("res://sim/calendar.gd")
const Works=preload("res://sim/works.gd")
const Dispatch=preload("res://sim/dispatch.gd")
const Market=preload("res://sim/market.gd")

static func total(s: Dictionary) -> Dictionary:
	var out={"treasury":s.treasury,"morale":s.morale,"food":0,"coal":0}
	for r in s.regions.values():
		if not r.owned:continue
		out.food+=r.stock.food
		out.coal+=r.stock.coal
	return out

static func figures(before: Dictionary,after: Dictionary,risks: Array) -> Dictionary:
	var totals={}
	for k in before:totals[k]={"now":before[k],"diff":after[k]-before[k],"risk":k in risks}
	return totals


static func make(s,c,k,grade,season)->Dictionary:
	var m=c.markets
	var r=s.regions[k]
	var wheat=0
	var coal=0
	var winter=int(season.winter)
	match k:
		"A":wheat=m.production.A
		"B":
			wheat=m.production.B-winter*c.economy.heating_loss-c.veil.loss[grade]
			if r.built.has("farm"):wheat+=m.boost_food
		"C":
			coal=m.production.C
			if r.built.has("mine"):coal+=m.boost_mine
		"F","H":
			if r.built.has("farm"):wheat=m.production[k]-winter*2-ceili(c.veil.loss[grade]*.5)
		"K":
			if r.built.has("mine"):coal=m.production.K
	if r.civic.kind=="farm":wheat+=c.towns.focus_food
	if k=="F" and s.get("elm",{}) and s.elm.crop=="lost" and season.month in c.elm.harvest:wheat=0
	return {"food":maxi(0,wheat),"coal":maxi(0,coal)}

# The numerator is hundredths of a person-month. Only open_market writes the
# carry, so forecasts, calendar queries and repeated quotes cannot consume it.
static func rates(s,c,k,grade,season,staff: Dictionary={})->Dictionary:
	var r=s.regions[k]
	var m=c.markets
	var citizens=r.pop
	if not staff:staff=People.staff(c,r)
	var units=r.grain_remainder+citizens*(100-m.ration_cut if s.ration else 100)
	var scale=m.grain_people*100
	var food=floori(units/float(scale)) if citizens else m.camp_food
	var heat=ceili(citizens/float(m.resident_heat))
	if season.winter:
		heat+=ceili(citizens/float(m.winter_heat))
		if not r.city and "camp" in r.built and not s.learned.has("insulate"):heat+=m.camp_heat
	if k=="F" and s.get("elm",{}):
		# In the lab, heating follows delayed air temperature rather than
		# charging a second dust surcharge on top of the temperature effect.
		if not season.winter and s.elm.air<c.elm.base_heat:heat+=ceili(citizens/float(m.winter_heat))
		heat+=clampi(ceili((-100-s.elm.air)/85.),0,2)
	elif r.city:heat+=c.veil.heat[grade]
	if "home" in r.built:heat-=m.home_bonus
	var factories=m.industrial.get(k,0) if r.city or k=="C" else 0
	if k=="B" and "farm" in r.built:factories+=1
	if "mill" in r.built:factories+=m.mill_coal
	if r.civic.kind=="industry":factories+=c.towns.focus_coal
	return {"food":food,"carry":units%scale,"coal":maxi(0,heat),"industry":factories+staff.fuel}

static func open_market(s,c,id,grade,season)->Dictionary:
	var r=s.regions[id]
	var staff=People.staff(c,r)
	var need=rates(s,c,id,grade,season,staff)
	r.grain_remainder=need.carry
	var output=make(s,c,id,grade,season)
	var local={"pop":r.pop,"staff":staff,"tax":0,"shortage":0,"stopped":0,"goods":{},"maint":Works.maintenance(s,c,id)}
	if id=="F" and s.get("elm",{}) and Net.Elm.heating(s,c,staff,need.coal,need.coal).curtail:
		need.industry=0
	for k in Dispatch.GOODS:
		var cap=Dispatch.civil_capacity(s,c,id,k,staff)
		var stock=r.stock[k]-r.opened[k]
		var reserve=r.reserve[k]+r.opened[k]
		var work=need.industry if k=="coal" else 0
		var buffer=mini(need[k],c.markets.buffers[k]) if r.city or id=="C" else 0
		r.stock[k]+=output[k]
		local.goods[k]={"start":stock,"bank":reserve,"produced":output[k],"capacity":cap,
			"basic":need[k],"factory":work,"keep":need[k]+work+buffer,"buffer":buffer,
			"price":Market.price(r.stock[k],need[k]+work),"opened":r.opened[k],"inbound":0,"outbound":0,
			"sold":0,"bought":0,"cost":0,"despatched":0,"received":0,"released":0,"missing":0,"stopped":0}
	return local

static func tax(s,c,id,local)->int:
	var m=c.markets
	var a=s.regions[id]
	var staff=local.staff if local.has("staff") else People.staff(c,a)
	var value=roundi(staff.employed/float(m.workers_per_tax))
	# Old works are first in the fuel queue. A shortage in the last street
	# cannot erase tax already earned by a fully supplied works or market.
	var leftover=maxi(0,staff.fuel-local.stopped)
	var idle=local.get("heating",{}).get("curtail",false)
	People.settle(staff,0 if idle else leftover,local.shortage>0)
	if local.shortage:return floori(value*.3)
	if not idle and local.stopped<=staff.fuel:
		if a.city or id=="C":value+=m.wages.get(id,0)
		if "mill" in a.built:value+=m.mill_tax
		if "mine" in a.built:value+=3
		if "farm" in a.built:value+=2
		if a.civic.kind=="industry":value+=c.towns.focus_tax
	return value+staff.tax

static func resolve(s,c,r):
	var distressed=0
	var exposed=0
	var homes=0
	for id in r.regions:
		var entry=r.regions[id]
		var zone=s.regions[id]
		if id=="F" and s.get("elm",{}):Net.Elm.record(s,c,entry)
		entry.tax=tax(s,c,id,entry)
		s.treasury+=entry.tax
		r.tax+=entry.tax
		homes+=zone.pop
		if entry.shortage:
			exposed+=zone.pop
			zone.lack+=1
			if not r.worst or entry.shortage>r.regions[r.worst].shortage:r.worst=id
			distressed+=int(zone.pop>0)
		else:zone.lack=0
		r.stopped+=entry.stopped
	r.exposed=exposed
	r.population=homes
	var severe=exposed*100>=homes*c.economy.failure_share and exposed>0
	s.streak=s.streak+1 if severe else 0
	if s.ration:s.morale-=c.economy.ration_loss
	if severe:s.morale-=c.markets.starvation
	elif distressed:s.morale-=mini(3,distressed)
	elif not s.ration and s.morale<c.markets.recovery_limit:s.morale+=c.markets.recover
	s.morale=clampi(s.morale,0,100)
	if s.morale<=0 or s.streak>=c.economy.collapse_after:
		s.result="collapse"
		s.part=0.
	if distressed and not s.flags.has("risk"):s.flags.risk=s.month

static func close(s: Dictionary,c: Dictionary) -> Dictionary:
	People.sync(s,c)
	var before=total(s)
	var season=Calendar.date(s.month,c)
	var grade=Calendar.grade(s.sky.dust,c)
	var m=c.markets
	var r={"month":s.month,"veil":s.sky.dust,"grade":grade,"season":season,"news":[],"net":Net.edges(s,c),
		"cost":s.spent,"expenses":s.expenses.duplicate(true),"tax":0,"regions":{},"flows":[],"warrants":[],
		"migration":[],"deliveries":{},"enterprises":{},"stalled":[],"worst":"","missing":{"food":0,"coal":0},"stopped":0,"purchase":0,"research":0,
		"base":m.administration+m.armament+m.survey+m.old_rail,"maint":0,"opening":s.treasury+s.spent,"ration":s.ration}
	for id in s.regions:
		if s.regions[id].owned:
			r.regions[id]=open_market(s,c,id,grade,season)
			r.maint+=r.regions[id].maint
	s.treasury-=r.base+r.maint
	Academy.pay(s,c,r)
	Market.run(s,c,r)
	resolve(s,c,r)
	var risks=[]
	for k in Dispatch.GOODS:
		if r.missing[k]:risks.append(k)
	if r.stopped and not "coal" in risks:risks.append("coal")
	if s.streak or s.morale<25:risks.append("morale")
	if s.treasury<0:risks.append("treasury")
	r.closing=s.treasury
	r.delta=r.closing-r.opening
	r.totals=figures(before,total(s),risks)
	r.morale=s.morale
	r.streak=s.streak
	return r
