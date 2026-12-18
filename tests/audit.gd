extends SceneTree
## Assertions independent of the balancing constants. Inspect each shipment
## on its real edges and reconstruct money and physical movements on both ends.
const Game=preload("res://sim/game.gd")
var n=0
var errors=0
var months=0
var trace=""

func check(ok,label):
	n+=1
	if not ok:
		errors+=1
		if errors<14:printerr("FAIL ",trace," ",label)

func issue(g,op,k="",arg="",opts={}):
	var err=g.order(op,k,arg,opts)
	check(err.is_empty(),"%s %d %s %s %s"%( [op,g.s.month,k,arg,err] ))

func audit_households(g,r,before):
	var census={}
	var residents=0
	var m=g.c.markets
	for id in r.regions:
		var zone=r.regions[id]
		var old=before.regions[id]
		var after=g.s.regions[id]
		var people=zone.pop
		census[id]=people
		residents+=people
		check(people==old.pop,"reported population precedes handover "+id)
		var a=zone.staff
		var able=floori(people*g.c.people.labor_percent/100.0)
		check(a.workers==maxi(0,able-a.deployed-a.sick),"available workforce "+id)
		check(a.employed+a.jobless==a.workers and a.employed+a.shortage==a.jobs,"employment totals "+id)
		check(a.lots.size()==old.lots.size(),"only delivered buildings "+id)
		var hired=mini(a.base,a.workers)
		var jobs=a.base
		var occupied=mini(people,old.civic.homes)
		var homes=old.civic.homes
		var taxes=0
		var fuel=0
		var used=0
		var stores=0
		var ids=old.lots.keys()
		ids.sort()
		for key in ids:
			var lot=a.lots[key]
			check(lot.kind==old.lots[key] and lot.filled==mini(lot.need,a.workers-hired),"priority "+key)
			check(lot.occupied==mini(lot.homes,people-occupied),"housing "+key)
			check(lot.worked>=0 and lot.worked<=lot.request and lot.request<=lot.coal,"coal allocation "+key)
			check(lot.tax>=0 and lot.tax<=lot.max_tax and lot.capacity<=lot.max_capacity,"lot yield "+key)
			if lot.kind=="workshop":
				var fraction=0.0 if zone.shortage else minf(float(lot.filled)/lot.need,float(lot.worked)/lot.coal)
				check(lot.output==floori(100*fraction+1e-8) and lot.tax==floori(lot.max_tax*fraction+1e-8),"workshop yield "+key)
			elif lot.kind=="store":
				check(lot.capacity==floori(float(lot.max_capacity*lot.filled)/lot.need),"staffed warehouse "+key)
			hired+=lot.filled
			jobs+=lot.need
			occupied+=lot.occupied
			homes+=lot.homes
			taxes+=lot.tax
			fuel+=lot.request
			used+=lot.worked
			stores+=lot.capacity
		check(hired==a.employed and jobs==a.jobs,"job roll "+id)
		check(homes==a.homes and occupied==mini(homes,people),"residence roll "+id)
		check(taxes==a.tax and taxes<=zone.tax and stores==a.stores,"civic income and storage "+id)
		check(fuel==a.fuel and used==a.worked and used==(0 if zone.get("heating",{}).get("curtail",false) else maxi(0,fuel-zone.goods.coal.stopped)),"industrial allocation "+id)
		var scale=m.grain_people*100
		var units=old.grain_remainder+people*(100-m.ration_cut if r.ration else 100)
		var civilian=zone.goods.food.basic if people else 0
		check(0<=after.grain_remainder and after.grain_remainder<scale,"bounded carry "+id)
		check(units==civilian*scale+after.grain_remainder,"fixed point grain "+id)
		if not people:check(zone.goods.food.basic==m.camp_food,"camp provisions "+id)
	for move in r.migration:
		check(move.amount>0 and move.from!=move.to and census[move.from]>=move.amount,"real households")
		if move.reason!="建城":check(move.amount<=g.c.people.monthly,"monthly passenger limit")
		census[move.from]-=move.amount
		census[move.to]+=move.amount
	for id in census:
		var district=g.s.regions[id]
		check(district.pop==census[id] and district.pop>=district.reserved,"remaining households "+id)
	check(residents==r.population and residents==g.Towns.count(g.s),"national population conservation")

func audit(g,report,before):
	var r=report
	var goods=["food","coal"]
	var counts={}
	var spent=0
	var purchase=0
	var inout={}
	var sold={}
	var tax=0
	trace="m%d"%r.month
	for key in r.net:counts[key]=0
	for e in r.expenses:spent+=e.cost
	for id in r.regions:
		inout[id]={"food":0,"coal":0}
		sold[id]={"food":0,"coal":0}
	for flow in r.flows:
		var at=flow.src
		check(flow.amount>0,"positive consignment")
		for key in flow.path:
			var leg=r.net[key]
			check(at in [leg.a,leg.b] and leg.held and leg.cap,"contiguous links")
			at=g.Net.other(leg,at)
			counts[key]+=flow.amount
		check(at==flow.dest,"cargo destination")
		inout[flow.src][flow.good]-=flow.amount
		inout[flow.dest][flow.good]+=flow.amount
		if flow.mode not in ["relief","warehouse"]:sold[flow.src][flow.good]+=flow.amount
		purchase+=flow.cost
	for key in r.net:
		var e=r.net[key]
		check(e.used<=e.cap and e.used>=0 and counts[key]+e.army==e.used,"capacity "+key)
	for k in r.regions:
		var zone=r.regions[k]
		tax+=zone.tax
		for item in goods:
			var b=zone.goods[item]
			var start=b.start+b.bank+b.produced+inout[k][item]
			check(b.start>=0 and b.stock>=0 and b.reserve>=0 and b.bank>=0,"nonnegative "+k+item)
			check(start==b.eaten+b.worked+b.stock+b.reserve+b.spoiled,"private+reserve conservation "+k+item)
			check(b.inbound-b.outbound==inout[k][item],"actual net flows "+k+item)
			check(b.sold==sold[k][item],"civil sales "+k+item)
			var kept=maxi(0,b.start+b.opened-b.eaten-b.worked-b.sold)
			check(b.stock<=maxi(kept,b.capacity) and b.stock>=kept,"preserve old lots, cap new intake "+k+item)
			check(b.basic==b.eaten+b.missing and b.factory==b.worked+b.stopped,"physical uses")
			check(b.cost<=g.s.regions[k].policy[item].budget,"procurement limit")
	check(tax==r.tax and spent==r.cost and purchase==r.purchase,"categories")
	check(r.closing==r.opening+r.tax-r.base-r.maint-r.cost-r.purchase-r.research,"treasury")
	check(r.closing==g.s.treasury,"payment timing")
	audit_households(g,r,before)
	months+=1

func step(g,count=1):
	for _i in count:
		if g.s.result:
			check(false,"early collapse")
			return
		var before=g.s.duplicate(true)
		var plan=g.preview()
		check(g.s==before,"projection mutation")
		g.skip_month()
		check(g.reports.back()==plan,"same projection")
		audit(g,plan,before)

func finish(label):
	print("%s months=%d checks=%d errors=%d"%[label,months,n,errors])
	quit(int(errors>0))
