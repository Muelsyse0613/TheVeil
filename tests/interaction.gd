extends "res://tests/drive.gd"
## Real viewport input for projected architecture, labels, rail corridors, controller
## detents, keyboard and trackpad gestures. No direct simulation commands.
func motion(p,delta=Vector2.ZERO,down=false):
	var e=InputEventMouseMotion.new()
	e.position=p
	e.global_position=p
	e.button_mask=MOUSE_BUTTON_MASK_LEFT if down else 0
	e.relative=delta
	root.push_input(e,true)

func button(p,down):
	var e=InputEventMouseButton.new()
	e.position=p
	e.global_position=p
	e.button_index=MOUSE_BUTTON_LEFT
	e.button_mask=MOUSE_BUTTON_MASK_LEFT if down else 0
	e.pressed=down
	root.push_input(e,true)
	inputs+=1

func drag(a,b):
	motion(a)
	button(a,true)
	# Configuration changes can refresh the pointer without a drag mask.
	motion(a)
	var steps=8
	for j in steps:
		motion(a.lerp(b,(j+1.)/steps),(b-a)/steps,true)
		await frames(1)
	button(b,false)
	await frames(2)

func zoom_gesture(p):
	var e=InputEventMagnifyGesture.new()
	e.factor=1.1
	e.position=p
	root.push_input(e,true)
	await frames(2)
	var s=main.span
	var g=InputEventPanGesture.new()
	g.delta=Vector2(0,2)
	g.position=p
	root.push_input(g,true)
	await frames(2)
	expect("双指缩放",true,main.span>s)
	inputs+=2

func clean():
	if errors:return
	if main.current_page:await key(KEY_ESCAPE)
	if main.selection:await key(KEY_ESCAPE)
	expect("解除选择","",main.selection)
	expect("检查面板关闭","",main.current_page)

func point(k,expected,shot_id=""):
	if errors:return
	await clean()
	if main.aside:await frames(18)
	var pos=main.camera.unproject_position(main.district.points[k])
	var actual=main.Maps.pick(pos,main.district,main.camera)
	expect(main.view+" 投影命中 "+k,k,actual)
	if errors:
		print("target ",k," pos ",pos)
		return
	motion(pos)
	await frames(2)
	expect(main.view+" 悬停 "+k,k,main.target)
	await press(pos)
	expect(main.view+" 点击 "+k,expected,main.current_page)
	if main.view!="W":expect("城区无常驻标牌",0,main.hud.map_labels.size())
	expect("档案名称",k,main.hud.panel.detail)
	if k=="mill" and main.view=="A":
		var pose=main.pivot
		await frames(23)
		expect("面板避让",true,main.camera.unproject_position(main.district.points[k]).x<main.hud.panel.position.x-10.)
		expect("不移动镜头记忆",true,pose.is_equal_approx(main.pivot))
	if shot_id:await shot(shot_id)

func nearby(kind):
	if errors:return
	await clean()
	if main.aside:await frames(18)
	var zone=main.district
	var picked=false
	for k in zone.buildings:
		var item=zone.buildings[k]
		if item.kind!=kind:continue
		var p=main.camera.unproject_position(item.bounds.get_center())
		if not Rect2(30,140,main.hud.size.x-60,main.hud.size.y-340).has_point(p):continue
		if main.Maps.pick(p,zone,main.camera)!=k:continue
		if main.hud.hits.any(func(a):return a.rect.has_point(p)):continue
		await press(p)
		expect("点选 "+kind,"place",main.current_page)
		expect("街区档案 "+kind,kind,main.hud.panel.detail)
		expect("不显示名牌",0,main.hud.map_labels.size())
		await shot("district-"+kind)
		picked=true
		break
	expect("可找到 "+kind,true,picked)

