extends RefCounted
## Town charter and borough register. Display the same offers used by order().
const C=preload("res://sim/towns.gd")
const Net=preload("res://sim/network.gd")
const KINDS=["farm","industry","transfer"]
const SHORT={"house":"住宅","market":"商栈","store":"仓街","wing":"粮库"}

static func entry(u,k):
	var r=u.s.regions[k]
	if not r.owned or not k in u.c.towns.sites:return
	var title="设市规划"
	if r.city:title="市政厅     ·     "+u.c.towns.modes[r.civic.mode]
	elif r.job.get("id","")=="town":title="市政厅营建中"
	elif k=="C":title="谷底设镇申请" if r.civic.petition else "谷底聚落"
	u.btn("city/"+k,title,not r.city)

static func paint(u,k):
	var r=u.s.regions[k]
	var name=u.game.region_name(k)
	u.eyebrow="南岸市政厅  /  "+name
	if not r.city:
		if r.job.get("id","")=="town":
			u.heading=name+"新镇"
			u.section("营建中的市街")
			u.row("预计交付","还需 %d 个月"%r.job.left)
			u.gauge(r.job.span-r.job.left,r.job.span)
			if r.job.stall:u.para(r.job.stall,17,u.RUBY)
			var x=r.job.extra
			if x.source:u.row("预留移民",u.game.region_name(x.source)+"   %d 人"%(x.n*100))
			u.row("发展方向",u.c.towns.kinds[x.kind].name)
			u.row("初始住房","%d 人"%(x.homes*100))
			u.row("地方营建金","%d 镑"%x.capital)
			u.para("竣工时划转户籍。首批街区由地方营建金支付，届时可改为指导或接管。",16)
		elif k in u.c.towns.found:charter(u,k)
		else:petition(u,k)
	else:council(u,k)
	u.rule()
	u.pair("projects/"+k,"公共工程","supply/"+k,"市场与国储")
	u.btn("visit/"+k,"查看"+name+"实景")

static func charter(u,k):
	var m=u.hud.controller
	var t=u.c.towns
	u.heading=u.game.region_name(k)+"设市"
	var pref=m.plan_options.get(k,{})
	var source=pref.get("source","A")
	var n=pref.get("n",3)
	var tier=pref.get("tier",1)
	var kind=pref.get("kind",u.c.regions[k].kind)
	var prefix="cityset/"+k+"/"
	u.section("发展方向")
	u.choices(KINDS.map(func(a):return prefix+"kind/"+a),["农业","工业","转运"],KINDS.find(kind))
	u.para(t.kinds[kind].focus,16,u.BURNT)
	var cities=u.game.places("city")
	u.row("由何处迁来","可迁出 %d 人"%(C.can_leave(u.s,u.c,source)*100))
	u.choices(cities.map(func(a):return prefix+"source/"+a),cities.map(func(a):return u.game.region_name(a)),cities.find(source))
	u.choices(t.settlers.map(func(n1):return prefix+"n/"+str(n1)),t.settlers.map(func(n1):return "%d 人"%(n1*100)),t.settlers.find(n))
	u.row("首期投入","地方营建金 %d 镑"%t.tiers[tier].capital)
	u.choices([prefix+"tier/0",prefix+"tier/1",prefix+"tier/2"],t.tiers.map(func(a):return a.name),tier)
	var q=u.game.quote("found",k,kind,{"source":source,"n":n,"tier":tier})
	if q.has("cost"):
		u.row("总价与工期","%d 镑   ·   %d 个月"%[q.cost,q.months],u.BURNT)
		u.row("可住 / 迁入","%d / %d 人"%[q.extra.homes*100,n*100])
		u.para("补给    "+Net.describe(u.c,q.path),16)
		if q.journey!=q.path:u.para("移民    "+Net.describe(u.c,q.journey),16)
	if not q.error:u.btn("plan/found/%s/%s/%d/%s/%d"%[k,kind,n,source,tier],"核对设市令",true)
	else:u.para(q.error,16,u.RUBY)
	if k=="F" and not "ferry" in u.s.regions.F.built:
		u.para("渡口未复开。驮运难以养活新镇，可先开渡或铺公路。",16,u.RUBY)
	if k=="K" and not "mine" in u.s.regions.K.built:
		u.para("山中煤井尚未开发，工场将向外采购燃煤。",16,u.BURNT)

static func petition(u,k):
	var r=u.s.regions[k]
	var policy=u.c.towns.applications[k]
	u.heading=u.game.region_name(k)+"聚落"
	u.section("谷底来信" if r.civic.petition else "矿工家属区")
	u.para("井上的工人和家属总要有个住处。我们已在谷底留出站台、锅炉房和两条街的位置，恳请准予设镇。" if r.civic.petition else "矿场照常生产。供给安定后，山上有工做，山下有空屋，就会有工人携家眷前来。",18,u.SEPIA,u.POST)
	u.row("常住 / 设镇所需","%d / %d 人"%[r.pop*100,policy.people*100])
	u.row("煤场岗位","%d 人"%(C.employment(u.c,r)*100))
	u.row("连续足供 / 所需","%d / %d 月"%[r.civic.settled,policy.months])
	if r.civic.petition:
		var q=u.game.quote("recognize",k)
		if not q.error:u.btn("plan/recognize/"+k,"批准设镇    %d 镑 · %d 月"%[q.cost,q.months],true)
		else:u.para(q.error,16,u.RUBY)
		if C.pending(u.s,k):u.btn("do/defer/"+k,"暂缓半年，维持生产")
		else:u.body("设镇已暂缓，可随时批准。")

