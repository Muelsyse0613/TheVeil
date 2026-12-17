extends RefCounted
const Calendar=preload("res://sim/calendar.gd")
const Ledger=preload("res://sim/ledger.gd")
const SCENARIO="res://data/north_line.json"

var c: Dictionary
var s: Dictionary
var paused := true
var speed := 1.0
var auto_pause := true
var notice := ""
signal settled(report: Dictionary)
signal changed
signal new_day

static func integers(value):
	if value is Dictionary:
		for k in value: value[k]=integers(value[k])
	elif value is Array:
		for i in value.size(): value[i]=integers(value[i])
	elif value is float and value==floor(value):
		return int(value)
	return value

func _init(seed_value: int=41):
	c=integers(JSON.parse_string(FileAccess.get_file_as_string(SCENARIO)))
	start(seed_value)

func start(seed_value: int) -> bool:
	if seed_value<1 or seed_value>2147483646: return false
	s=c.begin.duplicate(true)
	s.merge({"version":c.version,"scenario":c.scenario,"algorithm":c.algorithm,"seed":seed_value,
		"series":Calendar.series(seed_value,c),"month":1,"day":1,"part":0.0,
		"finished":{},"civil":{},"corps":{},"can_reach":true,"wire":false,"south":false,"north":false,
		"contract":"","auto_trade":true,"reserve":c.train.reserve,"exchanges":0,"lease_active":false,
		"morale":c.begin.morale,"shortage_streak":0,"forecast":0,"ration":false,"spent":0,"result":"",
		"flags":{},"events":[],"history":[],"reports":[],"decisions":[]})
	paused=true
	speed=1.0
	notice=""
	record("电报局","截获北方来电，字迹残缺。","telegram")
	changed.emit()
	return true

func date(month: int=0) -> Dictionary:
	return Calendar.date(s.month if month==0 else month,c)

func reading() -> int: return s.series[s.month-1]
func grade() -> int: return Calendar.grade(reading(),c)
func forecast() -> Array:
	var out=Calendar.outlook(s,c)
	for it in out:
		if it.known:
			var a=Ledger.rates(s,c,it.month,it.z0)
			var b=Ledger.rates(s,c,it.month,it.z1)
			it.merge({"min_grain":b.grain,"max_grain":a.grain,"min_heat":a.heat,"max_heat":b.heat})
	return out

func record(source: String, text: String, target: String) -> void:
	s.events.append({"month":s.month,"day":s.day,"source":source,"text":text,"target":target})

func validate(id: String, site: String="", value: int=0) -> String:
	if s.result: return "本局已经结束"
	if c.projects.has(id):
		var p=c.projects[id]
		if site!="" and site!=c.sites[id]: return "坡地仅能采矿" if id=="town" else "所选地块不适合这项工程"
		if s.finished.has(id): return "工程已完成"
		if s[p.crew]:
			return ("工兵团正忙" if p.crew=="corps" else "施工队正忙")+" · 还需 %d 个月" % s[p.crew].left
		if id=="survey" and not s.can_reach: return "驿道无法通行"
		if p.has("requires") and not s.finished.has(p.requires):return "需先"+c.projects[p.requires].name
		if p.get("contract",false) and not s.contract:return "需先与北汀签约"
		if p.cost>s.materials_a:return "还缺 %d 建材" % (p.cost-s.materials_a)
	elif c.contracts.has(id):
		if not s.wire:return "需先恢复电报"
		if s.contract:return "本局已签署协议"
		if s.materials_a<c.contracts[id].cost:return "还缺 %d 建材" % (c.contracts[id].cost-s.materials_a)
	elif id in ["rat","free"]:
		if s.ration==(id=="rat"):return "该政策已生效"
	elif id in ["stop","resume","reserve"]:
		if not s.contract:return "尚未签约"
		if s.exchanges>=c.train.max:return "约定班次已用尽"
		if id=="reserve" and not value in c.train.reserves:return "保留量不在可选范围"
		if id!="reserve" and s.auto_trade==(id=="resume"):return "发车设置未改变"
	else:return "未知指令"
	return ""

