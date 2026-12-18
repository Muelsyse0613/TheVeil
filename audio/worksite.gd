extends Node
## Project a handful of individual tool strokes into the district sound field.
## No audio loop and no extra clock for the workers. The points of contact are
## measured on the curves in tools/model/quarter_crew_pose.py.
const TEAM = ^"TownQuarters/ConstructionTeam"
const CLIPS = ["spade","ram","trowel","hammer","saw"]
const CONTACT = {
	"spade":.988, "ram":.955, "peg":.958, "peg_low":.958, "roof":.958,
	"trowel":.076, "saw":.805,
}
const AT = {
	"spade":Vector3(.13,.04,.365), "ram":Vector3(.008,.02,.247),
	"peg":Vector3(.104,.443,.349), "peg_low":Vector3(.104,.318,.349),
	"roof":Vector3(.104,.646,.249), "trowel":Vector3(.108,.441,.185),
	"saw":Vector3(.103,.412,.166),
}
const LEVEL = {"spade":.143,"ram":.089,"hammer":.137,"saw":.083,"trowel":.083}
const HOLDOFF = {"spade":.70,"ram":.46,"hammer":.37,"saw":.87,"trowel":.74}
const LIMIT = 4
var voices: Array[AudioStreamPlayer2D] = []
var takes: Dictionary = {}
var strikes := 0
var _last_take := {}
var _ready_at := {}
var _gap := 0.
var _last := -1.
var _team_id := 0


func setup() -> void:
	for key in CLIPS:
		takes[key]=[]
		for i in range(1,4):
			takes[key].append(load("res://audio/worksite/%s_%d.wav" % [key,i]))
	for i in LIMIT:
		var source:=AudioStreamPlayer2D.new()
		source.panning_strength=1.86
		source.attenuation=.01
		add_child(source)
		voices.append(source)


func hush() -> void:
	for source in voices:
		source.stop()
		source.stream=null
	_reset_time()


func _reset_time() -> void:
	_ready_at.clear()
	_gap=0.
	_last=-1.
	_team_id=0


func _level(rel: Vector2) -> float:
	# The ends of the quay should fall out of earshot at close inspection.
	return 1.-smoothstep(.075,.685,Vector2(rel.x*1.18,rel.y).length())


func _project(p: AudioStreamPlayer2D,rel: Vector2,size: Vector2,volume: float) -> void:
	p.max_distance=maxf(size.x*2.,2048.)
	p.position=size*Vector2(.5+clampf(rel.x,-.48,.48),.5)
	p.volume_db=linear_to_db(maxf(.0001,volume))


func _strike(worker: Dictionary,now: float,at: Vector3,rel: Vector2,size: Vector2,gain: float) -> void:
	var key: String=worker.task if worker.task in LEVEL else "hammer"
	for voice in voices:
		if voice.playing:continue
		# Independent of the gameplay RNG and of the UI's variation sequence.
		var previous: int=_last_take.get(key,-1)
		var seed_value: int=(worker.id+worker.task).hash()
		var which: int=(seed_value%3 if previous<0 else (previous+1+((seed_value+strikes)%2))%3)
		_last_take[key]=which
		var amount: float=LEVEL[key]*lerpf(.85,1.,worker.dye)
		voice.stream=takes[key][which]
		voice.set_meta("origin",at)
		voice.set_meta("amount",amount)
		voice.set_meta("work",key)
		voice.pitch_scale=clampf(worker.tempo/.85,.91,1.09) if key=="saw" else lerpf(.948,1.039,worker.offset)
		_project(voice,rel,size,gain*amount*_level(rel))
		voice.play()
		strikes+=1
		_gap=now+.093
		_ready_at[key]=now+HOLDOFF[key]
		return


func tick(zone, lens: Camera3D, size: Vector2, world_gain: float) -> void:
	# No off-screen catches, held button retriggers or delayed blows on resume.
	var team=null
	if zone!=null and lens.size<32. and world_gain>.0001:
		team=zone.get_node_or_null(TEAM)
	if team==null or not team.is_visible_in_tree():
		if _team_id!=0:hush()
		return
	var now: float=zone.traffic.elapsed
	var gain:=world_gain*(1.-smoothstep(9.,32.,lens.size))
	if zone.atmosphere:gain*=1.-.72*zone.atmosphere.night
	if team.get_instance_id()!=_team_id or now<_last or now-_last>.25:
		if _team_id!=0:hush()
		_team_id=team.get_instance_id()
		_last=now
		return
	for voice in voices:
		if not voice.playing:continue
		var rel:=lens.unproject_position(voice.get_meta("origin"))/size-Vector2(.5,.5)
		_project(voice,rel,size,gain*voice.get_meta("amount")*_level(rel))
	var prior:=_last
	_last=now
	if now<=prior or now<_gap or gain<.001:return
	var best:=.02
	var selected: Dictionary={}
	var point:=Vector3.ZERO
	var screen:=Vector2.ZERO
	for worker in team.sound_sources:
		var task: String=worker.task
		var shift: float=worker.offset-CONTACT[task]
		# Cross a single contact marker, even when the game runs at 30 Hz.
		if floori(prior*worker.tempo+shift)==floori(now*worker.tempo+shift):continue
		var key: String=task if task in LEVEL else "hammer"
		if now<_ready_at.get(key,0.):continue
		var at: Vector3=worker.world*AT[task]
		var rel:=lens.unproject_position(at)/size-Vector2(.5,.5)
		var score:=_level(rel)
		if score>best:
			best=score
			selected=worker
			point=at
			screen=rel
	if not selected.is_empty():_strike(selected,now,point,screen,size,gain)
