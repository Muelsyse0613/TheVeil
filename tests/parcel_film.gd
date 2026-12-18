extends "res://tests/film.gd"
## Rehearsed input on the shipped town. The scenery, site, fees, scaffolds,
## seasons, occupancy and heat pressure are those of the two real practice runs.
const SITE=Vector3(-26.51,2.03,-5.21)
const LENS=13.4
const SWING=.265
var survey
var stylus
var last=Vector2.ZERO
var held=false
var slot=""

# The operating system cursor is outside Godot's Movie Maker framebuffer.
# Draw a synchronized pen at the exact input position on the recording only.
class Needle extends Control:
	var active=false
	func _draw():
		var a=Color("fff5cb")
		var dark=Color("140f0a")
		draw_arc(Vector2.ZERO,7.8 if active else 5.8,0.,TAU,32,dark,2.9,true)
		draw_arc(Vector2.ZERO,7.8 if active else 5.8,0.,TAU,32,a,1.4,true)
		var v=Vector2(.707,-.707)
		var p=Vector2(.707,.707)
		draw_line(v*8,v*32,dark,7.,true)
		draw_line(v*10,v*30,Color("a16639"),4.5,true)
		draw_line(v*9-p*1.42,v*30-p*1.42,a,1.25,true)
		for i in [13,16,28]:
			draw_line(v*i-p*2.6,v*i+p*2.6,a,1.66,true)
		draw_circle(Vector2.ZERO,2.,a,true,-1.,true)

func snap(topic):
	if not slot:return
	# Read the preceding settled frame without advancing the clock.
	var pic=root.get_texture().get_image()
	require(not pic.is_empty() and pic.save_png(slot.path_join(topic+".png"))==OK,"image "+topic)

func site():
	pose(SITE,LENS,SWING)

func point_to(id):
	return main.camera.unproject_position(main.district.plot_point(id))

func handle_at(id):
	for item in survey.hits:
		if item.id==id:return item.rect.get_center()
	require(false,"handle "+id)
	return Vector2.ZERO

func send_pointer(pt):
	stylus.position=pt
	var e=InputEventMouseMotion.new()
	e.position=pt
	e.global_position=pt
	e.relative=pt-last
	e.button_mask=MOUSE_BUTTON_MASK_LEFT if held else 0
	root.push_input(e,true)
	last=pt

func slide(to,n,curve=0.):
	var start=last
	var length_of=length(n)
	for i in length_of:
		var t=smoothstep(0.,1.,(i+1.)/length_of)
		send_pointer(start.lerp(to,t)+Vector2(0.,sin(PI*t)*curve))
		await step()

func nib(down):
	held=down
	stylus.active=held
	stylus.queue_redraw()
	var e=InputEventMouseButton.new()
	e.position=last
	e.global_position=last
	e.button_index=MOUSE_BUTTON_LEFT
	e.button_mask=MOUSE_BUTTON_MASK_LEFT if held else 0
	e.pressed=down
	root.push_input(e,true)

func click(id,n):
	await slide(handle_at(id),n,-18.)
	require(survey.control_at(last)==id,"land on "+id)
	nib(true)
	await frames(5)
	nib(false)
	await frames(3)

func key(code):
	var e=InputEventKey.new()
	e.keycode=code
	e.pressed=true
	root.push_input(e,true)
	e.pressed=false
	root.push_input(e,true)
	await frames(3)

func sun(mode):
	main.light_mode=mode
	main.air(0.,true)

func skip(n):
	var silent=main.sound.demo_silent
	main.sound.demo_silent=true
	for j in n:game.skip_month()
	main.sound.demo_silent=silent
	require(not game.s.result,"survived months")
	main.air(0.,true)

