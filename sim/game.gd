extends RefCounted
## One writer. Every player action passes through quote() before it can be
## recorded. No display, audio or pacing value participates in the simulation.
const Calendar=preload("res://sim/calendar.gd")
const Net=preload("res://sim/network.gd")
const Expedition=preload("res://sim/expedition.gd")
const Works=preload("res://sim/works.gd")
const Dispatch=preload("res://sim/dispatch.gd")
const Ledger=preload("res://sim/ledger.gd")
const Towns=preload("res://sim/towns.gd")
const SCENARIO="res://data/south.json"
var c: Dictionary
var s: Dictionary
var decisions: Array
var reports: Array
var events: Array
var paused := true
var speed := 1.0
var auto_pause := true
var notice := ""
var replaying:=false
var _projection: Dictionary
signal settled(report: Dictionary)
signal changed
signal new_day

static func integers(value):
	if value is Dictionary:
		for k in value:value[k]=integers(value[k])
	elif value is Array:
		for i in value.size():value[i]=integers(value[i])
	elif value is float and value==floor(value):return int(value)
	return value

func _init(seed_value: int=41):
	c=integers(JSON.parse_string(FileAccess.get_file_as_string(SCENARIO)))
	c.works=integers(JSON.parse_string(FileAccess.get_file_as_string("res://data/works.json")))
	c.markets=integers(JSON.parse_string(FileAccess.get_file_as_string("res://data/markets.json")))
	c.towns=integers(JSON.parse_string(FileAccess.get_file_as_string("res://data/towns.json")))
	start(seed_value)

func start(seed_value: int) -> bool:
	if seed_value<1 or seed_value>2147483646:return false
	s={"scenario":c.scenario,"version":c.version,"algorithm":c.algorithm,"seed":seed_value,
		"month":1,"day":1,"part":0.0,"sky":Calendar.next({"x":seed_value,"dust":0},1,c),
		"forecast":0,"samples":0,"plates":false,"treasury":c.economy.treasury,"spent":0,"expenses":[],
		"morale":c.economy.morale,"ration":false,"streak":0,"winters":0,"flags":{},"result":"",
		"transfers":[],"priority":"","first":"food","hires":{},"halts":{},"learned":{},
		"regions":{},"links":{},"repairs":{},"pontoons":{},"teams":{"science":Expedition.unit(),"army":Expedition.unit()}}
	for k in c.regions:
		var p=c.regions[k]
		var owned=p.has("start")
		var start_values=p.get("start",[0,0,0])
		s.regions[k]={"known":owned,"reached":owned,"owned":owned,"city":p.get("city",false),
			"pop":start_values[0],"stock":{"food":start_values[1],"coal":start_values[2]},
			"reserve":{"food":0,"coal":0},"built":{},"job":{},"blocks":[],
			"policy":{"food":{"target":0,"budget":16,"auto":1},"coal":{"target":0,"budget":16,"auto":1}},
			"lack":0,"prices":{"food":1,"coal":1},"opened":{"food":0,"coal":0}}
	Towns.register(s,c)
	decisions=[]
	reports=[]
	events=[]
	notice=""
	paused=true
	speed=1.
	_notify()
	return true

func date(m: int=0) -> Dictionary:
	return Calendar.date(m if m else s.month,c)

func reading() -> int:return s.sky.dust
func grade() -> int:return Calendar.grade(reading(),c)
func forecast() -> Array:return Calendar.outlook(s,c)

func region_name(id: String)->String:
	return c.regions[id].name

func places(key: String)->Array:
	var result=[]
	for k in s.regions:
		if s.regions[k][key]:result.append(k)
	return result

func quote(op: String,id: String="",arg: String="",opts: Dictionary={}) -> Dictionary:
	if s.result:return {"error":"本局已经结束。"}
	var q={"error":"无此指令。"}
	match op:
		"move","survey","return","pontoon":q=Expedition.quote(s,c,op,id,arg)
		"build":q=Works.quote(s,c,id,arg,opts)
		_:
			if op in Towns.ACTIONS:q=Towns.quote(s,c,op,id,arg,opts)
			elif op in Dispatch.ORDERS:q=Dispatch.quote(s,c,op,id,arg,opts)
	if not q.error and q.cost>0 and q.cost>s.treasury:q.error="国库还缺 %d 镑。"%(q.cost-s.treasury)
	return q

func order(op: String,id: String="",arg: String="",opts: Dictionary={}) -> String:
	var q=quote(op,id,arg,opts)
	if q.error:return q.error
	match op:
		"move","survey","return","pontoon":Expedition.issue(s,c,op,q)
		"build":Works.issue(s,q)
		_:
			if op in Towns.ACTIONS:
				Towns.issue(s,c,op,id,arg,q)
				if q.months:Works.issue(s,q)
			elif op in Dispatch.ORDERS:Dispatch.issue(s,op,id,arg,opts,q)
	if q.cost:
		s.treasury-=q.cost
		s.spent+=q.cost
		s.expenses.append({"id":id,"op":op,"cost":q.cost,"text":q.title})
	decisions.append({"month":s.month,"day":s.day,"op":op,"id":id,"arg":arg,"opts":opts.duplicate(true)})
	events.append({"month":s.month,"day":s.day,"at":id if id in s.regions else "","id":op,"text":q.title})
	_notify()
	return ""

func _notify():
	_projection={}
	if not replaying:changed.emit()

func preview() -> Dictionary:
	if s.result:return reports.back()
	if not _projection:_projection=_close(s.duplicate(true))
	return _projection

func _close(state: Dictionary) -> Dictionary:
	var report=Ledger.close(state,c)
	Works.finish(state,c,report)
	Towns.grow(state,c,report)
	Expedition.finish(state,c,report)
	state.expenses=[]
	state.spent=0
	if not state.result:
		state.month+=1
		state.day=1
		state.sky=Calendar.next(state.sky,state.month,c)
	return report

func _settle():
	var report=_close(s)
	reports.append(report)
	for item in report.news:
		var line=item.duplicate()
		line.merge({"month":report.month,"day":c.calendar.days})
		events.append(line)
	if s.result:paused=true
	if report.news and auto_pause:paused=true
	_projection={}
	if not replaying:
		settled.emit(report)
		changed.emit()

func advance_day():
	if s.result:return
	if s.day==c.calendar.days:_settle()
	else:s.day+=1
	if not replaying:new_day.emit()

func skip_month():
	if s.result:return
	paused=true
	s.part=0.
	s.day=c.calendar.days
	advance_day()

func advance(delta: float):
	if paused or s.result or delta<=0:return
	var elapsed: float=s.part+delta*speed/c.calendar.seconds
	while elapsed>=1.-1e-8 and not paused and not s.result:
		elapsed=maxf(0.,elapsed-1.)
		s.part=0.
		advance_day()
	if not paused and not s.result:s.part=elapsed
