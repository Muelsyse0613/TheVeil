extends RefCounted
const Net=preload("res://sim/network.gd")
const Calendar=preload("res://sim/calendar.gd")
const NAMES={"science":"南岸科考队","army":"曙光陆军"}

static func unit() -> Dictionary:
	return {"at":"A","job":{},"cargo":[],"records":[]}

static func quote(s: Dictionary,c: Dictionary,op: String,id: String,arg: String) -> Dictionary:
	var team="science" if op in ["survey","return"] else ("army" if op=="pontoon" else arg)
	if not team in NAMES:return {"error":"请选择科考队或陆军。"}
	var u=s.teams[team]
	var at: String=u.at
	var f=c.field
	if u.job:return {"error":NAMES[team]+"正在执行任务。"}
	var q={"error":"","team":team,"cost":0,"months":1,"upkeep":0,"kit":0,"risk":"",
		"from":at,"to":id,"legs":[],"returning":op=="return","effect":"","path":[]}
	if op=="survey":
		if id!=at:return {"error":"科考队尚未抵达。"}
		if s.regions[at].known:return {"error":"当地已完成勘查。"}
		q.title="调查"+c.regions[id].name
		q.kit=1
		q.cost=f.survey+f.box_cost
		q.effect="核准地形与资源，取回样本。带回灯港后可用于研究。"
		if id=="D":q.effect="探查镜山旧驿，寻找底片。把实物送回灯港才能用于星历推算。"
		q.risk="就地扎营，无需转运"
	elif op=="pontoon":
		if not id in c.routes:return {"error":"线路不存在。"}
		var e=c.routes[id]
		var damaged=(id=="gd" and not "bridge" in s.regions.G.built) or Net.incident(s,c,id)
		if not damaged:return {"error":"此处没有待抢修的断桥。"}
		if not at in [e.a,e.b]:return {"error":"需先让陆军驻扎在桥头。"}
		if s.pontoons.get(id,0)>=s.month:return {"error":"便桥仍在使用。"}
		for district in s.regions.values():
			var work=district.job
			if not work or work.left>1 or work.stall:continue
			if (work.id=="repair" and work.target==id) or (id=="gd" and work.id=="bridge"):
				return {"error":"永久桥本月即可竣工，无需再架便桥。"}
		var duration=c.transport.temporary_months
		if id!="gd":
			var end=Net.incident(s,c,id)
			duration=mini(duration,end.month+end.span-s.month-1)
			if duration<=0:return {"error":"下月铁路即将恢复，无需再架便桥。"}
		q.duration=duration
		q.title="架设临时便桥"
		q.cost=f.bridge
		q.effect="下月起恢复每月 %d 批运力，维持 %d 个月。"%( [mini(e.cap,c.transport.temporary),duration] )
		q.risk="驻地施工，部队本月无法调动"
	else:
		if op=="return":
			id="A"
			q.to=id
		if not id in s.regions:return {"error":"目的地在南岸图幅以外。"}
		if id==at:return {"error":"队伍已在当地。"}
		var route=Net.search(Net.edges(s,c,false),at,id,"army" if team=="army" else "foot")
		if not route.ok:return {"error":"当前无法通行。"}
		q.title=NAMES[team]+"赴"+c.regions[id].name
		q.effect="抵达后可调查、返程或继续前进。途经不改变归属。" if team=="science" else "抵达后就地驻防。遇到断桥时可架设便桥。"
		if team=="science" and id=="A":
			q.title="携资料返回灯港" if u.cargo else "返回灯港"
			q.effect="带回 %d 份样本与调查记录，交由研究院整理。"%u.cargo.size()
		q.months=0
		var hard=false
		var posts=0
		for i in route.path.size():
			var src=route.places[i]
			var dest=route.places[i+1]
			var risky=dest in f.bad_ground and not s.regions[dest].known
			var post=src!="A" and s.regions[src].built.has("camp")
			var days=2 if risky and not post else 1
			if post:posts+=1
			if days==2:hard=true
			q.legs.append({"edge":route.path[i],"from":src,"to":dest,"time":days})
			q.months+=days
		q.path=route.places
		q.kit=maxi(1,q.months+int(Calendar.date(s.month,c).winter)-posts)
		q.cost=(f.march if team=="science" else f.army)+q.kit*f.box_cost
		q.risk="山险，已预留 1 个月绕行" if hard else "沿途有前哨补给" if posts else "可沿旧道通行"
		if team=="army":q.risk+="。只征用当月所在路段，最多 %d 批"%f.load
	return q

static func issue(s: Dictionary,c: Dictionary,op: String,q: Dictionary):
	var u=s.teams[q.team]
	if op in ["move","return"]:
		u.job={"type":"move","index":0,"legs":q.legs.duplicate(true),"rem":q.legs[0].time,
			"left":q.months,"to":q.to,"title":q.title,"stall":""}
	else:u.job={"type":op,"to":q.to,"left":1,"title":q.title,"stall":"","duration":q.get("duration",0)}
	u.records.append({"month":s.month,"text":q.title,"at":u.at})

static func finish(s: Dictionary,c: Dictionary,r: Dictionary):
	for key in s.pontoons.keys():
		if s.pontoons[key]<=s.month:s.pontoons.erase(key)
	for team in NAMES:
		var u=s.teams[team]
		var j=u.job
		if not j:continue
		var k=u.at
		var note=""
		var name=c.regions[k].name
		match j.type:
			"move":
				var leg=j.legs[j.index]
				var actual=Net.passage(r.net,leg)
				if not actual:
					j.stall="水涨断路，原地等待"
					continue
				if actual!=leg.edge:
					u.records.append({"month":s.month,"text":"改经"+c.routes[actual].name,"at":k})
					leg.edge=actual
				j.stall=""
				j.rem-=1
				j.left-=1
				if j.rem>0:continue
				k=leg.to
				u.at=k
				name=c.regions[k].name
				if team=="science":s.regions[k].reached=true
				j.index+=1
				if j.index<j.legs.size():
					j.rem=j.legs[j.index].time
					u.records.append({"month":s.month,"text":"途经"+name,"at":k})
					continue
				note=NAMES[team]+("进驻" if team=="army" else "抵达")+name
				if team=="science" and k=="A" and u.cargo:
					var n: int=u.cargo.size()*c.field.base_points
					s.samples+=n
					note+="，交回 %d 点资料"%n
					if "D" in u.cargo:
						s.plates=true
						s.flags["plates"]=s.month
						note+="与观测底片"
					u.cargo.clear()
			"survey":
				s.regions[k].known=true
				u.cargo.append(k)
				note=name+"已勘明，"+("取得旧底片" if k=="D" else "样本已封箱")
			"pontoon":
				s.pontoons[j.to]=s.month+j.duration
				note=c.routes[j.to].name+"便桥架通"
		u.records.append({"month":s.month,"text":note,"at":k})
		r.news.append({"id":team,"at":k,"text":note})
		u.job={}
