extends SceneTree
## A local digital loopback of the game's own buses. No input device, OS
## volume controls, gameplay archives or live speakers are used by this test.
## godot --headless --audio-driver Dummy --script res://tests/acoustics.gd
const District=preload("res://scenes/regions/district.gd")
const Sound=preload("res://audio/soundscape.gd")
const Maps=preload("res://scenes/maps.gd")
var sound=Sound.new()
var zone
var camera=Camera3D.new()
var scene=SubViewport.new()
var game={"speed":1.,"paused":true}
var grab=AudioEffectCapture.new()
var bus:int
var bypass:int
var checks:=0
var errors:=0

func _initialize():
	call_deferred("run")

func expect(ok:bool,label:String):
	checks+=1
	if not ok:
		errors+=1
		printerr("ACOUSTICS failure ",label)

func fixture():
	scene.own_world_3d=true
	scene.size=Vector2i(1440,900)
	scene.render_target_update_mode=SubViewport.UPDATE_DISABLED
	scene.audio_listener_enable_2d=true
	root.add_child(scene)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.far=260.
	scene.add_child(camera)
	camera.current=true
	scene.add_child(sound)
	sound.setup(true)
	bus=AudioServer.bus_count
	AudioServer.add_bus()
	AudioServer.set_bus_name(bus,"ShoreMix")
	grab.buffer_length=4.
	AudioServer.add_bus_effect(bus,grab)
	var attenuator=AudioEffectAmplify.new()
	attenuator.volume_db=-80.
	AudioServer.add_bus_effect(bus,attenuator)
	bypass=AudioServer.bus_count
	AudioServer.add_bus()
	AudioServer.set_bus_name(bypass,"ShoreIsolated")
	AudioServer.set_bus_mute(bypass,true)
	solo()
	sound.demo_silent=false

func solo(key:=""):
	for player in sound.outputs():
		player.bus="ShoreMix" if not key or player==sound.beds[key] else "ShoreIsolated"

func pose(centre:Vector3,span:=17.,heading:=0.):
	var axes=Basis(Vector3.UP,heading)*Basis(Vector3.RIGHT,deg_to_rad(-38.))
	camera.transform=Transform3D(axes,centre+axes.z*82.)
	camera.size=span

func place(id:String):
	if zone:zone.free()
	zone=null
	if id=="W":return
	zone=District.new()
	scene.add_child(zone)
	zone.setup(id)
	zone.optics.setup(camera,zone,0)
	zone.prepare_air()
	var view=Maps.VIEWS[id] if id in Maps.VIEWS else zone.layout.props.view
	pose(Vector3(view[0],view[1],view[2]),view[3],view[4])

func sample_field():
	sound._spatial(.05,zone,camera,game)
	return sound.field

func show(built:={},jobs:=[],ice:=false,idle:=false):
	var state={"finished":built,"jobs":jobs,"frozen":ice,"idle":idle}
	var before=state.duplicate(true)
	zone.refresh(state)
	if zone.ferry:zone.ferry.set_process(false)
	sample_field()
	expect(state==before,"unchanged public state "+zone.region)

func settle(steps:=40):
	for i in steps:sound.tick(.05,zone,camera,game)

func probe(label:String,quiet:=false,seconds:=.34,delay:=.21):
	if delay>0.:await create_timer(delay).timeout
	grab.clear_buffer()
	var deadline=Time.get_ticks_msec()+2600
	while grab.get_frames_available()<AudioServer.get_mix_rate()*seconds and Time.get_ticks_msec()<deadline:
		await process_frame
	var data=grab.get_buffer(grab.get_frames_available())
	var l:=0.
	var r:=0.
	var peak:=0.
	for frame in data:
		l+=frame.x*frame.x
		r+=frame.y*frame.y
		peak=maxf(peak,maxf(absf(frame.x),absf(frame.y)))
	var rms=sqrt((l+r)/maxi(data.size()*2,1))
	var side=linear_to_db(sqrt(maxf(l,.00000001)/maxf(r,.00000001)))
	print("Signal ",label," count=",data.size()," peak=",snappedf(peak,.0001),
		" rms=",snappedf(rms,.00001)," L-R dB=",snappedf(side,.01))
	expect(data.size()>=AudioServer.get_mix_rate()*seconds,label+" sample count")
	expect(peak<.0001 if quiet else rms>.00033,label+" signal")
	expect(peak<.93,label+" headroom")
	return {"rms":rms,"side":side,"peak":peak}

