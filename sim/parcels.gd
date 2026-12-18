extends RefCounted
## Stable lot ids are the only link between the simulation and the 3D survey.
## The polygon never enters a save or a quote. Road access and common edges
## are surveyed facts, never inferred from screen distance.
const People=preload("res://sim/people.gd")
const Net=preload("res://sim/network.gd")
const KINDS=["house","market","store","workshop"]
const ACTIONS=["zone","withdraw","hold","unhold","street","wing","quay"]

static func ids(job)->Array:
	return job.get("extra",{}).get("lots",[])

static func contract(r,id)->Dictionary:
	if id in ids(r.job):return r.job
	if id in ids(r.private_job):return r.private_job
	return {}

static func status(r,id)->String:
	if id in r.lots:return "built"
	var job=contract(r,id)
	if job:return "stalled" if job.stall else "work"
	if id in r.held:return "reserved"
	if id in r.plan:return "plan"
	return "free"

# Between settlements the visual construction changes each day. No execution
# progress, population or revenue is booked before the monthly delivery.
static func scene(g,id,blocked:=false)->Dictionary:
	var s=g.s
	var r=s.regions[id]
	var signed=1
	if ids(r.job) and r.job.left==r.job.span:
		for i in range(g.decisions.size()-1,-1,-1):
			var order=g.decisions[i]
			if order.month!=s.month:break
			if order.id==id and order.op in ["street","wing"]:
				signed=order.day
				break
	return view(r,1 if blocked else s.day,g.c.calendar.days,signed)

static func view(r,day:=1,days:=30,signed:=1)->Dictionary:
	var out={}
	for id in r.plan:out[id]={"state":"plan","kind":r.plan[id],"ratio":0.}
	for id in r.held:out[id]={"state":"reserved","kind":"","ratio":0.}
	for id in r.lots:out[id]={"state":"built","kind":r.lots[id],"ratio":1.}
	for job in [r.job,r.private_job]:
		if not ids(job):continue
		var start=1 if job.private else signed
		var progress=0. if job.stall else maxf(day-start,0.)/maxf(1.,days-start+1.)
		for id in ids(job):
			out[id]={"state":"stalled" if job.stall else "work","kind":job.id,
				"ratio":clampf(1.0-(job.left-progress)/job.span,0.,1.)}
	return out

static func connected(plot,r)->bool:
	if plot.road:return true
	for next in plot.adj:
		if next in r.lots:return true
	return false

static func link_label(c,k,id)->String:
	var p=c.parcels[k][id]
	if p.adj.is_empty():return "尚无支路通达此处。"
	return "先接通%s，也可与临路地一并投资。"%p.ward

# Count components instead of pairs. A fourth edge in a ring saves nothing.
static func groups(plots,r,chosen)->Dictionary:
	var pending={}
	for id in chosen:pending[id]=true
	var count=0
	var missing=[]
	for start in chosen:
		if not pending.erase(start):continue
		count+=1
		var stack=[start]
		var access=false
		while stack:
			var plot=plots[stack.pop_back()]
			if connected(plot,r):access=true
			for neighbor in plot.adj:
				if pending.erase(neighbor):stack.append(neighbor)
		if not access:missing.append(start)
	return {"count":count,"missing":missing}

static func price(c,r,chosen,kind)->Dictionary:
	var spec=c.works[kind]
	var t=c.towns
	var plots=c.parcels[r.id]
	var spread=groups(plots,r,chosen)
	var items=[]
	var total={"homes":0,"need":0,"capacity":0,"tax":0,"coal":0}
	var raw=0
	for id in chosen:
		var plot=plots[id]
		var cost=spec.cost+t.district_fee[plot.zone]
		var effect=People.benefit(c,plot.zone,kind)
		for key in total:total[key]+=effect.get(key,0)
		raw+=cost
		items.append({"lot":id,"cost":cost,"effect":effect})
	var saved=t.shared_road*(chosen.size()-spread.count)
	var surcharge=ceili((raw-saved)*c.markets.poor_surcharge*.01) if r.lack else 0
	var months=spec.months+maxi(0,ceili(float(chosen.size())/t.crew_size)-1)
	var effect=""
	match kind:
		"house":effect="可住 %d 人"%total.homes
		"store":effect="需 %d 人，民仓各增 %d 批"%[total.need,total.capacity]
		"market","workshop":effect="需 %d 人，月税至多 %d 镑"%[total.need,total.tax]
		"wing":effect="国家粮库增容 %d 批"%t.wing
	return {"raw":raw,"cost":raw-saved+surcharge,"saved":saved,"surcharge":surcharge,
		"upkeep":spec.maint,"months":months,"details":items,"total":total,"components":spread.count,
		"missing":spread.missing,"effect":effect,"id":kind,"slot":"lots","extra":{"lots":chosen.duplicate()},
		"title":spec.name+(" × %d"%chosen.size() if chosen.size()>1 else "")}

