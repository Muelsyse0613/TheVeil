extends SceneTree
## Offline, isolated saves. No user:// data, viewport, audio or active game.
const Game=preload("res://sim/game.gd")
const Archive=preload("res://sim/archive.gd")
const VIEW={"area":"W","previous":"A","selection":"D","layer":"goods","skipped":true,"mail_stowed":false,
	"poses":{"A":{"x":1.125,"y":2.,"z":-4.5,"angle":-.25,"span":32.},
		"W":{"x":598.25,"y":0.,"z":428.,"angle":0.,"span":271.25}}}
const OPTIONS={"light":"auto","skin":"field","scale":1.15,"muted":false,"guide":true,"auto_pause":false,
	"labels":true,"reflections":true,"audio_levels":{"ui":95,"notice":81,"world":65,"music":0}}

# Fault injection at the only point between rotating the good generation
# and publishing the new one. A normal read must not finish that commit.
class Interrupted extends Archive:
	func _rename(src: String,dst: String)->bool:
		if src.ends_with(".part"):return false
		return super._rename(src,dst)

class Counted extends Archive:
	var reads=0
	func _verified(d,writing:=false)->String:
		if not writing:reads+=1
		return super._verified(d,writing)

var checks=0
var failures=0
var root_dir=""
var months=0

func check(ok: bool,case: String):
	checks+=1
	if ok:return
	failures+=1
	if failures<=30:printerr("ARCHIVE FAILED ",case)

func fresh(id: String):
	return Archive.new(root_dir.path_join(id))

func put(path: String,text: String):
	var f=FileAccess.open(path,FileAccess.WRITE)
	check(f!=null,"test fixture "+path.get_file())
	if not f:return
	f.store_string(text)
	f.close()

func get_text(path: String)->String:
	return FileAccess.get_file_as_string(path)

func envelope(value,format_id=Archive.FORMAT)->String:
	var payload=JSON.stringify(value,"",true,true)
	return JSON.stringify({"format":format_id,"digest":payload.sha256_text(),"payload":payload})

func order(g,code: String):
	var c=g.read_code(code)
	var issue=g.order(c.op,c.id,c.arg,c.opts)
	check(issue=="","order %d %s %s"%[g.s.month,code,issue])

func same(g,ref,what: String):
	check(g.s==ref.s,what+" state")
	check(g.s.regions.keys()==ref.s.regions.keys(),what+" insertion order")
	check(g.reports==ref.reports,what+" ledger")
	check(g.events==ref.events,what+" events")
	check(g.decisions==ref.decisions,what+" decisions")
	check(g.preview()==ref.preview(),what+" next prediction")

