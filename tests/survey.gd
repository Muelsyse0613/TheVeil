extends "res://tests/drive.gd"
## Full input path, real 3D picks. No scripted lot id reaches an order.
var s
var g

func tap(id):
	# Regime and focus live on the town shelf behind the regime tag.
	if id.get_slice("/",0) in ["govern","focus"] and not s.shelf:await tap("schedule")
	for item in s.hits:
		if item.id==id:
			await press(item.rect.get_center())
			return
	expect("missing control "+id,true,false)

func screen(id:String)->Vector2:
	return main.camera.unproject_position(main.district.plot_point(id))

func button(at,down,code:=MOUSE_BUTTON_LEFT,shift:=false):
	var event=InputEventMouseButton.new()
	event.position=at
	event.global_position=at
	event.button_index=code
	event.pressed=down
	event.shift_pressed=shift
	root.push_input(event,true)
	inputs+=1

func draw_to(a,z,buttons:=MOUSE_BUTTON_MASK_LEFT):
	var e=InputEventMouseMotion.new()
	e.global_position=z
	e.position=z
	e.relative=z-a
	e.button_mask=buttons
	root.push_input(e,true)
	inputs+=1

func undo():
	var e=InputEventKey.new()
	e.pressed=true
	e.keycode=KEY_Z
	e.meta_pressed=true
	root.push_input(e,true)
	e.pressed=false
	root.push_input(e,true)
	inputs+=1
	await frames(2)

func drag(points):
	var start=points[0]
	button(start,true)
	for p in points.slice(1):
		draw_to(start,p)
		start=p
	button(start,false)
	await frames(3)

