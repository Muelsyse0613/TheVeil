extends RefCounted
## Reserve policy, freight warrants and the emergency orders are separate
## from investment. No civil stock may go negative to honour a public order.
const People=preload("res://sim/people.gd")
const Net=preload("res://sim/network.gd")
const Works=preload("res://sim/works.gd")
const GOODS=["food","coal"]
const ORDERS=["target","budget","release","open","transfer","revoke","priority","commodity","hire","halt","ration","mothball"]

static func capacity(s,c,k,item)->int:
	var r=s.regions[k]
	if not c.markets.goods[item].store in r.built or r.policy[item].get("idle",false):return 0
	var extra=c.markets.vent if item=="food" and "vent" in s.learned else 0
	if item=="food" and "wing" in r.built:extra+=c.towns.wing
	return c.markets.warehouse+extra

static func civil_capacity(s,c,k,item,staff: Dictionary={})->int:
	var r=s.regions[k]
	var n=c.markets.city_capacity if r.city else c.markets.camp_capacity
	var extra=c.markets.vent if item=="food" and "vent" in s.learned else 0
	if r.civic.kind=="transfer":extra+=c.towns.focus_capacity
	if not staff:staff=People.staff(c,r)
	return n+staff.stores+c.markets.depot*int("depot" in r.built)+extra

static func requested(s,k,item) -> int:
	var committed=0
	for warrant in s.transfers:
		if warrant.src==k and warrant.good==item:committed+=warrant.amount
	return committed