func integrity():
	var a=fresh("integrity")
	var g=Game.new(48)
	g.paused=false
	g.speed=3.
	g.advance(8.125)
	order(g,"move/D/science")
	g.advance(4.25)
	order(g,"study/clock")
	var path=a.path_of("manual")
	check(a.open_slot("manual").error==Archive.EMPTY,"empty slot")
	check(a.save("manual",g,VIEW,OPTIONS)=="","fractional save")
	var bytes=get_text(path)
	var original=JSON.parse_string(bytes)
	var data=Game.integers(JSON.parse_string(original.payload))
	var reader=Game.new(1)
	reader.paused=false
	reader.notice="old page"
	reader.preview()
	reader.trial("ration")
	var stored=a.restore("manual",reader)
	check(stored.error=="","fractional load")
	if stored.error:return
	same(reader,g,"fraction")
	check(reader.s.part==.375 and reader.paused and reader.speed==3. and reader.notice=="","exact clock")
	check(stored.data.options==OPTIONS and stored.data.view==VIEW,"view and preferences")
	check(stored.data.view.poses.W.z is float,"pose numerics")
	var captured=reader.s.duplicate(true)
	var logs=reader.decisions.duplicate(true)
	var cases=["", "not json", "null","{}",bytes.replace("clock","other"),
		envelope(null),envelope([]),envelope({"state":{}})]
	for field in [["digest",true],["format","2"],["payload",42],["digest",""]]:
		var e=original.duplicate(true)
		e[field[0]]=field[1]
		cases.append(JSON.stringify(e))
	for row in [
		["state","seed",0],["state","seed",2147483647],["state","day",0],["state","day",31],
		["state","part",1],["state","part",-.1],["state","part","0.3"],["state","month",8],
		["state","treasury",1980],["state","spent",999],["state","regions",{}],["state","result","collapse"],
		["state","scenario",[]],["state","version",false],["state","algorithm","2"],["state","years",[{}]],
		["view","area","E"],["view","area","M"],["view","previous","W"],["view","previous","D"],
		["view","selection",[]],["view","mail_stowed",1],["view","skipped","y"],["view","layer","hidden"],
		["view","poses",{"W":{"x":40}}],["view","poses",{"E":VIEW.poses.A}],
		["options","light","evening"],["options","skin","tall"],["options","scale",1.333],
		["options","guide",1],["options","audio_levels",[]],
	]:
		var d=data.duplicate(true)
		d[row[0]][row[1]]=row[2]
		cases.append(envelope(d))
	for row in [["closed",1],["closed",-1],["closed",10001],["closed",false],["speed",8],
			["speed",true],["view",null],["options",4],["decisions",{}],["decisions",[null]],["decisions",[]]]:
		var d=data.duplicate(true)
		d[row[0]]=row[1]
		cases.append(envelope(d))
	for row in [["day",0],["day",30],["month",2],["month",false],["op","invalid"],
			["arg",17],["id","Z"],["opts","!"],["opts",[]]]:
		var d=data.duplicate(true)
		d.decisions[0][row[0]]=row[1]
		cases.append(envelope(d))
	var back=data.duplicate(true)
	back.decisions.reverse()
	cases.append(envelope(back))
	for row in [["x",9999],["y",1e35],["z",-9999],["angle","south"],["span",5]]:
		var d=data.duplicate(true)
		d.view.poses.W[row[0]]=row[1]
		cases.append(envelope(d))
	for i in cases.size():
		var text=cases[i]
		put(path,text)
		check(a.slot_info("manual").error==Archive.BAD,"bad metadata "+str(i))
		check(a.restore("manual",reader).error==Archive.BAD,"bad restore "+str(i))
		check(reader.s==captured and reader.decisions==logs,"failed restore untouched")
		check(a.save("manual",g,VIEW,OPTIONS)==Archive.BAD,"unconfirmed overwrite "+str(i))
		check(text==get_text(path),"damaged bytes preserved "+str(i))
	put(path," ".repeat(Archive.LIMIT+1))
	check(a.restore("manual",reader).error==Archive.BAD,"oversized file")
	put(path,bytes)
	check(not a.open_slot("manual").error,"restored fixture")
	g.s.treasury+=1
	check(a.save("manual",g,VIEW,OPTIONS)!="","reject mismatched state")
	g.s.treasury-=1
	var bad_view=VIEW.duplicate(true)
	bad_view.poses.A.span=1.
	check(a.save("manual",g,bad_view,OPTIONS)!="","reject invalid camera")
	check(a.save("manual",g,VIEW,{})!="","reject invalid options")
	var cmd=g.decisions.pop_back()
	check(a.save("manual",g,VIEW,OPTIONS)!="","reject mismatched history")
	g.decisions.append(cmd)
	check(bytes==get_text(path) and not FileAccess.file_exists(path+".bak"),"invalid writes never rotate")
	check(a.save("../other",g,VIEW,OPTIONS)!="","no parent path")
	check(a.save("preferences",g,VIEW,OPTIONS)!="","dedicated options file")
	print("ARCHIVE malformed cases=",cases.size())

