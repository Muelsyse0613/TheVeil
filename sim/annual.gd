extends RefCounted
## A civil year runs between the ends of two heating seasons. The ongoing
## folio is provisional. A lost campaign never gets credit for a final winter.
const Calendar=preload("res://sim/calendar.gd")
const METRICS=["months","winter_months","food","coal","heat","idle","released","bought","short_fuel",
	"short_food","tax","expense","upkeep","capital","base","lab","purchase","ration","moved","refugees",
	"local","projects","civil_blocks","relief","severe","winter_outlay","winter_buys"]

static func create(month,cash,morale):
	var leaf={"start":month,"end":month-1,"opening":cash,"closing":cash,"morale":morale,"min_morale":morale,
		"known":[],"owned":[],"cities":[],"people":{},"blocks":{},"links":[],"learned":[],"months_due":[],
		"repaired":[],"risk":0,"peak":0,"peak_date":month,"archive":false}
	for key in METRICS:leaf[key]=0
	return leaf

static func settlement(s,year):
	year.known=[]
	year.owned=[]
	year.cities=[]
	year.people={}
	year.blocks={}
	for k in s.regions:
		var land=s.regions[k]
		if land.known:year.known.append(k)
		if not land.owned:continue
		year.owned.append(k)
		if land.city:year.cities.append(k)
		year.people[k]=land.pop
		year.blocks[k]=land.lots.size()
	year.links=s.links.keys()
	year.learned=s.learned.keys()

static func register(s):
	s.years=[]
	s.year=create(1,s.treasury,s.morale)
	settlement(s,s.year)

static func winter_ends(c,month):
	return Calendar.date(month,c).winter and not Calendar.date(month+1,c).winter

static func account(s,c,r):
	var y=s.year
	y.months+=1
	y.end=r.month
	y.closing=r.closing
	y.morale=r.morale
	y.min_morale=mini(y.min_morale,r.morale)
	y.tax+=r.tax
	var outgoing=r.cost+r.maint+r.purchase+r.research+r.base
	y.expense+=outgoing
	y.upkeep+=r.maint
	y.capital+=r.cost
	y.base+=r.base
	y.lab+=r.research
	y.purchase+=r.purchase
	y.ration+=int(r.ration)
	y.risk=maxi(y.risk,r.streak)
	y.severe+=int(r.streak>0)
	y.idle+=r.stopped
	y.short_fuel+=r.missing.coal
	y.short_food+=r.missing.food
	if r.veil>y.peak:
		y.peak=r.veil
		y.peak_date=r.month
	if r.season.winter:
		y.winter_months+=1
		y.winter_outlay+=outgoing
		y.winter_buys+=r.purchase
	if r.exposed:y.months_due.append(r.month)
	for key in r.regions:
		var box=r.regions[key].goods
		y.food+=box.food.eaten
		y.coal+=box.coal.eaten+box.coal.worked
		if r.season.winter:y.heat+=box.coal.eaten
		for item in box.values():
			y.released+=item.opened+item.released
			y.bought+=item.bought
	for flow in r.flows:
		if flow.mode=="relief":y.relief+=flow.amount
	for job in r.enterprises.values():
		y.local+=job.paid
		y.civil_blocks+=int(not job.done.is_empty())
	for entry in r.migration:
		y.moved+=entry.amount
		if entry.reason=="外迁":y.refugees+=entry.amount
	y.projects+=r.deliveries.size()
	for row in r.news:
		if row.id=="works":y.projects+=1
	for k in s.repairs:
		if s.repairs[k]==r.month:y.repaired.append(k)
	settlement(s,y)
	if s.result or not winter_ends(c,r.month):return
	y.archive=true
	s.years.append(y)
	s.winters+=1
	s.year=create(r.month+1,r.closing,r.morale)
	settlement(s,s.year)
	if s.winters==c.calendar.review:
		s.flags.review=r.month
		r.news.append({"id":"review","at":"A","text":"供暖季结束，南岸复盘已送达。可继续经营。"})

static func pages(s):
	var years=s.years.duplicate()
	if s.year.months or not years:years.append(s.year)
	return years

static func total(s):
	var all=pages(s)
	var y=all.back().duplicate(true)
	y.start=1
	y.opening=all[0].opening
	for index in range(all.size()-2,-1,-1):
		var leaf=all[index]
		for key in METRICS:y[key]+=leaf[key]
		y.min_morale=mini(y.min_morale,leaf.min_morale)
		y.risk=maxi(y.risk,leaf.risk)
		if leaf.peak>=y.peak:
			y.peak=leaf.peak
			y.peak_date=leaf.peak_date
		y.months_due=leaf.months_due+y.months_due
		y.repaired=leaf.repaired+y.repaired
	return y
