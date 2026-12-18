extends "res://tests/audit.gd"
## T02–07, including a chartered town built by ordinary orders. Tests that
## manipulate funds or lack to check an exact bound never enter the archive.
const Parcels=preload("res://sim/parcels.gd")
const Primer=preload("res://sim/primer.gd")
const Archive=preload("res://sim/archive.gd")
const Dispatch=preload("res://sim/dispatch.gd")
const Towns=preload("res://sim/towns.gd")
const VIEW={"area":"F","previous":"A","selection":"","poses":{}}
const OPTIONS={"light":"auto","skin":"field","scale":1.,"muted":true,"guide":true,"auto_pause":false,"labels":true,"reflections":true}
var store

func elm():
	var g=Game.new()
	check(not Primer.exercise(g),"normal survey, camp, town")
	check(g.s.regions.F.pop==300 and g.s.regions.A.pop==19700,"real residents")
	check(Towns.count(g.s)==34000,"national census")
	g.auto_pause=false
	return g

func quote_test():
	var g=elm()
	var pair=["W01","W02"]
	for row in [[pair,14,2],[["W01","W03"],16,2],[["W01","W02","W04","W05"],26,3],
			[["W01","W02","W01"],14,2],[["W01","W02","W03","W04","W05","W06"],38,3]]:
		var q=g.quote("street","F","house",{"lots":row[0]})
		check(not q.error and q.cost==row[1] and q.months==row[2],"edge discount "+str(row[0]))
		check(q.total.homes==240*q.lots.size(),"real homes")
	var separate=g.quote("street","F","house",{"lots":["W04"]})
	check(separate.error and separate.missing==["W04"],"road needed")
	check(not g.quote("zone","F","house",{"lots":["W04"]}).error,"can schedule future service")
	var before=g.s.duplicate(true)
	for ids in [[],["W01",1],["W01","Z03"],[{}],"W01","",null]:
		check(g.order("street","F","house",{"lots":ids})!="","malformed or mixed refused")
		check(g.s==before,"no partial order")
	var q=g.quote("street","F","house",{"lots":pair})
	g.s.regions.F.lack=1
	var scarcity=g.quote("street","F","house",{"lots":pair})
	check(scarcity.cost==18 and scarcity.surcharge==4,"one rounded surcharge")
	check(g.order("street","F","house",{"lots":pair,"stamp":q.stamp})!="","reject stale price")
	g.s.regions.F.lack=0
	g.s.treasury=13
	var opt={"lots":pair,"stamp":q.stamp}
	check(g.order("street","F","house",opt).contains("1 镑"),"exact funding gap")
	check(g.s.treasury==13 and not g.s.regions.F.job,"no partial debit")
	issue(g,"zone","F","house",{"lots":pair})
	check(g.s.treasury==13 and g.s.regions.F.sequence==pair,"plan can be made")
	g.s.treasury=14
	check(g.order("street","F","house",opt)!="","status changed")
	opt.stamp=g.quote("street","F","house",{"lots":pair}).stamp
	issue(g,"street","F","house",opt)
	check(g.s.treasury==0 and g.s.regions.F.job.extra.lots==pair and not g.s.regions.F.plan,"exact expense and ids")
	check(g.order("street","F","house",opt)!="" and g.s.treasury==0,"reject repeated confirmation")
	check(g.order("zone","F","store",{"lots":["W01","W03"]})!="" and not g.s.regions.F.plan,"mixed action atomic")

func archive_copy(g,slot):
	var err=store.save(slot,g,VIEW,OPTIONS)
	check(err=="","save "+slot+" "+err)
	var fork=Game.new()
	var result=store.restore(slot,fork)
	check(not result.error and fork.paused,"restore "+slot)
	check(fork.s==g.s and fork.decisions==g.decisions and fork.reports==g.reports,"replayed "+slot)
	check(fork.preview()==g.preview(),"forecast after load "+slot)
	return fork