func compatibility():
	var a=fresh("compatibility")
	var g=Game.new()
	check(a.save("reference",g,VIEW,OPTIONS)=="","compatibility fixture")
	var bytes=get_text(a.path_of("reference"))
	var d=Game.integers(JSON.parse_string(JSON.parse_string(bytes).payload))
	var old=envelope({"state":{"version":1,"algorithm":1,"scenario":"north_line"},"view":{},"options":{}},1)
	var prototype=d.duplicate(true)
	prototype.state.erase("year")
	prototype.state.erase("years")
	var foreign=[old,envelope(d,9),envelope(prototype)]
	for row in [["version",1],["version",2],["algorithm",2],["version",4],["algorithm",4],["scenario","north_line"],["scenario","delta"]]:
		var other=d.duplicate(true)
		other.state[row[0]]=row[1]
		other.view={}
		foreign.append(envelope(other))
	for slot in ["manual","auto"]:
		var path=a.path_of(slot)
		put(path+".bak",bytes)
		for text in foreign:
			put(path,text)
			check(a.restore(slot,g).error==Archive.OLD,"foreign slot must not fall through to backup")
			check(a.save(slot,g,VIEW,OPTIONS,true)==Archive.OLD,"protect incompatible "+slot)
			check(get_text(path)==text and get_text(path+".bak")==bytes,"preserve old generation")
	var prefs=a.path_of("preferences")
	var old_preferences=envelope(OPTIONS,1)
	put(prefs,old_preferences)
	check(a.preferences().is_empty(),"old preferences ignored")
	check(a.settings(OPTIONS)==Archive.OLD and get_text(prefs)==old_preferences,"old preferences retained")
	var legacy=fresh("NorthLine")
	check(legacy.save("auto",g,VIEW,OPTIONS,true)==Archive.OLD,"NorthLine path protected")
	check(legacy.settings(OPTIONS)==Archive.OLD,"NorthLine options protected")
	check(not DirAccess.dir_exists_absolute(ProjectSettings.globalize_path(legacy.folder)),"no legacy directory created")
	for suffix in [".bak",".part"]:
		var slot="legacy"+suffix
		var path=a.path_of(slot)
		put(path,bytes)
		put(path+suffix,old)
		check(a.save(slot,g,VIEW,OPTIONS,true)==Archive.OLD,"foreign sidecar protected")
		check(get_text(path)==bytes and get_text(path+suffix)==old,"sidecar preserved")

func preferences():
	var a=fresh("preferences")
	check(a.preferences().is_empty(),"no preferences at first launch")
	var old=OPTIONS.duplicate(true)
	old.erase("audio_levels")
	old.erase("skin")
	check(a.settings(old)=="" and a.preferences()==old,"early Southern Shore options")
	for light in Archive.LIGHTS:
		for skin in ["field","cabin"]:
			for scale in Archive.TEXT:
				var op=OPTIONS.duplicate(true)
				op.skin=skin
				op.light=light
				op.scale=scale
				check(a.settings(op)=="","write settings")
				check(a.preferences()==op,"round trip settings")
	var before=a.preferences()
	for name in before.audio_levels:
		for bad in [-1,101,false,4.5,"75",null]:
			var op=before.duplicate(true)
			op.audio_levels[name]=bad
			check(a.settings(op)!="" and a.preferences()==before,"bad level "+name)
	for bad in [null,{},false,[],{"ui":95},"bad"]:
		var op=before.duplicate(true)
		op.audio_levels=bad
		check(a.settings(op)!="" and a.preferences()==before,"damaged audio mixer")
	check(a.settings(OPTIONS)=="","last preference write")
	var path=a.path_of("preferences")
	put(path,"bad")
	check(a.preferences()==before and get_text(path)=="bad","preferences fallback read only")
	check(a.settings(OPTIONS)=="" and a.preferences()==OPTIONS,"new preference after damage")
	check(get_text(path+".damaged")=="bad","original preferences retained")

