extends SceneTree
## Capture an edited playthrough and camera checks using the real 3D world.
## Advancing to a new month always goes through the game's settlement.
## All decisions follow T3. This is excluded from the release pack.
const FPS=30
var main
var reel=0
var checks=0
var faults=0
var black
var emblem
var game

func _initialize():call_deferred("run")
func frames(n):
	for j in n:
		reel+=1
		await process_frame
func mark(label):
	print("REEL ",snappedf(reel/float(FPS),.01)," ",label," month ",game.s.month," scene ",main.view)
func check(condition,label):
	checks+=1
	if not condition:
		printerr("FILM ",label)
		faults+=1
func cut(finish,n):
	var old=black.modulate.a
	for i in n:
		black.modulate.a=lerpf(old,finish,smoothstep(0.,1.,float(i+1)/n))
		await frames(1)
func shot(a,z,rot,b,zoom,angle,n):
	for i in n:
		var d=float(i)/(n-1)
		var t=lerpf(d,smoothstep(0.,1.,d),.68)
		main.pivot=a.lerp(b,t)
		main.angle=lerpf(rot,angle,t)
		main.span=lerpf(z,zoom,t)
		main.update_camera()
		await frames(1)
func scene(id,light):
	game.paused=true
	main.hud.visible=false
	main.hud.toast_time=0.
	main.target=""
	main.selection=""
	main.light_mode=light
	main.switch_scene(id,false)
	main.reset_camera()
	main.air(0.,true)
func skip(ids):
	for k in ids:
		if k==".":
			game.skip_month()
		else:
			var reason=game.command(k,game.c.sites.get(k,""))
			check(not reason,k+" "+reason)
	main.hud.show_page("")
	main.hud.toast_time=0.
func ride(seconds,speed):
	game.speed=speed
	game.paused=false
	game.advance(seconds/speed)
	main.air(0.,true)
func cover():
	black=ColorRect.new()
	black.color=Color("0b161d")
	root.add_child(black)
	black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	emblem=TextureRect.new()
	black.add_child(emblem)
	emblem.texture=preload("res://art/splash.png")
	emblem.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	emblem.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	emblem.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	emblem.anchor_left=.16
	emblem.anchor_right=.84
	emblem.anchor_top=.12
	emblem.anchor_bottom=.88
	black.mouse_filter=Control.MOUSE_FILTER_IGNORE
	emblem.mouse_filter=Control.MOUSE_FILTER_IGNORE
