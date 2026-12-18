extends RefCounted
## One physical edge per mode, in both directions. A traveller may cross a
## ruined bridge on foot. A cart, a reserve transfer and a trader share capacity.
const Elm=preload("res://sim/elm_weather.gd")

static func other(e: Dictionary,at: String) -> String:
	return e.a if e.b==at else (e.b if e.a==at else "")

static func incident(s: Dictionary,c: Dictionary,id: String,lead: int=0) -> Dictionary:
	if s.get("elm",{}):return {}
	for f in c.transport.emergencies:
		if f.id==id and s.month+lead>=f.month and s.month<f.month+f.span and f.month>s.repairs.get(id,0):
			return f
	return {}

static func edge(s: Dictionary,c: Dictionary,id: String) -> Dictionary:
	var e: Dictionary=c.routes[id]
	var a=s.regions[e.a]
	var b=s.regions[e.b]
	var mx: int=e.cap
	var cause=""
	var mode: String=e.mode
	var fare=3
	var hazard=incident(s,c,id)
	var temporary=s.pontoons.get(id,0)>=s.month and (not hazard.is_empty() or (id=="gd" and "bridge" not in s.regions.G.built))
	var held=a.owned and b.owned
	var foot=true
	var level=s.links.get(id,"")
	var exists=not e.has("parallel") or id in s.links
	if mode=="river":
		fare=1
		if not held or (e.has("ferry") and not s.regions[e.ferry].built.has("ferry")):
			cause="渡口未开"
		elif Elm.frozen(s,c):cause="河面封冻"
		foot=not cause
	elif mode=="rail":
		fare=2
		if level=="signal":mx+=c.transport.block_bonus
		for r in [a,b]:
			if "depot" in r.built:mx+=3
		if hazard and not temporary:
			cause=hazard.reason
			foot=false
	else:
		if level=="pave":mx+=c.transport.road_bonus
		if a.civic.kind=="transfer" or b.civic.kind=="transfer":mx+=c.towns.focus_road
		if "station" in a.built or "station" in b.built:mx+=2
		if e.get("bridge",false) and not "bridge" in s.regions.G.built and not temporary:cause="断桥，仅能步行"
	if not exists:
		cause="铁路尚未铺设"
		foot=false
	elif temporary and (hazard or (id=="gd" and not s.regions.G.built.has("bridge"))):
		mx=mini(e.cap,c.transport.temporary)
		mode="road"
		fare=4
	if id in s.halts:cause="货运停开"
	if id in s.hires:mx+=c.markets.boost
	var charted=a.known and b.known
	return {"a":e.a,"b":e.b,"mode":mode,"cap":mx if not cause else 0,"design":mx,"foot":foot,
		"exists":exists,"charted":charted,"held":held,"reason":cause,"fare":fare,"army":0,"sent":0,"temporary":temporary,"used":0}

static func edges(s: Dictionary,c: Dictionary,with_army:=true) -> Dictionary:
	var out={}
	for id in c.routes:
		if c.routes[id].has("parallel") and not id in s.links:continue
		out[id]=edge(s,c,id)
	if with_army:
		var job=s.teams.army.job
		if job and job.type=="move" and job.index<job.legs.size():
			var key=passage(out,job.legs[job.index])
			if key:
				var current=out[key]
				current.army=mini(current.cap,c.field.load)
				current.used=current.army
	return out

# A journey spans months. Recheck the current leg against this month's
# actual edges. Only equivalent crossings between its two banks may substitute.
static func passage(net: Dictionary,leg: Dictionary) -> String:
	if leg.edge in net and net[leg.edge].foot:return leg.edge
	var best=""
	for key in net:
		var e=net[key]
		if not e.foot or other(e,leg.from)!=leg.to:continue
		if best=="" or (e.cap>0 and net[best].cap==0) or (e.mode=="road" and e.cap>0):best=key
	return best

static func remaining(e: Dictionary) -> int:
	return maxi(0,e.cap-e.used)

static func room(path: Array,net: Dictionary) -> int:
	var limit=1000000
	for key in path:limit=mini(limit,remaining(net[key]))
	return limit

static func use(route: Array,net: Dictionary,n: int):
	for id in route:
		net[id].used+=n
		net[id].sent+=n

## The least-cost path is recomputed after an edge fills. Tie order is the
## recorded order of physical edges, never the iteration order of a save.
static func search(net: Dictionary,origin: String,goal: String,kind: String="merchant",via: String="") -> Dictionary:
	if origin==goal:return {"ok":true,"cost":0,"path":[],"places":[origin]}
	var best={origin:0}
	var prev={}
	var open=[origin]
	while open:
		var here: String=open[0]
		for p in open:
			if best[p]<best[here]:here=p
		open.erase(here)
		if here==goal:break
		for key in net:
			var e=net[key]
			var dest=other(e,here)
			if not dest:continue
			var w: int=e.fare
			match kind:
				"foot","army":
					if not e.foot:continue
					# Prefer all-weather ground paths for long expeditions.
					w=3 if e.mode=="rail" else (5 if e.mode=="river" else 4)
				"supply":
					if e.cap<=0 or not e.charted:continue
					if dest!=goal and not e.held:continue
				_:
					if not e.held or remaining(e)<=0:continue
					if via and e.mode!=via:continue
			var d: int=best[here]+w
			if d<best.get(dest,10000000):
				best[dest]=d
				prev[dest]=[here,key]
				if dest not in open:open.append(dest)
	if not best.has(goal):return {"ok":false,"cost":0,"path":[],"places":[]}
	var route=[]
	var cities=[goal]
	var at=goal
	while at!=origin:
		var pair=prev[at]
		route.push_front(pair[1])
		at=pair[0]
		cities.push_front(at)
	return {"ok":true,"cost":best[goal],"path":route,"places":cities}

static func describe(c: Dictionary,path: Array) -> String:
	var names=PackedStringArray()
	for k in path:names.append(c.regions[k].name)
	return " → ".join(names)

static func route_names(c: Dictionary,path: Array) -> String:
	var names=PackedStringArray()
	for k in path:names.append(c.routes[k].name)
	return "、".join(names)
