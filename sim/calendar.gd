extends RefCounted
## No use of the runtime RNG. The complete series never leaves the simulation or saves.
static func series(seed_value: int, cfg: Dictionary) -> Array:
	var x = seed_value
	var p = cfg.veil
	var q: Array = []
	q.resize(cfg.calendar.months)
	q.fill(0)
	for _i in p.draws:
		x = (x * 48271) % 2147483647
		var index: int = p.earliest - 1 + x % p.range
		x = (x * 48271) % 2147483647
		q[index] += p.strength + x % p.spread
	var previous: int = 0
	for i in q.size():
		previous = (previous*3 >> 2) + q[i]
		q[i] = previous
	return q

static func grade(reading: int, cfg: Dictionary) -> int:
	return int(reading >= cfg.veil.limits[0])+int(reading >= cfg.veil.limits[1])

static func date(month: int, cfg: Dictionary) -> Dictionary:
	var index: int = cfg.calendar.start + month - 2
	var m: int = index % 12 + 1
	var year: int = cfg.calendar.year + floori(index/12.0)
	return {"year":year,"month":m,"winter":cfg.calendar.heating.has(m),
			"season":["冬","春","夏","秋"][floori(m%12/3.0)],"short":"%d 年 %02d 月" % [year,m]}

static func outlook(state: Dictionary, cfg: Dictionary) -> Array:
	var result := []
	var p = cfg.veil
	var width: int = p.width[state.forecast]
	for i in range(1,mini(p.reach.back(),cfg.calendar.months-state.month)+1):
		var entry = {"month":state.month+i, "known":i<=p.reach[state.forecast]}
		if entry.known:
			var v: int = state.series[entry.month-1]
			var low: int = v-v%width
			entry.merge({"low":low,"high":low+width-1,"z0":grade(low,cfg),"z1":grade(low+width-1,cfg)})
		result.append(entry)
	return result
