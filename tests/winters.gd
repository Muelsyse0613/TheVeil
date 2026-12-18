extends "res://tests/audit.gd"
## Deterministic campaigns made entirely of player orders. See tests/winter_routes.json.
## The audit below reconstructs both annual and cumulative results from the
## monthly books. It never asks the annual accumulator to calculate expectations.
const Annual=preload("res://sim/annual.gd")
const ROUTES="res://tests/winter_routes.json"
const SHOW=["north","west","continent"]
const CASES=["repair","pontoon","passive","first_only","late","last_chance","ration"]

func books(g,y,first,archived):
	var rows=g.reports.slice(first-1)
	var start=rows.front()
	var last=rows.back()
	var want={"start":first,"end":last.month,"months":rows.size(),"archive":archived,
		"opening":start.opening,"closing":last.closing,"morale":last.morale,
		"min_morale":g.c.economy.morale if first==1 else g.reports[first-2].morale,
		"known":g.places("known"),"owned":g.places("owned"),"cities":g.places("city"),
		"links":g.s.links.keys(),"learned":g.s.learned.keys(),"people":{},"blocks":{},
		"peak":-1,"peak_date":0,"risk":0,"severe":0,"ration":0,"months_due":[],"repaired":[],
		"food":0,"coal":0,"idle":0,"short_food":0,"short_fuel":0,"released":0,"bought":0,"relief":0,
		"tax":0,"expense":0,"upkeep":0,"capital":0,"base":0,"lab":0,"purchase":0,
		"winter_months":0,"heat":0,"winter_outlay":0,"winter_buys":0,
		"moved":0,"refugees":0,"local":0,"projects":0,"civil_blocks":0}
	for id in want.owned:
		var zone=g.s.regions[id]
		want.people[id]=zone.pop
		want.blocks[id]=0
		for slot in zone.lots:
			if slot:want.blocks[id]+=1
	for r in rows:
		var heating=r.season.month in [11,12,1,2,3]
		var spent=r.opening+r.tax-r.closing
		want.expense+=spent
		want.tax+=r.tax
		want.upkeep+=r.maint
		want.base+=r.base
		want.lab+=r.research
		want.purchase+=r.purchase
		for bill in r.expenses:want.capital+=bill.cost
		if heating:
			want.winter_months+=1
			want.winter_outlay+=spent
			want.winter_buys+=r.purchase
		if r.veil>want.peak:
			want.peak=r.veil
			want.peak_date=r.month
		want.min_morale=mini(want.min_morale,r.morale)
		want.risk=maxi(want.risk,r.streak)
		want.ration+=int(r.ration)
		var exposed=0
		for z in r.regions.values():
			var f=z.goods.food
			var c=z.goods.coal
			if f.missing+c.missing:exposed+=z.pop
			want.food+=f.basic-f.missing
			want.coal+=c.basic+c.factory-c.missing-c.stopped
			want.idle+=c.factory-c.worked
			want.short_food+=f.missing
			want.short_fuel+=c.missing
			want.released+=f.opened+c.opened+f.released+c.released
			if heating:want.heat+=c.basic-c.missing
		if exposed:want.months_due.append(r.month)
		if exposed and exposed*100>=r.population*g.c.economy.failure_share:want.severe+=1
		for f in r.flows:
			if f.mode=="buy":want.bought+=f.amount
			if f.mode=="relief":want.relief+=f.amount
		for move in r.migration:
			want.moved+=move.amount
			if move.reason=="外迁":want.refugees+=move.amount
		for account in r.enterprises.values():
			want.local+=account.opening+account.income-account.closing
			if account.done:want.civil_blocks+=1
		want.projects+=r.deliveries.size()
		for event in r.news:
			if event.id=="works":want.projects+=1
		for link in g.s.repairs:
			if g.s.repairs[link]==r.month:want.repaired.append(link)
	for key in want:
		check(y.get(key)==want[key],"from m%d %s got %s expected %s"%[first,key,y.get(key),want[key]])

func year_end(g,m):
	var s=g.s
	var archived=not s.result and m%12==0
	var complete=floori((m-1 if s.result else m)/12.)
	var pages=Annual.pages(s)
	check(s.winters==complete and s.years.size()==complete,"completed winters")
	check(pages.size()==ceili(m/12.),"no empty April or lost partial book")
	check(s.year.months==m-complete*12 and s.year.start==complete*12+1,"open year")
	check(s.year.end==m and s.year.closing==s.treasury,"last posting")
	if archived:
		check(s.year.opening==s.treasury and s.year.opening==pages.back().closing,"April carry")
		check(pages.back().winter_months==5 and g.date(m).month==3,"five heating months")
	if archived or s.result or m in [1,59,61]:
		books(g,pages.back(),(pages.size()-1)*12+1,archived)
	if s.result or m in [59,60,61,120]:
		books(g,Annual.total(s),1,archived)
	check(s.flags.get("review",0)==(60 if complete>=5 else 0),"review after five completed winters")

