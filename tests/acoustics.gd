extends SceneTree
## Inspect only the test game's local stereo mix. Capture is before a test-only
## output attenuator. Never records a microphone or changes host audio settings.
var grab=AudioEffectCapture.new()
var failed=0
var checks=0
var main
var sound
var bus
var rejected
func _initialize():call_deferred("begin")
func require(ok,topic):
	checks+=1
	if not ok:
		failed+=1
		printerr("MIX failed: ",topic)

func probe(caption,length=.65,silent=false):
	grab.clear_buffer()
	await create_timer(length).timeout
	var data=grab.get_buffer(grab.get_frames_available())
	var left=0.
	var right=0.
	var peak=0.
	for frame in data:
		left+=frame.x*frame.x
		right+=frame.y*frame.y
		peak=maxf(peak,maxf(absf(frame.x),absf(frame.y)))
	var rms=sqrt((left+right)/maxi(data.size()*2,1))
	var side=linear_to_db(sqrt(maxf(left,.0000001)/maxf(right,.0000001)))
	print("MIX ",caption," frames=",data.size()," peak=",snappedf(peak,.0001)," rms=",snappedf(rms,.00001)," L-R=",snappedf(side,.01)," dB")
	require(data.size()>=2000,caption+" sample count")
	require(rms>=.0005 if not silent else peak<.0001,caption+" level")
	require(peak<.98,caption+" headroom")
	return {"rms":rms,"side":side,"peak":peak}

func setup_mix():
	bus=AudioServer.bus_count
	AudioServer.add_bus()
	AudioServer.set_bus_name(bus,"InGame")
	grab.buffer_length=4.
	AudioServer.add_bus_effect(bus,grab)
	var output=AudioEffectAmplify.new()
	output.volume_db=-80.
	AudioServer.add_bus_effect(bus,output)
	rejected=AudioServer.bus_count
	AudioServer.add_bus()
	AudioServer.set_bus_name(rejected,"SoloRemainder")
	AudioServer.set_bus_mute(rejected,true)
	solo()
func solo(key=""):
	for stream in sound.outputs():
		stream.bus="InGame" if not key or stream==sound.beds[key] else "SoloRemainder"

func steering():
	solo("wheels")
	main.angle=0.
	main.span=16.
	main.game.speed=1.
	main.game.paused=false
	main.game.advance(8.)
	main.air(.01,true)
	for sign_x in [1,-1]:
		main.pivot=Vector3(main.district.train.position.x+5.6-sign_x*11.5,1.,4.)
		main.update_camera()
		await create_timer(.58).timeout
		var take=await probe("train right" if sign_x>0 else "train left",.4)
		require(take.side*sign_x < -1.7,"locomotive direction")
	main.game.paused=true
	await create_timer(1.47).timeout
	await probe("paused wheels",.23,true)
	solo()
	main.reset_camera()
	await create_timer(.42).timeout

func samples():
	require(sound.samples.size()==24,"one shots")
	require(sound.beds.size()==10,"layers")
	for key in sound.samples:
		var sample=sound.samples[key]
		require(sample.stereo and sample.mix_rate==44100 and sample.get_length()>.28,"cue "+key)
		if key in sound.NOTICES or sample.get_length()<1.6:
			require(sample.format==AudioStreamWAV.FORMAT_16_BITS,key+" uncompressed")
	for key in sound.beds:
		var bed=sound.beds[key].stream
		require(bed.stereo and bed.mix_rate==44100 and bed.get_length()>9.,"bed "+key)
		require(bed.loop_mode==AudioStreamWAV.LOOP_FORWARD and bed.loop_end>0,key+" loop")
	for group in ["touch","paper","seal","calendar","notch"]:
		var prev=""
		for n in 12:
			var variant=sound._take(group)
			require(variant!=prev,"round robin "+group)
			prev=variant

