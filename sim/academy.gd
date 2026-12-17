extends RefCounted
## An observation network changes only the resolution of the public outlook.
## This module has no access to future sky draws or the weather generator.
const Net=preload("res://sim/network.gd")
const ORDERS=["study","grant","shelve","program","detach","append","earlier","later","omit"]

static func register(s,c):
	s.academy={"main":"","queue":[],"progress":{},"grant":1,"spent":0,"used":0,"network":[]}
	for key in c.tech:s.academy.progress[key]=0

static func connect_stations(s,c):
	var connected=[]
	if "clock" in s.learned:
		var net=Net.edges(s,c,false)
		for k in c.academy.sites:
			var r=s.regions[k]
			if r.owned and "observatory" in r.built and Net.search(net,"A",k,"supply").ok:connected.append(k)
	s.academy.network=connected
	s.forecast=2 if connected and "joint" in s.learned else int("ephemeris" in s.learned)

static func unmet(s,c,key)->Array:
	var missing=[]
	for prev in c.tech[key].requires:
		if not s.learned.has(prev):missing.append(prev)
	return missing

static func target(s,c,key)->int:
	var discount=c.academy.plate if (s.plates and key=="ephemeris" and (key not in s.learned or s.flags.get("plates",0)<=s.learned[key])) else 0
	return maxi(1,c.tech[key].points-discount)

static func terms(s,c,key,available:=-1)->Dictionary:
	var budget=c.academy.budget[s.academy.grant]
	var points=target(s,c,key)
	var todo=maxi(0,points-s.academy.progress[key])
	var work=todo
	var available_points=s.samples if available<0 else available
	var bonus=available_points
	var months=0
	while work>0:
		var extra=mini(mini(bonus,c.academy.extra),maxi(0,work-budget.rate))
		bonus-=extra
		work-=budget.rate+extra
		months+=1
	return {"price":budget.price,"rate":budget.rate,"total":points,"left":todo,"months":months,"using":available_points-bonus}

static func append_chain(s,c,key,seen,order):
	if key in seen or key in s.learned:return
	seen[key]=true
	for prev in c.tech[key].requires:append_chain(s,c,prev,seen,order)
	order.append(key)

## The selected destination is explicit consent for its unmet prerequisites.
## Preserve an active prerequisite and never allocate the same sample twice.
static func pending(s):
	return [s.academy.main]+s.academy.queue if s.academy.main else []

static func program(s,c,key,keep=false):
	var order=pending(s) if keep else []
	var seen={}
	for id in order:seen[id]=true
	append_chain(s,c,key,seen,order)
	var main=s.academy.main
	if not keep and main and main in order:
		order.erase(main)
		order.push_front(main)
	return estimate(s,c,order)

static func estimate(s,c,order):
	var available=s.samples
	var months=0
	var cost=0
	var names=[]
	var stages=[]
	for id in order:
		var q=terms(s,c,id,available)
		var period=maxi(1,q.months)
		names.append(c.tech[id].name)
		stages.append({"key":id,"months":period,"cost":q.price*q.months,"using":q.using})
		available-=q.using
		months+=period
		cost+=q.price*q.months
	return {"path":order,"stages":stages,"months":months,"cost":cost,"using":s.samples-available,
		"name":" → ".join(names)}

static func revise(s,c,op,key):
	var order=pending(s)
	var i=order.find(key)
	if i<0:return {"error":"该课题未在研究安排中。"}
	if op=="omit":
		if i==0:return {"error":"当前主研请在研究院暂缓。"}
		order.remove_at(i)
	else:
		var j=i+(-1 if op=="earlier" else 1)
		if j<0 or j>=order.size():return {"error":"不能再移动。"}
		order[i]=order[j]
		order[j]=key
	var ready=s.learned.duplicate()
	for id in order:
		for pre in c.tech[id].requires:
			if pre not in ready:return {"error":c.tech[id].name+"需要先完成"+c.tech[pre].name+"。"}
		ready[id]=true
	return {"error":"","title":("撤下" if op=="omit" else "提前" if op=="earlier" else "顺延")+c.tech[key].name,
		"cost":0,"upkeep":0,"months":0,"effect":"","scope":"研究次序","route":estimate(s,c,order)}

