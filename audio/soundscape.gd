extends Node
## Independent local mixer. The UI, dispatch notices and score never touch
## the system mixer or share an interruptible voice with each other.
const DEFAULTS={"ui":64,"notice":76,"world":78,"music":75}
const GROUPS={
	"touch":["touch","touch_2","touch_3"],
	"notch":["notch","notch_2","notch_3"],
	"paper":["paper","paper_2","paper_3","paper_4"],
	"seal":["seal","seal_2"],
	"calendar":["date_bell","date_turn"],
	"lever":["lever"],"latch":["latch"],"atlas":["atlas"],"mail":["mail"]
}
const NOTICES=["telegraph","alarm","arrival"]
const MUSIC=["reconnected","wintered","collapse"]
const LOOPS=["quayside","backwater","valley_wind","flywheel","valves","windmill","wheels","steam","study","platform"]
const WIDE=["valley_wind","study"]
const PREVIEWS=["paper","lever","seal","telegraph","alarm","arrival","quayside","wintered"]
const TRIM={"touch":-8.0,"lever":-7.6,"latch":-6.6,"notch":-7.2,"paper":-6.9,
	"mail":-5.0,"atlas":-5.9,"seal":-6.0,"calendar":-8.9,
	"telegraph":-7.25,"alarm":-4.3,"arrival":-3.6,"quayside":-11.5}
const SPACING={"touch":.154,"notch":.116,"paper":.23,"seal":.28,"mail":.34,"atlas":.43,"calendar":1.05}
const CUE_FLAGS={"plates":"telegraph","founded":"arrival","risk":"alarm","review":"wintered"}
const LISTENERS={"A":Vector3(-14.7,1.,1.48),"B":Vector3(-.5,1.,3.6),
	"C":Vector3(13.35,1.,2.5),"E":Vector3(8.2,1.,1.85)}
const SILENT=-88.
var beds={}
var samples={}
var mix={}
var pan={}
var levels=DEFAULTS.duplicate()
var voices=[]
var ui_voices=[]
var foreground=[]
var auditions=[]
var event
var audition=""
var muted=false
var demo_silent=true
var region=""
var previous=Vector3.ZERO
var velocity=0.
var had_train=false
var clock=0.
var last_event=""
var last_ui=""
var last_variant=""
var cues=0
var interactions=0
var watched={}
var duck=1.
var rng=RandomNumberGenerator.new()
var variants={}
var blocked={}
var touch_time=-1.

func setup(silent):
	demo_silent=silent or DisplayServer.get_name()=="headless"
	rng.seed=465901
	for group in GROUPS.values():
		for id in group:_load_cue(id)
	for id in NOTICES+MUSIC:_load_cue(id)
	for i in 3:ui_voices.append(_voice())
	for i in 2:
		foreground.append(_voice())
		auditions.append(_voice())
	event=foreground.front()
	for id in LOOPS:
		var sample:AudioStreamWAV=load("res://audio/"+id+".wav")
		var b
		if id in WIDE:
			b=AudioStreamPlayer.new()
		else:
			b=AudioStreamPlayer2D.new()
			b.panning_strength=1.54
			b.attenuation=.01
		sample.loop_mode=AudioStreamWAV.LOOP_FORWARD
		sample.loop_end=roundi(sample.get_length()*sample.mix_rate)
		b.stream=sample
		b.volume_db=SILENT
		add_child(b)
		beds[id]=b
		mix[id]=0.
		pan[id]=0.

func _load_cue(id):
	samples[id]=load("res://audio/"+id+".wav")

func _voice():
	var p=AudioStreamPlayer.new()
	add_child(p)
	voices.append(p)
	return p

func outputs()->Array:
	return voices+beds.values()

func stop_all():
	demo_silent=true
	for p in outputs():
		p.stream_paused=false
		p.stop()
		p.stream=null
	audition=""

func _exit_tree():
	stop_all()

func quiet(value: bool):
	muted=value
	if muted:
		for p in voices:p.stop()
		audition=""
		for k in beds:
			beds[k].volume_db=SILENT
			mix[k]=0.
			beds[k].stop()
	_clear_gates()

func _clear_gates():
	blocked.clear()
	touch_time=-1.
	duck=1.

func set_level(key:String,amount:int):
	if not key in DEFAULTS:return
	levels[key]=clampi(amount,0,100)
	for p in voices:
		if p.playing and p.get_meta("section")==key:
			if levels[key]==0:p.stop()
			else:_trim(p)
	if levels[key]==0 and audition and lane(audition)==key:audition=""

func apply_levels(settings:Dictionary):
	for key in DEFAULTS:set_level(key,settings.get(key,DEFAULTS[key]))

func _gain(key):
	return pow(float(levels[key])*.01,1.65)