func inventory():
	expect(sound.samples.size()==23 and sound.beds.size()==14 and not "reconnected" in sound.samples,"source counts")
	for key in sound.samples:
		var cue=sound.samples[key]
		expect(cue.stereo and cue.mix_rate==44100 and cue.get_length()>.28,"cue "+key)
		if key in sound.NOTICES or cue.get_length()<1.6:
			expect(cue.format==AudioStreamWAV.FORMAT_16_BITS,"transients "+key)
	for key in sound.beds:
		var bed=sound.beds[key].stream
		expect(bed.stereo and bed.mix_rate==44100 and bed.get_length()>9.,"bed "+key)
		expect(bed.loop_mode==AudioStreamWAV.LOOP_FORWARD and bed.loop_end>0,"loop "+key)
		expect(sound.lane(key)=="world","world fader "+key)
	for group in ["touch","paper","seal","calendar","notch"]:
		var last=""
		for i in 12:
			var variant=sound._take(group)
			expect(variant!=last,"separate takes "+group)
			last=variant

func panorama():
	for id in ["A","B","C","D","F","G","H","I","J","K","L","M"]:
		place(id)
		show()
		expect("valley_wind" in sound.field and not "study" in sound.field,"outdoor "+id)
		expect(not "flywheel" in sound.field,"undeveloped factory "+id)
		match id:
			"A":expect("quayside" in sound.field,"harbour")
			"B":expect("windmill" in sound.field,"valley")
			"C":expect("valves" in sound.field and not "platform" in sound.field,"old pit")
			"D","J":
				expect("rafters" in sound.field and not "orrery" in sound.field,"abandoned instruments "+id)
				show({"observatory":true})
				expect("orrery" in sound.field and not "rafters" in sound.field,"working observatory "+id)
			"F","H":
				var shore=sound.field.backwater[0]
				show({"farm":true,"ferry":true})
				expect("windmill" in sound.field and "platform" in sound.field,"port "+id)
				show({"farm":true,"ferry":true},[],true)
				expect(sound.field.get("backwater",[0.])[0]<.2*shore and not "wash" in sound.field,"ice "+id)
			"G":
				expect("rafters" in sound.field and "backwater" in sound.field,"bridge ruin")
				for crossing in ["temp","bridge"]:
					show({crossing:true})
					expect("platform" in sound.field and not "rafters" in sound.field,"viable bridge "+crossing)
			"I","L","M":
				expect("rafters" in sound.field and not "platform" in sound.field,"deserted post "+id)
				expect(("quayside" in sound.field)==(id!="I"),"coastal surf "+id)
				show({},["station"])
				expect("rafters" in sound.field and "platform" in sound.field,"post construction "+id)
				show({"station":true})
				expect("platform" in sound.field and not "rafters" in sound.field,"post reopened "+id)
				var day=sound.field.platform[0]
				zone.atmosphere.night=1.
				expect(sample_field().platform[0]<.11*day,"night activity "+id)
			"K":
				expect("rafters" in sound.field,"kiln")
				show({"mine":true})
				expect("valves" in sound.field and not "rafters" in sound.field,"mine open")
		if id in ["A","C","F","K"]:
			show({"mill":true})
			expect("flywheel" in sound.field,"powered factory "+id)
			show({"mill":true},[],true,false)
			expect("flywheel" in sound.field,"stocked factory in winter "+id)
			show({"mill":true},[],false,true)
			expect(not "flywheel" in sound.field,"stopped factory "+id)

