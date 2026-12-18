extends "res://tests/drive.gd"
## T06. Real calendar and survey input, ordinary public contracts, one
## independent unrendered campaign as a control. No test writes to a game.
const Game=preload("res://sim/game.gd")
const SITES=["A","B","C","F","K"]
const PLOTS={"A":"E03","B":"E01","C":"E01","F":"E01","K":"E01"}
var g
var control_game
var costs={}
var taxes={}
var first_tax={}
var recruits={}
var advance_us=[]
var simulation_us=[]
var coal_idle=0

func tap(id):
	if errors:return
	for item in main.survey.hits:
		if item.id==id:
			await press(item.rect.get_center())
			return
	expect("survey button "+id,true,false)

func contract_workshop(k):
	var id=PLOTS[k]
	var q=g.quote("street",k,"workshop",{"lots":[id]})
	expect("workshop quote "+k,"",q.error)
	if q.error:return
	expect("span "+k,3,q.months)
	var before=g.s.treasury
	var opt={"lots":[id],"stamp":q.stamp}
	if k=="F":
		# Enter with the other four contracts already binding. Pick F on
		# the rendered district, then sign using the actual survey button.
		await press(main.atlas.project(main.atlas.points.F))
		await b("visit/F",true)
		await frames(8)
		await b("region/F")
		await b("city/F",true)
		await b("survey/F",true)
		expect("enter White Elm",true,main.survey.active and main.view=="F" and not main.hud.visible)
		if errors:return
		await tap("ward/east")
		await key(KEY_4)
		await press(main.camera.unproject_position(main.district.plot_point(id)))
		expect("picked plot",[id],main.survey.plan)
		expect("shown price",q.cost,main.survey.bid.get("cost",-1))
		await shot("east_bid")
		await tap("street")
	else:expect("sign "+k,"",g.order("street",k,"workshop",opt))
	expect("control sign "+k,"",control_game.order("street",k,"workshop",opt))
	expect("paid once "+k,before-q.cost,g.s.treasury)
	expect("same signed order "+k,g.decisions.back(),control_game.decisions.back())
	costs[k]=q.cost

func construction(m):
	for k in SITES:
		var town=g.s.regions[k]
		var id=PLOTS[k]
		if m<51:
			expect("builder "+k,"workshop",town.job.get("id"))
			expect("site "+k,[id],town.job.get("extra",{}).get("lots"))
			expect("remaining "+k,51-m,town.job.get("left"))
			expect("no early handover "+k,false,id in town.lots)
		else:
			expect("contract closed "+k,{},town.job)
			expect("handover "+k,"workshop",town.lots.get(id))
			expect("public deed "+k,{"month":51,"private":false,"count":1,"cost":costs[k]},town.deeds.get(id))
			var receipt=g.reports[-1].deliveries.get(k,{})
			expect("receipt lots "+k,[id],receipt.get("lots"))
			expect("receipt cost "+k,costs[k],receipt.get("paid"))
	var visible=main.district.lots.get(PLOTS.F,{})
	expect("district stage","work" if m<51 else "built",visible.get("state"))
	if m==51:
		expect("finished model",true,main.district.quarters.bounds(PLOTS.F).has_volume())
		expect("five public deliveries",5,g.reports[-1].deliveries.size())
		expect("no duplicate public notice",0,g.reports[-1].news.filter(func(item):return item.id=="works").size())

# Reconcile the report using the opening tax base. Land and migration are
# handed over at close, so neither can earn tax in its first partial month.
func check_tax(k,before,local,m):
	var c=g.c
	var roster=local.staff
	var base=roundi(roster.employed/float(c.markets.workers_per_tax))
	if local.shortage:base=floori(base*0.3)
	elif local.stopped<=roster.fuel:
		if before.city or k=="C":base+=c.markets.wages.get(k,0)
		if "mill" in before.built:base+=c.markets.mill_tax
		if "mine" in before.built:base+=3
		if "farm" in before.built:base+=2
		if before.civic.kind=="industry":base+=c.towns.focus_tax
	var street=0
	for id in roster.lots:
		var lot=roster.lots[id]
		var fraction=lot.filled/float(maxi(1,lot.need))
		if lot.coal:fraction=minf(fraction,lot.worked/float(lot.coal))
		if local.shortage or not lot.customers:fraction=0.
		var due=floori(lot.max_tax*fraction)
		expect("lot tax "+k+id,due,lot.tax)
		street+=due
	expect("local tax "+k,base+street,local.tax)
	if k not in PLOTS or m<49:return
	var shop=roster.lots.get(PLOTS[k],{})
	expect("on roll after handover "+k,m>51,not shop.is_empty())
	if m>51 and shop:
		expect("workshop "+k,"workshop",shop.kind)
		expect("east street "+k,6,shop.max_tax)
		if shop.tax and not first_tax.has(k):first_tax[k]=m
		if m==63:expect("all staffed after recruitment "+k,shop.max_tax,shop.tax)
		taxes[k]+=shop.tax

