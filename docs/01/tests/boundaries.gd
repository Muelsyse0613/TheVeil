extends SceneTree
const Game=preload("res://sim/game.gd")
const Archive=preload("res://sim/archive.gd")
const view={"area":"W","previous":"A","selection":"D","poses":{"A":{"x":2.65,"y":2.6,"z":-5.5,"angle":-.38,"span":42.0}}}
const options={"scale":1.15,"light":"dusk","muted":true,"guide":true,"labels":true,"auto_pause":true,"reflections":true}
var checks=0
var errors=0
var label=""
var month=0
var dir=Archive.new("res://.work/regression")
func eq(field,expected,actual):
	checks+=1
	if expected==actual:return
	errors+=1
	printerr("%s 月 %d 字段 %s 期望 %s 实际 %s"%[label,month,field,str(expected).left(255),str(actual).left(255)])

func refuse(g,key,site="",value=0):
	var snapshot=g.s.duplicate(true)
	eq("reject "+key,true,not g.command(key,site,value).is_empty())
	eq("unmodified "+key,snapshot,g.s)

func rules():
	label="无效指令"
	var g=Game.new()
	refuse(g,"town","slope")
	refuse(g,"farm","valley")
	refuse(g,"reserve","",12)
	refuse(g,"lease")
	refuse(g,"de")
	refuse(g,"plate")
	g.command("survey")
	g.command("town","valley")
	refuse(g,"home")
	refuse(g,"survey")
	g.skip_month()
	eq("T2勘查电报","reply",g.notice)
	eq("未通车",false,g.s.north)
	g.command("ad")
	refuse(g,"plate")
	g.skip_month()
	refuse(g,"town","valley")
	g.skip_month()
	refuse(g,"de")
	g.command("swap")
	refuse(g,"lease")
	refuse(g,"reserve","",9)
	g.s.materials_a=0
	refuse(g,"farm")
	g.s.grain_a=36
	g.s.fuel_a=35
	g.s.grain_b=16
	g.s.fuel_c=16
	var r=g.preview()
	eq("满仓不运粮",0,r.ab.shipped)
	eq("满仓余货",20,r.end.grain_b)
	eq("煤余一位",1,r.ac.shipped)
	eq("运煤后余货",19,r.end.fuel_c)
	eq("产地过量",8,r.ab.lost)
	eq("煤未入库",11,r.ac.lost)
	g.s.north=true
	for contract in ["lease","swap"]:
		g.s.contract=contract
		for reserve in [0,6,12]:
			g.s.reserve=reserve
			var price=g.c.contracts[contract].price
			for extra in [-1,0]:
				for grain in [32,33]:
					var t=Game.Ledger.order(g.s,g.c,grain,9+reserve+price+extra,9)
					var ok=extra==0 and grain==32
					eq("够整批",ok,t.ok)
					eq("整批煤",price if ok else 0,t.fuel)
					eq("整批粮",4 if ok else 0,t.grain)
	g.s.exchanges=6
	refuse(g,"resume")
	refuse(g,"stop")
	refuse(g,"reserve","",0)
	eq("无第七班",false,Game.Ledger.order(g.s,g.c,0,36,5).ok)
	g.start(41)
	g.s.morale=4
	g.command("rat")
	g.skip_month()
	eq("配给民心归零","collapse",g.s.result)
	refuse(g,"survey")
	g.start(41)
	g.s.month=18
	g.s.morale=1
	g.command("rat")
	g.skip_month()
	eq("期末先判失败","collapse",g.s.result)
	g.start(41)
	g.s.grain_a=0
	eq("库存用尽不缺货",0,g.preview().shortage_units)
	eq("库存用尽不计数",0,g.preview().end.shortage_streak)
	g.s.grain_a=0
	g.s.fuel_a=0
	g.s.month=11
	g.s.grain_b=0
	eq("同月短缺只算一次",1,g.preview().end.shortage_streak)
	eq("两项同时短缺",true,g.preview().lack_fuel>0 and g.preview().lack_grain>0)
	g.start(41)
	g.command("survey")
	g.paused=false
	g.advance(130.2)
	eq("自动暂停跨日余数",0.,g.s.part)
	eq("首次回电暂停",true,g.paused)
	eq("暂停停于月初",1,g.s.day)
	g.start(41)
	g.paused=false
	g.advance(2.99)
	eq("未满一天",1,g.s.day)
	g.advance(.01)
	eq("普通速度",2,g.s.day)
	for v in g.c.calendar.speeds:
		g.start(41)
		g.speed=v
		g.paused=false
		g.advance(90./v)
		eq("倍速 "+str(v),2,g.s.month)
		eq("日累加",1,g.s.day)
		eq("残值",true,g.s.part<.000001)

