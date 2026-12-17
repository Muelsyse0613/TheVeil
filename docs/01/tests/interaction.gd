extends "res://tests/player.gd"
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
	if shot_id:await snap(shot_id)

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
		if kind=="factory":
			var pose=main.pivot
			await frames(23)
			expect("面板避让",true,main.camera.unproject_position(item.bounds.get_center()).x<main.hud.panel.position.x-10.)
			expect("不移动镜头记忆",true,pose.is_equal_approx(main.pivot))
		await snap("district-"+kind)
		picked=true
		break
	expect("可找到 "+kind,true,picked)

func zone(id):
	if errors:return
	await clean()
	if main.view!="W":await key(KEY_TAB)
	await frames(12)
	expect("城市均有地名",5,main.hud.map_labels.size())
	await b("pin/"+id)
	expect("城市档案",id,main.hud.panel.detail)
	await b("visit/"+id,true)
	await frames(14)
	expect("城区",id,main.view)
	expect("无直接地名",[],main.labels())

func rail(k):
	if errors:return
	await clean()
	var pts=main.district.layout.props[k]
	var point=pts[roundi((pts.size()-1)*.52)]
	var p=main.camera.unproject_position(Vector3(point[0],point[1]+.15,point[2]))
	await press(p)
	expect("路线 "+k,k,main.selection)
	expect("调度 "+k,"route",main.current_page)

func compare_controller():
	var g=main.game
	var h=main.hud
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
			await snap("regulator")
	await b("speed/1")
	await key(KEY_SPACE)
	await b("view")
	await b("mode/dusk",true)
	expect("锁定黄昏","dusk",main.light_mode)
	var pose=main.camera.transform
	await b("cam/right",true)
	expect("旋转",false,pose.is_equal_approx(main.camera.transform))
	await b("cam/minus",true)
	await b("cam/compass",true)
	expect("镜头复位",true,pose.is_equal_approx(main.camera.transform))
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

func stop_if_failed():
	if not errors:return false
	print("INTERACTION  inputs=",inputs," checks=",checks," errors=",errors)
	quit(1)
	return true

func _run():
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://.work/shots"))
	main=load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	label="HIT"
	await frames(9)
	interactive="shots" in OS.get_cmdline_user_args()
	if not main.qa_mode:quit(2);return
	await compare_controller()
	if stop_if_failed():return
	await start_again(41)
	for pair in [["station","region"],["observatory","forecast"],["home","confirm"],["train","route"],["grain","route"]]:
		await point(pair[0],pair[1],"visit-"+pair[0])
	for name in ["street","tug","bridge","factory"]:await nearby(name)
	if stop_if_failed():return
	await clean()
	await key(KEY_TAB)
	await frames(15)
	expect("最初为空白地图",false,main.district.groups.contact.visible)
	for a in main.labels():
		if a.id=="E":
			expect("旧图不加后缀","北汀",a.text)
			expect("未勘明",true,a.unknown)
	await b("pin/E")
	expect("无入口",false,main.hud.panel.hits.any(func(el):return el.id=="visit/E"))
	await clean()
	for k in ["ab","ac","ad","de"]:await rail(k)
	if stop_if_failed():return
	await zone("B")
	for pair in [["station","region"],["mill","region"],["windmill","region"],["farm","confirm"],["hub","confirm"],["grain","route"]]:
		await point(pair[0],pair[1])
	await nearby("stove")
	if stop_if_failed():return
	await zone("C")
	await nearby("tipple")
	if stop_if_failed():return
	await point("slope","region","location")
	expect("不扣款",9,main.game.s.materials_a)
	expect("引导至台地","town",main.selection)
	await point("town","confirm")
	await b("confirm/town",true)
	expect("工地",true,main.district.groups.work_town.visible)
	if stop_if_failed():return
	await zone("D")
	await point("plate","confirm")
	await point("ad","confirm")
	await point("de","confirm")
	await point("survey","confirm")
	if stop_if_failed():return
	await b("confirm/survey",true)
	await clean()
	await key(KEY_TAB)
	await frames(16)
	await b("next")
	expect("联络",true,main.game.s.wire)
	expect("尚未送货",0,main.game.s.exchanges)
	expect("显影开始",true,main.district.impression<.9)
	await frames(21)
	await snap("contact")
	await frames(75)
	expect("显影结束",1.,main.district.impression)
	expect("北岸建筑",true,main.district.groups.contact.visible)
	if stop_if_failed():return
	await zone("E")
	for k in ["trade","exchange","silo"]:
		await point(k,"trade","visit-"+k)
		expect("点击建筑显示名称",{"trade":"北汀车站","exchange":"谷物交易所","silo":"北汀粮栈"}[k],main.hud.panel.heading)
	await zone("C")
	await b("next")
	expect("谷底矿镇落成",true,main.district.groups.done_town.visible)
	await point("station","region","station-town")
	await clean()
	await key(KEY_TAB)
	await b("menu")
	await b("settings",true)
	await b("option/labels",true)
	await close_page()
	expect("隐藏地名",0,main.hud.map_labels.size())
	await point("A","region")
	await clean()
	await key(KEY_TAB)
	expect("回到上一个区域","C",main.view)
	if errors:
		RenderingServer.force_draw(false)
		root.get_texture().get_image().save_png("res://.work/shots/hit-error.png")
	print("INTERACTION  inputs=",inputs," checks=",checks," errors=",errors)
	quit(1 if errors or checks<200 else 0)
