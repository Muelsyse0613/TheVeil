extends "res://tests/opening.gd"
## Drive actual viewport buttons, wheel gestures and keyboard shortcuts. No calls
## to issue(), dispatch(), game.command() or skip_month() from this test.
var inputs=0
var month_count=0
var label=""
var places=""
var cases=[]
var expected_route=""
var shots={}
var interactive=false
var last_report={}
var checks=0

func expect(k,v,actual):
	checks+=1
	if v!=actual:
		printerr("%s 月 %d 字段 %s 期望 %s 实际 %s"%[label,main.game.s.month,k,str(v).left(140),str(actual).left(140)])
		errors+=1

func key(code):
	for down in [true,false]:
		var e=InputEventKey.new()
		e.keycode=code
		e.pressed=down
		root.push_input(e,true)
	inputs+=1
	await frames(2)

func press(pos,wheel=0):
	var mot=InputEventMouseMotion.new()
	mot.position=pos
	mot.global_position=pos
	root.push_input(mot,true)
	for pressed in [true,false]:
		var e=InputEventMouseButton.new()
		e.button_index=MOUSE_BUTTON_LEFT if wheel==0 else (MOUSE_BUTTON_WHEEL_DOWN if wheel>0 else MOUSE_BUTTON_WHEEL_UP)
		e.factor=absf(wheel) if wheel else 1
		e.position=pos
		e.global_position=pos
		e.pressed=pressed
		root.push_input(e,true)
	inputs+=1
	await frames(2)

func b(id,on_panel=false):
	if errors:return
	var h=main.hud
	var p=h.panel
	var control=p if on_panel else h
	var did_wrap=false
	for attempt in 32:
		for item in control.hits:
			if item.id!=id:continue
			if item.disabled:
				expect("disabled "+id,"",item.tip)
				return
			var pos=item.rect.get_center()
			if on_panel and id!="close" and (pos.y<91 or pos.y>=p.size.y-23):continue
			await press(control.global_position+pos)
			return
		if not on_panel or not p.visible or p.extent<1:break
		if p.scroll>=p.extent-.01:
			if did_wrap:break
			did_wrap=true
			await press(p.global_position+Vector2(44,p.size.y*.5),-120.)
		else:await press(p.global_position+Vector2(44,p.size.y*.5),6.)
	var names=[]
	for h1 in control.hits:names.append(h1.id)
	printerr("不可达：",id," ",p.page,"/",p.detail," ",main.view," modal ",h.modal," scroll ",p.scroll,"/",p.extent," ",names)
	errors+=1

func snap(name):
	if not interactive or shots.has(name) or errors:return
	shots[name]=true
	await frames(5)
	RenderingServer.force_draw(false)
	var im=root.get_texture().get_image()
	if im==null or im.is_empty() or im.get_size()!=root.size:
		printerr("Missing frame ",name)
		errors+=1
		return
	if im.save_png("res://.work/shots/ui-"+name+".png")!=OK:errors+=1
	im.resize(912,570,Image.INTERPOLATE_LANCZOS)
	if im.save_png("res://.work/shots/ui-"+name+"-sm.png")!=OK:errors+=1

func close_page():
	if main.current_page:await b("close",true)

func place_order(id):
	var c=main.game.c
	if c.projects.has(id):
		var p=c.projects[id]
		if p.crew=="civil":
			await close_page()
			await b("build")
		else:
			await close_page()
			await b("corps")
			await b("locate/D",true)
		await b("order/"+id,true)
		expect("工程确认","confirm",main.current_page)
		if errors:return
		await snap("order-"+id)
		if id=="survey":
			var before=main.game.s.duplicate(true)
			await press(Vector2(320,308))
			await key(KEY_SPACE)
			await key(KEY_TAB)
			expect("弹窗点击拦截",before,main.game.s)
			expect("弹窗不切图","W",main.view)
			expect("弹窗不推进",true,main.game.paused)
		await b("confirm/"+id,true)
		expect("工程令 "+id,id,main.game.s[p.crew].get("id",""))
	elif id in ["swap","lease"]:
		await close_page()
		await b("telegram")
		await b("trade",true)
		await snap("terms")
		await b("contract/"+id,true)
		await snap(id)
		await b("cmd/"+id,true)
		expect("协议",id,main.game.s.contract)
		await snap("signed")
		if id=="swap" and label=="T2":
			await b("cmd/stop",true)
			expect("停运",false,main.game.s.auto_trade)
			await b("reserve/12",true)
			expect("保留量",12,main.game.s.reserve)
			await b("reserve/6",true)
			await b("cmd/resume",true)
			expect("恢复",true,main.game.s.auto_trade)
	elif id in ["rat","free"]:
		await close_page()
		await b("policy")
		await snap("ration")
		await b("cmd/"+id,true)
		expect("配给",id=="rat",main.game.s.ration)
	else:expect("未知命令","fixture",id)

