extends RefCounted
## Independent local slots. A save is verified before an atomic rename. Read never alters the files.
const Game=preload("res://sim/game.gd")
const FORMAT=2
const BAD="存档内容损坏，原文件已保留。"
const OLD="存档版本与本版不兼容，原文件已保留。"
const LIGHTS=["auto","day","dusk","night","dawn"]
const TEXT=[.9,1.,1.15,1.3]
const LOCATIONS=["A","B","C","D","F","G","H","I","J","K","L","M","W"]
var folder: String

func _init(path: String="user://"):
	folder=path
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(path))

func path_of(slot: String) -> String:
	return folder.path_join(slot+".json")

func _number(n) -> bool:
	return (n is int or n is float) and is_finite(n)

func _validate_view(view) -> bool:
	if not view is Dictionary:return false
	if not view.get("area") is String or not view.get("previous") is String:return false
	if not view.area in LOCATIONS or not view.previous in LOCATIONS.slice(0,12):return false
	if not view.get("poses") is Dictionary or not view.get("selection") is String:return false
	for flag in ["skipped","mail_stowed"]:
		if not view.get(flag,false) is bool:return false
	if not view.get("layer","lands") in ["lands","lines","goods"]:return false
	for name in view.poses:
		if not name in LOCATIONS:return false
		var p=view.poses[name]
		if not p is Dictionary or p.size()!=5:return false
		for k in ["x","y","z","angle","span"]:
			if not _number(p.get(k)):return false
		if name=="W":
			if absf(p.x)>1300 or absf(p.z)>900 or p.span<50 or p.span>2000:return false
		elif absf(p.x)>60 or absf(p.y)>25 or absf(p.z)>60 or p.span<6 or p.span>125:return false
	return true

func _validate_options(op) -> bool:
	if not op is Dictionary or not op.get("light") is String or not op.light in LIGHTS:return false
	if not op.get("skin","field") is String or not op.get("skin","field") in ["field","cabin"]:return false
	if not _number(op.get("scale")) or not float(op.scale) in TEXT:return false
	if op.has("audio_levels"):
		var levels=op.audio_levels
		if not levels is Dictionary or levels.size()!=4:return false
		for k in ["ui","notice","world","music"]:
			if not levels.get(k) is int or levels[k]<0 or levels[k]>100:return false
	for b in ["muted","guide","auto_pause","labels","reflections"]:
		if not op.get(b) is bool:return false
	return true

func _verified(d) -> String:
	if not d is Dictionary or not d.get("state") is Dictionary:return BAD
	if not _validate_view(d.get("view")) or not _validate_options(d.get("options")):return BAD
	var s=d.state
	var g=Game.new()
	if s.get("version")!=g.c.version or s.get("scenario")!=g.c.scenario or s.get("algorithm")!=g.c.algorithm:return OLD
	if not s.get("seed") is int or not g.start(s.seed):return BAD
	g.replaying=true
	g.auto_pause=false
	if not _number(d.get("speed")) or not d.speed in g.c.calendar.speeds:return BAD
	if not d.get("decisions") is Array or not d.get("closed") is int:return BAD
	if d.closed<0 or d.closed>10000 or s.get("month") not in [d.closed+1,d.closed]:return BAD
	if not s.get("day") is int or s.day<1 or s.day>g.c.calendar.days:return BAD
	if not _number(s.get("part")) or s.part<0 or s.part>=1:return BAD
	s.part=float(s.part)
	var step=0
	for m in range(1,d.closed+2):
		if g.s.result:break
		while step<d.decisions.size():
			var cmd=d.decisions[step]
			if not cmd is Dictionary or not cmd.get("month") is int or not cmd.get("day") is int:return BAD
			if cmd.month>m:break
			if cmd.month!=m or cmd.day<g.s.day or cmd.day>g.c.calendar.days:return BAD
			for key in ["op","id","arg"]:
				if not cmd.get(key) is String:return BAD
			if not cmd.get("opts") is Dictionary:return BAD
			g.s.day=cmd.day
			if g.order(cmd.op,cmd.id,cmd.arg,cmd.opts):return BAD
			step+=1
		if m<=d.closed:g.skip_month()
	if step!=d.decisions.size() or g.decisions!=d.decisions or s.day<g.s.day or g.reports.size()!=d.closed:return BAD
	g.s.day=s.day
	g.s.part=float(s.part)
	if g.s!=s or (s.result and (s.day!=g.c.calendar.days or s.part!=0.)):return BAD
	for k in [d.view.area,d.view.previous]:
		if k!="W" and not g.s.regions[k].known:return BAD
	# Hydrate in deterministic insertion order. Sorted JSON is never allowed to
	# change route tie-breaks, city order or the ordering of local decisions.
	d.state=g.s
	d.reports=g.reports
	d.events=g.events
	d.decisions=g.decisions
	return ""