func before_orders(g,id,m):
	if m in [16,40]:
		var key="ac" if m==16 else "ab"
		var warning=g.issue("bridge-"+key)
		check(warning.get("due")==m+2 and warning.get("route")==key,"two months of flood notice")
	if m in [18,42]:
		check(g.preview().net["ac" if m==18 else "ab"].cap==0,"line closed before work")
	if (id=="late" and m==20) or (id=="last_chance" and m==21):
		check(g.preview().streak>=2,"rescue starts with a visible crisis")

func milestones(g,id,r):
	var m=r.month
	var s=g.s
	check(r.population==34000,"34,000 people in the national register")
	if id in SHOW:check(not r.missing.food and not r.missing.coal,"all basic needs met")
	match id:
		"north":
			if m==7:check(s.plates and s.teams.science.at=="A","plates delivered")
			if m==9:check(s.academy.network==["D"],"mirror station wired")
			if m==12:check(g.forecast().size()==6,"joint forecast")
			if m==2:check("home" in s.regions.A.built,"capital heating upgrade")
			if m==16:check(s.regions.K.city and s.regions.K.pop==200,"mining town")
			if m>=25:check(g.places("city")==["A","B","C","K"],"four cities")
		"west":
			if m in [7,8]:
				check(s.regions.F.reserve.coal==(9 if m==7 else 16),"western stockpile")
				check(r.warrants.size()==(2 if m==7 else 1),"separate consignments")
				for w in r.warrants:check(w.filled==w.ordered,"all coal arrived")
			if m>=9 and m<=11:
				check(not r.net.fbr.cap and not r.regions.F.stopped,"factory kept warm on ice")
			if m>=36:check(g.places("city")==["A","B","C","F","K"],"five cities")
		"continent":
			if m>=27:check(g.places("known").size()==12,"all districts charted")
			if m>=29:check(g.places("city").size()==5,"five city charters")
			if m>=35:check(g.places("owned").size()==12,"all districts settled")
			if m>=41:check(s.links.get("ba","")=="pave","southern road ready before the floods")
			if m>=46:check(s.academy.network==["D","J"] and g.forecast().size()==6,"two observatories")
		"repair":
			if m>=44:check(s.repairs=={"ac":19,"ab":43},"both rail bridges repaired")
		"pontoon":
			check(r.net.ac.temporary==(m>=19 and m<=22),"first crossing from next month")
			check(r.net.ab.temporary==(m>=43 and m<=46),"second crossing expires before rail returns")
			if m==47:check(not r.net.ab.cap,"one month without the second bridge")
			check(not s.repairs,"temporary bridges earn no repairs")
		"late","last_chance":
			if m==(20 if id=="late" else 21):check(not r.streak,"last-minute rescue")
		"fifth":
			if m==59:check(s.morale==2 and s.winters==4,"one month short of review")
		"continued":
			if m==61:check(s.regions.A.built.get("bunker")==61,"first order after review")
			if m==62:check(s.year.bought==(6 if s.seed==1729 else 8),"actual purchases under an eight-batch target")
			if m==63:
				check(s.year.released==3 and s.year.relief==3,"domestic and remote relief")
				check(s.regions.A.reserve.coal==s.year.bought-6,"all remaining coal accounted for")
			if m==120:check(s.regions.C.built.get("bunker")==120 and s.years.back().projects==1,"last project counted")
	if m in [60,120] and not s.result:
		check(s.teams.science.at=="A" and s.teams.army.at=="A","both teams home")
		check(s.treasury>0 and s.morale>0,"long-term solvency")
		check(s.year.start==m+1 and s.month==m+1,"next April playable")
		if id in ["west","continent"]:
			for key in ["F","K"]:
				var town=s.regions[key]
				check(town.pop>g.c.towns.settlers[0] and town.pop<=g.Towns.room(g.c,town),"growth within delivered homes "+key)
		if id in SHOW:check(s.regions.K.city and s.regions.K.pop>=200,"inhabited eastern town")

func expected_loss(id,seed_id):
	match id:
		"passive":return 20 if seed_id==48 else 21
		"first_only":return 47
		"last_chance":return 20 if seed_id==48 else 0
		"ration":return 24
		"fifth":return 60
	return 0

# Use the real clock with ordinary alerts disabled. The five-winter review
# must still stop time once, even when a frame spans the start of next April.
func close_month(g,m):
	if m not in [60,120]:
		step(g)
		return
	var before=g.s.duplicate(true)
	var plan=g.preview()
	g.auto_pause=false
	g.paused=false
	g.advance(g.c.calendar.seconds*(g.c.calendar.days+int(m==60)))
	var day=g.c.calendar.days if g.s.result else 1
	check(g.paused==(m==60) and g.s.day==day,"stop on review or defeat")
	check(g.notice==("ending" if m==60 and not g.s.result else ""),"no review on defeat")
	g.notice=""
	g.auto_pause=true
	check(g.reports.back()==plan,"clock vs projection")
	audit(g,plan,before)

