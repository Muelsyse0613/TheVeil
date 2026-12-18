extends RefCounted
## One writer. Every player action passes through quote() before it can be
## recorded. No display, audio or pacing value participates in the simulation.
const Annual=preload("res://sim/annual.gd")
const Calendar=preload("res://sim/calendar.gd")
const Elm=preload("res://sim/elm_weather.gd")
const Net=preload("res://sim/network.gd")
const Expedition=preload("res://sim/expedition.gd")
const Works=preload("res://sim/works.gd")
const Dispatch=preload("res://sim/dispatch.gd")
const Ledger=preload("res://sim/ledger.gd")
const Counsel=preload("res://sim/counsel.gd")
const Academy=preload("res://sim/academy.gd")
const People=preload("res://sim/people.gd")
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
var _docket: Array
var _trials: Dictionary
var _registered: Dictionary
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

func _init(seed_value: int=41,config: Dictionary={}):
	if config:
		c=config
		return
	c=integers(JSON.parse_string(FileAccess.get_file_as_string(SCENARIO)))
	c.elm=integers(JSON.parse_string(FileAccess.get_file_as_string("res://data/elm_weather.json")))
	c.works=integers(JSON.parse_string(FileAccess.get_file_as_string("res://data/works.json")))
	c.markets=integers(JSON.parse_string(FileAccess.get_file_as_string("res://data/markets.json")))
	c.towns=integers(JSON.parse_string(FileAccess.get_file_as_string("res://data/towns.json")))
	c.people=integers(JSON.parse_string(FileAccess.get_file_as_string("res://data/people.json")))
	c.parcels=JSON.parse_string(FileAccess.get_file_as_string("res://data/parcels.json"))
	c.academy=integers(JSON.parse_string(FileAccess.get_file_as_string("res://data/academy.json")))
	c.tech=c.academy.tech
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
			"reserve":{"food":0,"coal":0},"built":{},"job":{},"id":k,
			"policy":{"food":{"target":0,"budget":16,"auto":1},"coal":{"target":0,"budget":16,"auto":1}},
			"lack":0,"prices":{"food":1,"coal":1},"opened":{"food":0,"coal":0}}
	Towns.register(s,c)
	Academy.register(s,c)
	Annual.register(s)
	decisions=[]
	reports=[]
	events=[]
	notice=""
	paused=true
	speed=1.
	_registered={}
	_notify()
	return true

func date(m: int=0) -> Dictionary:
	var when=m if m else s.month
	var result=Calendar.date(when,c)
	if s.get("elm",{}):result.ice=Elm.frozen(s,c,when)
	return result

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
		"season_trial":
			if id=="F" and s.seed in [44,48] and s.month==9 and s.day==1 and s.regions.F.city and not s.get("elm",{}):
				q={"error":"","cost":0,"title":"白榆湾气候观测开始"}
			else:q={"error":"请从调度台进入白榆湾气候对照。"}
		"build":q=Works.quote(s,c,id,arg,opts)
		_:
			if op in Academy.ORDERS:q=Academy.quote(s,c,op,id,opts)
			elif op in Towns.ACTIONS:q=Towns.quote(s,c,op,id,arg,opts)
			elif op in Dispatch.ORDERS:q=Dispatch.quote(s,c,op,id,arg,opts)
	if not q.error and q.cost>0 and q.cost>s.treasury:q.error="国库还缺 %d 镑。"%(q.cost-s.treasury)
	return q

