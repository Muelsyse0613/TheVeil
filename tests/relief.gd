extends "res://tests/audit.gd"
## Months and orders are public controls. All changes are issued before
## settlement, including the dangerous cases in which a rescue is delayed.
const Advice=preload("res://sim/counsel.gd")

func command(g,line):
	var cmd=g.read_code(line)
	issue(g,cmd.op,cmd.id,cmd.arg,cmd.opts)

func month(g,commands):
	for line in commands:command(g,line)
	step(g)

func check_pause():
	var g=Game.new(41)
	var pauses=[]
	while not g.s.result:
		g.paused=false
		g.advance(g.c.calendar.seconds*30)
		if g.paused:pauses.append(g.s.month)
		if g.s.month==16:
			check("build/ca/pave" in Advice.options(g,g.issue("bridge-ac")),"advance notice")
			check("commodity/coal" in Advice.options(g,g.issue("bridge-ac")),"prioritize before closure")
		if g.s.month==21 and not g.s.result:check(g.preview().streak==3,"real last chance")
		if g.s.month>25:break
	print("Auto-pause ",pauses)
	check(16 in pauses and 18 in pauses and 21 in pauses,"separate notice, escalation and imminent collapse")
	check(g.s.result=="collapse" and g.s.month==21,"collapse without help")
	g=Game.new()
	g.auto_pause=false
	g.paused=false
	g.advance(g.c.calendar.seconds*30*18)
	check(not g.paused and g.s.month==19,"auto pause optional")

func detour():
	var g=Game.new()
	command(g,"move/K/army")
	step(g,16)
	month(g,["move/A/army"])
	var p=g.preview()
	check(p.net.ac.cap==0 and p.net.ac.army==0 and p.net.ca.army==g.c.field.load,"only the crossing used")
	month(g,["build/ac/repair"])
	check(g.quote("pontoon","ac").error!="","do not finish two bridges")
	step(g)
	check(not g.preview().net.ac.temporary and g.preview().net.ac.mode=="rail","rail restored")
	g=Game.new()
	step(g,15)
	month(g,["build/A/bunker"])
	check("target/A/coal/12" in Advice.options(g,g.issue("bridge-ac")),"new bunker has stock option")

func weather(seed_num,action):
	var g=Game.new(seed_num)
	var cuts=0
	var helped=0
	while not g.s.result and g.s.month<=60:
		var m=g.s.month
		if m==18:
			match action:
				"pontoon":command(g,"pontoon/ac")
				"both":
					command(g,"build/ac/repair")
					command(g,"pontoon/ac")
				"normal","second":command(g,"build/ac/repair")
		if m==16 and action=="road":command(g,"build/ca/pave")
		if m==18 and action=="road":command(g,"commodity/coal")
		if not helped and m<24 and g.preview().streak>=3 and action=="delayed":
			helped=m
			for code in ["hire/ca","ration","commodity/coal","build/ac/repair"]:command(g,code)
			check(g.preview().streak<3,"rescue before month closes")
		if helped and m==helped+2 and g.s.ration:command(g,"ration")
		if m==42 and action!="second":command(g,"build/ab/repair")
		step(g)
		cuts+=g.reports[-1].missing.coal
		if m==19 and action=="both":check(g.preview().net.ac.temporary==false,"no stale pontoon")
	if action=="delayed":check(helped in [20,21],"last chance triggered")
	if action=="second":check(g.s.result=="collapse" and g.s.month>=42,"second flood demands attention")
	else:check(g.s.month==61 and not g.s.result,"five winters "+action)
	return cuts

func post():
	var g=Game.new()
	var tasks={1:["move/F/science","study/vent","build/A/home","build/B/farm","build/C/mine"],
		3:["survey/F","build/ca/pave","build/ba/pave"],4:["move/H/science"],5:["study/insulate"],
		6:["survey/H"],7:["return/A"],12:["build/F/camp"],13:["build/H/camp"],
		18:["build/ac/repair","pontoon/ac"],42:["build/ab/repair","pontoon/ab"]}
	for m in range(1,121):
		if m==14:
			var d=g.issue("supply-H")
			check(d and d.good=="food","empty post pressure")
			if d:
				var menu=Advice.options(g,d)
				check("hire/fb" in menu and "build/fb/pave" in menu and "build/H/farm" in menu,"fix upstream or local")
				check(not g.trial("hire/fb").after.regions.H.shortage,"upstream solution sufficient")
		month(g,tasks.get(m,[]))
		if g.s.result:break
	check(g.s.month==121 and g.s.morale>50,"one empty camp may not doom the country")

func industry(hire=false):
	var g=Game.new()
	var tasks={1:["move/K/science"],3:["survey/K"],4:["build/K/camp","return/A"],5:["build/K/mine"],
		7:["found/K/industry/2/B/1"],18:["build/ac/repair"],42:["build/ab/repair"]}
	if hire:tasks[12]=["hire/ck"]
	var lost=0
	var hired=0
	for m in range(1,121):
		if m==13 and g.preview().regions.K.goods.food.missing and not g.preview().regions.K.goods.coal.missing:
			check(g.issue("supply-K").good=="food","message matches commodity")
		month(g,tasks.get(m,[]))
		if g.reports[-1].regions.get("K",{}).get("shortage",0):lost+=1
		for move in g.reports[-1].migration:
			if move.to=="K" and move.reason=="招工":hired+=1
		if hire and m==12:check(not hired,"one month of requisition cannot attract permanent residents")
		if g.s.result:break
	print("Red Rock food shortage months ",lost," returning hires ",hired)
	check(lost<=6 and hired<=2,"no alternating recruitment and starvation")
	var k=g.s.regions.K
	var base=g.Ledger.tax(g.s,g.c,"K",{"stopped":0,"shortage":0})
	var shops=g.Towns.shop_limit(g.c,k)
	k.blocks.fill("market")
	check(g.Ledger.tax(g.s,g.c,"K",{"stopped":0,"shortage":0})-base<=shops*g.c.markets.civic_tax,"shops tied to customers")

func branch():
	var g=Game.new()
	month(g,["move/K/science"])
	step(g)
	month(g,["survey/K"])
	month(g,["build/K/camp"])
	command(g,"build/ck/rail")
	step(g,4)
	var normal=g.preview().maint
	var relief=g.quote("halt","ckx").maint_delta
	check(relief==-g.c.works.rail.maint,"actual maintenance saving")
	command(g,"halt/ckx")
	check(g.preview().maint==normal+relief and g.preview().net.ck.cap>0 and g.preview().net.ckx.cap==0,"branch closed, road remains")
	step(g)
	command(g,"halt/ckx")
	check(g.preview().maint==normal,"resume maintenance")
	g.s.treasury=-20
	g._notify()
	check("halt/ckx" in Advice.options(g,g.issue("funds")),"available in deficit")
	command(g,"halt/ckx")

func _initialize():
	check_pause()
	detour()
	for seed_num in Game.new().c.seeds:
		var counts={}
		for action in ["pontoon","normal","delayed","road","both","second"]:counts[action]=weather(seed_num,action)
		print("Coal shortfalls ",seed_num," ",counts)
		check(counts.both<=counts.normal and counts.delayed>=counts.both,"crisis has real costs")
	post()
	industry()
	industry(true)
	branch()
	finish("RELIEF")