func lane(id):
	if id in MUSIC:return "music"
	if id in NOTICES or id=="calendar":return "notice"
	if id in LOOPS:return "world"
	return "ui"

func _take(group):
	if not group in GROUPS:return group
	var bank=GROUPS[group]
	if bank.size()==1:return bank[0]
	var old=variants.get(group,-1)
	var index=rng.randi_range(0,bank.size()-1 if old<0 else bank.size()-2)
	if old>=0 and index>=old:index+=1
	variants[group]=index
	return bank[index]

func _trim(p):
	var scale=_gain(p.get_meta("section"))
	p.volume_db=maxf(SILENT,p.get_meta("base")+linear_to_db(maxf(.00001,scale*p.get_meta("fade"))))

func _play(p,id,variant,offset=0.):
	p.stream=beds[id].stream if id in LOOPS else samples[variant]
	p.set_meta("section",lane(id))
	p.set_meta("base",TRIM.get(id,-4.7)+offset)
	p.set_meta("fade",1.)
	p.set_meta("release",false)
	p.set_meta("start",clock)
	p.pitch_scale=rng.randf_range(.984,1.016) if id in GROUPS else 1.
	_trim(p)
	p.play()

func _free_voice(pool):
	for p in pool:
		if not p.playing:return p
	return null

func _crossfade(pool):
	var next=_free_voice(pool)
	if not next:
		next=pool[0] if pool[0].get_meta("start")<=pool[1].get_meta("start") else pool[1]
		next.stop()
	for p in pool:
		if p.playing:p.set_meta("release",true)
	return next

func action(id:String):
	if muted or demo_silent or not id in GROUPS or levels[lane(id)]==0:return
	if id=="calendar" and (event.playing or audition):return
	if (id!="seal" and clock<touch_time) or clock<blocked.get(id,-1.):return
	var p=_free_voice(ui_voices)
	if not p:return
	last_ui=id
	last_variant=_take(id)
	interactions+=1
	blocked[id]=clock+SPACING.get(id,.136)
	touch_time=clock+.083
	var offset=-3.8 if event.playing and clock-event.get_meta("start")<1.45 else 0.
	_play(p,id,last_variant,offset)

func play(id:String):
	if id in GROUPS:
		action(id)
		return
	if not id in NOTICES and not id in MUSIC:return
	if last_event==id:return
	cues+=1
	last_event=id
	if muted or demo_silent or levels[lane(id)]==0:return
	end_preview()
	event=_crossfade(foreground)
	_play(event,id,id)

func preview(id:String):
	if not id in PREVIEWS:return
	if id==audition:
		end_preview()
		return
	if muted or demo_silent or levels[lane(id)]==0:return
	for channel in foreground:
		if channel.playing:channel.set_meta("release",true)
	var p=_crossfade(auditions)
	audition=id
	_play(p,id,_take(id))

func end_preview():
	for p in auditions:
		if p.playing:p.set_meta("release",true)
	audition=""

func events(s,monthly:bool):
	if s.result:
		play(s.result)
		return
	var cue=""
	for k in CUE_FLAGS:
		if s.flags.has(k) and not watched.has(k):cue=CUE_FLAGS[k]
	watched=s.flags.duplicate()
	if cue:play(cue)
	elif monthly:action("calendar")

func reset(s):
	watched=s.flags.duplicate()
	last_event=""
	_clear_gates()
	for p in voices:
		if p.playing:p.set_meta("release",true)
	audition=""

func _envelopes(delta):
	var audible_preview=false
	for p in voices:
		if not p.playing:continue
		if p in auditions and not p.get_meta("release"):
			if audition in LOOPS and clock-p.get_meta("start")>=5.8:p.set_meta("release",true)
			else:audible_preview=true
		if p.get_meta("release"):
			var f=p.get_meta("fade")*exp(-delta*18.)
			if f<.004:p.stop()
			else:
				p.set_meta("fade",f)
				_trim(p)
	if not audible_preview:audition=""
	var goal=.27 if audition else (.46 if event.playing else 1.)
	duck=lerpf(duck,goal,1.-exp(-delta*(9.4 if goal<duck else 1.9)))

# Orthographic scenes share the same camera offset and perspective as the art.
# A field bed retains width, while a local machine follows the projected point.
var field={}
var viewport_size=Vector2.ONE
var lens:Camera3D
var proximity=0.
func _source(key,amount,at:Vector3,spread=.5):
	var rel=(lens.unproject_position(at)/viewport_size-Vector2(.5,.5))
	var radius=rel.length()
	var inside=1.-smoothstep(.31,.93+spread*.32,radius)
	var close=lerpf(.72,1.55,proximity)*lerpf(1.,.57,smoothstep(.09,.71,radius))
	var audible=lerpf(.08+spread*.23,1.,inside)
	field[key]=[amount*audible*lerpf(close,1.,spread*.59),clampf(rel.x*2.,-.98,.98)*(1.-.58*spread)]

