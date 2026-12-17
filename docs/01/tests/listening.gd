extends SceneTree
## Record only the game's private digital stereo mix, before its test attenuator.
## UI actions and the first telegram are from gameplay. The last three actions
## use the in-game cue buttons to avoid spoiling the rest of the scenario.
var main
var record=AudioEffectRecord.new()
var start=0
var errors=0
var bus:int
func _initialize():call_deferred("run")
func at(t:float,mark=""):
	var remain=t-(Time.get_ticks_usec()-start)/1000000.
	if remain>.003:await create_timer(remain).timeout
	if mark:print("LISTEN ",snappedf((Time.get_ticks_usec()-start)/1000000.,.001)," ",mark)
func check(cond):
	if not cond:errors+=1
func run():
	if DisplayServer.get_name()=="headless":quit(2);return
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	if not main.qa_mode or main.sound.demo_silent:quit(2);return
	bus=AudioServer.bus_count
	AudioServer.add_bus()
	AudioServer.set_bus_name(bus,"AuditionTake")
	AudioServer.add_bus_effect(bus,record)
	var silence=AudioEffectAmplify.new()
	silence.volume_db=-80.
	AudioServer.add_bus_effect(bus,silence)
	for p in main.sound.outputs():p.bus="AuditionTake"
	await create_timer(1.).timeout
	record.set_recording_active(true)
	start=Time.get_ticks_usec()
	await at(.82,"open mail")
	main.dispatch("open_mail")
	check(main.sound.last_ui=="mail")
	await at(1.68)
	main.dispatch("close")
	await at(2.12,"ledger")
	main.dispatch("ledger")
	await at(2.844)
	main.dispatch("stock/grain_a")
	await at(3.581)
	main.dispatch("stock/fuel_a")
	await at(4.193)
	main.dispatch("close")
	await at(4.72,"building")
	main.pin("station")
	await at(5.36)
	main.dispatch("close")
	await at(5.72,"running")
	main.dispatch("pause")
	await at(6.418)
	main.dispatch("speed/2")
	await at(7.18)
	main.dispatch("pause")
	await at(8.034,"map")
	main.dispatch("locate/D")
	await at(9.49)
	main.dispatch("order/survey")
	await at(10.31,"seal")
	main.dispatch("confirm/survey")
	check(main.sound.last_ui=="seal")
	await at(11.652,"first reply")
	main.dispatch("next")
	check(main.sound.last_event=="telegraph")
	await at(13.286)
	main.dispatch("close")
	await at(14.07,"reread")
	main.dispatch("telegram")
	check(main.sound.last_ui=="mail" and main.sound.cues==1)
	await at(15.213,"train from the right")
	main.switch_scene("A",false)
	main.light_mode="day"
	main.pivot=Vector3(.3,1.,4.)
	main.span=17.
	main.angle=.12
	main.update_camera()
	main.game.speed=3.
	main.game.paused=false
	main.game.advance(1.78)
	await at(21.63,"platform")
	main.game.paused=true
	await at(22.15,"lift to the quays")
	main.reset_camera()
	await at(24.17,"mechanical works")
	main.switch_scene("C",false)
	main.span=21.4
	main.pivot=Vector3(-13.,5.,-8.8)
	main.update_camera()
	await at(28.52,"notice desk")
	main.switch_scene("W",false)
	main.dispatch("sound")
	await at(29.414,"shortfall")
	main.dispatch("preview/alarm")
	await at(34.12,"arrival")
	main.dispatch("preview/arrival")
	await at(40.015,"chamber cue")
	main.dispatch("preview/wintered")
	await at(52.37,"room")
	check(main.sound.cues==1)
	record.set_recording_active(false)
	var wav=record.get_recording()
	var output="res://.work/foley/listen.wav"
	check(wav.stereo and wav.get_length()>51.9)
	check(DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(output.get_base_dir()))==OK)
	check(wav.save_to_wav(output)==OK)
	print("AUDITION length=",wav.get_length()," rate=",wav.mix_rate," errors=",errors)
	main.sound.stop_all()
	await create_timer(.2).timeout
	AudioServer.remove_bus(bus)
	quit(1 if errors else 0)
