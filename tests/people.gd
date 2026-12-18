extends "res://tests/audit.gd"
## T05 isolates the work, fuel and population constraints. All calendar
## transitions use the live projection and the shared cash and stock audit.
const People=preload("res://sim/people.gd")
const Primer=preload("res://sim/primer.gd")
const Ledger=preload("res://sim/ledger.gd")
const Dispatch=preload("res://sim/dispatch.gd")

func headcount(g)->int:
	var total=0
	for r in g.s.regions.values():total+=r.pop
	return total

func labour(g)->int:
	var count=0
	for r in g.s.regions.values():
		var a=People.staff(g.c,r)
		check(a.employed+a.jobless==a.workers and a.employed+a.shortage==a.jobs,"workforce "+r.id)
		count+=a.workers
	return count

func bay(pop=300):
	var g=Game.new(41)
	var r=g.s.regions.F
	for district in g.s.regions.values():district.civic.mode="take"
	r.owned=true
	r.known=true
	r.reached=true
	r.city=true
	r.built={"camp":1,"town":1}
	r.pop=pop
	g.s.regions.A.pop-=pop
	r.civic.kind="farm"
	r.civic.jobs=ceili(0.6*pop)+g.c.towns.founder_jobs
	r.civic.homes=pop
	r.stock={"food":4,"coal":24}
	g.clear_cache()
	return g

func census():
	var g=Game.new(41)
	check(headcount(g)==34000 and labour(g)==20400,"starting population")
	check(not g.s.regions.F.owned and not g.s.regions.K.known,"normal exploration gates")
	var food=0
	var heat=0
	for local in g.preview().regions.values():
		food+=local.goods.food.basic
		heat+=local.goods.coal.basic
	check(food==17 and heat==7,"April census and fuel")
	issue(g,"move","F","science")
	check(labour(g)==20400-g.c.people.deployed.science,"away from lamp harbour")
	step(g,2)
	issue(g,"return","A")
	step(g,2)
	check(labour(g)==20400,"team returned")
	var r=bay()
	var f=r.s.regions.F
	var count=0
	for i in 20:
		var current=r.s.duplicate(true)
		for j in 4:Ledger.rates(r.s,r.c,"F",0,r.date())
		check(current==r.s,"forecast leaves fractions intact")
		var a=Ledger.open_market(r.s,r.c,"F",0,r.date())
		count+=a.goods.food.basic
	check(count==3 and f.grain_remainder==0,"300 people consume three lots in 20 months")
	r.s.ration=true
	count=0
	for i in 20:
		var a=Ledger.open_market(r.s,r.c,"F",0,r.date())
		count+=a.goods.food.basic
	check(count==2 and f.grain_remainder==62000,"ration keeps the unused 0.31 batch")
	print("CENSUS residents=34000 workers=20400 April_food=",food," heat=",heat)

# The playable quick start uses eight months of ordinary commands, with no
# fixture writes. Keep its first residential contract in the same regression.
func charter_housing():
	var g=Game.new(41)
	check(Primer.exercise(g).is_empty(),"replay the first eight months")
	var a=g.s.regions.A
	var f=g.s.regions.F
	check(g.s.month==9 and a.pop==19700 and f.pop==300 and not a.reserved,"charter moved once")
	var opening=g.s.treasury
	var selection={"lots":["W01","W02"]}
	var q=g.quote("street","F","house",selection)
	check(not q.error and q.cost==14 and q.months==2 and q.total.homes==480,"actual western terrace")
	selection.stamp=q.stamp
	issue(g,"street","F","house",selection)
	check(g.s.treasury==opening-14,"contract charged at signature")
	step(g)
	check(f.pop==300 and People.room(g.c,f)==300,"no one in an unfinished house")
	step(g,2)
	check(f.pop==500 and a.pop==19500 and People.room(g.c,f)==780,"two months of migration")
	issue(g,"build","fb","pave")
	step(g)
	check(f.pop==600 and a.pop==19400 and People.room(g.c,f)-f.pop==180,"third group on the public route")
	step(g,3)
	check(f.pop==750 and a.pop==19250 and not People.demand(g.s,g.c,"F"),"jobs filled, last rooms remain free")
	print("T05 CHARTER opening=",opening," contract=",q.cost," M12=",g.reports[11].closing,
		" M14=",g.reports[13].closing," final residents=",f.pop)

