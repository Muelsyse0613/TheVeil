extends RefCounted
const Net=preload("res://sim/network.gd")

static func total(s: Dictionary) -> Dictionary:
	var out={"treasury":s.treasury,"morale":s.morale,"food":0,"coal":0}
	for r in s.regions.values():
		out.food+=r.stock.food
		out.coal+=r.stock.coal
	return out

static func figures(before: Dictionary,after: Dictionary,risks: Array) -> Dictionary:
	var totals={}
	for k in before:totals[k]={"now":before[k],"diff":after[k]-before[k],"risk":k in risks}
	return totals

static func close(s: Dictionary,c: Dictionary) -> Dictionary:
	return {"month":s.month,"news":[],"net":Net.edges(s,c),"delta":0,"cost":s.spent,"tax":0,"regions":{},"totals":figures(total(s),total(s),[])}
