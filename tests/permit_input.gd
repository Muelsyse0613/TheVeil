extends "res://tests/survey.gd"
## T02/T03/T07. All orders, calendar changes and survey actions are sent through
## the viewport. A mouse-down and its release can span a month or a new bid.

func action_point(id):
	for item in s.hits:
		if item.id==id:return item.rect.get_center()
	expect("survey control "+id,true,false)
	return Vector2.ZERO

func ready_site():
	await boot()
	s=main.survey
	g=main.game
	label="营建签发"
	await key(KEY_ESCAPE)
	await b("restart/elm",true)
	await b("exercise/elm",true)
	await frames(6)
	expect("regular practice",true,s.active and main.view=="F" and not g.s.get("elm",{}))
	await tap("atlas")
	expect("map","W",main.view)
	# Leave exactly £13, with no state injection and no local contract yet.
	for row in [["A","depot"],["B","granary"],["C","granary"]]:
		await b("build")
		await b("projects/"+row[0],true)
		await b("plan/build/"+row[0]+"/"+row[1],true)
		await b("send",true)
		await b("close",true)
		expect("public job "+row[0],row[1],g.s.regions[row[0]].job.get("id"))
		if errors:return
	await key(KEY_TAB)
	await key(KEY_B)
	await tap("ward/west")
	expect("return to F",true,s.active and main.view=="F")
	expect("opening cash",13,g.s.treasury)
	expect("public slot open",{},s.r.job)

func release_after(keycode):
	var pt=action_point("street")
	button(pt,true)
	await frames(2)
	await key(keycode)
	var gold=g.s.treasury
	var count=g.decisions.size()
	button(pt,false)
	await frames(2)
	expect("stale click keeps balance",gold,g.s.treasury)
	expect("no signature",count,g.decisions.size())
	expect("no public job",{},s.r.job)
	expect("retain draft",["W01","W02"],s.plan)

func consult_guide():
	var previous=g.s.duplicate(true)
	var quote=s.bid.duplicate(true)
	for dismiss in [KEY_ESCAPE,KEY_F1]:
		await key(KEY_F1)
		expect("help over active survey",true,s.active and s.get("guide")==true)
		if errors:return
		# The handbook shields both shortcuts and the selected land.
		await key(KEY_4)
		await key(KEY_N)
		await press(screen("W01"))
		if dismiss==KEY_ESCAPE:await shot("handbook")
		await key(dismiss)
		expect("dismiss in place",true,s.active and s.get("guide")==false)
		expect("unchanged bid",quote,s.bid)
		expect("unchanged plan",["W01","W02"],s.plan)
		expect("no order from handbook",true,g.s==previous)

func repeat_click(pt):
	# Godot flags only the second press of a double click. The district
	# redraw has already replaced the signed bid with the city hall button.
	for down in [true,false]:
		var event=InputEventMouseButton.new()
		event.button_index=MOUSE_BUTTON_LEFT
		event.position=pt
		event.global_position=pt
		event.pressed=down
		event.double_click=down
		root.push_input(event,true)
		inputs+=1
	await frames(2)

func stale_clicks():
	await drag([screen("W01"),screen("W02")])
	expect("two homes",14,s.bid.get("cost"))
	expect("short by one",true,s.bid.get("error","").contains("1 镑"))
	await shot("short_by_one")
	var before=g.s.duplicate(true)
	await tap("street")
	expect("no partial debit",true,g.s==before)
	expect("keep unaffordable draft",["W01","W02"],s.plan)
	await tap("zone")
	expect("can plan without funds",["W01","W02"],s.r.sequence)
	expect("planning is free",13,g.s.treasury)
	await drag([screen("W01"),screen("W02")])
	await tap("withdraw")
	expect("withdraw",{},s.r.plan)
	await drag([screen("W01"),screen("W02")])
	# The initially grey button becomes affordable while held. Its old
	# signature must not pay the bill, even though the price is unchanged.
	await release_after(KEY_N)
	if errors:return
	expect("new month",10,g.s.month)
	expect("now affordable","",s.bid.get("error"))
	expect("same price",14,s.bid.get("cost"))
	await consult_guide()
	if errors:return
	# Changing use between the press and release replaces the displayed bid.
	await release_after(KEY_4)
	expect("new use","workshop",s.pen)
	expect("replacement price",28,s.bid.get("cost"))
	await key(KEY_1)
	# The local contractor now takes W01 while the draft is still visible.
	await release_after(KEY_N)
	if errors:return
	expect("council contract",["W01"],s.r.private_job.get("extra",{}).get("lots"))
	expect("draft now invalid",true,not s.bid.get("error","").is_empty())
	await tap("street")
	expect("reject entire batch",{},s.r.job)
	expect("no lost selection",["W01","W02"],s.plan)
	await drag([screen("W02"),screen("W01"),screen("W02")])
	expect("erase invalid member mid-drag",[],s.plan)
	await undo()
	expect("undo only the eraser",["W01","W02"],s.plan)
	expect("town keeps the site",["W01"],s.r.private_job.get("extra",{}).get("lots"))
	await press(screen("W01"))
	expect("erase invalid member",["W02"],s.plan)
	expect("reprice remainder",8,s.bid.get("cost"))
	expect("can sign again","",s.bid.get("error"))

