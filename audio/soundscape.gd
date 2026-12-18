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
const MUSIC=["wintered","collapse"]
const ADDITIONS=["wash","piston","rafters","orrery"]
const LOOPS=["quayside","backwater","valley_wind","flywheel","valves","windmill","wheels","steam","study","platform"]+ADDITIONS
const MOVING=["steam","wheels","piston","wash"]
const DESKS=["help","ledger","agenda","build","network","stock","events","ending","policy"]
const WIND={"A":.124,"B":.191,"C":.189,"D":.223,"F":.153,"G":.195,
	"H":.146,"I":.221,"J":.206,"K":.181,"L":.188,"M":.157}
const WIDE=["valley_wind","study"]
const PREVIEWS=["paper","lever","seal","telegraph","alarm","arrival","quayside","wintered"]
const TRIM={"touch":-8.0,"lever":-7.6,"latch":-6.6,"notch":-7.2,"paper":-6.9,
	"mail":-5.0,"atlas":-5.9,"seal":-6.0,"calendar":-8.9,
	"telegraph":-7.25,"alarm":-4.3,"arrival":-4.9,"quayside":-11.5}
const SPACING={"touch":.154,"notch":.116,"paper":.23,"seal":.28,"mail":.34,"atlas":.43,"calendar":1.05}
const CUE_FLAGS={"plates":"telegraph","founded":"arrival","risk":"alarm","review":"wintered"}
const LISTENERS={"A":Vector3(-14.7,1.,1.48),"B":Vector3(-.5,1.,3.6),
	"C":Vector3(13.35,1.,2.5)}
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
var interior:=""
var had_packet:=false
var packet_last:=Vector3.ZERO
var packet_speed:=0.
var worksite=preload("res://audio/worksite.gd").new()

func office(page:String):
	# A side sheet retains the district air. Only a full page enters the hall.
	interior="research" if page in ["syllabus","warrant"] else page if page in DESKS or page in ["research","forecast"] else ""

func setup(silent):
	demo_silent=silent or DisplayServer.get_name()=="headless"
	rng.seed=465901
	add_child(worksite)
	worksite.setup()
	for group in GROUPS.values():
		for id in group:_load_cue(id)
	for id in NOTICES+MUSIC:_load_cue(id)
	for i in 3:ui_voices.append(_voice())
	for i in 2:
		foreground.append(_voice())
		auditions.append(_voice())
	event=foreground.front()
	for id in LOOPS:
		var folder="res://audio/ambience/" if id in ADDITIONS else "res://audio/"
		var sample:AudioStreamWAV=load(folder+id+".wav")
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
	return voices+beds.values()+worksite.voices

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
		_stop_beds()
	_clear_gates()

func _stop_beds():
	worksite.hush()
	had_packet=false
	had_train=false
	for k in beds:
		beds[k].volume_db=SILENT
		mix[k]=0.
		beds[k].stop()

func _clear_gates():
	blocked.clear()
	touch_time=-1.
	duck=1.

func set_level(key:String,amount:int):
	if not key in DEFAULTS:return
	levels[key]=clampi(amount,0,100)
	if key=="world" and not levels.world:_stop_beds()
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
	worksite.hush()
	watched=s.flags.duplicate()
	last_event=""
	had_packet=false
	had_train=false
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
	# Close, bright sounds disappear sooner than the darker engine or a whole
	# waterfront. Moving boats can leave the frame by several camera widths.
	if key in MOVING:
		audible*=1.-smoothstep(.54,1.2+spread*.9,radius)
	if key in ["wash","valves","orrery"]:
		audible*=lerpf(.69,1.11,proximity)*lerpf(.44,1.,inside)
	var gain=amount*audible*lerpf(close,1.,spread*.59)
	if gain<.0001:return
	var side=clampf(rel.x*2.,-.98,.98)*(1.-.58*spread)
	if field.has(key):
		# One bed for several groups of the same kind. Pan around the acoustic
		# centre of mass, so an outlying camp cannot silence the station.
		var old=field[key]
		var total=gain*gain+old[0]*old[0]
		side=lerpf(old[1],side,gain*gain/total)
		gain=sqrt(total)
	field[key]=[gain,side]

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