func _json(text: String):
	var json=JSON.new()
	if json.parse(text)!=OK:return null
	return json.data

func _read(path: String,settings: bool=false,verify:=true) -> Dictionary:
	if not FileAccess.file_exists(path):return {"error":"暂无存档"}
	var f=FileAccess.open(path,FileAccess.READ)
	if not f or f.get_length()>8*1024*1024:return {"error":BAD}
	var envelope=_json(f.get_as_text())
	f.close()
	if not envelope is Dictionary or not envelope.get("payload") is String:return {"error":BAD}
	if not _number(envelope.get("format")) or envelope.format!=FORMAT:return {"error":OLD}
	if not envelope.get("digest") is String or envelope.digest!=envelope.payload.sha256_text():return {"error":BAD}
	var data=Game.integers(_json(envelope.payload))
	var error=""
	if settings:
		if not _validate_options(data):error=BAD
	elif verify:error=_verified(data)
	if error:return {"error":error}
	if not settings:
		for pose in data.view.poses.values():
			for key in pose:pose[key]=float(pose[key])
		data.state.part=float(data.state.part)
	return {"data":data,"error":""}

func _write(slot: String,data: Dictionary,settings: bool=false) -> String:
	var path=path_of(slot)
	if FileAccess.file_exists(path):
		var old=_json(FileAccess.get_file_as_string(path))
		if old is Dictionary and old.has("format") and old.format!=FORMAT:return OLD
	var tmp=path+".part"
	var payload=JSON.stringify(data,"",true,true)
	var f=FileAccess.open(tmp,FileAccess.WRITE)
	if not f:return "存档室无法写入，请检查可用空间和目录权限。"
	f.store_string(JSON.stringify({"format":FORMAT,"digest":payload.sha256_text(),"payload":payload}))
	f.flush()
	var failed=f.get_error()!=OK
	f.close()
	if failed or _read(tmp,settings,false).error!="":return "写入校验失败，原存档已保留。"
	if DirAccess.rename_absolute(ProjectSettings.globalize_path(tmp),ProjectSettings.globalize_path(path))!=OK:
		return "无法更新存档，原存档已保留。"
	return ""

func save(slot: String,game,view: Dictionary,options: Dictionary) -> String:
	return _write(slot,{"state":game.s,"speed":game.speed,"view":view,"options":options,"decisions":game.decisions,"closed":game.reports.size()})

func open_slot(slot: String) -> Dictionary:
	return _read(path_of(slot))

func restore(slot: String,game) -> Dictionary:
	var check=open_slot(slot)
	if check.error:return check
	var d=check.data
	game.s=d.state
	game.decisions=d.decisions
	game.reports=d.reports
	game.events=d.events
	game.clear_cache()
	game._registered={}
	game.s.part=float(game.s.part)
	game.speed=float(d.speed)
	game.paused=true
	game.notice=""
	return check

func settings(op: Dictionary) -> String:return _write("preferences",op,true)
func preferences() -> Dictionary:return _read(path_of("preferences"),true).get("data",{})
