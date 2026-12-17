extends RefCounted
## Non-simulation pages are displayed on the same brass inspector as orders.
static func paint(u):
	var m=u.hud.controller
	var s=u.s
	var c=u.c
	var g=u.game
	match u.page:
		"menu":
			u.eyebrow="天幕  /  南岸复兴   ·   0.2"
			u.heading="调度台"
			u.row("当前天幕","编号  %d"%s.seed)
			u.btn("close","回到地图",true)
			u.pair("save","存档与读档","new","开始新局")
			u.pair("settings","偏好设置","view","时光与镜头")
			u.choices(["skin/field","skin/cabin"],["测绘桌","机械调度台"],int(u.hud.skin=="cabin"))
			u.pair("help","调度员手册","sound","声音与试听")
			u.btn("ending","查看结局" if s.result else "年度编年与复盘")
			u.btn("about","制作与许可")
			u.btn("quit","退出游戏")
		"save":
			u.eyebrow="调度台  /  本机存档"
			for slot in ["manual","auto"]:
				var a=m.entries[slot]
				u.section("手动存档" if slot=="manual" else "月初自动存档")
				if a.error:u.para(a.error,16,u.RUBY if a.error!="暂无存档" else u.SUBTLE)
				else:
					u.para(a.msg,17,u.SEPIA)
					if a.warning:u.para(a.warning,15,u.BURNT)
				if slot=="manual" and a.error not in [m.Archive.OLD,m.Archive.BLOCKED]:u.btn("store","保存当前进度",true)
				if not a.error:u.btn("load/"+slot,"读取"+("手动档" if slot=="manual" else "月初档"))
				u.rule()
			u.para("每次进入新月份时自动保存，读档后保持暂停。终局保留最后一个月初。",15,u.SUBTLE)
			u.btn("menu","返回调度台")
		"overwrite":
			u.heading="覆盖手动存档"
			u.body("原件将单独留存，另写当前进度。" if m.entries.manual.error==m.Archive.BAD else "保存当前进度后，以下手动存档会被替换。")
			u.para(m.entries.manual.get("msg",m.entries.manual.error),17,u.BURNT)
			u.btn("overwrite_yes","替换手动档",true)
			u.btn("save","取消")
		"restore":
			u.heading="读取存档"
			u.para(m.entries[u.detail].msg,17,u.BURNT)
			u.body("载入后，当前未保存的进度将丢失。")
			u.btn("restore_yes/"+u.detail,"读取并暂停",true)
			u.btn("save","取消")
		"new":
			u.heading="选择天幕"
			u.body("每个编号对应一组尘流。沿用原编号，可以比较你不同的决定带来的影响。")
			for k in c.seeds:
				u.btn("restart/"+str(k),"天幕  %d"%k+("  ·  当前" if s.seed==k else ""),s.seed==k)
			if not s.seed in c.seeds:u.btn("restart/"+str(s.seed),"当前天幕  %d"%s.seed)
			u.btn("menu","返回调度台")
		"restart":
			u.heading="重返南岸"
			u.body("以天幕 %s 从复兴历 17 年 4 月重新开始。未保存的进度会丢失，下次月结将替换自动档。"%u.detail)
			u.btn("start/"+u.detail,"开始新局",true)
			u.btn("new","重选天幕")
			u.btn("save","先存档")
		"settings":
			u.eyebrow="调度台  /  偏好"
			u.section("操作界面    ·    F3")
			u.choices(["skin/field","skin/cabin"],["测绘桌","机械调度台"],int(u.hud.skin=="cabin"))
			u.section("文字大小")
			u.choices(["scale/0","scale/1","scale/2","scale/3"],["90%","100%","115%","130%"],m.Archive.TEXT.find(u.text_scale))
			u.switcher("option/mute","静音    ·    M",m.muted)
			u.btn("sound","分项音量与试听")
			u.switcher("option/pause","首次事件自动暂停",g.auto_pause)
			u.switcher("option/guide","开局与建议提示",u.hud.guide)
			if u.hud.guide and u.hud.skipped:u.btn("resume_guide","恢复本局引导")
			u.switcher("option/labels","大陆图地名与旗标",m.paper_labels)
			u.switcher("option/quality","水面倒影与接触阴影",m.reflections)
			u.para("重要勘查、建镇和高风险预警会自动暂停。关闭声音后仍会显示通知。",15,u.SUBTLE)
			u.pair("view","时光与镜头","menu","返回调度台")
		"sound":
			u.eyebrow="调度台  /  声音"
			u.switcher("option/mute","静音    ·    M",m.muted)
			u.gain_control("ui","界面操作")
			u.gain_control("notice","事件提示")
			u.gain_control("world","场景环境")
			u.gain_control("music","复盘配乐")
			u.divider(u.x,u.y+3,u.w,u.SUBTLE)
			u.y+=9
			var names=["翻页","扳杆","盖章","呈报","座钟","汽笛","河岸","弦乐"]
			var ids=[]
			var active=m.sound.PREVIEWS.find(m.sound.audition)
			for id in m.sound.PREVIEWS:ids.append("preview/"+id)
			if m.muted:u.para("当前已静音。按 M 恢复声音。",16,u.RUBY)
			elif active>=0:u.para("正在试听"+names[active]+"，再按一次停止。",16,u.BURNT)
			else:u.para("点按试听，再按一次停止。",16,u.SUBTLE)
			u.choices(ids.slice(0,4),names.slice(0,4),active)
			u.choices(ids.slice(4),names.slice(4),active-4)
			u.y+=3
			u.pair("audio_reset","恢复默认音量","menu","返回调度台")
		"view":
			u.heading="时光与镜头"
			u.para("区域图每月演示一昼夜。自动模式在三倍及以上速度转为日间。大陆图保持测绘光照。",16)
			u.choices(["mode/auto","mode/dawn","mode/day","mode/dusk","mode/night"],["自动","清晨","白天","黄昏","夜间"],["auto","dawn","day","dusk","night"].find(m.light_mode))
			u.para("锁定日照只改变画面。天幕和供暖需求始终按真实游戏月份结算。",15,u.SUBTLE)
			u.rule()
			u.choices(["cam/left","cam/minus","cam/compass","cam/plus","cam/right"],["左转","缩小","复位","放大","右转"],-1)
			u.btn("close","返回地图查看",true)
			u.btn("settings","偏好设置")
			u.para("F2 隐藏或恢复界面。F3 在测绘桌和机械调度台之间切换。",15,u.SUBTLE)
		"quit":
			u.heading="离开调度台"
			u.body("本月未保存的进度将丢失。")
			u.btn("save","先存档",true)
			u.btn("exit_now","退出游戏")
			u.btn("close","继续游戏")
		"about":
			u.eyebrow="天幕  /  试玩版 0.2"
			u.heading="南岸复兴"
			u.body("以 Godot 4.8 制作。场景、建筑、车辆、人物、界面、光照和配乐由本项目制作。")
			u.section("材质与字体")
			u.body("地表与建筑材质取自 Poly Haven，按 CC0 使用。地名与题字由本作逐笔绘制。另选用 Noto 宋体与黑体、朱雀仿宋和 Cinzel，按 SIL OFL 重新命名和子集化。")
			u.section("声音与乐器")
			u.body("操作和环境音剪自 Freesound 上的 CC0 现场录音。复盘与失守乐曲使用 Versilian Studios 社区版的钢琴和弦乐采样。录音者与出处见 FieldRecordings.txt。")
			u.para("Godot Engine © 2014–2026 Godot Engine contributors. MIT License.",15,u.SUBTLE)
			u.para("来源清单见 art/SOURCES.md，许可原文见 art/licenses。",15,u.SUBTLE)
			u.btn("menu","返回调度台")
		"help":
			u.eyebrow="南岸行政署  /  调度员手册"
			u.pair("guide","灾前残图","agenda","待决事项",true)
			u.section("探路与返程")
			u.body("点地图上的地名，派科考队前往。抵达后再调查，带着资料回灯港。路过不会占领土地。铁松岭的煤仍由商人调运。")
			u.section("操作")
			u.body("点地图或建筑查看。拖动平移，滚轮、双指滚动或捏合缩放。按 Q 或 E 旋转地区，Tab 往返两张图。国家图上按 1、2、3 切换图层。")
			u.body("空格暂停，N 推进至月末，R 进入研究院。F2 隐藏界面，F3 切换操作台，F5 管理存档，M 静音。")
			u.btn("menu","返回调度台")
