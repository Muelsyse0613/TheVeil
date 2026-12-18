extends RefCounted
## The main file and its previous generation are independent of other scenarios.
## Reads never rename anything. Only a verified new save can replace an old one.
const Game=preload("res://sim/game.gd")
const FORMAT=3
const BAD="存档内容损坏，原文件已保留。"
const OLD="此存档不属于 0.3 版。请用原版本打开，文件已保留。"
const EMPTY="暂无存档"
const BLOCKED="存档室无法访问文件，请检查目录权限和可用空间。"
const FAILED="写入校验失败，原存档已保留。"
const LIMIT=8*1024*1024
const LIGHTS=["auto","day","dusk","night","dawn"]
const TEXT=[.9,1.,1.15,1.3]
const LOCATIONS=["A","B","C","D","F","G","H","I","J","K","L","M","W"]
var folder: String
var _rules: Dictionary
var _cursor: Dictionary
var _known: Dictionary

func _init(path: String="user://"):
	folder=path
	if not _legacy_dir():DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(path))

func _legacy_dir()->bool:
	var absolute=ProjectSettings.globalize_path(folder).simplify_path().trim_suffix("/")
	if "northline" in absolute.to_lower().split("/") or "southshore" in absolute.to_lower().split("/"):return true
	var parent=DirAccess.open(absolute.get_base_dir())
	return parent!=null and parent.is_link(absolute.get_file()) and parent.read_link(absolute.get_file()).trim_suffix("/").get_file().to_lower() in ["northline","southshore"]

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
		if absf(p.angle)>1e9 or absf(p.y)>25:return false
		if name=="W":
			if absf(p.x)>1300 or absf(p.z)>900 or p.span<50 or p.span>2000:return false
		elif absf(p.x)>60 or absf(p.z)>60 or p.span<6 or p.span>125:return false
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

# Identify other campaigns before inspecting the UI or command schema.
func _identity(d,settings: bool)->String:
	if not d is Dictionary:return BAD
	if settings:
		if d.has("state"):return OLD
		return "" if _validate_options(d) else BAD
	if not d.get("state") is Dictionary:return OLD if _validate_options(d) else BAD
	if not _rules:_rules=Game.new().c
	var s=d.state
	if not s.get("scenario") is String:return BAD
	if s.scenario!=_rules.scenario:return OLD
	if not s.get("version") is int or not s.get("algorithm") is int:return BAD
	if s.version!=_rules.version or s.algorithm!=_rules.algorithm:return OLD
	# South's development builds before the annual ledger also used format 2.
	if not s.has("year") and not s.has("years") and s.has_all(["sky","regions","teams"]):return OLD
	return ""

# A writer can resume a previously replayed prefix. The cursor belongs solely
# to the verifier, never to the live game or a returned slot. A different
# seed, a rewind or a branch automatically starts replay from month one.
func _continues(d)->bool:
	if not _cursor or _cursor.state.seed!=d.state.seed or _cursor.closed>d.closed:return false
	if _cursor.state.result:return false
	if _cursor.closed==d.closed and d.state.day<_cursor.state.day:return false
	var n=_cursor.decisions.size()
	if n>d.decisions.size() or _cursor.decisions!=d.decisions.slice(0,n):return false
	if n==d.decisions.size():return true
	var cmd=d.decisions[n]
	if not cmd is Dictionary or not cmd.get("month") is int or not cmd.get("day") is int:return false
	return cmd.month>_cursor.state.month or (cmd.month==_cursor.state.month and cmd.day>=_cursor.state.day)