func housing():
	var g=bay()
	var f=g.s.regions.F
	var a=g.s.regions.A
	var initial=People.staff(g.c,f)
	var proposed=People.offer(g.s,g.c,"F")
	check(proposed.source=="A" and proposed.willing==300,"housing shortage visible without available rooms")
	step(g)
	check(f.pop==300 and not g.reports[-1].migration,"full homes block migration")
	var former=g.preview().regions.F.tax
	f.lots={"W02":"house","W01":"house"}
	g.s.halts.fb=true
	g.clear_cache()
	check(People.room(g.c,f)==780,"two west lots provide 480 homes")
	check(g.preview().regions.F.tax==former,"empty residences do not yield tax")
	step(g)
	check(f.pop==300 and People.staff(g.c,f).workers==initial.workers,"no arrival on a closed route")
	g.s.halts.erase("fb")
	g.clear_cache()
	var before=a.pop
	for i in 3:
		step(g)
		var rows=g.reports[-1].migration
		check(rows.size()==1 and rows[0].from=="A" and rows[0].to=="F" and rows[0].amount==100,"one real move")
		check(g.reports[-1].regions.F.pop==f.pop-100,"population active next month")
		check(headcount(g)==34000 and before-a.pop==f.pop-300,"origin equals destination")
	var roster=People.staff(g.c,f)
	check(f.pop==600 and roster.workers-initial.workers==180 and roster.homes-f.pop==180,"T05 homes and new workers")
	check(roster.lots.W01.occupied==240 and roster.lots.W02.occupied==60,"stable assignment despite reversed lot order")
	step(g)
	check(f.pop==600 and not People.demand(g.s,g.c,"F"),"empty homes do not attract jobless families")
	print("T05 HOUSING moved=",before-a.pop," extra_workers=",roster.workers-initial.workers,
		" vacant=",roster.homes-f.pop," national=",headcount(g))

func admission():
	var g=bay()
	var f=g.s.regions.F
	f.lots.W01="house"
	f.civic.kind=""
	f.stock.food=20
	# The old pile in F and the reserve in B are both finite.
	g.c.markets.production.B=5
	g.s.regions.B.reserve.food=15
	step(g)
	check(f.pop==300,"old stock is not a recurring ration")
	g.c.markets.production.B=25
	g.s.halts.fb=true
	g.clear_cache()
	step(g)
	check(f.pop==300,"no route to recurring production")
	g.s.halts.erase("fb")
	g.clear_cache()
	issue(g,"hire","fb")
	step(g)
	check(f.pop==300,"one requisition cannot replace ordinary supply")
	g.s.links.fb="pave"
	g.clear_cache()
	step(g)
	check(f.pop==400,"ordinary grain route restores recruitment")
	g=bay()
	f=g.s.regions.F
	f.lots.W01="house"
	g.s.regions.A.reserved=g.s.regions.A.pop-maxi(g.c.towns.stable.A,ceili(g.c.towns.jobs.A/0.6))
	g.s.regions.B.reserved=500
	step(g)
	check(f.pop==300 and headcount(g)==34000,"charter reservations stay in the old census")
	g.s.regions.A.reserved-=35
	g.clear_cache()
	step(g)
	check(f.pop==335 and headcount(g)==34000,"partial group never exceeds source surplus")
	g=bay(1990)
	f=g.s.regions.F
	f.lots.W01="house"
	g.c.towns.focus_food=1
	g.c.markets.production.B=5
	# Keep a willing source while testing a ten-person food margin.
	g.s.regions.B.civic.jobs=5400
	step(g)
	check(f.pop==2000,"last ten places in the recurring food budget")