func compare_controller():
	var g=main.game
	var h=main.hud
	var initial_pose=main.camera.transform
	var initial_span=main.span
	var month=g.s.month
	for style in ["cabin","field"]:
		if errors:return
		if h.skin!=style:await key(KEY_F3)
		for i in [1,4,2,0,3]:
			await b("speed/"+str(i))
			expect("运行",false,g.paused)
			await b("pause")
			await frames(16)
			expect("暂停",true,g.paused)
			expect("挡位",float(g.c.calendar.speeds[i]),g.speed)
			if style=="cabin":expect("调速杆",float(i),h.gate)
		if style=="cabin":
			var a=Vector2(h.size.x-437.+153.,h.size.y-45.)
			await drag(a,a-Vector2(102,0))
			expect("拖动手柄落在 1×",1.,g.speed)
			await key(KEY_SPACE)
			expect("停止时钟",true,g.paused)
			a.x-=102.
			await drag(a,a+Vector2(108,-103))
			await frames(18)
			expect("拖出调速器回位",1.,h.gate)
			expect("拖出不启动",true,g.paused)
			await shot("regulator")
	await b("speed/1")
	await key(KEY_SPACE)
	await b("view")
	await b("mode/dusk",true)
	expect("锁定黄昏","dusk",main.light_mode)
	var pose=main.camera.transform
	expect("调速未跳月",month,g.s.month)
	expect("调速不改变镜头",true,pose.is_equal_approx(initial_pose))
	await b("cam/right",true)
	expect("旋转",false,pose.is_equal_approx(main.camera.transform))
	await b("cam/minus",true)
	await b("cam/compass",true)
	expect("镜头复位",true,initial_pose.is_equal_approx(main.camera.transform))
	expect("视幅复位",initial_span,main.span)
	if errors:
		print("View ",main.view," pivot=",main.pivot," angle=",main.angle," from=",initial_pose," after=",main.camera.transform)
		return
	await close_page()
	var start=Vector2(611,384)
	var span=main.span
	await zoom_gesture(start)
	expect("捏放",true,main.span<span)
	await press(start,-2)
	expect("滚轮",true,main.span<span*.9)
	await drag(start,start+Vector2(-121,64))
	expect("平移",false,pose.is_equal_approx(main.camera.transform))
	expect("拖动未选建筑","",main.selection)
	await key(KEY_F2)
	expect("隐藏",false,h.visible)
	await key(KEY_F2)
	await key(KEY_M)
	expect("静音",true,main.muted)
	await key(KEY_M)
	await key(KEY_F5)
	expect("存档快捷键","save",main.current_page)
	await close_page()
	await b("view")
	await b("cam/compass",true)
	await b("mode/auto",true)
	await close_page()

func close_page():
	if main.current_page:await key(KEY_ESCAPE)

func zone(id):
	if errors:return
	await clean()
	if main.view!="W":await key(KEY_TAB)
	await frames(13)
	expect("印刷地名 "+id,true,main.atlas.names.any(func(t):return t.id==id))
	for item in main.atlas.names:
		if item.id!=id:continue
		await press(item.rect.get_center())
		expect("地名点选",id,main.hud.panel.detail)
		await b("visit/"+id,true)
		expect("地区",id,main.view)
		await frames(16)
		break
	expect("无常驻标牌",[],main.hud.map_labels)

func _run():
	await boot()
	label="HIT"
	var g=main.game
	expect("地图开局","W",main.view)
	await key(KEY_TAB)
	await frames(20)
	expect("到灯港","A",main.view)
	await compare_controller()
	if errors:done("INTERACTION");return
	await clean()
	var before=g.s.duplicate(true)
	for k in ["station","observatory","home","grain","mill"]:await point(k,"place","visit-"+k)
	for name in ["street","tug","bridge"]:await nearby(name)
	if errors:done("INTERACTION");return
	await zone("B")
	for k in ["station","mill","windmill","farm","hub","grain"]:await point(k,"place")
	await nearby("stove")
	await zone("C")
	await nearby("tipple")
	await point("slope","place","location")
	await clean()
	if errors:done("INTERACTION");return
	await key(KEY_TAB)
	await frames(16)
	await press(main.atlas.project(main.atlas.points.K))
	expect("勘查前选中","K",main.hud.panel.detail)
	expect("不泄露现场",false,main.hud.panel.hits.any(func(h):return h.id=="visit/K"))
	await clean()
	await b("layer/lines")
	await frames(8)
	for mark in main.atlas.symbols:
		if mark.id not in g.c.routes:continue
		await press(mark.rect.get_center())
		expect("货运路径","route",main.current_page)
		expect("指定运段",mark.id,main.hud.panel.detail)
		break
	expect("视角和操作无经济副作用",true,before==g.s)
	done("INTERACTION")