func transport():
	place("I")
	show()
	solo("rafters")
	settle(80)
	await probe("abandoned post")
	show({"station":true})
	settle(80)
	await probe("restored post wind",true)
	solo("platform")
	await probe("restored post travellers")
	solo("wheels")
	place("A")
	zone.refresh({"finished":{},"jobs":[],"planned":true,"frozen":false,"idle":false})
	game.paused=false
	for step in 24:
		zone.traffic.animate(.05,.07+.003*step,1.)
		sound.tick(.05,zone,camera,game)
	expect("wheels" in sound.field and "steam" in sound.field,"rail traffic")
	for side in [1,-1]:
		var train:Vector3=zone.train.position
		pose(train+Vector3(5.6-side*10.7,1.,0.),16.)
		for step in 12:
			zone.train.position.x-=.045
			sound.tick(.05,zone,camera,game)
		var roll=await probe("train right" if side>0 else "train left")
		expect(roll.side*side< -1.35,"train direction")
	game.paused=true
	settle(50)
	await probe("paused wheels",true)
	solo()

func interiors():
	place("W")
	sound.office("")
	settle()
	expect(sound.field.size()==1 and sound.field.has("study"),"national chart")
	place("F")
	show({"town":true,"mill":true,"ferry":true})
	for page in ["ledger","agenda","build","network","stock","events","ending","policy","help","research","forecast","syllabus","warrant"]:
		sound.office(page)
		sample_field()
		expect("study" in sound.field and "valley_wind" not in sound.field,"indoor "+page)
		expect(("orrery" in sound.field)==(page in ["research","forecast","syllabus","warrant"]),"instruments "+page)
	sound.office("research")
	settle(80)
	var lab=await probe("research")
	sound.office("ledger")
	settle(80)
	var office=await probe("ledger")
	expect(lab.rms<.018 and office.rms<.018,"quiet desks")
	expect(sound.cues==0 and sound.interactions==0,"no cue on room change")
	for page in ["place","region",""]:
		sound.office(page)
		expect("flywheel" in sample_field() and "study" not in sound.field,"return to site "+page)

func steer():
	var tower:Vector3=zone.points.mill
	pose(tower,16.)
	var near=sample_field().flywheel[0]
	pose(tower,55.)
	expect(near>1.55*sample_field().flywheel[0],"zoom into engine")
	pose(tower,16.)
	settle(65)
	solo("flywheel")
	await probe("driven flywheel")
	show({"mill":true},[],false,true)
	settle(80)
	await probe("stopped flywheel",true)
	solo()
	show({"ferry":true})
	var packet=zone.ferry
	var slip:Vector3=zone.points.bay_packet
	pose(slip,16.)
	settle()
	expect("piston" in sound.field and "wash" not in sound.field,"moored vessel")
	var waiting=sound.field.piston[0]
	for i in 210:
		packet._process(.05)
		sound.tick(.05,zone,camera,game)
	expect("wash" in sound.field and sound.field.piston[0]>1.7*waiting,"engines under way")
	expect(sound.field.piston[1]>sound.field.wash[1],"spray astern")
	solo("wash")
	var right=await probe("paddles right",false,.57)
	pose(slip,16.,PI)
	for i in 12:
		packet._process(.05)
		sound.tick(.05,zone,camera,game)
	var left=await probe("paddles left",false,.57)
	expect(left.side>1.45 and right.side< -1.45,"rotated stereo image")
	show({"ferry":true},[],true)
	settle()
	expect("piston" not in sound.field and "wash" not in sound.field,"stopped ship")
	await probe("frozen reach",true)
	solo()
	pose(slip,16.)
	show({"ferry":true})
	settle()
	expect("piston" in sound.field and "wash" not in sound.field,"thaw restarts at quay")
	for i in 410:
		packet._process(.05)
		sound.tick(.05,zone,camera,game)
	expect(not "piston" in sound.field and not "wash" in sound.field,"beyond earshot")
	show({"ferry":true},[],true)
	show({"ferry":true,"town":true,"farm":true,"mill":true,"depot":true})
	for i in 207:
		packet._process(.05)
		sound.tick(.05,zone,camera,game)
	var port=await probe("busy quay",false,.64)
	expect(port.rms<.025,"quay under notices")

