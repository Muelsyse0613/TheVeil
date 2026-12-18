extends RefCounted
## Civil investment uses one contractor per district. Teams never build city
## projects. Maintenance is due from the month after completion.
const Net=preload("res://sim/network.gd")
const Towns=preload("res://sim/towns.gd")
const LINKS=["pave","rail","signal","repair"]
const FREE=["camp","farm","mine","ferry","bridge"]
const STORES={"food":"granary","coal":"bunker"}

static func supply(net: Dictionary,k: String)->Dictionary:
	return Net.search(net,"A",k,"supply")

static func is_route(work: String)->bool:
	return work in LINKS

static func location(c: Dictionary,id: String,work: String)->String:
	if is_route(work):
		if not c.routes.has(id):return ""
		var edge=c.routes[id]
		return edge.b if work=="repair" else (edge.a if edge.b=="A" else edge.b)
	return id if id in c.regions else ""

static func available(s: Dictionary,c: Dictionary,k: String)->Array:
	var r=s.regions[k]
	var list=[]
	if not r.owned:list.append("camp")
	for p in c.regions[k].sites:
		if p!="town" and (r.owned or p in FREE):list.append(p)
	if r.owned:list.append_array(["granary","bunker"])
	if k=="F" and r.city and s.get("elm",{}):list.append("heating")
	return list

static func quote(s: Dictionary,c: Dictionary,id: String,work: String,opt: Dictionary) -> Dictionary:
	if not work in c.works:return {"error":"此项目不在工程清单。"}
	var k=location(c,id,work)
	if not k:return {"error":"找不到工址。"}
	var r=s.regions[k]
	var p=c.works[work]
	if not r.known:return {"error":"请先调查当地。"}
	if r.job:return {"error":c.regions[k].name+"的承包商正在"+r.job.title+"。"}
	if p.has("requires") and not p.requires in s.learned:
		return {"error":"需先研究"+c.tech[p.requires].name+"。"}
	var scope=c.regions[k].name
	var net=Net.edges(s,c,false)
	if is_route(work):
		var base=c.routes[id]
		if not id in net:return {"error":"需先铺设铁路。"}
		if not net[id].held:return {"error":"需先在两端建立常驻据点。"}
		scope=base.name
		var level=s.links.get(id,"")
		match work:
			"pave":
				if base.mode!="road" or level:return {"error":"这条路不能再铺公路。"}
			"rail":
				if base.mode!="road" or not id+"x" in c.routes or (id+"x") in s.links:return {"error":"此处没有空余的铁路走廊。"}
				if base.get("bridge",false) and not s.regions.G.built.has("bridge"):return {"error":"需先永久修复长桥。"}
			"signal":
				if base.mode!="rail" or level=="signal":return {"error":"仅可升级尚无闭塞所的铁路。"}
			"repair":
				if not Net.incident(s,c,id):return {"error":"线路没有受灾。"}
	else:
		if work in r.built:return {"error":"此项已竣工。"}
		if not work in available(s,c,k):return {"error":"当前工址不适用。"}
	var path=supply(net,k)
	if not path.ok:return {"error":"灯港至工址的大宗补给中断。需恢复通道或先建沿途据点。"}
	return budget(s,c,k,id,work,path,scope)

static func budget(s,c,k,id,work,path,scope)->Dictionary:
	var p=c.works[work]
	var r=s.regions[k]
	var surcharge=ceili(p.cost*c.markets.poor_surcharge*.01) if r.lack>0 else 0
	var effect=p.effect
	if not r.owned and work in ["mine","farm","ferry"]:effect+=" 需设立常驻营地纳管后才正式运营。"
	return {"error":"","id":work,"at":k,"target":id,"title":p.name,"scope":scope,
		"cost":p.cost+surcharge,"upkeep":p.maint,"months":p.months,"surcharge":surcharge,
		"effect":effect,"path":path.places,"routes":path.path,"private":false}

static func issue(s: Dictionary,q: Dictionary):
	var job={"id":q.id,"title":q.title,"target":q.target,"left":q.months,"paid":q.cost,"span":q.months,
		"private":q.private,"stall":"","extra":q.get("extra",{}),"slot":q.get("slot",q.id)}
	s.regions[q.at].job=job

static func maintenance(s: Dictionary,c: Dictionary,k: String)->int:
	var r=s.regions[k]
	var value=0
	for p in r.built:
		if p in ["granary","bunker","wing"] and r.policy["coal" if p=="bunker" else "food"].get("idle",false):continue
		if p in c.works:value+=c.works[p].maint
	for edge in s.links:
		var line=c.routes[edge]
		if (line.a if line.b=="A" else line.b)!=k:continue
		if edge in s.halts:continue
		var kind=s.links[edge]
		value+=c.works[kind].maint
		if kind=="signal" and line.has("parallel"):value+=c.works.rail.maint
	if "gauge" in s.learned and k!="A":value=maxi(0,value-1)
	return value

static func complete(s,c,k,job,r):
	var p=job.id
	var land=s.regions[k]
	match p:
		"town","house","market","store","workshop","wing":Towns.complete(s,c,k,job,r)
		"pave","signal":s.links[job.target]=p
		"rail":s.links[job.target+"x"]="rail"
		"repair":
			s.repairs[job.target]=s.month
			s.pontoons.erase(job.target)
		_:
			land.built[p]=s.month
			if p=="camp":land.owned=true
			if p=="bridge":s.pontoons.erase("gd")
	var note=c.regions[k].name+" · "+job.title+"竣工"
	if p in Towns.STREETS:
		r.deliveries[k]={"text":note,"at":k,"name":job.title,"lots":job.extra.lots.duplicate(),"paid":job.paid}
	else:r.news.append({"id":"works","at":k,"text":note})
	land.job={}

static func finish(s,c,r):
	for k in s.regions:
		var work=s.regions[k].job
		if not work:continue
		var path=supply(r.net,k)
		if work.id=="town" and work.extra.source and path.ok:
			path=Net.search(r.net,work.extra.source,k,"supply")
		if not path.ok:
			work.stall="大宗补给中断，等待通路"
			r.stalled.append(k)
			continue
		work.stall=""
		work.left-=1
		if work.left<=0:complete(s,c,k,work,r)
