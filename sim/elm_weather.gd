extends RefCounted
## White Elm's optional experiment only. Temperatures are tenths of a degree,
## combustion and distribution are finite. Queries do not advance the sky.
const Clock=preload("res://sim/calendar.gd")

static func blend(old:int,target:int,memory:int)->int:
	return roundi((old*memory+target*(100-memory))*.01)

static func step(last:Dictionary,c:Dictionary,month:int,dust:int)->Dictionary:
	var rules=c.elm
	var m=Clock.date(month,c).month
	var air=rules.air[m-1]-last.cold
	var soil=blend(last.soil,air,rules.soil_memory)
	var water=blend(last.water,air,rules.water_memory)
	var ice=water<rules.breaks if last.ice else water<=rules.freezes
	var crop=last.crop
	if m==3:crop="wait"
	if m in rules.sowing and crop=="wait":
		if soil>=rules.germination:crop="sown"
		elif m==rules.sowing.back():crop="lost"
	var load=mini(rules.max_cold,roundi(dust*rules.dust_cooling*.01))
	return {"month":month,"sun":maxi(0,100-dust),"air":air,"soil":soil,"water":water,"ice":ice,
		"cold":blend(last.cold,load,rules.cold_memory),"crop":crop}

# Recreate local heat history from the same public seed, with a private cursor.
# The first eight months are the normal game. Activation is a replayable order.
static func enable(s,c):
	var sky={"x":s.seed,"dust":0}
	var state={"cold":0,"soil":12,"water":18,"ice":false,"crop":"wait"}
	for t in range(1,s.month+1):
		sky=Clock.next(sky,t,c)
		state=step(state,c,t,sky.dust)
	state.total={"missing":0,"stopped":0,"first":0,"restored":0,"spent":0,"thaw":0,"missed":0}
	s.elm=state

static func advance(s,c):
	var prev=s.elm
	var nxt=step(prev,c,s.month,s.sky.dust)
	nxt.total=prev.total
	if prev.ice and not nxt.ice:nxt.total.thaw=s.month
	if nxt.crop=="lost" and prev.crop!="lost":nxt.total.missed+=1
	s.elm=nxt

# Propagate both edges of the public forecast. Forecast quality never changes a
# physical state. With cold memory even a bright month can have closed reaches.
static func outlook(s,c)->Array:
	if not s.get("elm",{}):return []
	var rows=[]
	var high=s.elm
	var low=s.elm
	var base=s.duplicate()
	base.month=s.elm.month
	for sample in Clock.outlook(base,c):
		high=step(high,c,sample.month,sample.low)
		low=step(low,c,sample.month,sample.high)
		rows.append({"month":sample.month,"low":low,"high":high,"open":not low.ice,
			"closed":high.ice,"possible":low.ice and not high.ice})
	return rows

static func frozen(s,c,at:=0)->bool:
	var when=at if at else s.month
	if s.get("elm",{}):
		var n=when-s.elm.month
		if n==0:return s.elm.ice
		if n>=1 and n<=c.veil.reach[s.forecast]:
			return outlook(s,c)[n-1].low.ice # plan freight against the colder bound
	return Clock.date(when,c).ice

static func _separation(c,id:String)->float:
	var p=c.parcels.F[id]
	var hub=c.elm.works
	return Vector2(p.x-hub[0],p.z-hub[2]).length()

static func distance(c,id:String)->int:
	# White Elm: two metres per world unit (tools/model/elm_base.py).
	return roundi(_separation(c,id)*2.)

static func pressure(s,c,id:String)->int:
	var cfg=c.elm
	var loss=0
	if id:
		loss=roundi(snappedf(_separation(c,id),.1)*cfg.loss+maxf(0.,c.parcels.F[id].y-cfg.works[1])*cfg.lift)
	return maxi(1,cfg.head-loss+int("heating" in s.regions.F.built)*cfg.upgrade_head+int("insulate" in s.learned)*cfg.lagging)

static func heating(s,c,staff:Dictionary,basic:int,eaten:int)->Dictionary:
	var home=s.regions.F
	var cfg=c.elm
	var load=maxi(0,cfg.base_heat-s.elm.air)
	var reach=home.pop
	var exposed=0
	var sites={}
	for id in staff.lots:
		var n=staff.lots[id].occupied
		if n<=0:continue
		var head=pressure(s,c,id)
		var short=0 if head>=load else ceili(n*(load-head)/float(load))
		sites[id]=short
		reach-=short
		exposed=maxi(exposed,ceili(100.*short/n))
	var thermal=cfg.boiler+int("heating" in home.built)*cfg.upgrade_boiler
	var furnace=home.pop if not load else mini(home.pop,floori(thermal/float(load)))
	var plant=mini(furnace,reach)
	var fuel=home.pop if not load or not basic else floori(home.pop*eaten/float(basic))
	var served=mini(plant,fuel)
	# Throttle industrial steam first if a residential branch has a large
	# pressure loss. Do this before dispatch so idle works burn no coal.
	var diverted=exposed>=cfg.limit or furnace*100<home.pop*(100-cfg.limit)
	return {"population":home.pop,"served":served,"miss":home.pop-served,"pipe":home.pop-reach,
		"boiler":maxi(0,reach-furnace),"fuel":maxi(0,plant-fuel),"sites":sites,"curtail":diverted,
		"load":load,"head":pressure(s,c,""),"available":eaten,"requested":basic}

static func record(s,c,local):
	var coal=local.goods.coal
	var h=heating(s,c,local.staff,coal.basic,coal.eaten)
	var total=s.elm.total
	h.stopped=h.curtail or local.stopped>0
	total.missing+=h.miss
	total.stopped+=int(h.stopped)
	if h.miss:
		if not total.first:total.first=s.month
		total.restored=0
	elif total.first and not total.restored:total.restored=s.month
	h.total=total.duplicate()
	local.heating=h
	local.weather=s.elm.duplicate(true)
