extends RefCounted
## Order of operations is material. First the government freight warrants,
## then households, industry, small commercial buffers and finally purchasing.
## A transfer is a movement between two stocks, never a second production.
const Net=preload("res://sim/network.gd")
const Dispatch=preload("res://sim/dispatch.gd")

static func send(r,kind,src,dest,item,n,path,price=0):
	if n<=0:return
	Net.use(path,r.net,n)
	if kind not in ["relief","warehouse"]:r.regions[src].goods[item].sold+=n
	r.flows.append({"mode":kind,"src":src,"dest":dest,"good":item,"amount":n,"path":path,"cost":n*price})
	if src!=dest:
		r.regions[src].goods[item].outbound+=n
		r.regions[dest].goods[item].inbound+=n

static func warrant(s,c,r,w):
	var source=s.regions[w.src]
	var dest=s.regions[w.dest]
	var key=w.good
	var cap=r.regions[w.dest].goods[key].capacity if w.relief else Dispatch.capacity(s,c,w.dest,key)
	var receive=dest.stock if w.relief else dest.reserve
	var amount=mini(mini(w.amount,source.reserve[key]),cap-receive[key])
	var filled=0
	while amount>0:
		var route=Net.search(r.net,w.src,w.dest)
		if not route.ok:break
		var n=mini(amount,Net.room(route.path,r.net))
		if not n:break
		source.reserve[key]-=n
		receive[key]+=n
		send(r,"relief" if w.relief else "warehouse",w.src,w.dest,key,n,route.path)
		r.regions[w.src].goods[key].despatched+=n
		r.regions[w.dest].goods[key].received+=n
		filled+=n
		amount-=n
	r.warrants.append({"src":w.src,"dest":w.dest,"good":key,"ordered":w.amount,"filled":filled})

static func price(stock: int,need: int)->int:
	if stock<need:return 2
	if stock>=2*maxi(need,2):return 0
	return 1

static func offer(s,c,r,id,k,amount,purchase=false):
	var options=[]
	for src in r.regions:
		if id==src and not purchase:continue
		var a=s.regions[src]
		var bill=r.regions[src].goods[k]
		var available=a.stock[k]-bill.keep
		if available<1:continue
		var route=Net.search(r.net,src,id)
		if not route.ok:continue
		var fee=ceili(route.cost/float(c.markets.travel_cost))
		var unit=c.markets.goods[k].prices[bill.price]+fee
		var score=unit*100+route.cost if purchase else route.cost*10+bill.price
		options.append({"src":src,"path":route.path,"price":unit,"score":score,
			"max":mini(amount,mini(available,Net.room(route.path,r.net)))})
	if not options:return {}
	var best=options[0]
	for o in options:
		if o.score<best.score:best=o
	return best

static func exchange(s,c,r,id,k,goal,stage):
	var here=s.regions[id]
	while here.stock[k]<goal:
		var o=offer(s,c,r,id,k,goal-here.stock[k])
		if not o or o.max<=0:break
		s.regions[o.src].stock[k]-=o.max
		here.stock[k]+=o.max
		send(r,stage,o.src,id,k,o.max,o.path)

static func unseal(here,bill,k,auth):
	if here.policy[k].auto<auth:return
	var target=bill.basic if auth==1 else bill.basic+bill.factory
	var extra=mini(here.reserve[k],maxi(0,target-here.stock[k]))
	bill.released+=extra
	here.stock[k]+=extra
	here.reserve[k]-=extra

static func purchase(s,c,r,id,k):
	var land=s.regions[id]
	var policy=land.policy[k]
	var bill=r.regions[id].goods[k]
	# Never re-purchase goods just distributed to the public this month.
	if bill.released or bill.opened or bill.missing or bill.stopped or bill.received:return
	var goal=mini(policy.target,Dispatch.capacity(s,c,id,k))
	var budget=mini(policy.budget,s.treasury)
	while land.reserve[k]<goal and budget>0:
		var o=offer(s,c,r,id,k,goal-land.reserve[k],true)
		if not o:break
		var n=mini(o.max,floori(budget/float(o.price)))
		if n<=0:break
		var cost=n*o.price
		send(r,"buy",o.src,id,k,n,o.path,o.price)
		s.regions[o.src].stock[k]-=n
		s.treasury-=cost
		budget-=cost
		land.reserve[k]+=n
		bill.bought+=n
		bill.cost+=cost
		r.purchase+=cost

static func run(s,c,r):
	var order=r.regions.keys()
	if s.priority in order:
		order.erase(s.priority)
		order.push_front(s.priority)
	var goods=["food","coal"] if s.first=="food" else ["coal","food"]
	for w in s.transfers:warrant(s,c,r,w)
	s.transfers=[]
	for stage in ["household","factory","buffer"]:
		for k in goods:
			for id in order:
				var bill=r.regions[id].goods[k]
				var here=s.regions[id]
				var goal=bill.basic
				if stage!="household":goal+=bill.factory
				if stage=="buffer":goal+=bill.buffer
				exchange(s,c,r,id,k,goal,stage)
				if stage!="buffer":
					# A works cannot fire its boiler without fed workers. A
					# coal-first order may already have used the last wagon.
					if stage=="factory" and k=="coal":
						if here.stock.food<r.regions[id].goods.food.basic:continue
					unseal(here,bill,k,1 if stage=="household" else 2)
	for id in order:
		var land=s.regions[id]
		var local=r.regions[id]
		for k in goods:
			var bill=local.goods[k]
			bill.price=price(land.stock[k],bill.basic+bill.factory)
			bill.eaten=mini(land.stock[k],bill.basic)
			bill.missing=bill.basic-bill.eaten
			land.stock[k]-=bill.eaten
			local.shortage+=bill.missing
			r.missing[k]+=bill.missing
		for k in goods:
			var bill=local.goods[k]
			var factory=mini(land.stock[k],bill.factory)
			if local.shortage:factory=0
			bill.worked=factory
			bill.stopped=bill.factory-factory
			land.stock[k]-=factory
			bill.keep=bill.buffer
			local.stopped+=bill.stopped
			land.prices[k]=bill.price
	for k in goods:
		for id in order:purchase(s,c,r,id,k)
	for id in order:
		var land=s.regions[id]
		for k in goods:
			var bill=r.regions[id].goods[k]
			# Staff loss can close a receiving bay, never destroy its old cargo.
			# Draw existing lots first so that no new delivery refills a closed bay.
			var held=bill.start+bill.opened-bill.sold-bill.eaten-bill.worked
			bill.spoiled=maxi(0,land.stock[k]-maxi(bill.capacity,held))
			land.stock[k]-=bill.spoiled
			bill.stock=land.stock[k]
			bill.reserve=land.reserve[k]
			land.opened[k]=0