func controls():
	var morning=await probe("morning")
	require(morning.rms<.025,"background level")
	main.dispatch("open_mail")
	require(sound.last_ui=="mail" and not sound.cues,"opening paper")
	await probe("letter")
	main.dispatch("close")
	var count=sound.interactions
	for id in ["cam/plus","cam/minus","cam/compass","menu","close","skin/field","mode/auto"]:
		main.dispatch(id)
	require(count==sound.interactions,"silent navigation")
	await create_timer(.23).timeout
	for i in 25:main.dispatch("stock/"+["fuel_a","grain_a"][i%2])
	require(sound.interactions==count+1,"coalesce pages")
	await probe("rapid flips",.48)
	main.dispatch("close")
	main.dispatch("option/mute")
	await create_timer(.25).timeout
	sound.preview("alarm")
	main.dispatch("ledger")
	await probe("muted",.36,true)
	main.dispatch("option/mute")
	main.dispatch("close")
	await create_timer(.44).timeout
	await probe("unmuted")
	sound.set_level("world",0)
	sound.set_level("ui",0)
	main.dispatch("open_mail")
	await create_timer(.2).timeout
	await probe("zero faders",.24,true)
	sound.apply_levels(sound.DEFAULTS)

func priorities():
	var count=sound.interactions
	main.issue("de","north")
	require(count==sound.interactions,"no stamp on failure")
	main.issue("survey")
	require(sound.last_ui=="seal","approved survey")
	await probe("dispatch",.54)
	main.dispatch("next")
	require(sound.last_event=="telegraph" and sound.cues==1,"first reply")
	count=sound.interactions
	sound.action("calendar")
	require(sound.interactions==count,"calendar cannot interrupt a telegram")
	await probe("telegraph",1.04)
	await create_timer(.29).timeout
	main.dispatch("close")
	main.dispatch("telegram")
	require(sound.cues==1 and sound.last_ui=="mail","rereading is quiet")
	await create_timer(.4).timeout
	main.dispatch("close")
	sound.preview("quayside")
	sound.play("arrival")
	sound.action("calendar")
	require(not sound.audition and sound.event.stream==sound.samples.arrival,"notice priority")
	await probe("arrival",1.91)
	sound.play("alarm")
	await probe("alarm",1.83)
	main.dispatch("option/mute")
	sound.events({"result":"wintered"},false)
	await create_timer(.25).timeout
	await probe("muted score",.24,true)
	main.dispatch("option/mute")
	sound.play("reconnected")
	await probe("music",1.2)
	sound.set_level("music",0)
	require(not sound.event.playing,"music zero")
	sound.reset(main.game.s)
	sound.events(main.game.s,false)
	require(sound.last_event=="","no replay after restore")

func stress():
	for lane in sound.DEFAULTS:sound.set_level(lane,100)
	sound.play("arrival")
	sound.action("seal")
	main.dispatch("pause")
	await probe("maximum faders",1.78)
	sound.quiet(true)
	await create_timer(.24).timeout
	await probe("hard mute",.25,true)
	sound.quiet(false)
	sound.apply_levels(sound.DEFAULTS)
	main.game.paused=true
	for id in ["W","B","C","D","E","A"]:
		main.switch_scene(id,false)
		await create_timer(.71).timeout
		var ambient=await probe("region "+id,.4)
		require(ambient.rms<.042,"regional headroom")
		if id=="W":
			require(sound.field.has("study") and not sound.field.has("wheels"),"map indoor sound")
		if id=="B":require(sound.field.has("windmill"),"mill")
		if id=="C":require(sound.field.has("valves"),"foundry")
	require(main.game.s.month==2,"sound does not advance simulation")

func begin():
	if DisplayServer.get_name()=="headless":quit(2);return
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	sound=main.sound
	if sound.demo_silent or not main.qa_mode:quit(2);return
	setup_mix()
	print("Mix rate=",AudioServer.get_mix_rate())
	samples()
	await create_timer(1.).timeout
	await controls()
	await steering()
	await priorities()
	await stress()
	sound.stop_all()
	await create_timer(.24).timeout
	AudioServer.remove_bus(rejected)
	AudioServer.remove_bus(bus)
	print("AUDIO_CHECKS=",checks)
	print("AUDIO_ERRORS=",failed)
	quit(1 if failed else 0)