func _verified(d,writing:=false) -> String:
	var identity=_identity(d,false)
	if identity:return identity
	if not _validate_view(d.get("view")) or not _validate_options(d.get("options")):return BAD
	var s=d.state
	if not s.get("seed") is int or s.seed<1 or s.seed>2147483646:return BAD
	if not _number(d.get("speed")) or not d.speed in _rules.calendar.speeds:return BAD
	if not d.get("decisions") is Array or not d.get("closed") is int:return BAD
	if d.closed<0 or d.closed>10000 or s.get("month") not in [d.closed+1,d.closed]:return BAD
	if not s.get("day") is int or s.day<1 or s.day>_rules.calendar.days:return BAD
	if not _number(s.get("part")) or s.part<0 or s.part>=1:return BAD
	s.part=float(s.part)
	var g=Game.new(s.seed,_rules)
	g.replaying=true
	g.auto_pause=false
	var closed=0
	if writing and _continues(d):
		closed=_cursor.closed
		g.s=_cursor.state
		g.decisions=_cursor.decisions
		_cursor={}
	elif not g.start(s.seed):return BAD
	var step=g.decisions.size()
	if not writing:d.registered={}
	for m in range(closed+1,d.closed+2):
		if g.s.result:break
		# Reconstruct the alerts registered at the start of this month,
		# before applying any later orders to respond to them.
		if not writing and m>1 and m==d.closed+1 and d.options.get("auto_pause",true):
			d.registered=g.alert_levels()
		while step<d.decisions.size():
			var cmd=d.decisions[step]
			if not cmd is Dictionary or not cmd.get("month") is int or not cmd.get("day") is int:return BAD
			if cmd.month>m:break
			if cmd.month!=m or cmd.day<g.s.day or cmd.day>g.c.calendar.days:return BAD
			for key in ["op","id","arg"]:
				if not cmd.get(key) is String:return BAD
			if not cmd.get("opts") is Dictionary:return BAD
			if cmd.op in ["target","budget","release","open","transfer","grant"] and not cmd.opts.get("n") is int:return BAD
			g.s.day=cmd.day
			if g.order(cmd.op,cmd.id,cmd.arg,cmd.opts):return BAD
			step+=1
		if m<=d.closed:g.skip_month()
	if step!=d.decisions.size() or g.decisions!=d.decisions or s.day<g.s.day or g.reports.size()+closed!=d.closed:return BAD
	g.s.day=s.day
	g.s.part=s.part
	if g.s!=s or (s.result and (s.day!=g.c.calendar.days or s.part!=0.)):return BAD
	for k in [d.view.area,d.view.previous]:
		if k!="W" and not g.s.regions[k].known:return BAD
	if writing:
		_cursor={"state":g.s,"decisions":g.decisions,"closed":d.closed}
	else:
		# Sorted JSON must not change route tie-breaks, city or decision order.
		d.state=g.s
		d.reports=g.reports
		d.events=g.events
		d.decisions=g.decisions
	return ""

func _json(text: String):
	var json=JSON.new()
	if json.parse(text)!=OK:return null
	return json.data

func _check_file(path: String)->String:
	var dir=DirAccess.open(path.get_base_dir())
	if not dir or dir.is_link(path.get_file()) or dir.dir_exists(path.get_file()):return BLOCKED
	if not dir.file_exists(path.get_file()):return EMPTY
	return ""

# A listing can reuse metadata only if the bytes still match. The full read
# always verifies independently and rebuilds all reports and events.
func _remember(path,bytes,data,settings):
	var state={}
	if not settings:
		var s=data.state
		state={"month":s.month,"day":s.day,"seed":s.seed}
	if _known.size()>=8:_known.erase(_known.keys()[0])
	_known[path]={"bytes":bytes,"settings":settings,"state":state}
	return {"error":"","data":{"state":state.duplicate()}}

func _read(path: String,settings:=false,brief:=false) -> Dictionary:
	var issue=_check_file(path)
	if issue:return {"error":issue}
	var f=FileAccess.open(path,FileAccess.READ)
	if not f:return {"error":BLOCKED}
	var n=f.get_length()
	if n==0 or n>LIMIT:
		f.close()
		return {"error":BAD}
	var bytes=f.get_buffer(n)
	f.close()
	if bytes.size()!=n:return {"error":BLOCKED}
	if brief and path in _known:
		var entry=_known[path]
		if entry.settings==settings and entry.bytes==bytes:
			return {"error":"","data":{"state":entry.state.duplicate()}}
	if 0 in bytes:return {"error":BAD}
	var envelope=_json(bytes.get_string_from_utf8())
	if not envelope is Dictionary or not _number(envelope.get("format")):return {"error":BAD}
	if envelope.format!=FORMAT:return {"error":OLD}
	if not envelope.get("payload") is String:return {"error":BAD}
	if not envelope.get("digest") is String or envelope.digest!=envelope.payload.sha256_text():return {"error":BAD}
	var data=Game.integers(_json(envelope.payload))
	var error=_identity(data,true) if settings else _verified(data)
	if error:return {"error":error}
	var info=_remember(path,bytes,data,settings)
	if brief:return info
	if settings:data.scale=float(data.scale)
	else:
		data.options.scale=float(data.options.scale)
		data.speed=float(data.speed)
		for pose in data.view.poses.values():
			for key in pose:pose[key]=float(pose[key])
	return {"data":data,"error":""}