func run():
	if DisplayServer.get_name()=="headless":quit(2);return
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	game=main.game
	hud=main.hud
	survey=main.survey
	if not main.qa_mode or game.s.seed!=41:quit(2);return
	short="short" in OS.get_cmdline_user_args()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--stills="):
			slot=arg.trim_prefix("--stills=")
			DirAccess.make_dir_recursive_absolute(slot)
	stylus=Needle.new()
	stylus.mouse_filter=Control.MOUSE_FILTER_IGNORE
	root.add_child(stylus)
	stylus.visible=false
	game.auto_pause=false
	cover_glass()
	mark("title")
	await frames(32)
	main.dispatch("skin/cabin")
	main.exercise(false)
	require(survey.active and game.s.month==9 and game.s.regions.F.pop==300,"December primer")
	survey.act("govern/take")
	survey.close(false)
	scene("F","dawn")
	pose(Vector3(-.8,3.9,-6.),15.9,-.47)
	await frames(7)
	emblem.visible=false
	mark("white elm")
	await dissolve(0.,17)
	await move(Vector3(-5.25,3.3,-4.4),26.,-.16,117)
	await dissolve(1.,11)
	skip(4)
	require(game.s.month==13 and not game.s.regions.F.lots,"April forest")
	sun("day")
	pose(Vector3(-23.6,2.4,-4.1),22.5,.51)
	mark("bank")
	await dissolve(0.,15)
	await move(SITE,LENS,SWING,102)
	await frames(9)
	snap("01_land")
	main.enter_survey("F","",false)
	await frames(16)
	stylus.visible=true
	send_pointer(Vector2(403,562))
	var one=point_to("W01")
	var two=point_to("W02")
	mark("trial")
	await slide(one,26,8.)
	nib(true)
	await frames(12)
	require(survey.plan==["W01"] and survey.bid.get("cost")==8,"one lot")
	await slide(two,30,2.)
	nib(false)
	await frames(27)
	require(survey.plan==["W01","W02"] and survey.bid.get("cost")==14,"one shared lane")
	var cash=game.s.treasury
	stylus.visible=false
	await frames(3)
	snap("02_trial")
	stylus.visible=true
	await click("details",31)
	require(survey.detail,"signed estimate shown")
	await frames(60)
	await click("details",9)
	var work=main.sound.worksite
	var sound_start=work.strikes
	await click("street",21)
	require(game.s.treasury==cash-14 and survey.r.job.left==2,"single charge")
	stylus.visible=false
	mark("foundation")
	await frames(44)
	snap("03_paid")
	await key(KEY_F2)
	require(survey.clean,"hide survey")
	await frames(24)
	snap("04_earth")
	var gang=main.district.get_node_or_null("TownQuarters/ConstructionTeam")
	require(gang and gang._clock>0.,"live earthworks")
	var dig_clock=gang._clock if gang else 0.
	await move(Vector3(-28.27,1.65,-5.06),6.2,.38,72)
	snap("09_spade")
	await move(Vector3(-27.79,1.68,-5.17),6.05,.12,49)
	require(gang and gang._clock>dig_clock,"moving tools")
	await move(SITE,LENS,SWING,57)
	var earth_end=work.strikes
	await key(KEY_N)
	mark("raising")
	require(survey.r.job.left==1,"one month to handover")
	await frames(38)
	snap("05_frame")
	require(main.district.has_node("TownQuarters/ConstructionTeam"),"masons at work")
	await move(Vector3(-24.61,2.24,-5.26),6.32,-.12,68)
	snap("10_masonry")
	await move(SITE,LENS,SWING,48)
	# Stay on the building as the two-month contract reaches the trusses.
	# Only days are advanced here. The worker positions and skinning are live.
	var brick_end=work.strikes
	for day in 13:game.advance_day()
	require(main.district.quarters._physical.W01[0]=="qm_site_2b","roof beams before handover")
	require(survey.r.job.left==1 and survey.r.pop==300,"workers before tenants")
	await frames(16)
	snap("11_truss")
	await move(Vector3(-28.33,2.5,-5.08),6.6,.43,67)
	await move(Vector3(-28.07,2.64,-5.05),6.12,.197,41)
	await move(SITE,LENS,SWING,53)
	await key(KEY_F2)
	await frames(39)
	snap("06_build")
	await key(KEY_N)
	mark("delivery")
	if not main.sound.demo_silent and not short:
		print("SITES earth=",earth_end-sound_start," brick=",brick_end-earth_end," frame=",work.strikes-brick_end)
		require(earth_end>sound_start and brick_end>earth_end and work.strikes>brick_end,"sound at each construction phase")
		require(work._team_id==0,"worksite quiet on delivery")
	require(game.s.month==15 and survey.r.pop==400 and survey.r.lots.size()==2,"first residents")
	await frames(59)
	snap("07_home")
	await key(KEY_F2)
	await frames(10)
	snap("08_houses")
	require(not main.district.has_node("TownQuarters/ConstructionTeam"),"hands leave after delivery")
	mark("roofline")
	await move(SITE+Vector3(.34,.25,.18),9.3,-.31,108)
	await key(KEY_N)
	require(survey.r.pop==500,"second arrival")
	await move(Vector3(-21.6,2.56,-4.9),14.2,-.51,65)
	await dissolve(1.,11)
	await key(KEY_N)
	require(survey.r.pop==600,"third arrival")
	count=game.decisions.size()
	survey.close(false)
	scene("F","dusk")
	mark("wet stone")
	pose(Vector3(-30.,2.32,-4.),11.5,.67)
	await dissolve(0.,13)
	await move(Vector3(-25.71,2.02,-4.75),12.1,.3,101)
	await dissolve(1.,11)
	hud.visible=true
	main.dispatch("ledger")
	main.dispatch("chapter/hope")
	require(hud.panel.detail=="hope","hope")
	mark("hope")
	await dissolve(0.,12)
	await frames(87)
	await dissolve(1.,11)
	main.dispatch("close")
	main.exercise(true)
	main.exercise(false,48)
	require(survey.active and survey.weather and game.s.seed==48,"second practice")
	sun("day")
	mark("pilot")
	await dissolve(0.,13)
	await frames(75)
	stylus.visible=true
	send_pointer(Vector2(709,593))
	await click("heating",33)
	stylus.visible=false
	require(main.current_page=="confirm","heating tender")
	await frames(49)
	main.dispatch("send")
	await frames(16)
	require(main.district.steam and main.district.steam.gantry.visible,"contractor on roof")
	await dissolve(1.,11)
	skip(2)
	scene("F","day")
	require(main.district.steam and main.district.steam.extension.visible,"serving heat")
	count+=game.decisions.size()
	mark("waterworks")
	pose(Vector3(-.91,8.22,-6.8),6.55,-.4)
	await dissolve(0.,14)
	await move(Vector3(-.68,6.6,-6.7),12.1,.38,115)
	await dissolve(1.,11)
	mark("lanterns")
	sun("night")
	pose(Vector3(-.67,5.9,-6.78),14.9,.56)
	await dissolve(0.,12)
	await move(Vector3(-3.7,3.7,-4.99),29.3,.14,120)
	await finish()