func replay(g):
	var other=Game.new(g.s.seed)
	other.auto_pause=false
	var index=0
	var speeds=g.c.calendar.speeds
	for r in g.reports:
		var m=r.month
		trace="replay seed %d m%d"%[g.s.seed,m]
		while index<g.decisions.size() and g.decisions[index].month==m:
			var d=g.decisions[index]
			issue(other,d.op,d.id,d.arg,d.opts)
			index+=1
		other.speed=speeds[m%speeds.size()]
		other.paused=false
		var duration=other.c.calendar.seconds*other.c.calendar.days/other.speed
		other.advance(duration*.25)
		other.advance(duration*.75)
		check(other.paused==(m==60 or not other.s.result.is_empty()),"pause on review or loss")
		check(other.reports.size()==m and other.reports.back()==r,"same report at varied speed")
	check(other.s==g.s and other.events==g.events and other.decisions==g.decisions,"same chronicle")

func campaign(id,orders,seed_id,deep):
	var g=Game.new(seed_id)
	var prefix="%s/%d "%[id,seed_id]
	var expected=expected_loss(id,seed_id)
	var reviews=0
	var first_five=[]
	var balance=0
	var start_errors=errors
	for m in range(1,121):
		trace=prefix+"m"+str(m)
		check(g.s.month==m and g.s.day==1,"orders on the first day")
		before_orders(g,id,m)
		for line in orders.get(str(m),[]):
			var c=Game.read_code(line)
			if c.op=="transfer":
				var free=g.s.regions[c.id].reserve[c.arg]-g.Dispatch.requested(g.s,c.id,c.arg)
				check(c.opts.n in [1,3,6,12,free],"order available in shipping menu")
			issue(g,c.op,c.id,c.arg,c.opts)
		close_month(g,m)
		trace=prefix+"m"+str(m)
		var r=g.reports.back()
		check(r.month==m and g.reports.size()==m,"one statement per month")
		for event in r.news:
			if event.id=="review":reviews+=1
		check(reviews==int(g.s.winters>=5),"review delivered exactly once")
		milestones(g,id,r)
		year_end(g,m)
		if g.s.result:break
		if m==60:
			first_five=g.s.years.duplicate(true)
			balance=g.s.treasury
		if m==120:
			check(g.s.years.slice(0,5)==first_five,"first five winters unchanged")
			check(g.s.treasury>balance,"next five years fund themselves")
	if expected:
		check(g.s.result=="collapse" and g.reports.size()==expected,"collapse month "+str(expected))
		check(g.s.morale==0 if id in ["ration","fifth"] else g.s.streak==3,"cause of collapse")
		var final_state=g.s.duplicate(true)
		check(not g.order("ration").is_empty(),"no orders after collapse")
		g.skip_month()
		check(g.s==final_state and g.reports.size()==expected,"no phantom month after defeat")
	else:
		check(not g.s.result and g.s.winters==10,"ten winters playable")
	if deep:replay(g)
	if errors!=start_errors:printerr(prefix,"errors=",errors-start_errors)
	return "%d→%d"%[balance,g.s.treasury] if not g.s.result else "M%d!"%g.s.month

# Two deliberate deviations from the published routes for -- deep.
func extra_routes(schedules):
	schedules.fifth=schedules.north.duplicate(true)
	schedules.fifth["32"]=["ration"]
	schedules.continued=schedules.repair.duplicate(true)
	schedules.continued["61"]=["build/A/bunker"]
	schedules.continued["62"]=["target/A/coal/8","budget/A/coal/64"]
	schedules.continued["63"]=["budget/A/coal/0","open/A/coal/3","transfer/A/coal/3/B/relief"]
	schedules.continued["120"]=["build/C/bunker"]
	return ["fifth","continued"]

func _initialize():
	var start=Time.get_ticks_msec()
	var deep="deep" in OS.get_cmdline_user_args()
	var schedules=JSON.parse_string(FileAccess.get_file_as_string(ROUTES))
	if not schedules is Dictionary:
		check(false,"route data")
		finish("WINTERS")
		return
	var seeds=Game.new().c.seeds
	check(seeds==[41,44,48,1729],"all four presets")
	print("WINTERS £60→120 or M! collapse, seeds=",seeds)
	var ids=SHOW+CASES
	if deep and schedules.has_all(["north","repair"]):ids.append_array(extra_routes(schedules))
	for id in ids:
		check(id in schedules,id+" orders")
		if id not in schedules:continue
		var values=[]
		for seed_id in seeds:values.append(campaign(id,schedules[id],seed_id,deep))
		print(id,"  ","  ".join(values))
	print("WINTERS deep=",deep," elapsed_ms=",Time.get_ticks_msec()-start)
	finish("WINTERS")