func _run():
	await boot()
	s=main.survey
	g=main.game
	label="营建"
	var old=g.s.duplicate(true)
	var origin=main.archive.folder
	await key(KEY_ESCAPE)
	await b("restart/elm",true)
	await b("exercise/elm",true)
	await frames(9)
	expect("enter",true,s.active and main.view=="F" and not main.hud.visible)
	if not s.active:
		done("SURVEY")
		return
	expect("real campaign",9,g.s.month)
	expect("isolated saves",false,origin==main.archive.folder)
	expect("paused",true,g.paused)
	expect("authority","guide",s.r.civic.mode)
	expect("first site",true,"W01" in main.district.plots)
	var before=g.s.duplicate(true)
	var decisions=g.decisions.duplicate(true)
	var x=screen("W01")
	var y=screen("W02")
	var z=screen("W03")
	await shot("guide")
	await key(KEY_F2)
	await shot("nature")
	await key(KEY_F2)
	# The W02 sightline crosses the old towpath and the actual river.
	for i in 4:await press(y,1)
	var bank=screen("W02")
	var road=main.camera.unproject_position(Vector3(-24.3,1.18,-2.77))
	var river=main.camera.unproject_position(Vector3(-24.3,-.76,3.5))
	expect("road in view",true,Rect2(Vector2.ZERO,s.size).has_point(road) and not s.control_at(road))
	expect("water in view",true,Rect2(Vector2.ZERO,s.size).has_point(river) and not s.control_at(river))
	expect("no road parcels","",main.district.parcel_at(road,main.camera,false))
	expect("no water parcels","",main.district.parcel_at(river,main.camera,false))
	draw_to(bank,road,0)
	expect("deck above grass","road",s.ground)
	expect("road guidance",true,"道路" in s.restriction())
	draw_to(road,river,0)
	expect("submerged gravel","water",s.ground)
	expect("river guidance",true,"河面" in s.restriction())
	await frames(2)
	await shot("water")
	draw_to(river,bank,0)
	expect("selectable again","",s.ground)
	await drag([bank,road,river,road,bank])
	expect("returning over river",["W02"],s.plan)
	await key(KEY_ESCAPE)
	expect("cancelled river crossing",before,g.s)
	expect("no payment, seed or orders",decisions,g.decisions)
	await tap("ward/west")
	x=screen("W01")
	y=screen("W02")
	z=screen("W03")
	await drag([x,y,z,y,x])
	expect("each tile once",["W01","W02","W03"],s.plan)
	expect("road saving",20,s.bid.get("cost",-1))
	await drag([y,z,y])
	expect("eraser",["W01"],s.plan)
	await undo()
	expect("undo swipe",3,s.plan.size())
	await key(KEY_4)
	expect("fourth","workshop",s.pen)
	expect("preserve",3,s.plan.size())
	await key(KEY_2)
	await key(KEY_3)
	await key(KEY_1)
	expect("home","house",s.pen)
	await press(z)
	expect("toggle",["W01","W02"],s.plan)
	expect("priced",14,s.bid.get("cost",-1))
	expect("no side effects",before,g.s)
	expect("model trial",2,main.district.preview.size())
	await shot("trial")
	await key(KEY_F1)
	expect("retained folio",true,s.active and s.guide and g.paused)
	var held=s.plan.duplicate()
	await key(KEY_N)
	await press(screen("W03"))
	await shot("manual")
	expect("folio catches input",held,s.plan)
	expect("time frozen",9,g.s.month)
	await key(KEY_ESCAPE)
	expect("dismiss folio",true,s.active and not s.guide and g.paused)
	expect("price preserved",14,s.bid.get("cost",-1))
	var lens_pos=main.pivot
	await key(KEY_F5)
	expect("save during draft","save",main.current_page)
	await b("store",true)
	expect("stored once","",main.entries.manual.error)
	expect("no draft in manual",{},main.archive.open_slot("manual").data.state.regions.F.plan)
	await key(KEY_ESCAPE)
	expect("continue draft",true,s.active and s.plan==held and g.paused)
	expect("same lens",lens_pos,main.pivot)
	expect("tender rechecked",14,s.bid.get("cost",-1))
	await tap("details")
	expect("detail",true,s.detail)
	await shot("statement")
	await tap("details")
	await key(KEY_G)
	expect("hide",0,main.district.preview.size())
	await key(KEY_G)
	expect("restore",2,main.district.preview.size())
	button(x,true,MOUSE_BUTTON_RIGHT)
	button(x,false,MOUSE_BUTTON_RIGHT)
	await frames()
	expect("cancel",[],s.plan)
	expect("no charge",before,g.s)
	expect("no order",decisions,g.decisions)
	var at=main.pivot
	button(x,true,MOUSE_BUTTON_LEFT,true)
	draw_to(x,x+Vector2(50,21))
	button(x+Vector2(50,21),false)
	expect("shift drag",true,main.pivot.distance_to(at)>.001)
	expect("clean after pan",[],s.plan)
	x=screen("W01")
	var previous=main.span
	var lens=InputEventMagnifyGesture.new()
	lens.factor=1.2
	lens.position=x
	root.push_input(lens,true)
	inputs+=1
	expect("pinch",true,main.span<previous)
	expect("pinch anchor",true,x.distance_to(screen("W01"))<1.2)
	var roll=InputEventPanGesture.new()
	roll.delta=Vector2(0,1)
	roll.position=x
	root.push_input(roll,true)
	inputs+=1
	expect("trackpad",true,main.span>previous/1.2)
	await press(x,1.)
	expect("scroll",true,main.span>previous/1.18)
	lens.factor=10.
	root.push_input(lens,true)
	inputs+=1
	expect("close range",6.,main.span)
	expect("close enough to inspect",true,x.distance_to(screen("W01"))<1.2)
	expect("ground pick at minimum zoom","W01",main.district.parcel_at(x,main.camera,false))
	await tap("ward/west")
	x=screen("W01")
	y=screen("W02")
	await tap("govern/auto")
	expect("free council","auto",s.r.civic.mode)
	await drag([x,y])
	await tap("street")
	expect("no violation",0,s.r.job.size())
	expect("draft kept",2,s.plan.size())
	await tap("govern/guide")
	await tap("zone")
	expect("real zoning",["W01","W02"],s.r.sequence)
	expect("no money",0,g.s.spent)
	await undo()
	expect("no rewind",["W01","W02"],s.r.sequence)
	await drag([x,y])
	await key(KEY_2)
	await tap("zone")
	expect("rezone","market",s.r.plan.get("W02"))
	await drag([x,y])
	await tap("withdraw")
	expect("withdraw",0,s.r.plan.size())
	await tap("ward/river")
	await press(screen("R01"))
	await tap("hold")
	expect("reserved",["R01"],s.r.held)
	await press(screen("R01"))
	await tap("unhold")
	expect("released",[],s.r.held)
	await tap("ward/west")
	await key(KEY_1)
	await drag([screen("W01"),screen("W02")])
	var gold=g.s.treasury
	await tap("street")
	expect("once",gold-14,g.s.treasury)
	expect("one lot order",["W01","W02"],s.r.job.get("extra",{}).get("lots",[]))
	expect("payer",false,s.r.job.get("private",true))
	await shot("construction")
	var district=main.district
	expect("trench at signature","qm_site_0b",district.quarters._physical.W01[0])
	for i in 18:g.advance_day()
	expect("start masonry on site","qm_site_1b",district.quarters._physical.W01[0])
	expect("no progress in other months",2,s.r.job.left)
	expect("no early payment",gold-14,g.s.treasury)
	await key(KEY_N)
	expect("month",1,s.r.job.get("left",0))
	await shot("building")
	var paid=g.s.treasury
	var reports=g.reports.size()
	for i in 12:g.advance_day()
	expect("joiners arrive","qm_site_2b",district.quarters._physical.W01[0])
	expect("no advance rent",paid,g.s.treasury)
	expect("no phantom report",reports,g.reports.size())
	expect("no early arrival",300,s.r.pop)
	await shot("trusses")
	await tap("next")
	expect("complete","house",s.r.lots.get("W01"))
	expect("inhabited",400,s.r.pop)
	expect("treasury charge",14,s.r.deeds.get("W01",{}).get("cost",-1))
	await shot("delivery")
	await key(KEY_F2)
	await shot("finished")
	await key(KEY_F2)
	await tap("cancel")
	await press(screen("W01"))
	expect("inspect","W01",s.check_id)
	await key(KEY_ESCAPE)
	await drag([screen("W03"),screen("W01"),screen("W03")])
	expect("passes completed",["W03"],s.plan)
	expect("skip reason",true,s.message.contains("略过") and s.message.contains("西台"))
	await key(KEY_ESCAPE)
	await key(KEY_ESCAPE)
	expect("exit",false,s.active)
	expect("game visible",true,main.hud.visible)
	await press(screen("W01"))
	expect("pick roof in city",true,s.active and s.check_id=="W01")
	await tap("close")
	expect("layers restored","lands",main.atlas.layer)
	await b("survey/F")
	expect("footer",true,s.active)
	await key(KEY_TAB)
	expect("tab","W",main.view)
	await key(KEY_ESCAPE)
	await b("restart/return",true)
	await b("exercise/return",true)
	expect("return",old,g.s)
	expect("original slots",origin,main.archive.folder)
	expect("unmodified campaign",0,g.decisions.size())
	main.switch_scene("A",false)
	await frames(5)
	g.paused=false
	await key(KEY_B)
	expect("auto pause",true,s.active and g.paused)
	await key(KEY_ESCAPE)
	expect("auto resume",false,g.paused)
	await key(KEY_B)
	await key(KEY_SPACE)
	await key(KEY_SPACE)
	await key(KEY_ESCAPE)
	expect("explicit pause",true,g.paused)
	done("SURVEY")
