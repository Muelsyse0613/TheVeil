extends RefCounted
const Landmarks=preload("res://scenes/regions/landmarks.gd")

static func paint(u):
	var zone=u.hud.controller.view
	var r=u.report
	var s=u.s
	var k=u.detail
	var foreign=zone=="E"
	u.heading=Landmarks.NAMES.get(k,"城市档案")
	u.eyebrow=u.c.regions[zone].name+"  /  "+("北岸铁路局" if foreign else "城区档案")
	if foreign:
		match k:
			"light":u.body("栈桥尽头的煤油灯照向进港船只。往返灯港的粮食仍须经北线铁路运输。")
			"street":u.body("交易所背后是北汀的商住街。这里的供暖与建设由北汀自行管理。")
			"market","warehouse":u.body("港口收拢余粮，按协议整批装上回程车。粮栈的经营权与北汀的主权分开。")
			_:u.body("北岸码头负责短途驳运。与灯港的跨境交换需要先取得路权，再修复两段铁路。")
		u.row("交货班次","%d / %d"%[s.exchanges,u.c.train.max])
		u.btn("trade","查看协议与发车条件",true)
		u.btn("region/E","北汀档案")
		return
	match k:
		"street":
			if zone=="C":u.body("新矿镇的住宅沿站场排开。矿工家属入住后，每月多耗一批粮食。")
			elif zone=="B":u.body("穗谷的住屋沿农田与集市分布。谷物收入本地粮仓，再由车站按月运往灯港。")
			else:u.body("街屋楼下开店，楼上住人。冬季炉火昼夜不停。供热管网改造能减少整个灯港的煤耗。")
			if zone=="B":u.row("穗谷存粮","%d / %d"%[s.grain_b,u.c.economy.max_local])
			else:
				u.row("全城本月需求","%d 粮   ·   %d 燃料"%[r.rates.food,r.rates.heat])
				u.row("当前民心",str(s.morale),u.BURNT)
				u.btn("policy","查看配给试算")
				if zone=="A":u.project("home")
		"factory":
			u.body("车间按月为工地供应建材。月末入库的建材从下月起可用。")
			u.row("可用建材","%d 批"%s.materials_a)
			u.row("当月产量" if s.result else "本月预计产量","%d 批"%r.factory)
			if not r.factory:u.para("发生断供时，工场本月停产。",16,u.RUBY)
			u.btn("stock/materials_a","查看生产与领用",true)
		"pit","tipple":
			u.body("绞车把原煤送出矿井，栈桥把煤落入车厢。井上有存煤，车站也要有空余车皮。")
			u.row("本月开采","%d 批"%r.rates.fuel)
			u.row("装运 / 上限","%d  /  %d"%[r.ac.shipped,r.ac.cap])
			u.para(r.ac.reason,16,u.BURNT)
			u.btn("route/ac","查阅煤运调度",true)
		"stove","barn","market":
			u.body("粮食在月末先入穗谷粮仓，再由货站装车。增产和扩建货站解决的是不同问题。")
			u.row("月产 / 运力","%d  /  %d"%[r.rates.grain,r.ab.cap])
			u.para(r.ab.reason,16,u.BURNT)
			u.btn("route/ab","查看本月粮运",true)
			if k=="stove":u.project("farm")
		"road":
			u.body("北线受损后仍可由驿道步行越岭。驿桥只供人马通行，运煤的车厢必须走铁路。")
			u.btn("corps","查看工兵团履历",true)
		"water":
			u.body("蒸汽机车在此补充锅炉用水。货运计划和线路阻塞情况记在每月的铁路账本中。")
			u.btn("ledger","查看铁路运量",true)
		_:
			if k=="bridge":u.body("东岸的煤车越过这座钢桥进站。工兵出勤时，运煤线要腾出两个车位。")
			else:u.body("驳船、拖轮和吊机在河岸转运货物。穗谷与铁松岭的物资按铁路运量记入灯港仓库。")
			u.row("粮运 / 上限","%d  /  %d"%[r.ab.shipped,r.ab.cap])
			u.row("煤运 / 上限","%d  /  %d"%[r.ac.shipped,r.ac.cap])
			u.pair("route/ab","穗谷粮运","route/ac","铁松岭煤运",true)
	u.btn("region/"+zone,"查阅"+u.c.regions[zone].name+"档案")