func crew_step(when: float):
	zone.traffic.elapsed=when
	sound.tick(.016,zone,camera,game)

func crew_contact(worker: Dictionary):
	# Sample the animation on either side of the tool touching its surface.
	var f=sound.worksite
	f.hush()
	var hit: float=(2.+f.CONTACT[worker.task]-worker.offset)/worker.tempo
	crew_step(hit-.003)
	var count: int=f.strikes
	crew_step(hit+.003)
	expect(f.strikes==count+1,"single contact "+worker.task)
	crew_step(hit+.005)
	expect(f.strikes==count+1,"no double trigger "+worker.task)
	return f.voices[0]

func active_tools() -> int:
	var total:=0
	for v in sound.worksite.voices:
		if v.playing:total+=1
	return total

func worksite_mix():
	place("F")
	sound.office("")
	var f=sound.worksite
	var rng_before=sound.rng.state
	var initial=sound.interactions
	for key in f.CLIPS:
		expect(f.takes[key].size()==3,"three field takes "+key)
		for wav in f.takes[key]:
			expect(wav is AudioStreamWAV and wav.stereo and wav.mix_rate==44100 and
				wav.format==AudioStreamWAV.FORMAT_16_BITS,"stereo PCM "+key)
			expect(wav.get_length()>.33 and wav.loop_mode==AudioStreamWAV.LOOP_DISABLED,"no tool loops "+key)
	for p in sound.outputs():
		p.bus="ShoreMix" if p.get_parent()==f else "ShoreIsolated"
	var state={"finished":{"town":true},"jobs":[],"lots":{},"people":10800,"frozen":false,"idle":false}
	zone.refresh(state)
	pose(zone.plot_point("W01")+Vector3.UP,10.)
	zone.show_lots({"W01":"house"})
	var initial_count=f.strikes
	crew_step(.01)
	crew_step(.16)
	expect(active_tools()==0 and initial_count==f.strikes,"silent trial")
	zone.show_lots({})
	var last={}
	for stage in [0.,.45,.80]:
		state.lots.W01={"state":"work","kind":"house","ratio":stage}
		zone.refresh(state)
		var team=zone.get_node(f.TEAM)
		expect(team.sound_sources.size()>=2,"visible actors with tools")
		for actor in team.sound_sources:
			var key=actor.task if actor.task in f.LEVEL else "hammer"
			var at=actor.world*f.AT[actor.task]
			pose(at,10.)
			var voice=crew_contact(actor)
			expect(voice.stream in f.takes[key],"right material "+actor.task)
			expect(voice.stream!=last.get(key),"separate take "+actor.task)
			last[key]=voice.stream
			expect(voice.get_meta("origin").distance_to(at)<.001,"at tool "+actor.task)
			expect(voice.volume_db< -15. and voice.volume_db> -40.,"physical gain "+actor.task)
	expect(last.size()==5,"all trades")
	var saw: Dictionary=zone.get_node(f.TEAM).sound_sources[1]
	expect(saw.task=="saw","saw over street")
	var point: Vector3=saw.world*f.AT.saw
	for factor in [1.,-1.]:
		f.hush()
		await create_timer(.26).timeout
		pose(point+Vector3.RIGHT*4.1*factor,10.)
		var voice=crew_contact(saw)
		var sample=await probe("hand saw left" if factor>0 else "hand saw right",false,.27,0.)
		expect(sample.side*factor>1.8,"stereo side")
		var before=voice.volume_db
		pose(point+Vector3.RIGHT*4.1*factor,25.)
		crew_step(zone.traffic.elapsed+.01)
		expect(voice.volume_db<before-2.,"distant rolloff")
	sound.office("ledger")
	crew_step(zone.traffic.elapsed+.01)
	expect(active_tools()==0,"silence at desk")
	sound.office("")
	pose(point,10.)
	crew_contact(saw)
	sound.set_level("world",0)
	expect(active_tools()==0,"world fader")
	sound.set_level("world",78)
	crew_contact(saw)
	sound.quiet(true)
	expect(active_tools()==0,"mute")
	sound.quiet(false)
	crew_contact(saw)
	pose(point,42.)
	crew_step(zone.traffic.elapsed+.01)
	expect(active_tools()==0,"distant district")
	pose(point,10.)
	crew_contact(saw)
	state.lots.W01.state="stalled"
	zone.refresh(state)
	crew_step(zone.traffic.elapsed+.01)
	expect(active_tools()==0,"laid off")
	await probe("stalled site",true,.2,.17)
	state.lots.W01.state="built"
	zone.refresh(state)
	crew_step(zone.traffic.elapsed+.02)
	expect(active_tools()==0,"delivered")
	expect(sound.interactions==initial and sound.rng.state==rng_before,"separate from controls")
	solo()
	place("W")
	settle()