func recovery():
	var a=fresh("recovery")
	var g=Game.new()
	var path=a.path_of("manual")
	check(a.save("manual",g,VIEW,OPTIONS)=="","initial generation")
	var first=get_text(path)
	g.skip_month()
	check(a.save("manual",g,VIEW,OPTIONS)=="","second generation")
	var second=get_text(path)
	check(get_text(path+".bak")==first and not FileAccess.file_exists(path+".part"),"rotate")
	check(a.save("manual",g,VIEW,OPTIONS)=="" and get_text(path+".bak")==first,"duplicate save keeps previous distinct generation")
	var broken=second.replace("goods","waste")
	put(path,broken)
	var reader=Game.new(48)
	var info=a.slot_info("manual")
	check(not info.error and info.get("warning","")!="" and info.data.state.month==1,"stale listing invalidated")
	var result=a.restore("manual",reader)
	check(not result.error and result.get("warning","")!="" and reader.s.month==1,"verified backup")
	check(get_text(path)==broken and get_text(path+".bak")==first,"recovery read only")
	check(a.save("manual",g,VIEW,OPTIONS)==Archive.BAD,"requires overwrite confirmation")
	check(a.save("manual",g,VIEW,OPTIONS,true)=="","explicit recovery")
	check(get_text(path+".damaged")==broken and get_text(path+".bak")==first,"do not rotate damage")
	check(get_text(path)==second,"recovered bytes")
	var blocked=Interrupted.new(a.folder)
	g.skip_month()
	check(blocked.save("manual",g,VIEW,OPTIONS)!="","interrupted final rename")
	check(get_text(path)==second and FileAccess.file_exists(path+".part"),"rolled back current generation")
	check(a.slot_info("manual").data.state.month==2,"committed ahead of pending")
	check(a.save("manual",g,VIEW,OPTIONS)=="","resume after interrupted commit")
	check(get_text(path+".bak")==second,"rotated after resume")
	var third=get_text(path)
	path=a.path_of("powerloss")
	put(path+".part",third)
	put(path+".bak",second)
	check(a.slot_info("powerloss").data.state.month==2,"backup precedes uncommitted stage")
	put(path+".bak","truncated")
	var fallback=a.restore("powerloss",reader)
	check(not fallback.error and fallback.get("warning","")!="" and reader.s.month==3,"complete part rescues missing main")
	check(not FileAccess.file_exists(path),"no promotion on read")
	g.skip_month()
	check(a.save("powerloss",g,VIEW,OPTIONS)=="","write after loss")
	check(get_text(path+".bak")==third and get_text(path+".bak.damaged")=="truncated","valid part becomes backup")
	path=a.path_of("manual")
	put(path,"damaged")
	put(path+".bak","damaged backup")
	put(path+".part","partial")
	check(a.restore("manual",reader).error==Archive.BAD,"no usable copy")
	check(a.save("manual",g,VIEW,OPTIONS,true)=="","intentional replacement when no spare")
	check(get_text(path+".damaged.1")=="damaged","no lost damaged generation")
	check(get_text(path+".bak.damaged")=="damaged backup","damaged backup retained")
	check(get_text(path+".part.damaged")=="partial","damaged part retained")
	path=a.path_of("auto")
	put(path,broken)
	put(path+".bak",first)
	check(a.save("auto",g,VIEW,OPTIONS)=="","automatic recovery")
	check(get_text(path+".damaged")==broken and get_text(path+".bak")==first,"damaged auto protected")
	var current=get_text(path)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(path+".part"))
	check(a.save("auto",g,VIEW,OPTIONS)!="","directory blocks staging")
	check(get_text(path)==current and get_text(path+".bak")==first,"I/O error leaves both generations")
	check(a.slot_info("manual").data.state.month==4,"slot independence")