func _at(zone,site:String,key:String,amount:float,spread:float,height:float=1.7):
	if zone.points.has(site):
		_source(key,amount,zone.points[site]-Vector3.UP*height,spread)

func _rotor(zone,group:String,site:String,key:String,amount:float):
	var rotors=zone.layout.props.get("group_rotors",{}).get(group,[])
	if rotors:
		var r=rotors[0]
		_source(key,amount,Vector3(r[1],r[2],r[3]),.16)
	else:
		_at(zone,site,key,amount,.16)

func _packet(delta,zone,frozen:bool):
	if frozen or not "ferry" in zone.visible_projects or not zone.points.has("bay_packet"):
		had_packet=false
		packet_speed=0.
		return
	# Track real displacement, including bend and stops, independently of the
	# calendar speed. Only horizontal travel drives the paddle splash.
	var p:Vector3=zone.points.bay_packet-Vector3.UP*2.05
	var step=Vector2(p.x-packet_last.x,p.z-packet_last.z)
	if had_packet and delta>.0001:
		var speed=step.length()/delta
		if speed>7.:speed=0. # new save, scene or return to mooring
		packet_speed=lerpf(packet_speed,speed,1.-exp(-delta*6.8))
	else:packet_speed=0.
	had_packet=true
	packet_last=p
	var way=smoothstep(.10,3.26,packet_speed)
	var engine=beds.piston
	engine.pitch_scale=lerpf(.92,1.022,way)
	_source("piston",.062+.147*way,p+Vector3.UP*.67,.29)
	if way>.002:
		# Spray follows the stern on either leg. Its higher frequencies fall
		# away earlier than the drive below decks.
		var astern=Vector3(step.x,0.,step.y).normalized()*1.32
		_source("wash",.196*way,p-astern,.22)

func _works(zone,industry:float,people:float):
	var built=zone.visible_projects
	var idle=zone.traffic.public.get("idle",false)
	if "mill" in built and not idle:
		var group="bay_engine" if zone.region=="F" else "done_mill"
		_rotor(zone,group,"mill","flywheel",.178*industry)
		_at(zone,"mill","valves",.088*industry,.17,2.76)
	if "mine" in built:
		_rotor(zone,"done_mine","mine","valves",.117*industry)
	if "farm" in built and zone.region in ["H","F"]:
		_rotor(zone,"done_farm","farm","windmill",.098*industry)
	if "depot" in built:_at(zone,"depot","platform",.057*people,.32)
	if "town" in built and zone.region in ["F","K"]:
		_at(zone,"town","platform",.088*people,.47,3.2)
	if "camp" in built and "town" not in built:
		_at(zone,"camp","platform",.033*people,.31)
	# The arcades add pedestrians only where leases have actually filled.
	for plot in built:
		if plot.begins_with("block") and built[plot]=="market":
			_at(zone,plot,"platform",.046*people,.30,2.85)
	for job in zone.site_jobs:
		if job=="hub" and "depot" in zone.site_jobs:continue
		_at(zone,job,"rafters",.064*industry,.32)
		_at(zone,job,"platform",.051*people,.27)

func _post(zone,people:float):
	if "station" in zone.visible_projects:
		_at(zone,"station","platform",.126*people,.32,3.4)
	elif not "station" in zone.site_jobs:
		_at(zone,"station","rafters",.147,.28,2.87)

func _observatory(zone,night:float):
	if "observatory" in zone.visible_projects:
		_at(zone,"observatory","orrery",.089+night*.024,.24)
	elif not "observatory" in zone.site_jobs:
		_at(zone,"armillary" if zone.region=="J" else "plate","rafters",.094,.3)