func priorities():
	var count=sound.interactions
	for i in 24:sound.action("paper")
	expect(sound.interactions==count+1,"page coalescing")
	await probe("page foreground",false,.48,.0)
	sound.preview("quayside")
	expect(sound.audition=="quayside","preview runs")
	sound.play("telegraph")
	sound.action("calendar")
	expect(not sound.audition and sound.event.stream==sound.samples.telegraph,"notice priority")
	expect(sound.interactions==count+1,"calendar yields to dispatch")
	settle(5)
	expect(sound.duck<.63,"room ducks")
	await probe("dispatch",false,.75,.0)
	sound.quiet(true)
	sound.preview("lever")
	await probe("mute",true)
	sound.quiet(false)
	for channel in ["world","notice","ui","music"]:sound.set_level(channel,0)
	sound.action("paper")
	sound.preview("quayside")
	sound.play("wintered")
	settle()
	await probe("zero faders",true)
	for channel in ["world","notice","ui","music"]:sound.set_level(channel,100)
	settle()
	sound.play("arrival")
	sound.action("seal")
	await probe("maximum faders",false,1.34,.0)
	sound.set_level("world",0)
	var playing=0
	for bed in sound.beds.values():playing+=int(bed.playing)
	expect(not playing and sound.event.playing,"world fader independent of notices")
	sound.quiet(true)
	sound.quiet(false)
	sound.apply_levels(sound.DEFAULTS)
	sound.reset({"flags":{"plates":1}})
	sound.events({"result":"","flags":{"plates":1}},false)
	expect(sound.last_event=="","no replay after restore")

func founding():
	# A town can open before there is a railway. Isolate the seal and the
	# distant clock, then check that the notices fader silences their tail.
	sound.quiet(true)
	sound.quiet(false)
	sound.reset({"flags":{}})
	var cue=sound.samples.arrival
	expect(cue.get_length()>2.55 and cue.get_length()<2.69,"civic cue duration")
	expect(sound.lane("arrival")=="notice","civic channel")
	var snapshot={"result":"","flags":{"founded":9}}
	var start=sound.cues
	sound.events(snapshot,false)
	expect(sound.last_event=="arrival" and sound.event.stream==cue and sound.event.playing,"founding plays")
	sound.events(snapshot,false)
	expect(sound.cues==start+1,"founding plays once")
	var seal=await probe("town charter",false,1.41,0.)
	expect(seal.rms>.003 and seal.rms<.031 and seal.peak<.25,"short restrained notice")
	sound.set_level("notice",0)
	expect(not sound.event.playing,"civic tail muted")
	await probe("silent charter",true)
	sound.apply_levels(sound.DEFAULTS)
	sound.reset(snapshot)
	sound.events(snapshot,false)
	expect(sound.last_event=="" and sound.cues==start+1,"no second charter on load")

func run():
	Engine.max_fps=18
	fixture()
	inventory()
	panorama()
	await transport()
	await interiors()
	await steer()
	await worksite_mix()
	await priorities()
	await founding()
	sound.stop_all()
	await create_timer(.29).timeout
	scene.free()
	AudioServer.remove_bus(bypass)
	AudioServer.remove_bus(bus)
	await create_timer(.18).timeout
	print("ACOUSTICS mix checks=%d errors=%d"%[checks,errors])
	quit(int(errors>0))
