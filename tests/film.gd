extends SceneTree
## An edited recording of seed 41 using Godot Movie Maker. The itinerary
## matches the playable continent fixture. Only the camera, cuts and timing
## are directed here. No world state, inventory or research is injected.
const FPS=30
const ROUTE="res://tests/winter_routes.json"
var main
var game
var chart
var frame=0
var count=0
var checks=0
var failures=0
var index=0
var cover
var emblem
var short=false
var academy_only=false
var hud

func _initialize():call_deferred("run")

func require(ok,title):
	checks+=1
	if not ok:
		printerr("REEL ERROR at %d for %s"%[frame,title])
		failures+=1

func mark(label):
	print("REEL ",snappedf(frame/float(FPS),.01)," ",label," month=",game.s.month," scene=",main.view," page=",main.current_page)

func length(n):
	return maxi(2,roundi(n*.18)) if short else n

func step():
	frame+=1
	await process_frame

func frames(n):
	for j in length(n):await step()

func cover_glass():
	cover=ColorRect.new()
	cover.color=Color("0b161d")
	root.add_child(cover)
	cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	emblem=TextureRect.new()
	cover.add_child(emblem)
	emblem.texture=load("res://art/splash.png")
	emblem.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	emblem.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	emblem.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	emblem.anchor_left=.16
	emblem.anchor_right=.84
	emblem.anchor_top=.12
	emblem.anchor_bottom=.88
	cover.mouse_filter=Control.MOUSE_FILTER_IGNORE
	emblem.mouse_filter=Control.MOUSE_FILTER_IGNORE

func dissolve(target,n=13):
	var start=cover.modulate.a
	var end=length(n)
	for j in end:
		cover.modulate.a=lerpf(start,target,smoothstep(0.,1.,float(j+1)/end))
		await step()

func stop_clock():
	game.paused=true
	hud.show_page("")
	hud.toast_time=0.
	main.target=""
	main.selection=""
	main.clear_sheet_margin()

func scene(id,light,show=false):
	stop_clock()
	hud.visible=show
	main.light_mode=light
	main.switch_scene(id,false)
	require(main.view==id,id)
	main.reset_camera()
	main.air(0.,true)

func pose(p,z,yaw):
	main.pivot=p
	main.angle=yaw
	main.span=z
	main.update_camera()

func move(p,z,yaw,n):
	var start=main.pivot
	var span=main.span
	var angle=main.angle
	var end=length(n)
	for i in end:
		var d=(i+1.)/end
		var t=lerpf(d,smoothstep(0.,1.,d),.78)
		pose(start.lerp(p,t),lerpf(span,z,t),lerpf(angle,yaw,t))
		await step()

func ride(speed=1.,skip=0.):
	game.speed=speed
	game.paused=false
	if skip>0.:game.advance(skip/speed)
	main.air(0.,true)

func due():
	return chart.get(str(game.s.month),[])

func account(code):
	require(index<due().size() and due()[index]==code,code)
	index+=1
	count+=1

func direct(code):
	var cmd=game.read_code(code)
	var reason=game.order(cmd.op,cmd.id,cmd.arg,cmd.opts)
	require(not reason,code+" "+reason)
	account(code)

func until(m):
	stop_clock()
	game.speed=1.
	# Off-screen months still run all orders, news, ledger and autosave
	# code. Only send notices that belong to a scene shown in the edit.
	var silent=main.sound.demo_silent
	while game.s.month<m and not game.s.result:
		main.sound.demo_silent=silent or academy_only or game.s.month!=m-1 or m==10
		while index<due().size():direct(due()[index])
		game.skip_month()
		index=0
	main.sound.demo_silent=silent
	require(game.s.month==m and not game.s.result,"month %d"%m)
	if m!=61:stop_clock()

func cue(id,n):
	main.dispatch(id)
	await frames(n)

func hover(id):
	for item in hud.panel.hits:
		if item.id==id:
			var e=InputEventMouseMotion.new()
			e.position=hud.panel.global_position+item.rect.get_center()
			e.global_position=e.position
			root.push_input(e,true)
			return
	require(false,"hover "+id)

func issue_plan(code,n):
	main.dispatch("plan/"+code)
	require(not main.review_draft().error,code)
	await frames(n)
	account(code)
	main.dispatch("send")

func finish():
	mark("end")
	await dissolve(1.,19)
	emblem.visible=true
	await frames(53)
	main.sound.stop_all()
	await frames(11)
	print("FILM frames=",frame," orders=",count," checks=",checks," errors=",failures)
	quit(1 if failures else 0)

func run():
	if DisplayServer.get_name()=="headless":quit(2);return
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	game=main.game
	hud=main.hud
	if not main.qa_mode or game.s.seed!=41:quit(2);return
	short="short" in OS.get_cmdline_user_args()
	academy_only="academy" in OS.get_cmdline_user_args()
	chart=JSON.parse_string(FileAccess.get_file_as_string(ROUTE)).continent
	game.auto_pause=false
	cover_glass()
	mark("title")
	await frames(36)
	if not academy_only:
		main.dispatch("all")
		await dissolve(0.,18)
		emblem.visible=false
		mark("inland sea")
		await frames(28)
		await move(Vector3(592.,0.,439.),321.,0.,80)
		await frames(40)
		await cue("pin/K",45)
		await issue_plan("move/K/science",60)
		await frames(35)
		stop_clock()
	else:
		direct("move/K/science")
	main.dispatch("research/joint")
	if academy_only:
		await dissolve(0.,18)
		emblem.visible=false
	mark("dependencies")
	await frames(68)
	hover("topic/clock")
	await frames(36)
	hover("topic/gauge")
	await frames(12)
	await cue("topic/gauge",39)
	account("study/gauge")
	await cue("do/study/gauge",34)
	hover("topic/insulate")
	await cue("topic/insulate",36)
	await issue_plan("append/insulate",50)
	await frames(28)
	hover("topic/joint")
	await cue("topic/joint",49)
	mark("research order")
	await issue_plan("append/joint",72)
	require(game.s.academy.queue==["vent","insulate","ephemeris","clock","joint"],"dependencies")
	await frames(60)
	await cue("syllabus/joint",64)
	await dissolve(1.)
	if not academy_only:await western_route()
	until(14)
	scene("W","day",true)
	hud.skipped=true
	main.dispatch("research")
	mark("astrolabe")
	require(game.s.academy.main=="ephemeris" and game.s.academy.progress.ephemeris==4,"month 14")
	await dissolve(0.)
	await frames(83)
	if academy_only:
		await cue("topic/joint",58)
		await finish()
		return
	await midlands()
	await last_winter()
	await finish()