func command(id: String,site: String="",value: int=0) -> String:
	var reason=validate(id,site,value)
	if reason:return reason
	var cost=0
	if c.projects.has(id):
		var p=c.projects[id]
		s[p.crew]={"id":id,"left":p.months}
		cost=p.cost
		record(c.regions[p.region].name,p.name+"已开工。",p.region)
	elif c.contracts.has(id):
		s.contract=id
		s.auto_trade=true
		s.lease_active=id=="lease"
		cost=c.contracts[id].cost
		record("北汀","签署"+c.contracts[id].name+"，获准修复北段。","E")
	elif id in ["rat","free"]:
		s.ration=id=="rat"
		record("政务厅","启用紧急配给。" if s.ration else "解除紧急配给。","policy")
	elif id=="reserve":
		s.reserve=value
		record("车站","燃料保留量改为 %d 批。"%value,"E")
	else:
		s.auto_trade=id=="resume"
		record("车站","恢复北线发车。" if s.auto_trade else "暂停北线发车。","E")
	s.materials_a-=cost
	s.spent+=cost
	s.decisions.append({"month":s.month,"day":s.day,"id":id,"site":site,"value":value})
	_risk()
	changed.emit()
	return ""

func preview(override_ration=null) -> Dictionary:
	if s.result:return s.reports.back().duplicate(true)
	var copy=s.duplicate(false)
	if override_ration!=null:copy.ration=override_ration
	return Ledger.close(copy,c)

func _first(key: String, source: String, text: String, target: String) -> void:
	if s.flags.has(key):return
	s.flags[key]=s.month
	record(source,text,target)
	if auto_pause:
		paused=true
		notice=key

func _risk():
	if not s.result and not s.flags.has("risk"):
		var report=preview()
		if report.shortage_units>0:
			_first("risk","调度室","本月预计缺粮 %d、缺燃料 %d。"%[report.lack_grain,report.lack_fuel],"ledger")

func _finish(crew: String) -> void:
	var job=s[crew]
	if job.is_empty():return
	job.left-=1
	if job.left>0:return
	var id=job.id
	s.finished[id]=s.month
	s[crew]={}
	if crew=="corps":
		var mark={"survey":"首次越过镜山口，接通北汀电报","ad":"抢通南段","de":"北线全线通车","plate":"找回旧观测站的玻璃底片"}
		s.history.append({"month":s.month,"text":mark[id]})
	if id=="survey":
		s.wire=true
		_first("reply","北汀站","收到完整回电。双方可以谈判，铁路仍未接通。","telegram")
	else:
		if id=="ad":s.south=true
		if id=="de":s.north=true
		record("工程局",c.projects[id].name+"已完成。",c.projects[id].region)

func _settle() -> void:
	var report=Ledger.close(s,c)
	s.reports.append(report)
	s.merge(report.end,true)
	if report.shortage_units:
		record("灯港","发生断供，缺粮 %d、缺燃料 %d。"%[report.lack_grain,report.lack_fuel],"ledger")
	if report.trade.ok:
		var msg="第 %d 班抵达，运回 %d 粮，付出 %d 燃料。"%[s.exchanges,report.trade.grain,report.trade.fuel]
		if s.exchanges==1:_first("arrival","北线",msg,"E")
		else:record("北线",msg,"E")
	_finish("civil")
	_finish("corps")
	if s.finished.has("plate"):
		var level=2 if s.exchanges>=c.veil.joint_after else 1
		if s.forecast!=level:
			s.forecast=level
			record("天文台","启用"+c.veil.forecast[level]+"，可预报 %d 个月。"%c.veil.reach[level],"forecast")
	if s.shortage_streak>=c.economy.collapse_after or s.morale<=0:
		s.result="collapse"
	elif s.month>=c.calendar.months:
		s.result="reconnected" if s.exchanges>=c.economy.reconnect_after else "wintered"
	if s.lease_active and (s.exchanges>=c.train.max or s.result):
		s.lease_active=false
		record("北汀","粮栈经营权已归还。","E")
	if s.result:
		paused=true
		s.part=0.0
	else:
		s.month+=1
		s.day=1
		s.spent=0
		_risk()
	settled.emit(report)
	changed.emit()

func advance_day() -> void:
	if s.result:return
	if s.day==c.calendar.days:
		_settle()
	else:
		s.day+=1
	new_day.emit()

func skip_month() -> void:
	paused=true
	var month=s.month
	s.part=0.0
	while not s.result and s.month==month:advance_day()

func advance(delta: float) -> void:
	if paused or s.result or delta<=0:return
	# A settlement listener (autosave) must always see the start of the new day.
	var elapsed: float=s.part+delta*speed/c.calendar.seconds
	while elapsed>=1.0-0.00000001 and not paused and not s.result:
		elapsed=maxf(0.0,elapsed-1.0)
		s.part=0.0
		advance_day()
	if not paused and not s.result:s.part=elapsed