func lists():
	var a=Counted.new(root_dir.path_join("lists"))
	var g=Game.new()
	order(g,"build/A/bunker")
	g.skip_month()
	order(g,"release/A/coal/0")
	check(not a.save("manual",g,VIEW,OPTIONS),"valid zero-quantity policy")
	var tab=Counted.new(a.folder)
	for j in 120:
		var entry=tab.slot_info("manual")
		check(not entry.error and entry.data.state.month==2,"stable listing")
		entry.data.state.month=-1
	check(tab.reads==1 and a.reads==0,"one verification across 120 listings")
	var path=a.path_of("manual")
	var bytes=get_text(path)
	var data=Game.integers(JSON.parse_string(JSON.parse_string(bytes).payload))
	data.decisions.back().opts={}
	put(path,envelope(data))
	check(tab.slot_info("manual").error==Archive.BAD,"missing quantity rejected before dispatch")
	put(path,bytes)
	var got=tab.open_slot("manual")
	check(not got.error and got.data.reports==g.reports,"rebuild full data after a listing")
	got.data.state.treasury=0
	check(a.restore("manual",g).error=="" and g.s.treasury>0,"released objects cannot taint future restores")

func branches():
	var a=fresh("branches")
	var g=Game.new()
	check(a.save("auto",g,VIEW,OPTIONS)=="","fresh seed")
	g.advance_day()
	check(a.save("manual",g,VIEW,OPTIONS)=="","one day")
	for j in 6:g.skip_month()
	check(a.save("auto",g,VIEW,OPTIONS)=="","first future")
	var rewind=Game.new(41)
	order(rewind,"study/clock")
	for j in 7:rewind.skip_month()
	check(a.save("auto",rewind,VIEW,OPTIONS)=="","fork earlier in identical seed")
	check(a.restore("manual",g).error=="","rewind")
	order(g,"build/C/depot")
	check(a.save("auto",g,VIEW,OPTIONS)=="","play another branch")
	var fresh_game=Game.new(2147483646)
	for j in 40:
		if fresh_game.s.result:break
		fresh_game.skip_month()
	check(fresh_game.s.result=="collapse","collapse fixture")
	check(a.save("manual",fresh_game,VIEW,OPTIONS)=="","save terminal state")
	check(not a.restore("manual",g).error,"load terminal state")
	same(g,fresh_game,"terminal")
	check(g.paused and g.s.day==g.c.calendar.days and g.s.part==0.,"terminal calendar")
	fresh_game.start(1)
	check(a.save("auto",fresh_game,VIEW,OPTIONS)=="","new seed after collapse")

# Same ordered decisions, two clocks. The first jumps to month end. The
# second uses all speeds and is repeatedly replaced by a freshly loaded game.
const PLAN={
	1:["build/A/home","build/C/depot","move/F/science"],
	3:["survey/F"],4:["build/F/camp"],5:["build/F/ferry","return/A"],
	6:["build/fb/pave","defer/C","recognize/C","found/F/farm/300/A/1"],
	9:["govern/F/auto","quay/F","govern/F/guide","focus/F/transfer","govern/F/take","street/F/market/E01","govern/F/auto"],
	11:["program/lathe"],12:["build/A/bunker"],
	13:["target/A/coal/12","budget/A/coal/32","release/A/coal/2"],
	15:["move/D/science"],18:["build/ac/repair","pontoon/ac","survey/D"],
	19:["return/A"],22:["program/joint"],24:["move/G/science"],25:["survey/G"],
	26:["build/G/camp"],27:["build/G/bridge"],30:["build/C/mine","build/D/camp"],
	31:["build/D/observatory"],35:["halt/gd","halt/gd"],
	42:["build/ab/repair","pontoon/ab"],55:["build/B/farm"]
}