func _load(slot: String,settings:=false,brief:=false)->Dictionary:
	if not slot.is_valid_filename():return {"error":BLOCKED}
	if _legacy_dir():return {"error":OLD}
	var path=path_of(slot)
	var main=_read(path,settings,brief)
	if not main.error or main.error==OLD:return main
	# Prefer the last committed generation to a staged but uncommitted file.
	for suffix in [".bak",".part"]:
		var spare=_read(path+suffix,settings,brief)
		if not spare.error:
			spare.warning="已从上一份备份恢复，原文件已保留。" if suffix==".bak" else "已从完整临时档恢复，原文件已保留。"
			return spare
		if main.error==EMPTY and spare.error!=EMPTY:main=spare
	return main

func _rename(src: String,dst: String)->bool:
	if DirAccess.rename_absolute(ProjectSettings.globalize_path(src),ProjectSettings.globalize_path(dst))!=OK:return false
	_known.erase(dst)
	if src in _known:
		_known[dst]=_known[src]
		_known.erase(src)
	return true

func _preserve(path: String,suffix: String)->bool:
	var target=path+suffix
	var i=0
	while FileAccess.file_exists(target):
		i+=1
		target=path+suffix+"."+str(i)
	if _check_file(target)!=EMPTY:return false
	return _rename(path,target)

func _stage(path: String,bytes: PackedByteArray)->bool:
	var file=FileAccess.open(path,FileAccess.WRITE)
	if not file:return false
	var written=file.store_buffer(bytes)
	file.flush()
	var ok=written and file.get_error()==OK
	file.close()
	return ok and FileAccess.get_file_as_bytes(path)==bytes

func _write(slot: String,data: Dictionary,settings:=false,confirmed:=false) -> String:
	if not slot.is_valid_filename() or (slot=="preferences")!=settings:return BLOCKED
	if _legacy_dir():return OLD
	var path=path_of(slot)
	var bak=path+".bak"
	var tmp=path+".part"
	var primary=_read(path,settings,true).error
	if primary==OLD or primary==BLOCKED:return primary
	if primary==BAD and not (settings or slot=="auto" or confirmed):return BAD
	var spare=_read(bak,settings,true).error
	var pending=_read(tmp,settings,true).error
	for err in [spare,pending]:
		if err==OLD or err==BLOCKED:return err
	var payload=JSON.stringify(data,"",true,true)
	var bytes=JSON.stringify({"format":FORMAT,"digest":payload.sha256_text(),"payload":payload}).to_utf8_buffer()
	if bytes.size()>LIMIT:return FAILED
	var candidate=Game.integers(_json(payload))
	var check=_identity(candidate,true) if settings else _verified(candidate,true)
	if check:return OLD if check==OLD else FAILED
	# Repeated saves of one instant must not evict a distinct older generation.
	if primary=="" and pending==EMPTY and spare!=BAD and path in _known and _known[path].bytes==bytes:return ""

	# Preserve damaged evidence and complete interrupted saves. Never rotate a
	# broken main file into the last known good backup.
	if spare==BAD and not _preserve(bak,".damaged"):return BLOCKED
	if pending=="" and primary!="" and spare!="":
		if not _rename(tmp,bak):return BLOCKED
	elif pending!=EMPTY:
		if not _preserve(tmp,".damaged" if pending else ".uncommitted"):return BLOCKED
	if not _stage(tmp,bytes):return FAILED
	if not primary:
		if not _rename(path,bak):return BLOCKED
	elif primary==BAD:
		if not _preserve(path,".damaged"):return BLOCKED
	if not _rename(tmp,path):
		if not primary:_rename(bak,path)
		return BLOCKED
	_remember(path,bytes,candidate,settings)
	return ""

func save(slot: String,game,view: Dictionary,options: Dictionary,confirmed:=false) -> String:
	return _write(slot,{"state":game.s,"speed":game.speed,"view":view,"options":options,"decisions":game.decisions,"closed":game.reports.size()},false,confirmed)

func slot_info(slot: String)->Dictionary:
	return _load(slot,false,true)

func open_slot(slot: String) -> Dictionary:
	return _load(slot)

func restore(slot: String,game) -> Dictionary:
	var check=open_slot(slot)
	if check.error:return check
	var d=check.data
	game.s=d.state
	game.decisions=d.decisions
	game.reports=d.reports
	game.events=d.events
	game.clear_cache()
	game._registered=d.registered
	game.s.part=float(game.s.part)
	game.speed=float(d.speed)
	game.paused=true
	game.notice=""
	return check

func settings(op: Dictionary) -> String:return _write("preferences",op,true)
func preferences() -> Dictionary:return _load("preferences",true).get("data",{})