static func register(u,k):
	var r=u.s.regions[k]
	var t=u.c.towns
	var line=Color("664d31")
	var step=u.w/3.
	var ht=47.*u.text_scale
	for i in t.blocks:
		var name=r.blocks[i]
		var slot="block"+str(i)
		var job=r.job if r.job.get("slot","")==slot else r.private_job if r.private_job.get("slot","")==slot else {}
		var busy=not job.is_empty()
		var reserved=r.civic.quay and t.quay.get(k,-1)==i
		if job:name=job.id
		if t.quay.get(k,-1)==i and "wing" in r.built:name="wing"
		var text=SHORT.get(name,"留地" if reserved else "待建")
		var col=u.RUBY if busy else u.VERDE if name or reserved else u.SUBTLE
		var cell=Rect2(u.x+(i%3)*step,u.y+floori(i/3.)*ht,step,ht)
		u.draw_rect(cell,Color(col,.105 if name else .04))
		u.draw_rect(cell,Color(line,.55),false,.89)
		u.label(Rect2(cell.position+Vector2(5,0),Vector2(27,ht)),u.Hall.roman(i+1),14,col,u.DIAL,1)
		u.label(cell.grow_individual(-32,0,-6,0),text+("在建" if busy else ""),16,col,u.SERIF,1)
	u.y+=ht*2.+10.

static func council(u,k):
	var r=u.s.regions[k]
	var civ=r.civic
	var t=u.c.towns
	u.heading=u.game.region_name(k)+"市政厅"
	var mode=civ.mode
	var actions="do/govern/"+k+"/"
	u.choices([actions+"auto",actions+"guide",actions+"take"],["自治","指导","接管"],["auto","guide","take"].find(mode))
	u.row("居民 / 住房","%d / %d 人"%[r.pop*100,C.room(u.c,r)*100])
	u.row("受雇 / 岗位","%d / %d 人"%[mini(r.pop,C.employment(u.c,r))*100,C.employment(u.c,r)*100])
	if r.reserved:u.row("待迁出","%d 人"%(100*r.reserved))
	u.row("地方营建金","%d 镑   ·   已投入 %d 镑"%[civ.purse,civ.spent])
	if mode=="guide":
		var prefix="do/focus/"+k+"/"
		u.choices(KINDS.map(func(a):return prefix+a),["农业","工业","转运"],KINDS.find(civ.kind))
		if civ.kind:u.para(t.kinds[civ.kind].focus,16,u.BURNT)
		if k in t.quay and not r.blocks[t.quay[k]]:
			var q=u.game.quote("quay",k)
			if not q.error:u.switcher("do/quay/"+k,"临河 III 号街区留给粮库",civ.quay)
	elif civ.kind:u.row("发展方向",t.kinds[civ.kind].name)
	if r.blocks.has("market"):
		u.row("商栈 / 当地纳税上限","%d / %d 座"%[r.blocks.count("market"),C.shop_limit(u.c,r)])
	register(u,k)
	for j in [r.private_job,r.job]:
		if not j:continue
		u.row(("地方   " if j.private else "国库   ")+j.title,"已付 %d 镑   ·   余 %d 月"%[j.paid,j.left],u.BURNT)
		if j.stall:u.para(j.stall,15,u.RUBY)
	if mode=="take":
		if not r.job and C.available(u.c,r,k)>=0:
			u.para("选择由国库出资的下一街区。",16,u.BURNT)
			u.choices(C.STREETS.map(func(id):return "plan/street/"+k+"/"+id),C.STREETS.map(func(id):return SHORT[id]+"  "+str(u.game.quote("street",k,id).get("cost","—"))+" 镑"),-1)
		u.para("地方不再另开工。居民买卖照常，已签工程继续。",16)
	else:
		var local=u.report.enterprises.get(k,{})
		if local.get("work",""):u.para("本月拟用地方款 %d 镑开建%s。"%[local.paid,local.work],16,u.VERDE)
		elif local.get("reason",""):u.para("地方营建  ·  "+local.reason+"。",16,u.BURNT)
		u.para("商会自筹费用。更改授权不影响在建工程。",15)
	if civ.quay:
		var wing=u.game.quote("wing",k)
		if wing.error:u.para("河岸已留给粮库。"+wing.error,16,u.BURNT)
		else:u.btn("plan/wing/"+k,"扩建临河粮库   ·   %d 镑"%wing.cost,true)