func prospects():
	var g=bay()
	var f=g.s.regions.F
	var current=g.preview()
	check(People.prospects(g.s,g.c,"F",140,current)==0,"no speculative hiring without vacant homes")
	f.lots={"W01":"house","W02":"house"}
	g.clear_cache()
	current=g.preview()
	var old=g.s.duplicate(true)
	var history=current.duplicate(true)
	check(People.prospects(g.s,g.c,"F",140,current)==108,"old vacancies fill first")
	check(old==g.s and current==history,"hiring projection is read only")
	f.civic.jobs=120
	f.lots.W03="house"
	g.clear_cache()
	check(People.prospects(g.s,g.c,"F",1000,g.preview())==360,"six groups at sixty percent")
	g.s.halts.fb=true
	g.clear_cache()
	check(People.prospects(g.s,g.c,"F",140,g.preview())==0,"no usable road")
	f.built.ferry=1
	f.civic.jobs-=g.c.towns.extra_jobs.ferry
	g.s.month=8
	g.clear_cache()
	check(People.prospects(g.s,g.c,"F",1000,g.preview())==180,"only three open months after November")
	f.civic.kind=""
	g.c.markets.production.B=5
	g.clear_cache()
	check(People.prospects(g.s,g.c,"F",140,g.preview())==0,"a pantry is not a six-month recruitment plan")

func guided_hiring():
	var g=bay()
	var f=g.s.regions.F
	f.civic.jobs=120
	f.lots.W01="house"
	f.civic.purse=12
	g.clear_cache()
	check(not People.staff(g.c,f).jobless,"the old jobs are exactly filled")
	step(g) # The registrar has to finish before the council may sign.
	issue(g,"govern","F","guide")
	issue(g,"zone","F","market",{"lots":["E01"]})
	var treasury=g.s.treasury
	step(g)
	check(f.private_job.get("id","")=="market" and f.pop==300,"recruitment estimate earns a local contract")
	check(g.reports[-1].enterprises.F.paid==12 and g.reports[-1].opening==treasury and g.reports[-1].cost==0,"merchant capital alone pays")
	step(g,2)
	check(f.lots.get("E01","")=="market" and f.pop==400,"first arrivals on delivery")
	step(g,2)
	check(f.pop==417 and g.reports[-1].regions.F.staff.lots.E01.tax==4,"last partial group fills the guided shop")
	g=bay()
	f=g.s.regions.F
	f.civic.jobs=120
	f.lots.W01="house"
	f.civic.purse=12
	g.s.regions.A.reserved=g.s.regions.A.pop-g.c.towns.stable.A
	g.s.regions.B.reserved=g.s.regions.B.pop-g.c.towns.stable.B
	step(g) # The registrar has to finish before the council may sign.
	issue(g,"govern","F","guide")
	issue(g,"zone","F","market",{"lots":["E01"]})
	step(g)
	check(not f.private_job and f.plan.get("E01","")=="market" and g.reports[-1].enterprises.F.skipped.has("E01"),"no willing source, preserve the plan")

func production():
	var g=bay(500)
	var f=g.s.regions.F
	f.civic.jobs=170
	f.lots.E01="workshop"
	var half=g.preview().regions.F.staff
	check(half.shortage==70 and half.lots.E01.filled==70,"140-place workshop half staffed")
	check(half.lots.E01.worked==1 and half.lots.E01.output==50 and half.lots.E01.tax==3,"half output")
	step(g)
	f.civic.homes+=117
	f.pop+=117
	g.s.regions.A.pop-=117
	g.clear_cache()
	step(g)
	var full=g.reports[-1].regions.F.staff
	check(full.lots.E01.filled==140 and full.lots.E01.output==100 and full.lots.E01.tax==6,"workers restore output")
	check(half.lots.E01.filled==70,"historical report unchanged")
	g.s.halts.fb=true
	f.stock.coal=3
	g.clear_cache()
	step(g)
	var ration=g.reports[-1].regions.F
	check(ration.staff.lots.E01.worked==1 and ration.staff.lots.E01.output==50 and ration.staff.tax==3,"fuel also caps production")
	check(ration.stopped==1 and ration.goods.coal.worked==2,"fuel charged once")
	f.stock.coal=0
	g.clear_cache()
	step(g)
	check(g.reports[-1].regions.F.staff.tax==0,"no heat, no workshop income")
	print("T05 WORKSHOP staff=70/140 output=",half.lots.E01.output," full=",full.lots.E01.output,
		" fuel_limited=",ration.staff.lots.E01.output)
	g=bay(1000)
	f=g.s.regions.F
	f.civic.jobs=0
	f.lots={"W01":"market","E01":"market"}
	var shops=g.preview().regions.F.staff
	check(shops.lots.E01.tax==4 and shops.lots.W01.tax==0 and shops.tax==4,"local customers pay once")
	check(People.benefit(g.c,"river","market").tax==2 and People.benefit(g.c,"west","workshop").tax==4,"ordinary business yields")

