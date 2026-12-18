extends "res://tests/audit.gd"
const Towns=preload("res://sim/towns.gd")
const Dispatch=preload("res://sim/dispatch.gd")

func depart(g,k):
	var n=g.quote("move",k,"science").months
	issue(g,"move",k,"science")
	step(g,n)
	issue(g,"survey",k)
	step(g)
	issue(g,"build",k,"camp")
	step(g)

func founding(g,k,src,n=300,tier=0,kind="farm"):
	var terms={"source":src,"n":n,"tier":tier}
	var q=g.quote("found",k,kind,terms)
	var pop=g.s.regions[src].pop
	check(not q.error and q.path[0]=="A" and q.journey[0]==src and q.journey[-1]==k,"supply & residents")
	issue(g,"found",k,kind,terms)
	check(g.s.regions[src].pop==pop and g.s.regions[src].reserved==n,"residents not yet moved")
	check(g.order("found",k,kind,terms)!="","no duplicates")

func record(g,n=1):
	for i in n:
		var old=g.s.regions.duplicate(true)
		step(g)
		var outcome=g.reports[-1]
		for row in outcome.migration:
			old[row.from].pop-=row.amount
			old[row.to].pop+=row.amount
			check(old[row.from].pop>=0 and row.amount>0,"real migration")
		for k in g.s.regions:
			var a=g.s.regions[k]
			check(old[k].pop==a.pop and a.pop>=a.reserved,"register "+k)
			if k in outcome.enterprises:
				var bank=outcome.enterprises[k]
				check(bank.closing==bank.opening+bank.income-bank.paid and bank.closing>=0 and a.civic.purse==bank.closing,"local financing")
			check(a.lots.size()+a.held.size()+a.plan.size()<=g.c.parcels.get(k,{}).size(),"every parcel has one status")
		check(Towns.count(g.s)==34000,"no creation")
		if "trace" in OS.get_cmdline_user_args():
			var f=g.s.regions.F
			if outcome.month>5 and "F" in outcome.regions:
				print("DETAIL ",outcome.month," dust ",outcome.veil," held ", f.reserve.coal," output ",outcome.regions.C.goods.coal.spoiled," coal ", "A", outcome.regions.A.goods.coal.stock, " B",outcome.regions.B.goods.coal.stock, " C",outcome.regions.C.goods.coal.stock," F ",outcome.regions.F.goods.coal)
				if outcome.month in [7,8,9]:print("FLOW ",outcome.flows)
			print("m",outcome.month, " residents ",[g.s.regions.A.pop,g.s.regions.B.pop,g.s.regions.C.pop,f.pop]," F ",f.built.keys(),f.lots, " £",g.s.treasury, " short=",outcome.missing," morale=",g.s.morale)

func river(store,road=false):
	var g=Game.new()
	issue(g,"build","A","home")
	issue(g,"build","C","depot")
	depart(g,"F")
	issue(g,"build","F","ferry")
	record(g)
	if store:issue(g,"build",store,"bunker")
	record(g)
	if store:
		issue(g,"target",store,"coal",{"n":16})
		issue(g,"budget",store,"coal",{"n":64})
		issue(g,"release",store,"coal",{"n":2})
	if road:issue(g,"build","fb","pave")
	founding(g,"F","A")
	var export=g.s.regions.A.pop
	record(g,2)
	var f=g.s.regions.F
	check(f.pop==300 and f.city and g.s.regions.A.pop==export-300 and not g.s.regions.A.reserved,"delivered")
	check(not g.quote("found","F","farm",{}).error.is_empty(),"one town")
	var stock=g.s.regions[store].reserve.coal if store else 0
	var lost=0
	var stopped=0
	for i in 3:
		if road and g.preview().regions.F.stopped:issue(g,"hire","ba")
		record(g)
		var last=g.reports[-1]
		check(last.net.fbr.cap==0,"no river")
		lost+=last.regions.F.goods.coal.missing
		stopped+=last.regions.F.stopped
	print("LIVE white elm bank=",store," road=",road," before=",stock," missing=",lost," factory=",stopped)
	return [lost,stopped]

func policies():
	var g=Game.new()
	issue(g,"build","A","home")
	issue(g,"build","C","depot")
	depart(g,"F")
	issue(g,"build","F","ferry")
	var c=g.s.regions.C
	var f=g.s.regions.F
	check(Towns.pending(g.s,"C") and not c.city,"petition")
	issue(g,"defer","C")
	check(not Towns.pending(g.s,"C"),"deferred")
	record(g)
	check(g.reports[-1].regions.C.goods.coal.produced>=20 and not c.city,"delayed mine")
	issue(g,"build","fb","pave")
	issue(g,"recognize","C")
	founding(g,"F","A",300,1)
	check(c.job and f.job and g.s.regions.B.job,"independent")
	record(g,3)
	check(f.city and c.city and f.pop==300 and c.pop>=4000,"both")
	check(f.civic.mode=="guide","charter gives guidance")
	issue(g,"focus","F","transfer")
	issue(g,"quay","F")
	issue(g,"build","F","granary")
	record(g,5)
	var treasury=g.s.treasury
	check(f.private_job or f.civic.spent>0,"started privately")
	var prev=f.civic.spent
	issue(g,"govern","F","take")
	check(g.s.treasury==treasury and f.civic.spent==prev,"private paid once")
	if f.private_job:record(g,f.private_job.left)
	var lot="W03" if "W03" not in f.lots else "W02"
	issue(g,"street","F","house",{"lots":[lot]})
	var charge=g.s.treasury
	check(f.job.extra.lots==[lot] and lot!="R01","quay held")
	issue(g,"govern","F","auto")
	check(f.job and charge==g.s.treasury and f.civic.spent==prev,"public retained")
	record(g)
	check(g.reports[-1].cost==g.c.works.house.cost and not f.lots.has(lot),"public charged at start")
	record(g)
	check(f.lots[lot]=="house" and g.reports[-1].cost==0,"public charged once")
	issue(g,"govern","F","guide")
	issue(g,"wing","F")
	record(g)
	check(Dispatch.capacity(g.s,g.c,"F","food")==24 and f.lots.R01=="wing","river wing")
	check(not c.lots.is_empty() and f.lots.size()>1,"new streets")
	check(g.s.regions.A.civic.spent>0 and g.s.regions.B.civic.spent>0,"original cities grow")

func eastern():
	var g=Game.new()
	depart(g,"K")
	var old=g.s.duplicate(true)
	for opts in [{"source":"A","tier":-1,"n":3},{"source":"C","n":200,"tier":0},{"source":[],"n":300,"tier":1},{"source":"A","n":[],"tier":0}]:
		check(g.order("found","K","industry",opts)!="","bad terms")
	check(g.s==old,"bad actions atomic")
	issue(g,"build","K","mine")
	record(g,2)
	check(g.preview().regions.K.goods.coal.produced>0 and not g.s.regions.K.city,"industry before city")
	founding(g,"K","B",200,2,"industry")
	record(g,4)
	check(g.s.regions.K.city and Towns.room(g.c,g.s.regions.K)==500,"industrial town")
	check(g.preview().regions.K.goods.coal.factory==3,"specialized manufacturing")

func _initialize():
	var local=river("F")
	var remote=river("C")
	var none=river("")
	var road=river("",true)
	check(local==[0,0] and road==[0,0],"viable protections")
	check(remote[0]>0 and none[0]>0 and remote[1]>0 and none[1]>0,"remote storage cannot cross")
	policies()
	eastern()
	finish("CITIES")
