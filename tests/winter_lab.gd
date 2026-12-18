extends "res://tests/audit.gd"
## Two separate comparisons: orders and replay through the real practice
## opener, then a fixed census in the same December for the supply controls.
const Elm=preload("res://sim/elm_weather.gd")
const Primer=preload("res://sim/primer.gd")
const Net=preload("res://sim/network.gd")
const Archive=preload("res://sim/archive.gd")
const Props=preload("res://tests/parcels.gd")
const Advice=preload("res://sim/counsel.gd")
const Budget=preload("res://sim/ledger.gd")
const NEAR=["W07","W08"]
const FAR=["W01","W02"]
var vault

func open(seed:int):
	var g=Game.new()
	g.auto_pause=false
	check(not Primer.exercise(g,seed),"replay primer "+str(seed))
	check(g.s.seed==seed and g.s.month==9 and g.s.regions.F.city,"same entry point")
	check(g.s.regions.F.pop==300 and g.s.regions.F.reserve.coal==16,"same starting coal and households")
	check(g.quote("season_trial","F").error!="","activation cannot repeat")
	return g

func defend(g):
	var state=g.s.duplicate(true)
	var base=Elm.outlook(g.s,g.c)
	check(base.size()==g.c.veil.reach[g.s.forecast],"forecast length")
	check(g.s==state,"forecast side effect")
	var actual=g.s.duplicate(true)
	var prev=[]
	for i in 3:
		var sample=g.s.duplicate(true)
		sample.forecast=i
		var forecast=Elm.outlook(sample,g.c)
		check(forecast.size()==[1,3,6][i],"research range "+str(i))
		for j in forecast.size():
			var band=forecast[j]
			var quote=Advice.winter(sample,g.c,"F",j+1)
			check(quote.visible and quote.possible==band.possible,"agenda matches published ice risk")
			if i==2:
				actual.month+=1
				actual.sky=Elm.Clock.next(actual.sky,actual.month,g.c)
				Elm.advance(actual,g.c)
				var rates=Budget.rates(actual,g.c,"F",0,Elm.Clock.date(actual.month,g.c))
				var gross=rates.coal+rates.industry
				check(quote.low<=gross and quote.high>=gross,"published temperature brackets gross fuel")
			for metric in ["sun","air","soil","water"]:
				var a=band.low[metric]
				var b=band.high[metric]
				check(a<=b,"forecast ordered "+metric)
				if j<prev.size():check(a>=prev[j].low[metric] and b<=prev[j].high[metric],"precision "+metric)
				if i==2:check(a<=actual.elm[metric] and actual.elm[metric]<=b,"contains reading "+metric)
			if i==2:
				check((not band.open or not actual.elm.ice) and (not band.closed or actual.elm.ice),"no false safe window")
		prev=forecast
	check(g.s==state,"prediction consumes no draws")

func reload_game(g,key):
	check(not vault.save(key,g,Props.VIEW,Props.OPTIONS),"write trial")
	var twin=Game.new()
	var loaded=vault.restore(key,twin)
	check(not loaded.error,"restore "+loaded.error)
	check(g.s==twin.s and g.reports==twin.reports,"weather, records, labour and ledger replay")
	check(twin.paused,"loaded clock stopped")
	return twin

func playable(seed,sites):
	var g=open(seed)
	var f=g.s.regions.F
	issue(g,"street","F","house",{"lots":sites})
	check(f.job.paid==14 and f.job.left==2,"same quote")
	var path=[]
	for i in range(9):
		trace="%d-%s M%d"%[seed,sites[0],g.s.month]
		defend(g)
		var p=g.preview()
		var rec=p.regions.F
		check(rec.heating.fuel==0 and not rec.shortage,"enough coal and grain")
		check((p.net.fbr.cap==0)==g.s.elm.ice,"physical ice")
		check(rec.heating.served+rec.heating.miss==rec.pop,"served households")
		check(rec.heating.miss==rec.heating.pipe+rec.heating.boiler+rec.heating.fuel,"unheated decomposition")
		check(not g.issues().any(func(d):return d.kind=="bridge"),"quiet laboratory")
		if g.s.month==15:check(rec.goods.food.produced==(0 if seed==48 else g.c.towns.focus_food),"missed sowing changes harvest")
		path.append([f.pop,rec.staff.homes,g.s.sky.duplicate(),g.s.elm.sun,g.s.elm.water,g.s.elm.soil,g.s.elm.ice])
		step(g)
	check(not Net.incident(g.s,g.c,"ac") and g.preview().net.ac.cap>0,"fixed bridge flood disabled")
	check(f.pop==750 and f.stock.food>=0,"gradual arrival")
	var twin=reload_game(g,"route"+str(seed)+sites[0])
	step(g)
	step(twin)
	check(twin.s==g.s and twin.reports==g.reports,"continue replay")
	print("  public ",seed," ",sites," ",g.s.elm.total)
	return {"path":path,"stat":g.s.elm.total}

