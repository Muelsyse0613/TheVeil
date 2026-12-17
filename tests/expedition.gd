extends SceneTree
const Game=preload("res://sim/game.gd")
var n=0
var errors=0

func check(ok,label):
	n+=1
	if not ok:
		printerr("FAIL ",label)
		errors+=1

func _initialize():
	var g=Game.new()
	check(g.places("owned")==["A","B","C"] and g.c.regions.size()==12,"territory")
	var full=g.preview().net.ac.cap
	for k in g.s.regions:
		if k!="A":check(not g.quote("move",k,"science").error,"route "+k)
	var offer=g.quote("move","D","science")
	check(offer.path==["A","G","D"] and offer.months==3,"old post road")
	check(not g.order("move","D","science"),"send survey")
	check(not g.order("move","G","army"),"send army")
	var copy=g.s.duplicate(true)
	check(g.order("move","B","army")!="" and g.s==copy,"busy invalid")
	var r=g.preview()
	check(g.s==copy,"forecast read only")
	check(r.net.ac.army==0 and r.net.ag.army==2 and r.net.ac.cap==full,"only travelled edge")
	g.skip_month()
	check(r==g.reports.back(),"single calculation")
	check(g.s.teams.science.at=="G" and not g.s.regions.G.owned and not g.s.regions.G.known,"passage")
	check(g.s.teams.army.at=="G","garrison")
	check(not g.order("pontoon","gd"),"army repair")
	g.skip_month()
	check(g.s.pontoons.gd>g.s.month,"bridge")
	g.skip_month()
	check(g.s.teams.science.at=="D" and not g.s.regions.D.known,"arrive")
	check(not g.order("survey","D"),"investigation")
	g.skip_month()
	check(g.s.regions.D.known and not g.s.regions.D.owned and not g.s.plates,"know vs own")
	check(g.s.teams.science.cargo==["D"] and not g.s.samples,"samples in transit")
	check(not g.order("return"),"send home")
	for i in 2:g.skip_month()
	check(g.s.teams.science.at=="A" and g.s.plates and g.s.samples>=0,"photo recovered")
	check(g.s.teams.science.cargo.is_empty() and g.s.teams.army.records.size()>=4,"history")
	for step in g.reports:
		check(step.net.ac.army==0 and step.net.ac.cap==full,"no hidden deduction")
	check(not ("wire" in g.s or "contract" in g.s or "exchanges" in g.s),"no old rules")
	print("EXPEDITION checks=%d errors=%d"%[n,errors])
	quit(int(errors>0))