func _train(delta,zone,game):
	if not zone.train or not zone.train.visible:
		had_train=false
		return
	var p=zone.train.position
	if had_train and region==zone.region and delta>.0001:
		var v=previous.distance_to(p)/delta
		if v<97.0:velocity=lerpf(velocity,v,1.-exp(-delta*5.1))
	else:velocity=0.
	previous=p
	had_train=true
	var speed=smoothstep(.06,1.1,velocity)
	var high=game.speed>=3.
	var powered=0. if game.paused else speed
	# A short delay between the boiler and the trucks sweeps the soundstage.
	_source("steam",.055+powered*.045,p+Vector3(0,1.55,0),.14)
	if powered>0.:
		_source("wheels",(.337 if high else .412)*powered,p+Vector3(5.6,.5,0),.27)
	beds.wheels.pitch_scale=lerpf(.905,1.075,smoothstep(0.,6.5,velocity))

func _spatial(delta,zone,camera,game):
	lens=camera
	viewport_size=get_viewport().get_visible_rect().size
	proximity=1.-smoothstep(12.,58.,camera.size)
	if zone==null:
		field={"study":[.093,0.]}
		had_train=false
		region="W"
		return
	var id=zone.region
	var night=zone.atmosphere.night if zone.atmosphere else 0.
	var industry=1.-.47*night
	field.clear()
	_train(delta,zone,game)
	if id in LISTENERS and (id!="C" or zone.groups.done_town.visible):
		var population=.084 if id in ["A","E"] else .047
		_source("platform",population*(1.-.94*night),LISTENERS[id],.34)
	field.valley_wind=[{"A":.124,"B":.217,"C":.19,"D":.262,"F":.164,"G":.19,"I":.248,"J":.211}.get(id,.163)*(1.+.08*night),0.]
	match id:
		"A":
			_source("quayside",.195,Vector3(2.,0.,-3.),.82)
			_source("backwater",.081*industry,Vector3(-2.,0.,12.3),.44)
			_source("flywheel",.155*industry,Vector3(-19.3,2.8,-13.),.12)
			_source("valves",.052*industry,Vector3(4.6,1.,-1.53),.23)
		"B":
			_source("windmill",.156*industry,Vector3(-6.98,6.2,-14.375),.19)
			_source("backwater",.13,Vector3(-9.,.35,3.),.75)
		"C":
			_source("flywheel",.19*industry,Vector3(-18.07,6.,-8.8),.2)
			_source("valves",.127*industry,Vector3(-8.91,7.,-8.8),.16)
		"D":
			_source("backwater",.154,Vector3(-3.,.1,7.1),.81)
			if game.s.regions.D.job:_source("valves",.083*industry,zone.points.plate,.26)
		"F","H":
			var open=not game.date().ice
			_source("backwater",.17 if open else .043,zone.points.get("ferry",Vector3.ZERO),.82)
			if open and "ferry" in zone.visible_projects:_source("steam",.046,zone.points.get("ferry",Vector3.ZERO),.24)
		"K":
			if "mine" in zone.visible_projects:_source("flywheel",.165*industry,zone.points.get("mine",Vector3.ZERO),.17)
		"G","J":_source("backwater",.102,zone.points.get("bridge",Vector3.ZERO),.76)
		"L","M":_source("quayside",.216,Vector3(2.,0.,3.),.86)
	region=id

func tick(delta,zone,camera,game):
	clock+=delta
	if demo_silent or muted:return
	_envelopes(delta)
	_spatial(delta,zone,camera,game)
	var room=_gain("world")*duck
	for key in LOOPS:
		var source=field.get(key,[0.,0.])
		var target=source[0]*room
		var p=beds[key]
		var moving=key in ["steam","wheels"]
		var k=1.-exp(-delta*(5.8 if moving else 2.72))
		mix[key]=lerpf(mix[key],target,k)
		if levels.world==0:mix[key]=0.
		if mix[key]<.00019 and target<.00019:
			if p.playing:p.stop()
			p.volume_db=SILENT
			continue
		if p is AudioStreamPlayer2D:
			if not p.playing:pan[key]=source[1]
			if target>0.:pan[key]=lerpf(pan[key],source[1],1.-exp(-delta*8.6))
			p.max_distance=maxf(2048.,viewport_size.x*2.)
			p.position=viewport_size*Vector2(.5+.5*pan[key],.5)
		p.volume_db=linear_to_db(maxf(.00002,mix[key]))
		if not p.playing:p.play(fposmod(clock,p.stream.get_length()))
