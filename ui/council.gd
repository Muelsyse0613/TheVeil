extends RefCounted
## Each sheet gets a read-only projection. An active choice is sent to Main for
## validation and is re-quoted by the simulation on the day it is signed.
const TEAMS=preload("res://sim/expedition.gd")
const Net=preload("res://sim/network.gd")
const Landmarks=preload("res://scenes/regions/landmarks.gd")
const NAMES={"station":"铁路车站","mill":"机修工场","windmill":"风磨","farm":"田庄","hub":"货站",
	"town":"预定城址","train":"蒸汽列车","observatory":"天文台","survey":"镜山旧驿","plate":"旧观测站",
	"ad":"南坡旧轨","de":"北坡旧轨","home":"锅炉房","grain":"民营粮栈","slope":"松岭煤层","mine":"采煤场"}

static func paint(u):
	var m=u.hud.controller
	var s=u.s
	var g=u.game
	var k=u.detail
	match u.page:
		"guide":
			u.eyebrow="复兴历十七年  /  测绘局留档"
			u.para("图上的山河还在。西岸的渡口、北山的星台，还有东边的矿脉，都已有多年无人复测。",19,u.SEPIA,u.POST)
			u.para("点一处地名，下令科考队探路。抵达后调查，当地情形才会明朗。",16,u.BURNT)
			u.btn("locate/F","西行  ·  白榆湾旧渡",true)
			u.btn("locate/D","北上  ·  镜山旧底片")
			u.btn("locate/K","东行  ·  赤岩矿脉")
			u.pair("dismiss","以后再读","skip_guide","本局收起引导")
		"region":region(u,k)
		"place":place(u,k)
		"teams":teams(u,k if k else "science")
		"confirm":offer(u)
		"network":
			for id in u.c.routes:segment(u,id)
		"route":
			u.heading=u.c.routes[k].name
			var e=u.report.net[k]
			u.eyebrow=g.region_name(e.a)+"  /  "+g.region_name(e.b)
			u.row("通行方式",u.c.modes[e.mode])
			u.row("人员","可通过" if e.foot else "中断")
			if e.charted:
				u.row("已用运力","%d / %d 批"%[e.used,e.cap])
				u.row("陆军征用","%d 批"%e.army)
			if e.reason:u.para(e.reason,16,u.RUBY)
			if not e.charted:u.para("沿路调查尚未完成，无法安排常规货运。",16)
			if k=="gd" and not s.regions.G.built.has("bridge"):
				if s.teams.army.at in ["D","G"]:u.btn("plan/pontoon/gd","架设便桥",true)
				else:u.btn("plan/move/G/army","派陆军进驻长桥坪",true)
			u.pair("locate/"+e.a,g.region_name(e.a),"locate/"+e.b,g.region_name(e.b))
			u.btn("network","全部线路")
		"build":
			u.btn("network","路网与通行")
			for id in s.regions:
				var r=s.regions[id]
				var title="城市" if r.city else "矿区" if r.owned else "勘明" if r.known else "待查"
				u.btn("locate/"+id,"%s    ·    %s"%[g.region_name(id),title],r.owned)
		"agenda":
			if u.hud.next_guide:u.btn(u.hud.next_guide,u.hud.next_label,true)
			u.btn("guide","查阅测绘局残图")
			u.btn("teams","科考队与陆军")
			u.btn("events","署中纪事")
		"events":
			if not g.events:u.body("这里记录你签发的命令和队伍发回的报告。")
			for i in range(g.events.size()-1,maxi(-1,g.events.size()-31),-1):
				var event=g.events[i]
				u.row(g.date(event.month).short+" %02d 日"%event.day,g.region_name(event.at) if event.at else "",u.BURNT)
				u.body(event.text)
				if event.at:u.btn("locate/"+event.at,"前往"+g.region_name(event.at))
				u.rule()
		"calendar":
			u.para("复兴历 %s  %02d 日"%[g.date().short,s.day],22,u.BURNT,u.SERIF)
			u.body("每月三十天，月末结算生产、转运和消费。十一月到来年三月供暖，十二月到二月河面封冻。")
			u.row("度过的供暖季","%d 季"%s.winters)
			u.btn("forecast","天幕观测",true)
		"ledger","stock":
			u.row("国库","%d 镑"%s.treasury)
			u.row("本月已付","%d 镑"%s.spent)
			for e in s.expenses:u.row(e.text,"−%d 镑"%e.cost)
			u.rule()
			u.table_line(["地区","人口","民粮","民煤"],u.BURNT)
			for id in g.places("owned"):
				var r=s.regions[id]
				u.table_line([g.region_name(id),r.pop*100,r.stock.food,r.stock.coal])
			u.btn("network","查阅线路")
		"forecast","research":
			u.row("当前读数","%s    %d"%[u.c.veil.grade[g.grade()],g.reading()])
			for a in g.forecast():u.row(g.date(a.month).short,"尘值 %d — %d"%[a.low,a.high])
			u.row("科考资料","%d 点"%s.samples)
			u.row("镜山底片","已归档" if s.plates else "尚未入馆")
			u.btn("teams/science","科考队履历")

static func segment(u,id):
	var e=u.report.net[id]
	var info=e.reason if e.reason else "%d / %d 批"%[e.used,e.cap]
	if not e.charted:info="待勘"
	u.btn("route/"+id,u.c.routes[id].name+"    ·    "+info)