func reconcile(m,before,r):
	var population={}
	var collected=0
	var total=0
	for k in SITES:population[k]=before[k].pop
	for row in r.migration:
		expect("real transfer",true,row.amount>0 and row.from!=row.to)
		population[row.from]-=row.amount
		population[row.to]+=row.amount
		if m>=49 and row.reason=="招工":recruits[row.to]+=row.amount
	for k in r.regions:
		var local=r.regions[k]
		expect("opening census "+k,before[k].pop,local.pop)
		check_tax(k,before[k],local,m)
		if k not in SITES:expect("outpost "+k,0,g.s.regions[k].pop)
		collected+=local.tax
	for k in SITES:
		var town=g.s.regions[k]
		expect("closing census "+k,population[k],town.pop)
		total+=town.pop
		if before[k].city:
			var bank=r.enterprises.get(k,{})
			expect("local books "+k,true,not bank.is_empty())
			if not bank:continue
			expect("opening purse "+k,before[k].civic.purse,bank.opening)
			expect("closing purse "+k,bank.opening+bank.income-bank.paid,bank.closing)
			expect("cash "+k,bank.closing,town.civic.purse)
			expect("local investment "+k,before[k].civic.spent+bank.paid,town.civic.spent)
	expect("nationwide opening",34000,r.population)
	expect("nationwide closing",34000,total)
	expect("tax sum",collected,r.tax)
	expect("treasury",r.opening+collected-r.cost-r.base-r.maint-r.purchase-r.research,r.closing)
	expect("cash in hand",r.closing,g.s.treasury)
	expect("no collapse","",g.s.result)
	expect("no household deficit",0,r.missing.food+r.missing.coal)
	if m>=29:expect("five charters",5,g.places("city").size())
	if m>=49:expect("five municipal ledgers",true,r.enterprises.has_all(SITES))
	if m>=52:coal_idle+=r.stopped
	if m in [49,50,51,52,60,63,120]:
		print("T06 month=",m," people=",population," cumulative workshop tax=",taxes," tax=",r.tax," closing=",r.closing)

func milestones(m):
	var towns=g.s.regions
	match m:
		3:expect("survey K",true,towns.K.known and not towns.K.owned)
		4:expect("camp K",true,towns.K.owned and not towns.K.city)
		8:expect("K settlers reserved",200,towns.B.reserved)
		9:
			expect("K charter",true,towns.K.city and towns.K.pop==200 and "mine" in towns.K.built)
			expect("survey F",true,towns.F.known and not towns.F.owned)
		11:expect("C petition",true,towns.C.civic.petition>0 and towns.C.job.get("id")=="town")
		12:
			expect("C charter",true,towns.C.city)
			expect("existing residents",4000,towns.C.pop)
			expect("operating mine",g.c.markets.production.C+g.c.markets.boost_mine,g.reports[11].regions.C.goods.coal.produced)
			expect("mine predates charter",true,towns.C.built.get("mine",12)<12)
		13:expect("same mine output",g.reports[11].regions.C.goods.coal.produced,g.reports[12].regions.C.goods.coal.produced)
		15:expect("camp F",true,towns.F.owned and not towns.F.city)
		28:expect("F settlers reserved",200,towns.A.reserved)
		29:expect("F charter",true,towns.F.city and towns.F.pop==200 and "farm" in towns.F.built)
		60:expect("fifth year counts each public delivery once",5,g.s.years[-1].projects)