func order(op: String,id: String="",arg: String="",opts: Dictionary={}) -> String:
	var q=quote(op,id,arg,opts)
	if q.error:return q.error
	match op:
		"move","survey","return","pontoon":Expedition.issue(s,c,op,q)
		"season_trial":Elm.enable(s,c)
		"build":
			Works.issue(s,q)
			if arg=="heating":s.elm.total.spent+=q.cost
		_:
			if op in Academy.ORDERS:Academy.issue(s,op,id,opts,q)
			elif op in Towns.ACTIONS:
				Towns.issue(s,c,op,id,arg,q)
				if q.months:Works.issue(s,q)
			elif op in Dispatch.ORDERS:Dispatch.issue(s,op,id,arg,opts,q)
	if op=="halt":Academy.connect_stations(s,c)
	if q.cost:
		s.treasury-=q.cost
		s.spent+=q.cost
		s.expenses.append({"id":id,"op":op,"cost":q.cost,"text":q.title})
	decisions.append({"month":s.month,"day":s.day,"op":op,"id":id,"arg":arg,"opts":opts.duplicate(true)})
	events.append({"month":s.month,"day":s.day,"at":id if id in s.regions else "","id":op,"text":q.title})
	_notify()
	return ""

func clear_cache():
	_projection={}
	_docket=[]
	_trials={}

func issues()->Array:
	if s.result:return []
	if not _docket:_docket=Counsel.collect(s,c,preview())
	return _docket

func issue(key):
	for d in issues():
		if d.key==key:return d
	return {}

static func read_code(code: String):
	var parts=(code+"//////").split("/",true)
	var extras={}
	if parts[3].is_valid_int():extras.n=int(parts[3])
	if parts[0]=="found":
		if extras.get("n",0) in [2,3,4]:extras.n*=100 # play back pre-0.3 route notation
		extras.source=parts[4]
		extras.tier=int(parts[5])
	if parts[0] in ["street","zone","hold","unhold","withdraw","wing"] and parts[3]:
		extras.lots=Array(parts[3].split(",",false))
	if parts[0]=="transfer":
		extras.to=parts[4]
		extras.relief=parts[5]!="reserve"
	return {"op":parts[0],"id":parts[1],"arg":parts[2],"opts":extras}

func trial(code: String)->Dictionary:
	if code in _trials:return _trials[code]
	var cmd=read_code(code)
	var q=quote(cmd.op,cmd.id,cmd.arg,cmd.opts)
	var data={"quote":q,"after":{}}
	if not q.error:
		var other=get_script().new(s.seed,c)
		other.replaying=true
		other.s=s.duplicate(true)
		var err=other.order(cmd.op,cmd.id,cmd.arg,cmd.opts)
		if not err:data.after=other.preview()
	_trials[code]=data
	return data

func _notify():
	People.sync(s,c)
	clear_cache()
	if not replaying:changed.emit()

func preview() -> Dictionary:
	if s.result:return reports.back()
	if not _projection:_projection=_close(s.duplicate(true))
	return _projection

func _close(state: Dictionary) -> Dictionary:
	var report=Ledger.close(state,c)
	Works.finish(state,c,report)
	Towns.grow(state,c,report)
	state.hires={}
	Expedition.finish(state,c,report)
	People.sync(state,c)
	Academy.finish(state,c,report)
	Annual.account(state,c,report)
	state.expenses=[]
	state.spent=0
	if not state.result:
		state.month+=1
		state.day=1
		state.sky=Calendar.next(state.sky,state.month,c)
		if state.get("elm",{}):Elm.advance(state,c)
	Academy.connect_stations(state,c)
	return report

func alert_levels()->Dictionary:
	var urgent={}
	for d in issues():
		if d.rank>=70:
			var severity=2 if d.due==s.month else 1
			if d.kind=="bridge" and not preview().net[d.route].cap:severity=3
			if preview().streak>=c.economy.collapse_after or preview().morale<=0:severity=4
			urgent[d.key]=severity
	return urgent

func _settle():
	var report=_close(s)
	reports.append(report)
	for item in report.news:
		var line=item.duplicate()
		line.merge({"month":report.month,"day":c.calendar.days})
		events.append(line)
	if s.result:paused=true
	if report.news and auto_pause:paused=true
	if not replaying and not s.result and report.month==s.flags.get("review",0):
		notice="ending"
		paused=true
	clear_cache()
	if not replaying:
		if auto_pause and not s.result:
			var urgent=alert_levels()
			for key in urgent:
				if urgent[key]>_registered.get(key,0):paused=true
			_registered=urgent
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
