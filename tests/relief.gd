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
	empty_store()
	deficit()
	finish("RELIEF")

# Expansion without sufficient recurring income. All projects use the normal order API.
const OVERBUILD={
	1:["build/A/home","build/B/farm","build/C/mine","study/vent","move/G/science"],
	2:["survey/G"],
	3:["build/ca/pave","build/ba/pave","move/D/science"],
	5:["study/insulate","survey/D"],
	6:["move/J/science"],
	8:["survey/J"],
	9:["move/K/science"],
	10:["survey/K"],
	11:["move/M/science"],
	12:["survey/M"],
	13:["return/A"],
	14:["move/L/science"],
	16:["survey/L"],
	17:["move/F/science"],
	18:["build/ac/repair","survey/F"],
	19:["move/H/science"],
	20:["survey/H"],
	21:["move/I/science"],
	23:["survey/I"],
	24:["return/A"],
	42:["build/ab/repair"],
	65:["build/G/camp"],
	66:["build/K/camp"],
	67:["build/H/camp"],
	68:["build/I/camp"],
	69:["build/M/camp"],
	70:["build/L/camp"],
	71:["build/F/camp"],
	72:["build/J/camp"],
	73:["build/D/camp"],
	74:["build/G/bridge"],
	75:["build/F/ferry"],
	76:["build/H/ferry"],
	77:["build/M/station"],
	78:["build/L/station"],
	79:["build/I/station"],
	80:["build/K/mine"],
	81:["build/H/farm"],
	82:["build/F/farm"],
	83:["build/ag/pave"],
	84:["build/fb/pave"],
	85:["build/ck/pave"],
	86:["build/hf/pave"],
	87:["build/ih/pave"],
	88:["build/if/pave"],
	89:["build/gh/pave"],
	90:["build/gb/pave"],
	91:["build/gc/pave"],
	92:["build/dj/pave"],
	93:["build/jk/pave"],
	94:["build/bl/pave"],
	95:["build/lf/pave"],
	96:["build/am/pave"],
	97:["build/mc/pave"],
	98:["build/mk/pave"],
	99:["build/A/granary"],
	100:["build/B/granary"],
	101:["build/A/bunker"],
	102:["build/B/bunker"],
	103:["build/C/granary"],
	110:["govern/A/guide","focus/A/industry","govern/B/guide","focus/B/industry","study/gauge"]
}

func empty_store():
	var g=Game.new()
	month(g,["build/A/bunker","build/C/bunker","build/ba/pave"])
	month(g,["target/C/coal/16","budget/C/coal/64"])
	var dest=g.s.regions.A
	check(g.s.regions.C.reserve.coal>0 and not dest.reserve.coal,"origin full, destination empty")
	check(g.order("mothball","C","coal")!="","no sequestration of goods")
	command(g,"transfer/C/coal/1/A/reserve")
	check(g.order("mothball","A","coal")!="","keep receiving warehouse")
	command(g,"revoke/C/coal")
	command(g,"target/A/coal/12")
	var base=g.preview()
	var q=g.trial("mothball/A/coal")
	check(not q.quote.error and q.after.maint==base.maint-1,"preview saves a pound")
	command(g,"mothball/A/coal")
	check(g.preview()==q.after and not g.preview().regions.A.goods.coal.bought,"do not fill inactive store")
	check(g.order("transfer","C","coal",{"n":1,"to":"A","relief":false})!="","deny incoming")
	check(g.order("target","A","coal",{"n":8})!="","cannot edit idle warehouse")
	check(not g.quote("transfer","C","coal",{"n":1,"to":"A","relief":true}).error,"relief still available")
	command(g,"mothball/A/coal")
	check(g.preview()==base and dest.policy.coal.target==12,"resume all policies")
	var fee=g.preview().maint
	command(g,"halt/ba")
	check(g.preview().net.ba.foot and not g.preview().net.ba.cap and g.preview().maint==fee-1,"road not freight")
	command(g,"halt/ba")
	check(g.preview().maint==fee,"restart road")
	step(g)

func deficit():
	var g=Game.new(41)
	for i in range(1,111):month(g,OVERBUILD.get(i,[]))
	check(g.s.treasury<0 and g.preview().lab.hold and g.issue("funds"),"maintenance trap")
	var baseline=g.s.treasury
	var savings=[]
	for j in 24:
		var r=g.preview()
		var target=r.base+r.maint+7
		if r.tax>=target:break
		var chosen=""
		for code in Advice.options(g,g.issue("funds")):
			if not code.begins_with("mothball/") and not code.begins_with("halt/"):continue
			var trial=g.trial(code)
			if trial.quote.error:continue
			var b=trial.after
			if b.tax>=r.tax and b.missing==r.missing and b.stopped==r.stopped and b.maint<r.maint:
				chosen=code
				break
		if not chosen:break
		savings.append(chosen)
		command(g,chosen)
	print("MAINTENANCE before=",baseline," costs=",g.preview().base+g.preview().maint," tax=",g.preview().tax," cuts=",savings)
	check(g.preview().tax>g.preview().base+g.preview().maint,"viable monthly income")
	step(g,20)
	print("MAINTENANCE after=",g.s.treasury," tech=",g.s.learned)
	check(not g.s.result and g.s.treasury>0 and g.s.learned.has("gauge"),"return to balanced accounts and finish studies")
