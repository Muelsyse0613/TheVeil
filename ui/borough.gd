extends RefCounted
## Town charter and borough register. Display the same offers used by order().
const C=preload("res://sim/towns.gd")
const Net=preload("res://sim/network.gd")
const KINDS=["farm","industry","transfer"]
const People=preload("res://sim/people.gd")

static func entry(u,k):
	var r=u.s.regions[k]
	if not r.owned or not k in u.c.towns.sites:return
	var title="设市规划"
	if r.city:title="市政厅     ·     "+u.c.towns.modes[r.civic.mode]
	elif r.job.get("id","")=="town":title="市政厅营建中"
	elif k=="C":title="谷底设镇申请" if r.civic.petition else "谷底聚落"
	if r.city:u.btn("survey/"+k,"营建    ·    选择用地",true)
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
			if x.source:u.row("预留移民",u.game.region_name(x.source)+"   %d 人"%(x.n))
			u.row("发展方向",u.c.towns.kinds[x.kind].name)
			u.row("初始住房","%d 人"%(x.homes))
			u.row("地方营建金","%d 镑"%x.capital)
			u.para("竣工时划转户籍。新镇将按指导授权自行筹建，随时可接管。",16)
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
	var n=pref.get("n",300)
	var tier=pref.get("tier",1)
	var kind=pref.get("kind",u.c.regions[k].kind)
	var prefix="cityset/"+k+"/"
	u.section("发展方向")
	u.choices(KINDS.map(func(a):return prefix+"kind/"+a),["农业","工业","转运"],KINDS.find(kind))
	u.para(t.kinds[kind].focus,16,u.BURNT)
	var cities=u.game.places("city")
	u.row("由何处迁来","可迁出 %d 人"%(C.can_leave(u.s,u.c,source)))
	u.choices(cities.map(func(a):return prefix+"source/"+a),cities.map(func(a):return u.game.region_name(a)),cities.find(source))
	u.choices(t.settlers.map(func(n1):return prefix+"n/"+str(n1)),t.settlers.map(func(n1):return "%d 人"%(n1)),t.settlers.find(n))
	u.row("首期投入","地方营建金 %d 镑"%t.tiers[tier].capital)
	u.choices([prefix+"tier/0",prefix+"tier/1",prefix+"tier/2"],t.tiers.map(func(a):return a.name),tier)
	var q=u.game.quote("found",k,kind,{"source":source,"n":n,"tier":tier})
	if q.has("cost"):
		u.row("总价与工期","%d 镑   ·   %d 个月"%[q.cost,q.months],u.BURNT)
		u.row("可住 / 迁入","%d / %d 人"%[q.extra.homes,n])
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
	u.row("常住 / 设镇所需","%d / %d 人"%[r.pop,policy.people])
	u.row("煤场岗位","%d 人"%(C.employment(u.c,r)))
	u.row("连续足供 / 所需","%d / %d 月"%[r.civic.settled,policy.months])
	if r.civic.petition:
		var q=u.game.quote("recognize",k)
		if not q.error:u.btn("plan/recognize/"+k,"批准设镇    %d 镑 · %d 月"%[q.cost,q.months],true)
		else:u.para(q.error,16,u.RUBY)
		if C.pending(u.s,k):u.btn("do/defer/"+k,"暂缓半年，维持生产")
		else:u.body("设镇已暂缓，可随时批准。")

static func council(u,k):
	var r=u.s.regions[k]
	var civ=r.civic
	var t=u.c.towns
	var staff=People.staff(u.c,r)
	u.heading=u.game.region_name(k)+"市政厅"
	var mode=civ.mode
	u.btn("survey/"+k,"营建    ·    选择用地",true)
	var actions="do/govern/"+k+"/"
	u.choices([actions+"auto",actions+"guide",actions+"take"],["自治","指导","接管"],["auto","guide","take"].find(mode))
	if mode=="guide":
		var prefix="do/focus/"+k+"/"
		u.choices(KINDS.map(func(a):return prefix+a),["农业","工业","转运"],KINDS.find(civ.kind))
		if civ.kind:u.para(t.kinds[civ.kind].focus,16,u.BURNT)
	elif civ.kind:u.row("发展方向",t.kinds[civ.kind].name)
	u.row("居民 / 住房","%d / %d 人"%[r.pop,staff.homes])
	u.row("劳动人口 / 在岗","%d / %d 人"%[staff.workers,staff.employed])
	u.row("待业 / 缺工","%d / %d 人"%[staff.jobless,staff.shortage])
	if staff.sick or staff.deployed:u.row("暂不能工作 / 外派","%d / %d 人"%[staff.sick,staff.deployed])
	if r.reserved:u.row("设市已预留","%d 人"%r.reserved)
	u.row("地方营建金","%d 镑  ·  已投入 %d 镑"%[civ.purse,civ.spent])
	u.row("建成 / 规划 / 留地","%d / %d / %d 块"%[r.lots.size(),r.plan.size(),r.held.size()])
	if "market" in r.lots.values():
		u.row("商栈 / 客源上限","%d / %d 座"%[r.lots.values().count("market"),C.shop_limit(u.c,r)])
	for j in [r.private_job,r.job]:
		if not j:continue
		u.row(("地方   " if j.private else "国库   ")+j.title,"已付 %d 镑   ·   余 %d 月"%[j.paid,j.left],u.BURNT)
		if j.stall:u.para(j.stall,15,u.RUBY)
	if mode=="take":
		u.para("地方暂停签新单。已签工程继续，居民和贸易照常。",16)
	else:
		var local=u.report.enterprises.get(k,{})
		if local.get("work",""):u.para("本月拟用地方款 %d 镑开建%s。"%[local.paid,local.work],16,u.VERDE)
		elif local.get("reason",""):u.para("地方营建  ·  "+local.reason,16,u.BURNT)
		u.para("商会自筹费用。更改授权不影响在建工程。",15)
	if t.quay.get(k,"") in r.held:
		var wing=u.game.quote("wing",k)
		if wing.error:u.para("河岸已留给粮库。"+wing.error,16,u.BURNT)
		else:u.btn("survey/"+k+"/R01","前往河岸扩建粮库    ·    %d 镑"%wing.cost,true)