func weather():
	label="预报"
	var g=Game.new()
	for seed_value in [1,41,44,48,1729,2147483646]:
		g.start(seed_value)
		for m in range(1,19):
			month=m
			g.s.month=m
			var prev={}
			for lvl in 3:
				g.s.forecast=lvl
				var cells=g.forecast()
				eq("格数",mini(18-m,6),cells.size())
				for entry in cells:
					if entry.known:
						var real=g.s.series[entry.month-1]
						eq("实际区间",true,real>=entry.low and real<=entry.high)
						eq("预报宽度",g.c.veil.width[lvl],entry.high-entry.low+1)
						if prev.has(entry.month):
							eq("区间收窄",true,prev[entry.month].low<=entry.low and prev[entry.month].high>=entry.high)
						prev[entry.month]=entry
					else:eq("未观测",{"known":false,"month":entry.month},entry)
			eq("供暖月",m>=8 and m<=12,g.date().winter)
		g.start(seed_value)
		var before=g.s.duplicate(true)
		eq("非法种子",false,g.start(0))
		eq("未改变状态",before,g.s)
	g.start(41)
	g.s.month=9
	for f in [1,2]:
		g.s.forecast=f
		eq("十二月上限",35 if f==1 else 29,g.forecast()[2].high)
	g.start(48)
	g.s.month=3
	g.s.forecast=1
	for i in [1,2]:eq("早期浓幕可预见",2,g.forecast()[i].z0)

func replay():
	var cases=Game.integers(JSON.parse_string(FileAccess.get_file_as_string("res://tests/fixtures/Tianmu_TestCases.json"))).cases
	eq("首选项保存","",dir.settings(options))
	eq("首选项恢复",options,dir.preferences())
	var control=options.duplicate(true)
	control.audio_levels={"ui":100,"notice":68,"world":54,"music":0}
	eq("音量偏好保存","",dir.settings(control))
	eq("音量偏好恢复",control,dir.preferences())
	for inval in [null,{},false,["bad"],"100",{"music":24}]:
		var bad=control.duplicate(true)
		bad.audio_levels=inval
		eq("损坏的音量",true,not dir.settings(bad).is_empty())
		eq("保留声音",control,dir.preferences())
	for channel in control.audio_levels:
		for inval in [-1,101,4.5,false,"78",null]:
			var bad=control.duplicate(true)
			bad.audio_levels[channel]=inval
			eq("拒绝音量 "+channel,true,not dir.settings(bad).is_empty())
			eq("保留原值",control,dir.preferences())
	for route in cases:
		label=route.id
		var baseline=Game.new(route.seed)
		var cases_speed=[Game.new(route.seed),Game.new(route.seed),Game.new(route.seed)]
		for idx in 3:
			cases_speed[idx].speed=[1.,5.,.5][idx]
			cases_speed[idx].auto_pause=false
		for expect in route.monthly:
			month=expect.month
			for order in route.orders:
				if order.month!=month:continue
				for id in order.commands:
					for game in [baseline]+cases_speed:
						eq(id,"",game.command(id,game.c.sites.get(id,"")))
			baseline.skip_month()
			for i in 3:
				var g=cases_speed[i]
				g.paused=false
				if i==0 or i==1:
					var frames=720 if i==0 else 288
					for k in frames:g.advance(90.0/g.speed/frames)
				else:g.skip_month()
				eq("重放 "+str(i),baseline.s,g.s)
				if i==2 and (month==3 or g.s.result):
					eq("写入","",dir.save("test",g,view,options))
					g=Game.new(1)
					var loaded=dir.restore("test",g)
					eq("读取","",loaded.error)
					if loaded.error:continue
					eq("加载暂停",true,g.paused)
					eq("还原存档",baseline.s,g.s)
					eq("设置",options,loaded.data.options)
					eq("区域镜头",view,loaded.data.view)
					cases_speed[i]=g
			if route.id=="T2" and month in [1,6,7,8,12]:
				if month==1:eq("起始产地库存",[4,9],[baseline.s.grain_b,baseline.s.fuel_c])
				if month==6:eq("刚修完",[true,0],[baseline.s.north,baseline.s.exchanges])
				if month==7:eq("首班",1,baseline.s.exchanges)
				if month==8:eq("联测",2,baseline.s.forecast)
				if month==12:eq("度冬余量",[4,1],[baseline.s.grain_a,baseline.s.fuel_a])
			if route.id=="T4" and month in [12,13,14]:eq("短缺清零",0 if month==13 else 1,baseline.s.shortage_streak)