func stats(name,values):
	var sorted=values.duplicate()
	sorted.sort()
	print("T06 %s n=%d median=%.2fms p95=%.2fms max=%.2fms"%[name,sorted.size(),
		sorted[ceili(sorted.size()*.5)-1]*.001,sorted[ceili(sorted.size()*.95)-1]*.001,sorted[-1]*.001])

func sample_frames():
	if not main.motion_art or DisplayServer.get_name()=="headless":return
	# Sample a running district in the last winter. The subsequent regular
	# close must converge with the control even after a partial day.
	await tap("pause")
	expect("clock started",false,g.paused)
	await frames(15)
	var drawn=Engine.get_frames_drawn()
	var start=Time.get_ticks_usec()
	var prev=start
	var intervals=[]
	for i in 120:
		await process_frame
		var now=Time.get_ticks_usec()
		intervals.append(now-prev)
		prev=now
	stats("running survey frame",intervals)
	print("T06 frames drawn=",Engine.get_frames_drawn()-drawn," elapsed_ms=",(prev-start)*.001,
		" draws=",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
	expect("calendar moved",true,g.s.part>0. or g.s.day>1)
	await shot("running_winter")
	await tap("pause")
	expect("clock stopped",true,g.paused)

func _run():
	await boot()
	label="T06"
	g=main.game
	control_game=Game.new(g.s.seed)
	var route=JSON.parse_string(FileAccess.get_file_as_string("res://tests/winter_routes.json")).continent
	expect("ordinary campaign",true,not g.s.get("elm",{}) and not main.practice)
	for k in ["F","K"]:expect("uncharted "+k,false,g.s.regions[k].known)
	for k in SITES:
		taxes[k]=0
		recruits[k]=0
	for m in range(1,121):
		if errors:break
		for code in route.get(str(m),[]):
			var cmd=Game.read_code(code)
			for board in [g,control_game]:expect(code,"",board.order(cmd.op,cmd.id,cmd.arg,cmd.opts))
		if m==49:
			for k in ["A","B","C","K","F"]:
				await contract_workshop(k)
				if errors:break
			if errors:break
			construction(48)
			await shot("five_sites")
		if m==61:
			expect("review",true,main.current_page=="ending" and not main.survey.active)
			await b("close")
			await key(KEY_B)
		if m>=49:expect("survey open",true,main.view=="F" and main.survey.active and not main.hud.visible)
		if errors:break
		if m==120:await sample_frames()
		var before=g.s.regions.duplicate(true)
		if m>=49:
			var started=Time.get_ticks_usec()
			await tap("next")
			advance_us.append(Time.get_ticks_usec()-started)
		else:await b("next")
		expect("one close",m,g.reports.size())
		if errors:break
		var start=Time.get_ticks_usec()
		control_game.skip_month()
		if m>=49:simulation_us.append(Time.get_ticks_usec()-start)
		expect("state vs control",true,g.s==control_game.s)
		expect("report vs control",true,g.reports[-1]==control_game.reports[-1])
		reconcile(m,before,g.reports[-1])
		milestones(m)
		if m>=49 and m<=51:construction(m)
		if m==50:await shot("five_framed")
		if m==51:await shot("five_delivered")
		if m==120:await shot("ten_winters")
	if not errors:
		expect("120 months",120,g.reports.size())
		expect("ten winters",10,g.s.winters)
		expect("all reports",true,g.reports==control_game.reports)
		expect("all orders",true,g.decisions==control_game.decisions)
		expect("all events",true,g.events==control_game.events)
		expect("survey still open",true,main.survey.active and not g.s.get("elm",{}))
		for k in SITES:
			expect("taxable workshop "+k,true,taxes[k]>0)
			if k!="A":expect("hiring "+k,true,recruits[k]>0)
		for k in ["A","B"]:expect("first taxable month "+k,52,first_tax.get(k))
		for k in ["C","F","K"]:expect("initially understaffed "+k,true,first_tax.get(k,0)>52)
		print("T06 first taxable month=",first_tax)
		print("T06 live_art=",main.motion_art," costs=",costs," recruited=",recruits," stopped coal=",coal_idle)
		stats("survey click + two frames",advance_us)
		stats("control skip_month",simulation_us)
	done("FIVE_TOWNS")