func autonomy():
	var g=elm()
	var f=g.s.regions.F
	issue(g,"hold","F","",{"lots":["R01"]})
	issue(g,"zone","F","market",{"lots":["E01"]})
	issue(g,"zone","F","house",{"lots":["W04","W02","W01"]})
	check(g.s.spent==0 and f.civic.purse==4,"no public or private money in draft")
	archive_copy(g,"plan")
	step(g)
	check(not f.private_job and f.civic.purse<8,"save up")
	step(g)
	var job=f.private_job
	check(job and job.extra.lots==["W02"] and job.paid==8,"skip demand and road blocks in stable order")
	check(f.civic.spent==8 and f.civic.purse==0,"one local debit")
	var stale=g.quote("street","F","store",{"lots":["W01"]})
	issue(g,"govern","F","take")
	check(g.order("street","F","store",{"lots":["W01"],"stamp":stale.stamp})!="","authorization changed")
	check(g.order("street","F","house",{"lots":["W01","W02"]})!="","cannot steal a private job")
	issue(g,"street","F","house",{"lots":["W01"]})
	var cash=g.s.treasury
	issue(g,"govern","F","auto")
	check(f.job and f.private_job and g.s.treasury==cash and f.civic.spent==8,"independent contractors")
	check(g.order("zone","F","store",{"lots":["W04"]})!="","zoning needs permission")
	issue(g,"hold","F","",{"lots":["W03"]})
	issue(g,"unhold","F","",{"lots":["W03"]})
	var second=archive_copy(g,"both")
	issue(g,"govern","F","take")
	issue(second,"govern","F","take")
	step(g,2)
	step(second,2)
	check(g.s==second.s and g.reports==second.reports,"same settlement after restore")
	check(f.lots.get("W01")=="house" and f.lots.get("W02")=="house" and f.civic.spent==8,"no repeated debit")
	check(f.deeds.W02.private and not f.deeds.W01.private and not f.private_job,"payer recorded")
	check("R01" in f.held and f.sequence==["E01","W04"],"preserve plans")
	issue(g,"zone","F","workshop",{"lots":["W04"]})
	issue(g,"withdraw","F","",{"lots":["E01"]})
	check(f.sequence==["W04"] and f.plan.W04=="workshop","explicit editing")

func raising():
	var g=elm()
	for i in 22:g.advance_day()
	var f=g.s.regions.F
	issue(g,"street","F","house",{"lots":["W01","W02"]})
	check(Parcels.scene(g,"F").W01.ratio==0.,"a permit on day 23 still starts with digging")
	var paid=g.s.treasury
	for i in 7:g.advance_day()
	var frame=Parcels.scene(g,"F")
	check(is_equal_approx(frame.W01.ratio,.4375) and frame.W02==frame.W01,"remaining days of the signing month")
	check(g.s.treasury==paid and f.job.left==2 and not f.lots,"the daily view is not billed")
	var restored=archive_copy(g,"month_end")
	check(Parcels.scene(restored,"F")==frame,"restore partial masonry")
	step(g)
	check(Parcels.scene(g,"F").W01.ratio==.5 and f.job.left==1,"a calendar month")
	for i in 9:g.advance_day()
	var roof=Parcels.scene(g,"F")
	check(is_equal_approx(roof.W01.ratio,.65),"roofing exactly on day 10")
	check(not f.lots and f.pop==300,"no early deed or tenants")
	restored=archive_copy(g,"rafters")
	check(Parcels.scene(restored,"F")==roof,"restore trusses")
	step(g)
	step(restored)
	check(g.s==restored.s and f.pop==400 and f.lots.size()==2,"one delivery after reload")
	var last=elm()
	for i in 29:last.advance_day()
	issue(last,"street","F","house",{"lots":["W01"]})
	check(Parcels.scene(last,"F").W01.ratio==0.,"last day is not a complete shell")

func wing():
	var g=elm()
	var f=g.s.regions.F
	issue(g,"hold","F","",{"lots":["R01"]})
	check(g.order("street","F","store",{"lots":["R01"]})!="","reserved from ordinary business")
	check(g.order("wing","F")!="","no granary yet")
	issue(g,"build","F","granary")
	step(g,2)
	check(f.private_job and "R01" not in f.private_job.extra.lots,"local bypass")
	issue(g,"mothball","F","food")
	check(g.order("wing","F")!="","must operate parent")
	issue(g,"mothball","F","food")
	var a=Dispatch.civil_capacity(g.s,g.c,"F","food")
	var b=Dispatch.capacity(g.s,g.c,"F","food")
	issue(g,"wing","F")
	var paid=f.job.paid
	issue(g,"halt","fb")
	issue(g,"halt","fbr")
	step(g)
	check(f.job and f.job.stall and f.job.left==1 and f.private_job.stall,"parallel stoppage")
	var still=Parcels.scene(g,"F")
	for i in 23:g.advance_day()
	check(still==Parcels.scene(g,"F"),"no framing during a supply interruption")
	var second=archive_copy(g,"blocked")
	check(still==Parcels.scene(second,"F"),"restored stalled sites")
	for w in [g,second]:
		issue(w,"halt","fb")
		step(w)
		check(w.reports.back().cost==0,"no second payment when reconnected")
	check(g.s==second.s and g.reports==second.reports,"rescue replay")
	check(f.lots.get("R01")=="wing" and not f.held and f.deeds.R01.cost==paid,"specific deed")
	check(Dispatch.capacity(g.s,g.c,"F","food")==b+8 and Dispatch.civil_capacity(g.s,g.c,"F","food")==a,"state only")
	check(g.order("wing","F")!="","no duplication")
	check(g.order("hold","F","",{"lots":["R01"]})!="","no re-reservation")

func _initialize():
	store=Archive.new("res://.work/south/tests/parcels-"+str(Time.get_ticks_usec()))
	quote_test()
	autonomy()
	raising()
	wing()
	finish("PARCELS")
