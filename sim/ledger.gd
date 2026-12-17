extends RefCounted
## The exact same calculation serves the forecasted closing balance and actual settlement.
const Calendar = preload("res://sim/calendar.gd")

static func rates(s: Dictionary, c: Dictionary, month: int, z: int) -> Dictionary:
	var e=c.economy
	var p=c.projects
	var f=s.finished
	var w=int(Calendar.date(month,c).winter)
	return {
		"grain":e.grain_output-w*e.winter_loss-c.veil.loss[z]+int(f.has("farm"))*p.farm.extra_grain,
		"fuel":e.fuel_output+int(f.has("town"))*p.town.extra_fuel,
		"food":e.grain_need+int(f.has("town"))*p.town.grain_cost-int(s.ration)*e.ration_saves,
		"heat":e.fuel_need+w*e.winter_fuel+c.veil.fuel[z]+int(f.has("farm"))*p.farm.fuel_cost-int(f.has("home"))*p.home.fuel_saved
	}

static func blockage(available: int, cap: int, space: int, used: int) -> String:
	if used==space and available>used: return "灯港仓容已满"
	if used==cap and available>used: return "铁路运力已用尽"
	if available<cap: return "产地库存已运完"
	return "本月运量已安排"

static func order(s: Dictionary, c: Dictionary, g: int, fuel: int, heat: int) -> Dictionary:
	var reason=""
	var price=0
	var train=c.train
	if s.contract!="": price=c.contracts[s.contract].price
	if not s.wire:
		reason="北汀尚未联络"
	elif not s.contract:
		reason="尚未与北汀签约"
	elif s.exchanges>=train.max:
		reason="约定班次已用尽"
	elif not s.auto_trade:
		reason="已手动停运"
	elif not s.south:
		reason="南段未通，电报线不能运粮"
	elif not s.north:
		reason="北段未通，仍需工兵修路"
	elif train.grain>mini(c.routes.ad.capacity,c.routes.de.capacity) or price>mini(c.routes.ad.capacity,c.routes.de.capacity):
		reason="线路无法容纳整批货物"
	elif g+train.grain>c.economy.max_a:
		reason="粮仓只余 %d 位，装不下整批 %d 粮" % [c.economy.max_a-g,train.grain]
	elif fuel-heat-price<s.reserve:
		reason="扣除供暖与货款后剩 %d 燃，低于保留量 %d" % [fuel-heat-price,s.reserve]
	var ok=reason.is_empty()
	return {"ok":ok,"reason":reason,"grain":train.grain if ok else 0,"fuel":price if ok else 0}

static func close(s: Dictionary, c: Dictionary) -> Dictionary:
	var e=c.economy
	var p=c.projects
	var z=Calendar.grade(s.series[s.month-1],c)
	var r=rates(s,c,s.month,z)
	var g=s.grain_a
	var f=s.fuel_a
	var b=mini(e.max_local,s.grain_b+r.grain)
	var mine=mini(e.max_local,s.fuel_c+r.fuel)
	var busy=not s.corps.is_empty()
	var cap_g=c.routes.ab.capacity+p.hub.capacity*int(s.finished.has("hub"))
	var cap_f=c.routes.ac.capacity+p.town.capacity*int(s.finished.has("town"))-e.corps_cost*int(busy)
	var shipped_g=mini(b,mini(cap_g,e.max_a-g))
	var shipped_f=mini(mine,mini(cap_f,e.max_a-f))
	var gb=blockage(b,cap_g,e.max_a-g,shipped_g)
	var fb=blockage(mine,cap_f,e.max_a-f,shipped_f)
	g+=shipped_g
	f+=shipped_f
	var trade=order(s,c,g,f,r.heat)
	g+=trade.grain
	f-=trade.fuel
	var missing_g=maxi(0,r.food-g)
	var missing_f=maxi(0,r.heat-f)
	var shortfall=missing_g+missing_f
	var morale=s.morale-e.ration_loss*int(s.ration)
	if shortfall: morale-=e.morale_loss
	elif not s.ration: morale+=e.morale_recover
	var made=0 if shortfall else e.factory
	var end={"grain_a":maxi(0,g-r.food),"fuel_a":maxi(0,f-r.heat),"materials_a":s.materials_a+made,
		"grain_b":b-shipped_g,"fuel_c":mine-shipped_f,"morale":clampi(morale,0,e.max_morale),
		"exchanges":s.exchanges+int(trade.ok),"shortage_streak":s.shortage_streak+1 if shortfall else 0}
	var opening={}
	for id in c.begin: opening[id]=s[id]
	opening.materials_a+=s.spent
	return {"month":s.month,"veil":s.series[s.month-1],"grade":z,"opening":opening,"end":end,
		"spent":s.spent,"factory":made,"rates":r,"ration":s.ration,"busy":busy,"trade":trade,
		"ab":{"shipped":shipped_g,"cap":cap_g,"reason":gb,"lost":s.grain_b+r.grain-b,"available":b},
		"ac":{"shipped":shipped_f,"cap":cap_f,"reason":fb,"lost":s.fuel_c+r.fuel-mine,"available":mine},
		"shortage_units":shortfall,"lack_grain":missing_g,"lack_fuel":missing_f,
		"work": [s.civil.get("id",""),s.corps.get("id","")],"reserve":s.reserve,"contract":s.contract}