static func region(u,k):
	var m=u.hud.controller
	var r=u.s.regions[k]
	var info=u.c.regions[k]
	var unit=u.s.teams.science
	u.heading=info.name
	u.eyebrow=("直辖  /  " if r.owned else "已勘明  /  ")+info.role if r.known else "灾前测绘局  /  待勘"
	if r.known:
		if k!=m.view:u.btn("visit/"+k,"进入"+info.name,true)
		else:u.btn("map","返回国家图")
		u.row("当地",info.resource)
		if r.owned:
			u.row("常住人口","%d 人"%(r.pop*100))
			u.row("民间市场","存粮 %d   煤 %d"%( [r.stock.food,r.stock.coal] ))
		else:u.body(info.note)
	else:u.para(info.hint,19,u.BURNT,u.POST)
	if not unit.job and unit.at==k:
		if not r.known:u.btn("plan/survey/"+k,"调查"+info.name,true)
		if k!="A":u.btn("plan/return/A","科考队返回灯港",not unit.cargo.is_empty())
	elif unit.job:
		u.row(unit.job.title,"余 %d 月"%unit.job.left)
		u.btn("teams/science","查看科考进度")
	elif not r.known:u.btn("plan/move/"+k+"/science","派科考队前往",true)
	if k=="G" and not u.s.regions.G.built.has("bridge"):u.btn("route/gd","断桥抢修")
	if u.s.teams.army.at!=k and not u.s.teams.army.job:u.btn("plan/move/"+k+"/army","调陆军驻防")
	if r.known:u.btn("teams","队伍与行程")
	u.rule()
	u.section("通往此地")
	for key in u.c.routes:
		var e=u.c.routes[key]
		if k in [e.a,e.b]:segment(u,key)

static func teams(u,team):
	var t=u.s.teams[team]
	var k=t.at
	u.eyebrow="调度处  /  "+u.game.region_name(k)
	u.heading=TEAMS.NAMES[team]
	u.choices(["teams/science","teams/army"],["科考队","陆军"],int(team=="army"))
	if t.job:
		u.row(t.job.title,"还需 %d 个月"%t.job.left,u.BURNT)
		if t.job.stall:u.para(t.job.stall,16,u.RUBY)
		if t.job.type=="move":
			var split=t.job.legs[t.job.index]
			u.row("当前路段",u.c.routes[split.edge].name)
			if team=="army":u.row("本月征用","%d 批"%u.report.net[split.edge].army)
			u.btn("locate/"+t.job.to,"查看目的地")
		else:u.btn("locate/"+k,"查看所在地")
	else:
		u.row("驻地",u.game.region_name(k))
		if team=="science":
			u.row("随队样本","%d 份"%t.cargo.size())
			if not u.s.regions[k].known:u.btn("plan/survey/"+k,"就地调查",true)
			if k!="A":u.btn("plan/return/A","带回资料" if t.cargo else "返回灯港",not t.cargo.is_empty())
		elif k in ["G","D"] and not u.s.regions.G.built.has("bridge"):
			u.btn("plan/pontoon/gd","架设临时便桥",true)
		u.btn("choose/"+team,"在图上选择目的地",k=="A")
		u.btn("locate/"+k,"前往驻地")
	u.rule()
	u.section("行动履历")
	if not t.records:u.para("尚未出发。",16,u.SUBTLE)
	for i in range(t.records.size()-1,maxi(-1,t.records.size()-17),-1):
		var e=t.records[i]
		u.row(u.game.date(e.month).short,e.text)

static func offer(u):
	var m=u.hud.controller
	var order=m.draft
	var q=m.review_draft()
	if q.error and not q.has("title"):
		u.para(q.error,17,u.RUBY)
		u.btn("cancel","返回")
		return
	u.heading=q.title
	u.eyebrow="南岸调度署  /  "+TEAMS.NAMES[q.team]
	if q.path:u.para(Net.describe(u.c,q.path),19,u.BURNT,u.SERIF)
	u.row("总计","%d 镑"%q.cost,u.BURNT)
	u.row("签发后国库","%d → %d 镑"%[u.s.treasury,u.s.treasury-q.cost])
	if q.kit:u.row("途中补给","%d 箱  ·  已计入报价"%q.kit)
	u.row("历时","%d 月   ·   %s末完成"%[q.months,u.game.date(u.s.month+q.months-1).short])
	u.para(q.risk,16,u.RUBY)
	u.body(q.effect)
	if q.error:u.para(q.error,16,u.RUBY)
	else:u.btn("send","确认签发",true)
	u.btn("cancel","返回")

static func place(u,key):
	var m=u.hud.controller
	var zone=m.district
	var props=zone.layout.props
	var k=m.view
	u.heading=props.get("landmarks",{}).get(key,Landmarks.NAMES.get(key,NAMES.get(key,"街区")))
	if key=="mill" and k=="B":u.heading="穗谷水磨"
	u.eyebrow=u.game.region_name(k)+"  /  "+u.c.regions[k].role
	if key=="town" and u.s.regions[k].city:u.heading="市街"
	if key=="observatory" or key=="plate":u.btn("forecast","查看天幕观测",true)
	if key in ["station","train","bridge","road"]:u.btn("network","查阅运力",true)
	u.para(u.c.regions[k].get("note",u.c.regions[k].hint),18,u.BURNT,u.POST)
	u.btn("region/"+k,"查阅"+u.game.region_name(k),true)
	u.btn("map","返回国家图")