func play(seed_value: int,count: int):
	var a=fresh("long-"+str(seed_value))
	var g=Game.new(seed_value)
	var clock=Game.new(seed_value)
	var view=VIEW.duplicate(true)
	var times=[]
	var lists=[]
	var cold_us=0
	for month in range(1,count+1):
		if g.s.result or clock.s.result:
			check(false,"unexpected early collapse month "+str(month))
			return
		for sim in [g,clock]:
			sim.auto_pause=false
			sim.speed=sim.c.calendar.speeds[month%sim.c.calendar.speeds.size()]
			sim.paused=false
			sim.advance(12.5*sim.c.calendar.seconds/sim.speed)
			check(sim.s.day==13 and sim.s.part==.5,"half day")
			for code in PLAN.get(month,[]):order(sim,code)
		view.layer=["lands","lines","goods"][month%3]
		view.area="F" if month>=4 and month%2 else "W"
		if month==4:view.poses.F={"x":4.,"y":3.,"z":-4.,"angle":1.25,"span":40.}
		if month in [1,4,6,9,13,18,26,35,42,60,61,65,97]:
			check(a.save("manual",clock,view,OPTIONS)=="","manual month "+str(month))
			clock=Game.new(1)
			var read=Archive.new(a.folder).restore("manual",clock)
			check(not read.error,"manual cold read "+str(month))
			if read.error:return
			check(clock.paused and clock.speed==g.speed and read.data.view==view,"view and speed")
			same(clock,g,"manual "+str(month))
		g.skip_month()
		clock.paused=false
		clock.auto_pause=false
		clock.advance(17.5*clock.c.calendar.seconds/clock.speed)
		check(clock.s==g.s and clock.reports.back()==g.reports.back(),"elapsed vs skipped "+str(month))
		var t=Time.get_ticks_usec()
		var issue=a.save("auto",clock,view,OPTIONS)
		times.append(Time.get_ticks_usec()-t)
		check(not issue,"automatic month %d %s"%[month,issue])
		t=Time.get_ticks_usec()
		var meta=a.slot_info("auto")
		lists.append(Time.get_ticks_usec()-t)
		check(not meta.error and meta.data.state.month==month+1,"auto month metadata")
		if month==60:
			check(g.s.winters==5 and g.s.flags.review==60 and g.notice=="ending","fifth winter review")
		if month in [1,18,42,60,61] or month==count:
			var restored=Game.new()
			t=Time.get_ticks_usec()
			var load_result=Archive.new(a.folder).restore("auto",restored)
			cold_us=Time.get_ticks_usec()-t
			check(not load_result.error,"auto cold read "+str(month))
			if load_result.error:return
			same(g,restored,"auto "+str(month))
			check(g.s.years==restored.s.years and g.forecast()==restored.forecast(),"yearbooks and forecast")
		months+=1
	times.sort()
	lists.sort()
	check(g.s.winters>5 and g.s.month==count+1,"beyond the fifth winter")
	check(g.s.regions.F.city and g.s.regions.C.city and g.s.plates,"new cities and plates retained")
	print("ARCHIVE seed=",seed_value," months=",count," save_us median=",times[count/2],
		" p95=",times[floori(count*.95)]," metadata_us median=",lists[count/2]," final_cold_read_us=",cold_us)

func alerts():
	var folder=Archive.new(root_dir+"/threshold")
	var g=Game.new(41)
	for j in 15:g.skip_month()
	var setting=OPTIONS.duplicate(true)
	setting.auto_pause=true
	check(not g._registered.is_empty(),"pre-closure alert")
	check(not folder.save("manual",g,VIEW,setting),"save before closure")
	var resumed=Game.new(44)
	check(not folder.restore("manual",resumed).error,"read before closure")
	check(g._registered==resumed._registered,"retain previous threshold")
	for i in 2:
		for board in [g,resumed]:
			board.paused=false
			board.advance(board.c.calendar.seconds*board.c.calendar.days)
		check(g.s==resumed.s and g.paused==resumed.paused,"same escalation after restore")
	check(resumed.paused and resumed.s.month==18,"pause on actual break")

func _initialize():
	root_dir="res://.work/south/archives/%d-%d"%[OS.get_process_id(),Time.get_ticks_usec()]
	alerts()
	integrity()
	compatibility()
	preferences()
	recovery()
	lists()
	branches()
	play(41,144)
	if "stress" in OS.get_cmdline_user_args():
		for seed_value in [44,48,1729]:play(seed_value,144)
	check(months==(576 if "stress" in OS.get_cmdline_user_args() else 144),"finished long replay")
	print("ARCHIVES months=",months," checks=",checks," errors=",failures)
	quit(1 if failures else 0)
