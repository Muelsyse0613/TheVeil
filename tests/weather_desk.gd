extends "res://tests/survey.gd"
## The laboratory is only reachable from the sealed practice menu. Exercise
## both public seeds, sign a heating tender, go home and check real poses.
func _run():
	await boot()
	s=main.survey
	g=main.game
	var old=g.s.duplicate(true)
	var start=main.archive.folder
	var folders=[start]
	for seed in [48,44]:
		label="河务局 "+str(seed)
		await key(KEY_ESCAPE)
		await b("restart/elm",true)
		await shot("practice")
		await b("exercise/"+str(seed),true)
		await frames(7)
		expect("isolated experiment",true,s.weather and s.active and g.s.has("elm"))
		if errors:break
		expect("new folder",false,main.archive.folder in folders)
		folders.append(main.archive.folder)
		expect("weather",seed,g.s.seed)
		expect("primer",9,g.s.month)
		expect("reservoir",16,s.r.reserve.coal)
		expect("one hired cart",true,"fb" in g.s.hires)
		expect("no event",true,g.s.elm.ice and main.district.ferry.frozen)
		await shot("instrument-"+str(seed))
		if seed==48:
			await tap("pipes/far")
			expect("back in game",false,s.weather)
			await drag([screen("W01"),screen("W02")])
			expect("priced",14,s.bid.get("cost",-1))
			await shot("far")
			await tap("street")
			for i in 2:await key(KEY_N)
			expect("inhabited",400,s.r.pop)
			expect("steaming",true,g.preview().regions.F.heating.curtail)
			await key(KEY_H)
			expect("reopened",true,s.weather)
			await shot("shortage")
			await key(KEY_N)
			expect("stepped",12,g.s.month)
			expect("ice remains",true,g.date().ice and not g.preview().net.fbr.cap)
			expect("unheated",true,g.s.elm.total.missing>0)
			await key(KEY_ESCAPE)
			expect("table only",true,s.active and not s.weather)
			await key(KEY_H)
			for i in 3:await key(KEY_N)
			expect("thaw",false,main.district.ferry.frozen)
			expect("barge",true,g.preview().net.fbr.cap>0)
			expect("lost harvest","lost",g.s.elm.crop)
			await shot("late-thaw")
			await key(KEY_H)
			await key(KEY_TAB)
		else:
			var cash=g.s.treasury
			await tap("heating")
			expect("read estimate","confirm",main.current_page)
			expect("no charge yet",cash,g.s.treasury)
			await b("send",true)
			expect("single debit",cash-24,g.s.treasury)
			expect("record",24,g.s.elm.total.spent)
			for i in 3:await key(KEY_N)
			expect("pump",true,"heating" in s.r.built)
			expect("clear river",true,not g.date().ice and not main.district.ferry.frozen)
			await key(KEY_TAB)
		if errors:break
		await key(KEY_ESCAPE)
		await b("restart/return",true)
		await b("exercise/return",true)
		expect("restore",old,g.s)
		expect("normal folder",start,main.archive.folder)
		expect("sealed",true,g.decisions.is_empty() and g.quote("build","F","heating").error!="")
	done("WEATHER_DESK")