func stores():
	var g=bay()
	var f=g.s.regions.F
	f.civic.jobs=90
	f.built.granary=1
	f.lots.R02="store"
	var normal=g.c.markets.city_capacity
	var state=Dispatch.capacity(g.s,g.c,"F","food")
	for good in Dispatch.GOODS:
		check(Dispatch.civil_capacity(g.s,g.c,"F",good)==normal+5,"working waterfront store "+good)
	check(Dispatch.capacity(g.s,g.c,"F","food")==state,"no public gain from a private warehouse")
	f.lots.R01="wing"
	f.built.wing=1
	check(Dispatch.capacity(g.s,g.c,"F","food")==state+8,"only the state grain store grows")
	check(Dispatch.civil_capacity(g.s,g.c,"F","food")==normal+5,"wing is not a second civil store")
	f.civic.jobs=105
	check(Dispatch.civil_capacity(g.s,g.c,"F","food")==normal+2,"fifteen workers open two of five bays")
	f.civic.jobs=120
	g.s.halts.fb=true
	f.stock.food=normal+5
	f.reserve.food=1
	g.clear_cache()
	check(g.quote("open","F","food",{"n":1}).error!="","no new intake above usable capacity")
	step(g)
	var bill=g.reports[-1].regions.F.goods.food
	check(bill.capacity==normal and bill.stock==normal+5 and bill.spoiled==bill.produced,"old cargo survives understaffing")
	f.grain_remainder=180000
	g.clear_cache()
	step(g)
	bill=g.reports[-1].regions.F.goods.food
	check(bill.stock==normal+4 and bill.eaten==1 and bill.spoiled==bill.produced,"new grain cannot refill closed bays")

# One playable sequence in a chartered district, including the real rail link,
# contractor, second payroll, vacancy queue and repeated deterministic close.
func investment_trace():
	var g=bay()
	var f=g.s.regions.F
	f.civic.jobs=120
	g.clear_cache()
	issue(g,"build","A","home")
	issue(g,"build","C","mine")
	issue(g,"build","fb","rail")
	issue(g,"street","F","house",{"lots":["W02","W01"]})
	check(f.job.paid==14 and People.room(g.c,f)==300,"work under contract is not yet housing")
	step(g,2)
	check(f.pop==300 and People.room(g.c,f)==780,"actual handover without a job prospect")
	issue(g,"street","F","workshop",{"lots":["E02","E01"]})
	step(g,3)
	check(g.reports[-1].regions.F.staff.lots.size()==2,"no workshop payroll on delivery day")
	var first=People.staff(g.c,f)
	check(first.shortage==220 and first.lots.E01.filled==60 and not first.lots.E02.filled,"first group cannot fill both factories")
	step(g,2)
	check(f.pop==600 and g.s.regions.A.pop==19400,"three active migrations add 300 people without duplication")
	step(g,2)
	check(g.reports[-1].regions.F.stopped>0 and f.pop==600,"winter transport bottleneck interrupts recruitment")
	step(g,5)
	var staff=g.reports[-1].regions.F.staff
	check(staff.lots.E01.output==100 and staff.lots.E02.output==100 and staff.tax==12,"two fully active street workshops")
	check(f.pop==767 and headcount(g)==34000,"no excess recruitment when all jobs fill")
	check(g.reports[-1].regions.F.goods.coal.worked==staff.worked+1,"industrial fuel matches the two real orders")
	return g

func _initialize():
	census()
	charter_housing()
	housing()
	admission()
	prospects()
	guided_hiring()
	production()
	stores()
	var first=investment_trace()
	var second=investment_trace()
	check(first.reports==second.reports and first.s==second.s,"same monthly books on replay")
	print("T05 CONTRACTS repeated months=",first.reports.size()," F residents=",first.s.regions.F.pop,
		" workshop tax=",first.reports[-1].regions.F.staff.tax," treasury=",first.s.treasury)
	finish("PEOPLE")