func corruption():
	label="存档完整性"
	var g=Game.new(48)
	g.paused=false
	g.advance(28.6675)
	g.command("survey")
	eq("日内保存","",dir.save("clock",g,view,options))
	var restored=Game.new()
	eq("日内读取","",dir.restore("clock",restored).error)
	eq("日内小数",true,absf(restored.s.part-g.s.part)<.00000001)
	var path=dir.path_of("clock")
	var original=FileAccess.get_file_as_string(path)
	var old=JSON.parse_string(original)
	old.format=122
	var invalid=g.s.duplicate(true)
	invalid.exchanges=7
	var before=g.s.duplicate(true)
	g.s=invalid
	eq("无效新档",true,not dir.save("clock",g,view,options).is_empty())
	eq("原档保留",original,FileAccess.get_file_as_string(path))
	g.s=before
	var broken=["<<",JSON.stringify(old),original.replace("survey","north")]
	for pair in [["format","1"],["digest",12],["payload",{}]]:
		var wrap=JSON.parse_string(original)
		wrap[pair[0]]=pair[1]
		broken.append(JSON.stringify(wrap))
	for pair in [["state","scenario",[]],["state","version","1"],["state","algorithm",true],["state","spent",14],
			["state","series",[6]],["state","reports",0],["state","day",0],["state","part",1.],["state","decisions",[{"day":3}]],
			["view","poses",{"A":{"x":1}}],["view","area","E"],["view","previous","W"],["view","selection",[]],["view","skipped",1],["view","mail_stowed","text"],
			["options","skin","wrong"],["options","light",true],["options","guide",0],["options","scale",12]]:
		var wrap=JSON.parse_string(original)
		var d=JSON.parse_string(wrap.payload)
		d[pair[0]][pair[1]]=pair[2]
		wrap.payload=JSON.stringify(d,"",true,true)
		wrap.digest=wrap.payload.sha256_text()
		broken.append(JSON.stringify(wrap))
	for err in broken:
		var f=FileAccess.open(path,FileAccess.WRITE)
		f.store_string(err)
		f.close()
		eq("损坏检查",true,not dir.restore("clock",g).error.is_empty())
		eq("坏档保留",err,FileAccess.get_file_as_string(path))
		eq("未影响当前局",before,g.s)

func _initialize():
	rules()
	weather()
	replay()
	corruption()
	print("BOUNDARY_CHECKS=",checks," FAILURES=",errors)
	quit(1 if errors or checks<4138 else 0)
