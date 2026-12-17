extends RefCounted
## Non-simulation pages are displayed on the same brass inspector as orders.
static func paint(u):
	var m=u.hud.controller
	var s=u.s
	var c=u.c
	var g=u.game
	match u.page:
		"menu":
			u.eyebrow="天幕  /  北线回电   ·   0.1"
			u.heading="调度台"
			u.row("当前天幕","编号  %d"%s.seed)
			u.btn("close","回到地图",true)
			u.pair("save","存档与读档","new","开始新局")
			u.pair("settings","偏好设置","view","时光与镜头")
			u.choices(["skin/field","skin/cabin"],["测绘桌","机械调度台"],int(u.hud.skin=="cabin"))
			u.pair("help","调度员手册","sound","声音与试听")
			if s.result:u.btn("ending","查看结局")
			u.btn("about","制作与许可")
			u.btn("quit","退出游戏")
		"save":
			u.eyebrow="调度台  /  本机存档"
			for slot in ["manual","auto"]:
				var a=m.entries[slot]
				u.section("手动存档" if slot=="manual" else "月初自动存档")
				if a.error:u.para(a.error,16,u.RUBY if a.error!="暂无存档" else u.SUBTLE)
				else:u.para(a.msg,17,u.SEPIA)
				if slot=="manual":u.btn("store","保存当前进度",true)
				if not a.error:u.btn("load/"+slot,"读取"+("手动档" if slot=="manual" else "月初档"))
				u.rule()
			u.para("每次进入新月份时自动保存，读档后保持暂停。终局保留最后一个月初。",15,u.SUBTLE)
			u.btn("menu","返回调度台")
		"overwrite":
			u.heading="覆盖手动存档"
			u.body("保存当前进度后，以下手动存档会被替换。")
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
			u.heading="重返灯港"
			u.body("以天幕 %s 从第一年四月重新开始。未保存的进度会丢失，下次月结将替换自动档。"%u.detail)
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
			u.para("回电、预警与首班到货会自动暂停一次。关闭声音后仍会显示通知。",15,u.SUBTLE)
			u.pair("view","时光与镜头","menu","返回调度台")
		"sound":
			u.eyebrow="调度台  /  声音"
			u.switcher("option/mute","静音    ·    M",m.muted)
			u.gain_control("ui","界面操作")
			u.gain_control("notice","事件提示")
			u.gain_control("world","场景环境")
			u.gain_control("music","结局音乐")
			u.divider(u.x,u.y+3,u.w,u.SUBTLE)
			u.y+=9
			var names=["翻页","扳杆","盖章","回电","座钟","汽笛","河岸","弦乐"]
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
			u.eyebrow="天幕  /  试玩版 0.1"
			u.heading="北线回电"
			u.body("以 Godot 4.8 制作。场景、建筑、车辆、人物、界面、光照和配乐由本项目制作。")
			u.section("材质与字体")
			u.body("地表与建筑材质取自 Poly Haven，按 CC0 使用。地名与题字由本作逐笔绘制。另选用 Noto 宋体与黑体、朱雀仿宋和 Cinzel，按 SIL OFL 重新命名和子集化。")
			u.section("声音与乐器")
			u.body("操作和环境音剪自 Freesound 上的 CC0 现场录音。三段结局乐曲使用 Versilian Studios 社区版的钢琴和弦乐采样。录音者与出处见 FieldRecordings.txt。")
			u.para("Godot Engine © 2014–2026 Godot Engine contributors. MIT License.",15,u.SUBTLE)
			u.para("来源清单见 art/SOURCES.md，许可原文见 art/licenses。",15,u.SUBTLE)
			u.btn("menu","返回调度台")
		"help":
			u.eyebrow="铁路调度署  /  入职手册"
			u.section("先让灯港过冬")
			u.body("从复兴历十七年四月起，守住灯港十八个月。连续两月断供或民心归零，城市失守。库存恰好见底不算断供。")
			u.section("粮食和煤在哪里")
			u.body("穗谷的农场、铁松岭的矿场每月自动发货。点顶栏食品或燃料能看见产地余货、仓容和铁路瓶颈。工兵出勤会挤占煤运。")
			u.section("临冬前做选择")
			u.body("十一月至次年三月，农场少收粮，居民多用煤。点天文台看尘带预报，考虑扩建货站、改善供热或暂时配给。工程竣工次月起生效。")
			u.section("北方回讯")
			u.body("查线可恢复电报。签署协议、修复南北两段铁路，检查本地用煤和余下仓位，才有机会收到粮食。完成三班交换并存续到期，就能重建联系。也可以独立过冬。")
			u.section("操作")
			u.body("点击建筑或地名，拖动地图平移。滚轮和触控板缩放，Q / E 旋转，空格暂停，Tab 切图，Esc 返回，M 静音，F5 存档室，F2 隐藏界面，F3 切换界面风格。")
			u.pair("telegram","查阅电报","close","回到地图",true)