func western_route():
	until(2)
	scene("A","dawn")
	pose(Vector3(1.8,2.,3.),18.,-.32)
	ride(3.,6.5)
	mark("arrival at Central")
	var train=main.district.train
	require(train.visible,"freight in service")
	var x0=train.position.x
	await dissolve(0.)
	await move(Vector3(-10.2,2.,2.55),15.8,-.62,152)
	require(train.position.x<x0-.3,"train in motion")
	scene("B","day")
	mark("valley")
	pose(Vector3(-9.,4.9,-10.),18.8,-.58)
	ride(1.,12.)
	await move(Vector3(-5.8,4.45,-7.5),27.,-.29,104)
	until(5)
	scene("C","dusk")
	mark("coal")
	pose(Vector3(-10.,7.2,-6.4),23.,-.36)
	ride(1.,13.)
	await move(Vector3(-7.8,6.8,-5.5),31.,-.66,100)
	await dissolve(1.,10)
	until(9)
	scene("W","day",true)
	main.dispatch("locate/F")
	mark("survey")
	await dissolve(0.,10)
	await frames(58)
	await issue_plan("survey/F",54)
	await frames(25)
	until(10)
	scene("F","day")
	pose(Vector3(-2.,1.85,9.),15.5,.39)
	mark("old river crossing")
	ride()
	await move(Vector3(-2.6,2.,4.8),25.2,.58,103)
	await dissolve(1.,10)

func midlands():
	await dissolve(1.,11)
	until(18)
	direct("return/A")
	scene("W","day",true)
	main.dispatch("brief/bridge-ac")
	mark("bridge decision")
	require(main.current_page=="brief","bridge notice")
	await dissolve(0.,12)
	await frames(104)
	await issue_plan("pontoon/ac",65)
	await frames(39)
	until(19)
	scene("W","day",true)
	main.dispatch("network")
	mark("dispatch")
	await frames(71)
	await dissolve(1.,11)
	until(27)
	scene("F","dawn")
	pose(Vector3(-4.6,1.8,6.83),18.8,.59)
	ride(2.,17.)
	mark("packet")
	await dissolve(0.,11)
	await move(Vector3(-1.,1.8,7.),15.,.22,99)
	until(28)
	direct("return/A")
	scene("F","day",true)
	main.dispatch("city/F")
	main.dispatch("cityset/F/kind/farm")
	main.dispatch("cityset/F/source/A")
	main.dispatch("cityset/F/n/200")
	main.dispatch("cityset/F/tier/0")
	mark("charter")
	await frames(77)
	await issue_plan("found/F/farm/200/A/0",65)
	await frames(33)
	until(29)
	scene("F","day")
	pose(Vector3(-1.6,2.,.9),29.,.17)
	ride()
	mark("building")
	await frames(53)
	await dissolve(1.,10)
	until(34)
	scene("F","day")
	pose(Vector3(-1.6,2.,.9),29.,.17)
	ride()
	mark("town")
	require(game.s.regions.F.city,"charter in force")
	await dissolve(0.,12)
	await move(Vector3(-1.2,2.,-2.4),24.,-.28,99)
	scene("G","dusk")
	mark("restored crossing")
	pose(Vector3(-1.,2.7,1.),21.8,-.34)
	ride(2.)
	await move(Vector3(1.,2.3,.8),16.,-.57,82)
	await dissolve(1.)

func last_winter():
	until(45)
	scene("D","night")
	pose(Vector3(3.7,7.9,-10.4),13.,-.24)
	ride()
	mark("mirror pass")
	await dissolve(0.)
	await move(Vector3(6.,7.5,-8.9),20.8,-.59,94)
	stop_clock()
	hud.visible=true
	main.dispatch("forecast")
	mark("forecast")
	require(game.forecast().size()==6,"six months")
	await frames(86)
	await dissolve(1.,12)
	until(55)
	scene("W","day",true)
	main.dispatch("home")
	main.dispatch("skin/cabin")
	main.dispatch("layer/lines")
	ride(2.,10.)
	mark("routes")
	await dissolve(0.,12)
	await frames(88)
	await cue("ledger",70)
	await dissolve(1.)
	until(61)
	mark("yearbook")
	require(game.s.winters==5 and main.current_page=="ending" and game.paused,"review")
	await dissolve(0.,16)
	await frames(98)
	main.dispatch("close")
	await dissolve(1.,11)
	until(62)
	scene("A","night",true)
	main.dispatch("skin/field")
	require(count==57 and game.places("city").size()==5 and game.places("owned").size()==12,"replay")
	mark("fifth anniversary")
	ride(1.,12.)
	await dissolve(0.,14)
	await frames(44)
	hud.visible=false
	await move(Vector3(-8.5,3.4,1.4),20.4,-.64,138)
