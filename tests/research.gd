extends "res://tests/audit.gd"
const Academy=preload("res://sim/academy.gd")
const Dispatch=preload("res://sim/dispatch.gd")
const Clock=preload("res://sim/calendar.gd")

func bounds(g):
	var s=g.s
	var copy=s.duplicate(true)
	var lines=g.forecast()
	var reach=g.c.veil.reach[s.forecast]
	var width=g.c.veil.width[s.forecast]
	check(reach==lines.size(),"outlook horizon")
	var sky=g.s.sky
	for j in lines.size():
		var item=lines[j]
		sky=Clock.next(sky,s.month+j+1,g.c)
		check(item.keys()==["month","low","high","z0","z1"],"no raw future")
		check(item.month==s.month+j+1 and item.high-item.low+1==width and item.low<item.high,"resolution")
		check(item.low<=sky.dust and sky.dust<=item.high,"bound covers truth")
	check(copy==g.s,"forecast does not consume weather")

func compare():
	var a=Game.new(48)
	var b=Game.new(48)
	check(a.order("study","joint")!="" and a.order("study","block")!="","cross-branch locks")
	check(a.quote("build","ac","signal").error and a.quote("build","A","mill").error,"technology gates")
	issue(a,"study","ephemeris")
	issue(b,"study","vent")
	for j in 16:
		if j==2:
			issue(a,"study","clock")
			check(a.s.academy.progress.ephemeris==4,"retained")
		if j==4:
			issue(b,"study","insulate")
			check(Dispatch.civil_capacity(b.s,b.c,"B","food")==36+b.People.staff(b.c,b.s.regions.B).stores,"vent capacity")
			check(Dispatch.civil_capacity(b.s,b.c,"B","food")-Dispatch.civil_capacity(b.s,b.c,"B","coal")==b.c.markets.vent,"grain only")
		if j==6:
			issue(a,"study","ephemeris")
			check(Academy.terms(a.s,a.c,"ephemeris").months==4,"remaining")
		if j==8:
			issue(b,"study","gauge")
		if j==10:
			check(a.forecast().size()==3 and b.forecast().size()==1,"repro without photos")
			issue(a,"study","block")
		if j==12:issue(b,"study","lathe")
		bounds(a)
		bounds(b)
		step(a)
		step(b)
		check(a.s.sky==b.s.sky and a.reports[-1].veil==b.reports[-1].veil,"same weather")
		check(a.s.academy.spent==(j+1)*5 and b.s.academy.spent==(j+1)*5,"one monthly grant")
	check(a.quote("build","ac","signal").error.is_empty(),"signal allowed")
	check(b.quote("build","A","mill").error and not b.s.learned.has("lathe"),"lathe incomplete")
	issue(a,"build","ac","signal")
	step(a,2)
	check(a.preview().net.ac.design==a.c.routes.ac.cap+a.c.transport.block_bonus,"closed block system")
	issue(b,"build","ca","pave")
	step(b,3)
	check(b.s.learned.has("lathe") and not b.quote("build","A","mill").error,"mill unlocked")
	check(b.preview().regions.C.maint==0,"gauges remove regional maintenance")

func northern():
	var g=Game.new()
	var s=g.s
	issue(g,"grant","","",{"n":2})
	issue(g,"study","clock")
	issue(g,"move","G","science")
	step(g)
	issue(g,"survey","G")
	step(g)
	issue(g,"build","G","camp")
	step(g)
	check(g.quote("move","D","science").months==1,"post shortens survey")
	issue(g,"build","G","bridge")
	issue(g,"move","D","science")
	step(g)
	issue(g,"survey","D")
	step(g)
	check(not s.plates and Academy.terms(s,g.c,"ephemeris").months==4,"photos not teleported")
	issue(g,"return")
	issue(g,"build","D","camp")
	step(g)
	issue(g,"build","D","observatory")
	step(g)
	check(s.plates and s.samples==6,"return")
	check(Academy.terms(s,g.c,"ephemeris").total==8 and Academy.terms(s,g.c,"ephemeris").months==2,"plate credit and samples")
	check(g.order("study","joint")!="","needs both")
	issue(g,"study","ephemeris")
	step(g,2)
	check(s.forecast==1 and s.academy.network==["D"],"one station pair without joint")
	issue(g,"study","joint")
	step(g,4)
	check(s.forecast==2 and s.samples==0,"full horizon")
	bounds(g)
	issue(g,"halt","gd")
	check(s.forecast==1 and not s.academy.network,"network physically broken")
	issue(g,"halt","gd")
	check(s.forecast==2,"linked again")
	check(g.order("study","joint")!="","no repeats")
	issue(g,"study","vent")
	issue(g,"shelve")
	step(g)
	check(g.reports[-1].research==0 and s.academy.progress.vent==0,"suspended")
	print("JOINT m",s.month," network=",s.academy.network," tech=",s.learned," samples used=",s.academy.used," £",s.academy.spent)

