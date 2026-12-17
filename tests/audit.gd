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

func audit(g,report):
	var r=report
	var goods=["food","coal"]
	var counts={}
	var spent=0
	var purchase=0
	var inout={}
	var tax=0
	trace="m%d"%r.month
	for key in r.net:counts[key]=0
	for e in r.expenses:spent+=e.cost
	for id in r.regions:
		inout[id]={"food":0,"coal":0}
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
			check(b.basic==b.eaten+b.missing and b.factory==b.worked+b.stopped,"physical uses")
			check(b.cost<=g.s.regions[k].policy[item].budget,"procurement limit")
	check(tax==r.tax and spent==r.cost and purchase==r.purchase,"categories")
	check(r.closing==r.opening+r.tax-r.base-r.maint-r.cost-r.purchase-r.research,"treasury")
	check(r.closing==g.s.treasury,"payment timing")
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
		audit(g,plan)

func finish(label):
	print("%s months=%d checks=%d errors=%d"%[label,months,n,errors])
	quit(int(errors>0))