static func quote(s,c,op,key,opt):
	var q={"error":"","scope":"研究院","cost":0,"months":0,"upkeep":0,"effect":""}
	match op:
		"earlier","later","omit":return revise(s,c,op,key)
		"program","append":
			if key not in c.tech or key in s.learned:return {"error":"没有待研究的目标。"}
			if op=="append" and (not s.academy.main or key in pending(s)):return {"error":"请在主研之后追加未安排的课题。"}
			var route=program(s,c,key,op=="append")
			if route.path.size()<2:return {"error":"前置已经满足，可直接选择主研。"}
			if route.path==[s.academy.main]+s.academy.queue:return {"error":"已经按此路线研究。"}
			q.title=("接续研究" if op=="append" else "排定研究")+"  ·  "+c.tech[key].name
			q.route=route
			q.effect="按次序逐项主研。每月拨付 %d 镑，资金不足时暂停。可随时中止或改研，已取得的进度保留。"%c.academy.budget[s.academy.grant].price
		"detach":
			if not s.academy.queue:return {"error":"当前没有后续课题。"}
			q.title="撤销后续课题，继续当前研究"
		"study":
			if not key in c.tech:return {"error":"研究院没有这项计划。"}
			if key in s.learned:return {"error":"已掌握这项技术。"}
			if key==s.academy.main:return {"error":"正在主研。"}
			var missing=unmet(s,c,key)
			if missing:return {"error":"需先完成"+"、".join(missing.map(func(id):return c.tech[id].name))+"。"}
			q.title="主研"+c.tech[key].name
			q.effect=c.tech[key].effect
		"grant":
			var idx=opt.get("n",-1)
			if not idx is int or idx<0 or idx>=c.academy.budget.size():return {"error":"无此经费档次。"}
			if idx==s.academy.grant:return {"error":"拨款档次未变。"}
			q.title="科研经费每月 %d 镑"%c.academy.budget[idx].price
		"shelve":
			if not s.academy.main:return {"error":"当前没有主研项目。"}
			q.title="暂缓研究，保留进度"
	return q

static func issue(s,op,key,opt,q):
	var a=s.academy
	match op:
		"program","append","earlier","later","omit":
			a.main=q.route.path[0]
			a.queue=q.route.path.slice(1)
		"study","shelve":
			a.queue=[]
			a.main=key if op=="study" else ""
		"detach":a.queue=[]
		"grant":a.grant=opt.n

static func pay(s,c,report):
	var a=s.academy
	var key=a.main
	report.lab={"key":key,"points":0,"bonus":0,"hold":false,"complete":false}
	if not key:return
	var t=terms(s,c,key)
	if t.left>0 and s.treasury<t.price:
		report.lab.hold=true
		return
	if t.left:
		s.treasury-=t.price
		a.spent+=t.price
		report.research=t.price
		report.lab.points=mini(t.left,t.rate)
		var bonus=mini(c.academy.extra,mini(s.samples,t.left-report.lab.points))
		report.lab.bonus=bonus
		a.used+=bonus
		s.samples-=bonus
		a.progress[key]+=bonus+report.lab.points
	report.lab.complete=a.progress[key]>=t.total

static func finish(s,c,report):
	# Research affects the following month only. The charge and actual work
	# are recorded together before any market purchase of surplus goods.
	var a=s.academy
	var key=a.main
	if not key:return
	if not report.lab.complete and a.progress[key]<target(s,c,key):return
	report.lab.complete=true
	a.main=""
	s.learned[key]=s.month
	a.progress[key]=target(s,c,key)
	var message="研究完成  ·  "+c.tech[key].name
	if a.queue and not s.result:
		a.main=a.queue.pop_front()
		message+="，转研"+c.tech[a.main].name
	report.news.append({"id":"learn","at":"A","text":message})