func dry():
	var g=Game.new()
	g.s.treasury=0
	issue(g,"study","clock")
	step(g)
	check(g.s.academy.progress.clock==0 and g.reports.back().lab.hold,"insufficient grant")
	var s=g.s
	s.regions.G.built.camp=1
	var normal=g.Ledger.rates(s,g.c,"G",1,{"winter":true})
	s.learned.insulate=1
	var improved=g.Ledger.rates(s,g.c,"G",1,{"winter":true})
	check(improved.coal==normal.coal-1,"winter insulation")
	var sky=s.sky
	var dust=[]
	for i in range(1,241):
		dust.append(sky.dust)
		sky=Clock.next(sky,i+1,g.c)
	check(dust.slice(0,18)!=dust.slice(18,36) and dust.slice(0,60)!=dust.slice(60,120),"no 18- or 60-month loop")

func path_plan():
	var g=Game.new()
	issue(g,"study","clock")
	step(g)
	var s=g.s
	var a=s.academy
	var original=s.duplicate(true)
	var program=Academy.program(s,g.c,"joint")
	check(program.path==["clock","ephemeris","joint"] and program.months==16 and program.cost==80,"current prerequisite first")
	check(original==s,"planning is free")
	check(g.order("program","clock")!="" and g.order("program","invalid")!="","reject bad paths")
	issue(g,"program","joint")
	check(a.queue==["ephemeris","joint"] and a.main=="clock","two waiting")
	issue(g,"grant","","",{"n":2})
	step(g,2)
	check(a.main=="ephemeris" and a.progress.ephemeris==0 and a.spent==23,"no double allocation")
	issue(g,"detach")
	check(not a.queue and a.main=="ephemeris","remove future only")
	issue(g,"program","joint")
	step(g,1)
	issue(g,"shelve")
	check(a.progress.ephemeris==3 and not a.main and not a.queue,"cancel keeps points")
	step(g,1)
	check(g.reports.back().research==0,"uncommitted progress incurs no fee")
	issue(g,"program","joint")
	var cost=a.spent
	var left=Academy.program(s,g.c,"joint")
	step(g,left.months)
	check(a.spent-cost==left.cost and not a.main and not a.queue,"finish path once")
	check(s.learned.has("joint") and s.forecast==1,"field station still required")
	g=Game.new()
	s=g.s
	s.samples=9
	var q=Academy.program(s,g.c,"joint")
	check(q.using==9 and q.months<17,"shared samples")
	s.treasury=0
	issue(g,"program","joint")
	step(g)
	check(g.reports.back().lab.hold and s.academy.queue.size()==2 and s.samples==9,"funds hold keeps route")
	s.treasury+=q.cost
	g._notify()
	step(g,q.months)
	check(g.s.learned.has("joint") and s.academy.spent==q.cost and s.academy.used==9,"one use per point")

func sequence():
	var g=Game.new()
	var s=g.s
	issue(g,"program","lathe")
	step(g,2)
	issue(g,"append","joint")
	issue(g,"append","block")
	issue(g,"append","insulate")
	check(Academy.pending(s)==["gauge","lathe","ephemeris","clock","joint","block","vent","insulate"],"unique prerequisites")
	var invalid=s.duplicate(true)
	for pair in [["append","clock"],["earlier","lathe"],["omit","clock"],["omit","gauge"],["later","insulate"]]:
		check(g.order(pair[0],pair[1])!="","reject breaking order")
	check(s==invalid,"failed edits retain route")
	issue(g,"earlier","ephemeris")
	issue(g,"later","gauge")
	check(s.academy.main=="ephemeris" and s.academy.progress.gauge==4,"change current retains points")
	issue(g,"omit","lathe")
	issue(g,"omit","gauge")
	check(s.academy.queue==["clock","joint","block","vent","insulate"],"surviving independent goals")
	issue(g,"detach")
	check(s.academy.main=="ephemeris" and not s.academy.queue,"detach future only")

func _initialize():
	sequence()
	path_plan()
	compare()
	northern()
	dry()
	finish("RESEARCH")