func save_restore():
	var snapshot=main.game.s.duplicate(true)
	var zone=main.view
	var pose=main.camera.transform
	await b("menu")
	await b("save",true)
	await b("store",true)
	if main.current_page=="overwrite":await b("overwrite_yes",true)
	await snap("archive")
	await close_page()
	await b("map")
	await b("next")
	await b("menu")
	await b("save",true)
	await b("load/manual",true)
	await b("restore_yes/manual",true)
	expect("中途读档",snapshot,main.game.s)
	expect("载入默认暂停",true,main.game.paused)
	expect("选中区域",zone,main.view)
	expect("镜头",true,pose.is_equal_approx(main.camera.transform))
	expect("南段剩余工期",1,main.game.s.corps.get("left",-1))

func start_again(seed_num):
	await close_page()
	await b("menu")
	await b("new",true)
	await b("restart/"+str(seed_num),true)
	await b("start/"+str(seed_num),true)
	expect("新天幕",seed_num,main.game.s.seed)
	expect("重新进入灯港","A",main.view)
	expect("开局暂停",true,main.game.paused)
	expect("新局第一月",1,main.game.s.month)
	expect("新局决策清空",[],main.game.s.decisions)

func run_case(test):
	label=test.id
	await start_again(test.seed)
	for expected in test.monthly:
		if errors:break
		var m=expected.month
		expect("游戏月",m,main.game.s.month)
		for order in test.orders:
			if order.month!=m:continue
			for id in order.commands:
				await place_order(id)
				if errors:return
		if test.id=="T2" and m==4:await save_restore()
		if test.id=="T2" and m==7:
			await close_page()
			await snap("world")
		if m==3 and test.seed==48:
			await close_page()
			await b("forecast")
			await snap("prediction")
			await b("policy",true)
			await snap("trial")
		if not main.game.s.result:
			await b("next")
			month_count+=1
		if errors:return
		var r=main.game.s.reports.back()
		for field in expected:
			expect(field,expected[field],r.get(field,main.game.s.get(field)))
		if main.game.s.result:break
		if main.current_page=="trade" and main.game.s.exchanges==1:await snap("arrival")
		if main.current_page=="ledger":await snap("risk")
	expect("结局",test.expected_result,main.game.s.result)
	expect("结算页","ending",main.current_page)
	await snap(test.expected_result)
	if errors:return
	await b("statements",true)
	await b("report/1",true)
	expect("历史第一月",1,main.selected_ledger)
	await snap("history")
	await close_page()
	await b("show_end")
	print("GUI ",label," ",main.game.s.result,"  orders=",main.game.s.decisions.size(),"  clock=",main.game.s.month,"  errors=",errors)

func _run():
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await frames(9)
	if not main.qa_mode:quit(2);return
	var opts=OS.get_cmdline_user_args()
	interactive="shots" in opts
	if "cabin" in opts:
		await key(KEY_F3)
		expect("机械调度台","cabin",main.hud.skin)
	cases=main.Game.integers(JSON.parse_string(FileAccess.get_file_as_string("res://tests/fixtures/Tianmu_TestCases.json"))).cases
	if "big" in opts:
		await b("menu")
		await b("settings",true)
		await b("scale/3",true)
		expect("字号",1.3,main.hud.text_scale)
		await snap("large")
		await close_page()
	for id in ["T2","T0","T1","T5","T6","T3","T4"]:
		if errors:break
		if opts.has("short") and id!="T2":continue
		for entry in cases:
			if entry.id==id:await run_case(entry)
	if not errors and not opts.has("short"):expect("测例月数",113,month_count)
	if errors:
		RenderingServer.force_draw(false)
		root.get_texture().get_image().save_png("res://.work/shots/ui-failure.png")
	print("PLAYER  inputs=",inputs," months=",month_count," checks=",checks," errors=",errors)
	quit(1 if errors or month_count<18 else 0)