static func reason(r,id,op)->String:
	match status(r,id):
		"built":return "此处已建成，无法改划。"
		"work","stalled":return "此处已签施工合同。"
		"reserved":
			if op not in ["wing","unhold"]:return "这是公共留地，需先释放。"
		"plan":
			if op=="hold":return "请先撤回已划用途。"
	if op=="unhold" and id not in r.held:return "此处未留作公用。"
	if op=="withdraw" and id not in r.plan:return "此处没有可撤回的用途。"
	if op=="wing" and id not in r.held:return "请先保留分仓所需的河岸。"
	return ""

static func quote(s,c,k,op,kind,opt)->Dictionary:
	var r=s.regions[k]
	var plots=c.parcels.get(k,{})
	var quay=c.towns.quay.get(k,"")
	var source=opt.get("lots",[])
	if op=="quay":
		if not quay:return {"error":"此地没有粮库分仓专用河岸。"}
		source=[quay]
		op="unhold" if quay in r.held else "hold"
	if op=="wing":
		kind="wing"
		if not opt.has("lots"):source=[quay]
	if not source is Array or not source:return {"error":"请先在城里选择地块。"}
	var chosen=[]
	var condition=[]
	for id in source:
		if not id is String or id not in plots:return {"error":"有地块不在本城可用范围内。"}
		if id in chosen:continue
		chosen.append(id)
		condition.append([id,status(r,id),r.plan.get(id,"")])
	if op in ["zone","street"] and kind not in KINDS:return {"error":"请指定有效的用途。"}
	if op=="wing" and (not quay or chosen!=[quay]):return {"error":"分仓须建在白榆湾指定河岸。"}
	var q={"error":"","cost":0,"scope":c.regions[k].name,"at":k,"target":k,"months":0,"upkeep":0,
		"action":op,"lots":chosen,"effect":"","private":false}
	var path=[]
	match op:
		"zone":q.title="划定%s用地 · %d 块"%[c.works[kind].name,chosen.size()]
		"hold":q.title="保留公共用地 · %d 块"%chosen.size()
		"unhold":q.title="释放公共用地 · %d 块"%chosen.size()
		"withdraw":q.title="撤回用地规划 · %d 块"%chosen.size()
		"street","wing":
			q.merge(price(c,r,chosen,kind),true)
			var net=Net.edges(s,c,false)
			var route=Net.search(net,"A",k,"supply")
			q.path=route.get("places",[])
			q.routes=route.get("path",[])
			path=[route.ok,q.routes,q.missing,r.job.get("id",""),r.lack>0]
	q.stamp=JSON.stringify([op,k,kind,condition,r.civic.mode,q.cost,q.months,path]).sha256_text()
	if opt.has("stamp") and opt.stamp!=q.stamp:
		q.error="地块、授权、补给或报价已变，请核对新报价。"
	elif op in ["street","zone","withdraw","wing"] and r.civic.mode=="auto":
		q.error="自治中。切换到指导或接管后可指定用途或投资。"
	if not q.error:
		for id in chosen:
			q.error=reason(r,id,op)
			if q.error:break
	if not q.error and op=="zone":
		var changed=false
		for id in chosen:
			if r.plan.get(id,"")!=kind:changed=true
		if not changed:q.error="这些地块已经划作此用途。"
	if not q.error and op=="wing":
		if "wing" in r.built:q.error="河岸分仓已建成。"
		elif "granary" not in r.built:q.error="请先在白榆湾建成国家粮库。"
		elif r.policy.food.get("idle",false):q.error="请先启用国家粮库。"
	if not q.error and q.months:
		if r.job:q.error="承包商正在%s，尚需 %d 月。"%[r.job.title,r.job.left]
		elif not path[0]:q.error="灯港至此的大宗补给中断。"
		elif q.missing:q.error=link_label(c,k,q.missing[0])
	return q

static func unplan(r,id):
	r.plan.erase(id)
	r.sequence.erase(id)

static func issue(r,kind,q):
	for id in q.lots:
		match q.action:
			"hold":r.held.append(id)
			"unhold":r.held.erase(id)
			"zone":
				if r.plan.get(id,"")!=kind:
					unplan(r,id)
					r.plan[id]=kind
					r.sequence.append(id)
			"street","wing","withdraw":
				unplan(r,id)
				r.held.erase(id)

static func finish(s,r,job):
	if job.id=="wing":r.built.wing=s.month
	var batch=ids(job)
	for id in batch:
		r.lots[id]=job.id
		r.deeds[id]={"private":job.private,"month":s.month,"cost":job.paid,"count":batch.size()}