func _spatial(delta,zone,camera,game):
	lens=camera
	viewport_size=get_viewport().get_visible_rect().size
	proximity=1.-smoothstep(12.,58.,camera.size)
	field.clear()
	if interior or zone==null:
		# The measured room stays on the same playback head when changing
		# documents. No turn or hammer sound is generated by entering here.
		field.study=[.093 if not interior else .104,0.]
		if interior in ["research","forecast"]:
			field.study[0]=.066
			field.orrery=[.103 if interior=="research" else .077,.19]
		elif interior=="ending":
			field.study[0]=.057
		had_train=false
		had_packet=false
		region="W" if zone==null else zone.region
		return
	var id=zone.region
	var night=zone.atmosphere.night if zone.atmosphere else 0.
	var industry=1.-.47*night
	var people=1.-.94*night
	var ice:bool=zone.traffic.public.get("frozen",false)
	var built=zone.visible_projects
	var idle=zone.traffic.public.get("idle",false)
	_train(delta,zone,game)
	if id!="F":had_packet=false
	if id in LISTENERS and (id!="C" or "town" in built):
		_source("platform",(.084 if id=="A" else .047)*people,LISTENERS[id],.34)
	var air=WIND.get(id,.163)*(1.+.08*night)
	# Retain the width of the surrounding hills as the lens comes down, but
	# leave room for the object in front of the listener.
	field.valley_wind=[air*lerpf(1.,.74,proximity*proximity),0.]
	_works(zone,industry,people)
	match id:
		"A":
			_source("quayside",.191,Vector3(2.,0.,-3.),.82)
			_source("backwater",(.022 if ice else .081)*industry,Vector3(-2.,0.,12.3),.44)
			if not idle:
				_source("valves",.057*industry,Vector3(4.6,1.,-1.53),.23)
				if "home" in built:_at(zone,"home","flywheel",.107*industry,.15)
		"B":
			_source("windmill",.156*industry,Vector3(-6.98,6.2,-14.375),.19)
			_source("backwater",.025 if ice else .13,Vector3(-9.,.35,3.),.75)
		"C":
			# The existing headframe keeps turning independently of the mill.
			_source("valves",.118*industry,Vector3(-8.91,7.,-8.8),.16)
		"D":
			_source("backwater",.021 if ice else .116,Vector3(-3.,.1,7.1),.81)
			_observatory(zone,night)
		"F":
			if not ice:
				_source("backwater",.112 if "ferry" in built else .159,Vector3(-1.85,-.76,8.98),.82)
			elif "ferry" in built:_at(zone,"ferry","rafters",.064,.29)
			if "ferry" not in built and "ferry" not in zone.site_jobs:
				_at(zone,"ferry","rafters",.082,.26)
			elif "ferry" in built and not ice:
				_at(zone,"ferry","platform",.063*people,.34)
			_packet(delta,zone,ice)
		"G":
			_at(zone,"bridge","backwater",.023 if ice else .17,.78,5.8)
			if "bridge" in built or "temp" in built:
				_at(zone,"bridge" if "bridge" in built else "temp","platform",.048*people,.27)
			else:_at(zone,"tollhouse","rafters",.083,.25)
		"H":
			if ice:_at(zone,"sluice","rafters",.063,.26,3.38)
			else:_at(zone,"sluice","backwater",.176,.75,3.38)
			if "ferry" in built and not ice:
				_at(zone,"ferry","wash",.075,.59)
				_at(zone,"ferry","platform",.052*people,.31)
		"I":
			_post(zone,people)
		"J":
			_at(zone,"span","backwater",.012 if ice else .101,.65)
			_observatory(zone,night)
		"K":
			if "mine" not in built and "mine" not in zone.site_jobs:
				_at(zone,"kiln","rafters",.081,.24)
		"L","M":
			_post(zone,people)
			_at(zone,"causeway" if id=="L" else "quay","quayside",.224,.89)
	region=id

func tick(delta,zone,camera,game):
	clock+=delta
	if demo_silent or muted:return
	_envelopes(delta)
	_spatial(delta,zone,camera,game)
	# Avoid additive surges in a crowded district while preserving the
	# relation of local sources to each other and the foreground voices.
	var power:=0.
	for source in field.values():power+=source[0]*source[0]
	var room=_gain("world")*duck*minf(1.,.356/sqrt(maxf(.0001,power)))
	# Keep the sound of tools behind hand controls and clear of a full desk.
	var space=0. if audition or interior else room*(.42 if clock<touch_time+.13 else 1.)
	worksite.tick(zone,camera,viewport_size,space)
	for key in LOOPS:
		var source=field.get(key,[0.,0.])
		var target=source[0]*room
		var p=beds[key]
		var moving=key in MOVING
		var rate=5.8 if moving else 2.72
		if target<mix[key] and (event.playing or audition):rate=maxf(rate,8.)
		var k=1.-exp(-delta*rate)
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