func save_both_jobs():
	var old=g.s.duplicate(true)
	var orders=g.decisions.duplicate(true)
	await key(KEY_F5)
	await b("store",true)
	if main.current_page=="overwrite":await b("overwrite_yes",true)
	expect("readable manual","",main.entries.manual.error)
	await b("close",true)
	await b("next")
	expect("month changed after save",old.month+1,g.s.month)
	await key(KEY_F5)
	await b("load/manual",true)
	await b("restore_yes/manual",true)
	expect("restore both contracts",true,g.s==old)
	expect("no second payment after restore",true,g.decisions==orders)
	expect("restore F","F",main.view)
	await key(KEY_B)
	expect("reopen planner",true,s.active and g.paused)

func parallel_work():
	var private_job=s.r.private_job.duplicate(true)
	var cash=g.s.treasury
	var local=s.r.civic.purse
	await press(screen("W03"))
	await tap("govern/take")
	await tap("zone")
	expect("ordered zoning",["W02","W03"],s.r.sequence)
	await drag([screen("W02"),screen("W03")])
	await key(KEY_2)
	await tap("govern/auto")
	await tap("zone")
	await tap("withdraw")
	await tap("street")
	expect("auto keeps zoning",{"W02":"house","W03":"house"},s.r.plan)
	expect("auto blocks investment",{},s.r.job)
	expect("auto keeps draft",["W02","W03"],s.plan)
	expect("no unauthorized debit",cash,g.s.treasury)
	await tap("govern/take")
	await key(KEY_1)
	await shot("concurrent_bid")
	expect("same local contract",private_job,s.r.private_job)
	expect("same local funds",local,s.r.civic.purse)
	expect("final bid",14,s.bid.get("cost"))
	var pt=action_point("street")
	var count=g.decisions.size()
	await press(pt)
	await repeat_click(pt)
	expect("second click cannot open town hall",true,s.active and main.current_page.is_empty())
	expect("one signature",count+1,g.decisions.size())
	expect("one debit",cash-14,g.s.treasury)
	expect("national batch",["W02","W03"],s.r.job.get("extra",{}).get("lots"))
	expect("plans consumed",[],s.r.sequence)
	expect("local contract intact",private_job,s.r.private_job)
	if errors:return
	var public_job=s.r.job.duplicate(true)
	await tap("govern/guide")
	await tap("govern/auto")
	await shot("concurrent_sites")
	expect("both jobs survive",true,s.r.private_job==private_job and s.r.job==public_job)
	expect("no extra municipal payment",local,s.r.civic.purse)
	expect("no extra treasury payment",cash-14,g.s.treasury)
	if errors:return
	await save_both_jobs()
	if errors:return
	await tap("next")
	expect("local progress",1,s.r.private_job.get("left"))
	expect("national progress",1,s.r.job.get("left"))
	await tap("next")
	expect("local delivery",true,s.r.deeds.get("W01",{}).get("private"))
	expect("local price",8,s.r.deeds.get("W01",{}).get("cost"))
	for id in ["W02","W03"]:
		expect("public deed "+id,{"cost":14,"month":12,"private":false,"count":2},s.r.deeds.get(id))
	expect("all three homes",{"W01":"house","W02":"house","W03":"house"},s.r.lots)
	expect("migration",400,s.r.pop)
	expect("national count",34000,g.Towns.count(g.s))

func _run():
	await ready_site()
	if not errors:await stale_clicks()
	if not errors:await parallel_work()
	done("PERMIT_INPUT")