# Isolated controls. Copy one post-charter test snapshot, move 450 real
# residents into two already occupied houses and fix fuel. No fixture can
# enter Archive. Construction and taxes continue through the normal game.
func occupied(seed,sites,pump:=false,coal:=20):
	var g=open(seed)
	var f=g.s.regions.F
	issue(g,"govern","F","take")
	g.s.regions.A.pop-=450
	f.pop+=450
	f.stock.coal=coal
	for id in sites:f.lots[id]="house"
	g.clear_cache()
	var entry=g.preview().regions.F
	check(entry.staff.homes==780 and entry.pop==750,"constant housing")
	if pump:
		var funds=g.s.treasury
		issue(g,"build","F","heating")
		check(g.s.treasury==funds-24 and f.job.left==2,"pump cost")
		check(g.order("build","F","heating")!="","no duplicate tender")
	var pattern=[]
	for i in 7:
		var k=g.preview().regions.F
		pattern.append(k.heating.miss)
		check(k.heating.fuel==0 and k.goods.coal.missing==0,"sufficient stock")
		if k.heating.curtail:check(k.goods.coal.factory==0 and not k.goods.coal.worked,"steam shutoff saves coal")
		if pump:check(("heating" in f.built)==(i>=2),"commission only on handover")
		step(g)
	print("  controlled ",seed," ",sites[0]," upgrade=",pump," extra=",coal," ",pattern," ",g.s.elm.total)
	return {"pat":pattern,"stat":g.s.elm.total}

func limits():
	var a=open(48)
	var current=a.s
	var empty=Game.People.staff(a.c,current.regions.F)
	var nobody=Elm.heating(current,a.c,empty,4,0)
	check(nobody.miss==300 and nobody.fuel==300,"boiler needs coal")
	var small=a.c.duplicate(true)
	small.elm.boiler=50000
	var limited=Elm.heating(current,small,empty,4,4)
	check(limited.miss>0 and limited.boiler==limited.miss,"boiler limit")
	for id in FAR:current.regions.F.lots[id]="house"
	current.regions.F.pop=750
	current.regions.A.pop-=450
	var pop=Game.People.staff(a.c,current.regions.F)
	var plain=Elm.heating(current,a.c,pop,4,4)
	current.learned.insulate=1
	var insulated=Elm.heating(current,a.c,pop,4,4)
	check(insulated.miss<plain.miss,"insulation lowers losses")
	var base=Game.new()
	check(not Primer.exercise(base),"normal seed")
	check(not base.s.has("elm") and base.quote("build","F","heating").error!="","no leaking pump")
	check(base.order("season_trial","F")!="" and not base.s.has("elm"),"lab opt-in only")
	var plain_sky=base.s.sky.duplicate()
	Elm.enable(base.s,base.c)
	check(base.s.sky==plain_sky,"no activation reroll")
	for i in 3:
		base.s.month+=1
		base.s.sky=Elm.Clock.next(base.s.sky,base.s.month,base.c)
		Elm.advance(base.s,base.c)
	check(base.s.sky.dust<15 and base.s.elm.air>0 and base.s.elm.ice,"sun returns before the ferry can sail")

func _initialize():
	vault=Archive.new("res://.work/south/tests/winter-"+str(Time.get_ticks_usec()))
	limits()
	for seed in [44,48]:
		var near=playable(seed,NEAR)
		var far=playable(seed,FAR)
		check(near.path==far.path,"same housing, people, solar stream, river and climate")
		check(near.stat.thaw==(12 if seed==44 else 15),"ordinary / delayed thaw")
		check(near.stat.missed==int(seed==48),"ground heat and sowing")
		check(near.stat.missing==0 and (far.stat.missing>0)==(seed==48),"distance matters only in a cold winter")
		var a=occupied(seed,NEAR)
		var b=occupied(seed,FAR)
		var more=occupied(seed,FAR,false,28)
		var rebuilt=occupied(seed,FAR,true)
		check(b.pat==more.pat,"adding coal beyond delivery constraint")
		check(rebuilt.stat.spent==24 and b.stat.spent==0,"public retrofit spending")
		if seed==48:
			check(b.stat.first<a.stat.first and b.stat.missing>a.stat.missing,"earlier and larger loss")
			check(b.stat.stopped>a.stat.stopped,"forced industrial stoppage")
			check(rebuilt.stat.missing<b.stat.missing and rebuilt.stat.restored<b.stat.restored,"pump brings earlier recovery")
		else:check(a.stat.missing==0 and b.stat.missing==0,"ordinary frost covered")
	finish("WINTER_LAB")