static func quote(s,c,op,id,arg,opt)->Dictionary:
	var q={"title":"","months":0,"upkeep":0,"cost":0,"error":"","effect":"","scope":"调度署"}
	var m=c.markets
	if op in ["hire","halt"]:
		if not c.routes.has(id):return {"error":"无此路段。"}
		var e=Net.edge(s,c,id)
		if not e.exists or not e.held:return {"error":"需先纳管两端并开通线路。"}
		q.scope=c.routes[id].name
		if op=="halt":
			q.title="恢复货运" if id in s.halts else "暂停货运"
			q.effect="本段所有大宗供给按新状态结算，不改变人员通行条件。"
			if id in s.links:
				var copy=s.duplicate(true)
				var at=Works.location(c,id,"rail")
				if id in copy.halts:copy.halts.erase(id)
				else:copy.halts[id]=true
				q.maint_delta=Works.maintenance(copy,c,at)-Works.maintenance(s,c,at)
				q.effect+=" 停运期间免本段增建部分的维护费，每月变化 %+d 镑。"%q.maint_delta
		else:
			if not e.cap:return {"error":"断路或封冻时不能征用。"}
			if id in s.hires:return {"error":"本月已经征用。"}
			q.title="应急征用"
			q.cost=m.requisition
			q.effect="本月临时增派车船，运力增加 %d 批。期满自动撤回。"%m.boost
	elif op=="ration":
		q.title="解除紧急配给" if s.ration else "实行紧急配给"
		q.effect="紧急配给将压低居民口粮，每月损失 %d 点民心。"%c.economy.ration_loss
	elif op=="priority":
		if id and (id not in s.regions or not s.regions[id].owned):return {"error":"只能优先保障本国地区。"}
		if s.priority==id:return {"error":"调度顺序未变。"}
		q.title="优先保障"+c.regions[id].name if id else "恢复常规顺序"
	elif op=="commodity":
		if not id in GOODS or s.first==id:return {"error":"货序未变。"}
		q.title=m.goods[id].name+"优先"
	else:
		if not id in s.regions or not s.regions[id].owned or not arg in GOODS:return {"error":"无法在此处办理收储。"}
		var r=s.regions[id]
		var cap=capacity(s,c,id,arg)
		var store=m.goods[arg].store
		var closed=r.policy[arg].get("idle",false)
		if op=="mothball":
			if not store in r.built:return {"error":"需要已经建成的国家仓库。"}
			if arg=="food" and r.job.get("id","")=="wing":return {"error":"粮库正在扩建。"}
			if r.reserve[arg]:return {"error":"仓里还有储备，需先开仓或调出。"}
			for w in s.transfers:
				if w.dest==id and w.good==arg and not w.relief:return {"error":"已有调拨单要求本库收货。"}
			var copy=s.duplicate(true)
			copy.regions[id].policy[arg].idle=not closed
			q.maint_delta=Works.maintenance(copy,c,id)-Works.maintenance(s,c,id)
			q.scope=c.regions[id].name+"  /  "+c.works[store].name
			q.title=("启用" if closed else "封存")+c.works[store].name
			q.effect="本月起按原定目标收储，恢复仓库维护。" if closed else "停收国储，停止支付本库维护费。保留目标和预算，随时可重新启用。当地民间交易照常进行。"
			q.effect+=" 本月维护开支变化 %+d 镑。"%q.maint_delta
			return q
		if closed:return {"error":"国储仓库已封存，请先启用。"}
		if not cap:return {"error":"需先建造"+c.works[m.goods[arg].store].name+"。"}
		var amount=opt.get("n",0 if op=="revoke" else null)
		if not amount is int:return {"error":"数量须为整数。"}
		var policy=r.policy[arg]
		q.scope=c.regions[id].name+"  /  "+c.works[m.goods[arg].store].name
		var free=r.reserve[arg]-requested(s,id,arg)
		match op:
			"target":
				if not amount in m.targets or amount>cap or amount==policy.target:return {"error":"目标不变或超过库容。"}
				q.title="储备目标改为 %d 批"%amount
			"budget":
				if not amount in m.limits or amount==policy.budget:return {"error":"收储预算未变。"}
				q.title="每月收储上限 %d 镑"%amount
			"release":
				if amount not in [0,1,2] or amount==policy.auto:return {"error":"开仓授权未变。"}
				q.title="开仓授权  ·  "+m.release[amount]
			"open":
				if amount<=0 or amount>free:return {"error":"这批货已调出或库存不足。"}
				if r.stock[arg]+amount>civil_capacity(s,c,id,arg):return {"error":"当地民间仓容不足。"}
				q.title="就地开仓 %d 批"%amount
				q.effect="转入本地民用库存，当月即可消费。国储相应扣减，余量可流通。"
			"transfer":
				var to=opt.get("to","")
				var relief=opt.get("relief",true)
				if not to is String or not to in s.regions or not s.regions[to].owned or to==id or not relief is bool:return {"error":"请选择另一处已纳管地区。"}
				if not relief and not capacity(s,c,to,arg):return {"error":"目的地没有对应的国家仓库。"}
				if amount<1 or amount>free:return {"error":"可用国储不足。"}
				var route=Net.search(Net.edges(s,c),id,to)
				if not route.ok:return {"error":"至当地没有可用的大宗货运通道。"}
				q.title="调拨 %d 批%s"%[amount,m.goods[arg].short]
				q.effect="发往%s%s。月末按实际运力扣货，未发出的货留在原库，本次调令随后失效。"%[c.regions[to].name,"直接救济" if relief else "国家仓库"]
				q.path=route.places
				q.warrant={"src":id,"dest":to,"amount":amount,"good":arg,"relief":relief}
			"revoke":
				if not requested(s,id,arg):return {"error":"本库没有调令。"}
				q.title="撤回本库调令"
			_:return {"error":"无此授权。"}
	return q

static func issue(s,op,id,arg,opt,q):
	match op:
		"priority":s.priority=id
		"commodity":s.first=id
		"ration":s.ration=not s.ration
		"halt":
			if s.halts.has(id):s.halts.erase(id)
			else:s.halts[id]=true
		"hire":s.hires[id]=true
		"mothball":
			var policy=s.regions[id].policy[arg]
			if policy.get("idle",false):policy.erase("idle")
			else:policy.idle=true
		"transfer":s.transfers.append(q.warrant)
		"revoke":
			for i in range(s.transfers.size()-1,-1,-1):
				if s.transfers[i].src==id and s.transfers[i].good==arg:s.transfers.remove_at(i)
		"open":
			var r=s.regions[id]
			r.reserve[arg]-=opt.n
			r.stock[arg]+=opt.n
			r.opened[arg]+=opt.n
		_:
			s.regions[id].policy[arg]["auto" if op=="release" else op]=opt.n
