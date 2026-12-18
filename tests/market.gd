extends "res://tests/audit.gd"
## A deliberately identical town in each storage comparison. Integration and
## UI tests found it from an untouched new game, without this fixture.
func station(g,k):
	var r=g.s.regions[k]
	r.known=true
	r.reached=true
	r.owned=true
	r.built.camp=1

func white_elm():
	var g=Game.new()
	station(g,"F")
	var r=g.s.regions.F
	r.built.ferry=1
	r.built.farm=1
	r.built.town=1
	r.city=true
	g.s.regions.A.pop-=300
	r.pop=300
	r.civic.jobs=300
	r.civic.homes=300
	return g

func trial(store):
	var g=white_elm()
	if store:
		issue(g,"build",store,"bunker")
		step(g)
		issue(g,"target",store,"coal",{"n":16})
		issue(g,"budget",store,"coal",{"n":32})
		issue(g,"release",store,"coal",{"n":2})
	else:step(g)
	step(g,7)
	var start=g.s.regions[store].reserve.coal if store else 0
	var missed=0
	var stopped=0
	var drawn=0
	for i in 3:
		step(g)
		var r=g.reports[-1]
		check(r.net.fbr.cap==0 and r.net.fb.cap==1,"ice closure")
		missed+=r.regions.F.shortage
		stopped+=r.regions.F.stopped
		drawn+=r.regions.F.goods.coal.released
	print("BF store=",store," before=",start," unmet=",missed," idle=",stopped," drawn=",drawn)
	return [missed,stopped,drawn]

func _initialize():
	var a=trial("F")
	var b=trial("C")
	var d=trial("")
	check(a[0]==0 and a[1]==0 and a[2]>0,"at destination")
	check(b[0]>0 and d[0]>0,"distant or no bank")
	var g=white_elm()
	issue(g,"build","F","granary")
	issue(g,"build","A","granary")
	step(g,2)
	issue(g,"target","F","food",{"n":8})
	step(g,3)
	check(g.s.regions.F.reserve.food==8,"filled")
	issue(g,"transfer","F","food",{"to":"A","n":5,"relief":false})
	check(g.order("open","F","food",{"n":6})!="","can't spend committed amount")
	issue(g,"open","F","food",{"n":3})
	step(g)
	check(g.s.regions.A.reserve.food==5 and g.s.regions.F.reserve.food==0,"one charge for transfer and release")
	issue(g,"transfer","A","food",{"to":"F","n":2})
	issue(g,"revoke","A","food")
	check(not g.s.transfers,"revoked")
	issue(g,"halt","fb")
	issue(g,"halt","fbr")
	check(not g.Net.search(g.preview().net,"F","A").ok,"block all")
	station(g,"L")
	g._notify()
	check(g.Net.search(g.preview().net,"F","A","supply").ok,"detour")
	issue(g,"build","F","depot")
	issue(g,"halt","lf")
	step(g)
	check(g.s.regions.F.job.stall!="" and g.s.regions.F.job.left==2,"blocked contractor")
	issue(g,"halt","lf")
	step(g,2)
	check(g.s.regions.F.built.has("depot"),"resumed")
	issue(g,"build","fb","rail")
	step(g,4)
	issue(g,"halt","fb")
	check(g.preview().net.fb.cap and g.preview().net.fbx.cap,"parallel")
	var h=Game.new()
	step(h,17)
	check(h.preview().net.ac.cap==0,"damaged bridge")
	issue(h,"pontoon","ac")
	step(h)
	check(h.preview().net.ac.cap==h.c.transport.temporary,"army passage")
	issue(h,"build","ac","repair")
	step(h,2)
	print("RECOVERY month=",h.s.month," result=",h.s.result," cut=",h.preview().net.ac.reason," cap=",h.preview().net.ac.cap," work=",h.s.regions.A.job)
	for j in range(17,20):
		var t=h.reports[j]
		print("CRISIS m",t.month," streak=",t.streak," missing=",t.missing," temporary=",t.net.ac.cap," A=",t.regions.A.shortage)
	check(not h.s.result and h.preview().net.ac.cap==h.c.routes.ac.cap,"full recovery")
	stranded()
	finish("MARKET")

func stranded():
	var west=JSON.parse_string(FileAccess.get_file_as_string("res://tests/winter_routes.json")).west
	for kind in ["transfer","industry"]:
		var g=Game.new(41)
		for m in range(1,9):
			for code in west[str(m)]:
				var cmd=g.read_code(code)
				if cmd.op=="found":cmd.opts.n=400
				issue(g,cmd.op,cmd.id,cmd.arg,cmd.opts)
			step(g)
		var f=g.s.regions.F
		check(f.reserve.coal==16 and f.policy.coal.auto==2,"industrial reserve ready")
		var snapshot=g.s.duplicate(true)
		for op in ["budget","release","target"]:
			check(not g.order(op,"F","coal").is_empty() and g.s==snapshot,"missing amount "+op)
		# The first whole ration for 400 residents is due after five months.
		# Open the state bunker for homes through the winter. Close both routes
		# at thaw and request industrial release with no grain at the door.
		issue(g,"focus","F",kind)
		issue(g,"govern","F","take")
		issue(g,"release","F","coal",{"n":1})
		issue(g,"commodity","coal")
		step(g,3)
		issue(g,"halt","fb")
		issue(g,"halt","fbr")
		step(g)
		var bank=f.reserve.coal
		check(f.pop==400 and f.grain_remainder==160000 and not f.stock.food and bank>0,"winter bank before food is due")
		issue(g,"release","F","coal",{"n":2})
		step(g)
		var report=g.reports.back().regions.F
		var coal=report.goods.coal
		check(report.goods.food.missing==1 and not coal.worked and report.stopped==coal.factory and report.stopped>0,"no industrial use without food")
		check(coal.released==coal.basic and coal.released>0 and coal.stock==0 and f.reserve.coal==bank-coal.basic,"release for heating only")
