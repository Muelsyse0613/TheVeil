extends RefCounted
## Absolute month 1 is April in year 17. A local integer stream produces
## independent dust fronts. Advancing a view never consumes a random draw.
static func grade(value: int, cfg: Dictionary) -> int:
	return int(value >= cfg.veil.limits[0]) + int(value >= cfg.veil.limits[1])

static func date(month: int,c: Dictionary) -> Dictionary:
	var idx: int=c.calendar.start+month-2
	var m=idx%12+1
	var year: int=c.calendar.year+floori(idx/12.)
	return {"year":year,"month":m,"winter":m in c.calendar.heating,"ice":m in c.calendar.ice,
		"season":["冬","春","夏","秋"][floori(m%12/3.)],"short":"%d 年 %02d 月"%[year,m]}

static func next(prev: Dictionary,m: int,c: Dictionary) -> Dictionary:
	var v=c.veil
	var roll: int=(prev.x*v.stride)%2147483647
	var front=roll%100<v.impulse and m>v.delay
	var x: int=roll*v.stride%2147483647
	var dust: int=floori(prev.dust*v.decay/100.) + (v.min+x%v.spread if front else 0)
	return {"x":x,"dust":dust}

static func outlook(s: Dictionary,c: Dictionary) -> Array:
	var v=c.veil
	var width: int=v.width[s.forecast]
	var data: Dictionary=s.sky
	var out=[]
	for i in range(1,v.reach[s.forecast]+1):
		data=next(data,s.month+i,c)
		var lo: int=data.dust-data.dust%width
		out.append({"month":s.month+i,"low":lo,"high":lo+width-1,"z0":grade(lo,c),"z1":grade(lo+width-1,c)})
	return out