func run():
	if DisplayServer.get_name()=="headless":quit(2);return
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	game=main.game
	if not main.qa_mode or game.s.seed!=41:quit(2);return
	cover()
	mark("title")
	await frames(35)
	await cut(0.,19)
	emblem.visible=false
	mark("harbour")
	await frames(68)
	main.dispatch("skin/cabin")
	await frames(63)
	main.dispatch("open_mail")
	mark("telegram")
	await frames(79)
	main.dispatch("locate/D")
	await frames(58)
	main.dispatch("order/survey")
	await frames(48)
	main.dispatch("confirm/survey")
	check(main.hud.report.ac.cap==8,"corps")
	await frames(15)
	main.dispatch("close")
	main.dispatch("skin/field")
	await frames(32)
	main.dispatch("order/town")
	await frames(36)
	main.dispatch("confirm/town")
	main.dispatch("close")
	main.selection=""
	await frames(19)
	mark("reveal")
	main.dispatch("next")
	check(game.s.wire and not game.s.north and not game.s.exchanges,"contact only")
	await frames(90)
	mark("negotiation")
	main.dispatch("trade")
	await frames(67)
	main.dispatch("contract/swap")
	await frames(73)
	main.dispatch("cmd/swap")
	check(game.s.contract=="swap" and game.s.exchanges==0,"contract is not a delivery")
	await frames(46)
	main.dispatch("close")
	await frames(28)
	scene("D","dawn")
	mark("broken viaduct")
	await shot(Vector3(-8.6,2.4,3.),23.,.54,Vector3(-7.,2.,2.),18.,.37,84)
	await cut(1.,11)
	skip(["ad",".",".","de",".",".","plate"])
	check(game.s.north and game.s.finished.has("town") and not game.s.exchanges,"northern line")
	main.air(.01,true)
	mark("restored viaduct")
	await cut(0.,12)
	ride(10.,1.)
	await shot(Vector3(-7.,2.,2.),18.,.37,Vector3(-6.,2.1,1.8),21.,.18,74)
	scene("W","day")
	main.hud.visible=true
	ride(8.5,1.)
	mark("dispatch")
	await frames(12)
	await frames(61)
	main.hud.visible=false
	var north
	for service in main.district.traffic.services:
		if service.key=="out":north=service
	check(north and north.root.visible,"outward train")
	mark("mountain")
	var start=north.cars[0].position
	game.speed=1.5
	for j in 142:
		var t=float(j)/141.
		var front:Vector3=north.cars[0].position
		var rear:Vector3=north.cars[3].position
		main.angle=lerpf(-.73,-.39,t)
		main.span=lerpf(25.,18.,smoothstep(0.,1.,t))
		main.pivot=front.lerp(rear,.37)
		main.update_camera()
		await frames(1)
	check(start.distance_to(north.cars[0].position)>4.,"freight in motion")
	scene("E","dusk")
	mark("northern port")
	game.speed=1.
	game.paused=false
	await shot(Vector3(-3.8,2.4,-2.),31.,.195,Vector3(0,2.1,-3.),43.,.37,117)
	skip(["."])
	check(game.s.exchanges==1 and game.grade()==2,"first delivery and heavy veil")
	scene("C","day")
	ride(10.,2.)
	mark("colliery")
	await shot(Vector3(3.1,4.6,-3.4),44.,-.42,Vector3(1.55,5.2,-3.4),32.,-.23,109)
	scene("A","dusk")
	mark("observatory")
	await shot(Vector3(14.5,6.4,-15.),15.4,-1.,Vector3(14.6,6.9,-15.1),12.65,-.65,86)
	main.hud.visible=true
	main.dispatch("forecast")
	check(game.s.forecast==1 and main.current_page=="forecast","observatory record recovered")
	await frames(91)
	main.dispatch("close")
	main.hud.visible=false
	skip([".","home",".",".",".","hub",".","rat",".",".",".","free",".",".","."])
	scene("B","dawn")
	mark("water mill")
	await shot(Vector3(-9.1,1.,-2.),15.,-.64,Vector3(-6.5,2.3,-2.5),23.,-.38,91)
	check(game.s.month==18,"calendar")
	scene("A","night")
	ride(6.2,3.)
	mark("platform")
	await shot(Vector3(5.55,1.4,3.65),14.,.54,Vector3(-6.,1.2,3.5),18.,.22,151)
	check(main.district.train.visible and main.district.train.position.x<0.,"night approach")
	await shot(Vector3(-13.3,3.7,-.4),16.,-.5,Vector3(-7.55,3.2,-.55),31.,-.36,88)
	game.paused=true
	main.reset_camera()
	main.hud.visible=true
	main.dispatch("next")
	check(game.s.result=="reconnected" and game.s.exchanges==6 and game.s.grain_a==1,"ending")
	mark("two clocks")
	await frames(144)
	main.dispatch("close")
	main.hud.visible=false
	await shot(Vector3(2.65,2.6,-5.5),42.,-.38,Vector3(1.,2.7,-4.),48.,-.13,131)
	emblem.modulate.a=0.
	emblem.visible=true
	for k in 64:
		black.modulate.a=smoothstep(0.,.85,k/63.)
		emblem.modulate.a=smoothstep(.5,1.,k/63.)
		await frames(1)
	await frames(49)
	main.sound.stop_all()
	await frames(9)
	print("FILM frames=",reel," checks=",checks," errors=",faults)
	quit(1 if faults else 0)
