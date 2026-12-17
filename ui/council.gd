extends RefCounted
## Each sheet gets a read-only projection. An active choice is sent to Main for
## validation and is re-quoted by the simulation on the day it is signed.
const Almanac=preload("res://ui/almanac.gd")
const Handbook=preload("res://ui/handbook.gd")
const Book=preload("res://ui/book.gd")
const Docket=preload("res://ui/docket.gd")
const Academy=preload("res://ui/academy.gd")
const Borough=preload("res://ui/borough.gd")
const Economy=preload("res://ui/economy.gd")
const TEAMS=preload("res://sim/expedition.gd")
const Net=preload("res://sim/network.gd")
const Landmarks=preload("res://scenes/regions/landmarks.gd")
const NAMES={"granary":"国家粮库","bunker":"国家煤库","depot":"货运站","camp":"常驻营地","ferry":"渡口","station":"铁路车站","mill":"机修工场","windmill":"风磨","farm":"田庄","hub":"货站",
	"town":"预定城址","train":"蒸汽列车","observatory":"天文台","survey":"镜山旧驿","plate":"旧观测站",
	"ad":"南坡旧轨","de":"北坡旧轨","home":"锅炉房","grain":"民营粮栈","slope":"松岭煤层","mine":"采煤场"}

static func paint(u):
	var m=u.hud.controller
	var s=u.s
	var g=u.game
	var k=u.detail
	match u.page:
		"help":Handbook.paint(u)
		"guide":
			u.eyebrow="复兴历 17 年  /  测绘局留档"
			u.para("图上的山河还在。西岸的渡口、北山的星台，还有东边的矿脉，都已有多年无人复测。",19,u.SEPIA,u.POST)
			u.para("点一处地名，下令科考队探路。抵达后调查，当地情形才会明朗。",16,u.BURNT)
			u.btn("locate/F","西行  ·  白榆湾旧渡",true)
			u.btn("locate/D","北上  ·  镜山旧底片")
			u.btn("locate/K","东行  ·  赤岩矿脉")
			u.pair("dismiss","以后再读","skip_guide","本局收起引导")
		"city":Borough.paint(u,k)
		"region":region(u,k)
		"place":place(u,k)
		"teams":teams(u,k if k else "science")
		"confirm":offer(u)
		"ledger":Book.accounts(u)
		"network","route","build","projects","stock","reserves","manifest","supply","policy":Economy.paint(u)
		"agenda":Docket.docket(u)
		"brief":Docket.brief(u)
		"events":Docket.history(u)
		"ending":Almanac.paint(u)
		"calendar":
			u.para("复兴历 %s  %02d 日"%[g.date().short,s.day],22,u.BURNT,u.SERIF)
			u.body("每月 30 天，月末结算生产、转运和消费。11 月到来年 3 月供暖，12 月到次年 2 月河面封冻。")
			u.row("度过的供暖季","%d 季"%s.winters)
			u.btn("ending","年度编年与复盘")
			u.btn("forecast","天幕观测",true)
		"forecast":Academy.sky(u)
		"research","warrant":Academy.research(u)
		"syllabus":Academy.syllabus(u)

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
		else:u.para(info.note,16)
		Economy.local_actions(u,k)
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
	for key in u.report.net:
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
			var road=Net.passage(u.report.net,split)
			u.row("改经" if road!=split.edge else "当前路段",u.c.routes[road].name if road else "等待恢复通路")
			if team=="army" and road:u.row("本月征用","%d 批"%u.report.net[road].army)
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
	if not q.has("team"):
		Economy.offer(u,q)
		return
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
	if key=="town" and u.s.regions[k].city:u.heading="市政厅"
	if key.begins_with("block") and key.trim_prefix("block").is_valid_int():
		var lot=int(key.trim_prefix("block"))
		var local=u.s.regions[k]
		if lot>=0 and lot<local.blocks.size():
			var flag=local.blocks[lot]
			if k=="F" and lot==2 and local.built.has("wing"):flag="wing"
			u.heading="%s 号街区"%u.Hall.roman(lot+1)
			for job in [local.job,local.private_job]:
				if job.get("slot","")==key:
					flag=job.id
					u.row("施工中","余 %d 月"%job.left)
			if flag:
				u.section(u.c.works[flag].name)
				u.body(u.c.works[flag].effect)
	if key=="town" or key.begins_with("block") or key in ["street","bay_belfry","camp"]:Borough.entry(u,k)
	if key=="observatory" or key=="plate":u.btn("forecast","查看天幕观测",true)
	if key in ["station","train","bridge","road"]:u.btn("network","查阅运力",true)
	if key in ["bunker","granary"]:
		u.btn("reserves/"+k+("/coal" if key=="bunker" else "/food"),"管理国家仓库",true)
	elif key in ["camp","farm","town","mill","mine","home","depot","ferry","station","bridge","observatory","hub"]:
		u.btn("projects/"+k,"查看本区工程")
	elif not key.begins_with("block"):u.para(u.c.regions[k].get("note",u.c.regions[k].hint),18,u.BURNT,u.POST)
	u.btn("region/"+k,"查阅"+u.game.region_name(k),true)
	u.btn("map","返回国家图")
