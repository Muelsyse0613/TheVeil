extends RefCounted
## A field guide bound in the same format as the Treasury books. No prices,
## losses or campaign thresholds are copied out of the simulation.
const H=preload("res://ui/hall.gd")
const Book=preload("res://ui/book.gd")
const CHAPTERS=["开局","测绘","建镇","越冬","救援","科研","操作"]
const SUBJECTS=[
	["guide","calendar"],["teams","region"],["city","projects","build","place"],
	["supply","reserves","stock","manifest","forecast"],["network","route","brief","agenda","policy","ending"],
	["research","syllabus"],["menu","sound","settings","about","view","save"]]
const SHORTCUTS=[
	["guide","测绘局的残图","agenda","待决事项"],
	["teams/science","科考队","locate/F","定位白榆湾"],
	["build","营建与城务","locate/C","定位铁松岭"],
	["stock/coal","调度煤炭","forecast","天幕观测"],
	["agenda","待决事项","policy","国家调度"],
	["research","南岸研究院","forecast","天幕观测"],
	["settings","偏好设置","save","存档室"]]

static func section_for(page):
	if page=="menu":return 0
	for i in SUBJECTS.size():
		if page in SUBJECTS[i]:return i
	return 0

static func text(u,i):
	var s=u.s
	var g=u.game
	var c=u.c
	var f=c.economy
	var a=s.academy
	match i:
		0:
			return ["南岸的第一年","station",
				"灯港靠穗谷的粮食和铁松岭的煤炭过冬。先让两条旧铁路维持供应，再选一处渡口、山口或矿脉，重开通往内陆的驿道。",
				"月末才结算生产、运输与税款。首冬先保民生，再培育新城。第五个供暖季结束会刊发复盘特号，此后仍可经营。",
				"已度过  %d  个供暖季"%s.winters,
				"第一道命令",
				[["看账","顶栏显示现有财货和本月预计变化。点国库看收支，点民粮或民煤看各地短缺。"],
				["派队","打开残图，选白榆湾。先读行程和费用，确认后派科考队西行。也可以从北线或东线开局。"],
				["结算","按 N 结算本月。要务会列出急事，点一项就能定位事发地，比较应对办法。"]]]
		1:
			var n=0
			for r in s.regions.values():n+=int(r.known)
			return ["循旧迹出发","scope",
				"斜线覆盖的浅色区域来自灾前测绘。地名和山川可供辨认，当地资源与设施要等调查后才会显露。",
				"点地名查看行程。队伍抵达后，打开队伍调度，选择调查。勘明后可以继续前行，也可以把资料带回灯港。",
				"已勘明  %d / %d  区    ·    资料  %d  份"%[n,s.regions.size(),s.samples],
				"从探路到常驻",
				[["西行","白榆湾有旧渡。调查后先设常驻营地，再修渡口。队伍过境和调查都不会让国界前移。"],
				["北上","从长桥坪探路前往镜山口，把旧底片带回灯港，可缩短尘带星历的研究时间。"],
				["东进","赤岩台适宜采矿。开工前查清接回旧路的补给线。人员能走的山道未必运得动大宗货物。"]]]
		2:
			var cities=0
			for r in s.regions.values():cities+=int(r.city)
			return ["从营地到城镇","exchange",
				"白榆湾和赤岩台可主动建镇。设营纳管后，打开设市规划，选择产业方向、移民来源、人数和投资。工期内要保持补给。",
				"住宅只提供空房。实际迁入还要有愿迁家庭、岗位、粮源和运输能力。每月最多迁入 100 人，户籍在两地同时划转。",
				"现有  %d  座城市    ·    国库  %d  镑"%[cities,s.treasury],
				"谁来安排街区",
				[["自治","可保留公共用地。地方用营建金逐块动工，优先承接有需求且付得起的规划。"],
				["指导与接管","在城中按 B 营建。指导可划用途或单独投资，接管暂停地方新单。切换时合同照常履行。"],
				["矿镇","铁松岭供给安定后可申请设镇。白榆湾河岸 I 可留给国家粮库分仓。"]]]
		3:
			return ["封河前的煤","mill",
				"白榆湾试验中，封河与复航取决于水温。天幕散去后，河冰仍可能滞留。打开营建图按 H 查看河务局预报。" if s.get("elm",{}) else "每年 11 月到次年 3 月供暖，12 月到次年 2 月河面封冻。天幕变浓时，穗谷粮产下降，各地煤耗上升。",
				"煤即使堆满铁松岭，封冻后也未必能运到白榆湾。可先在当地存煤，或者在封河前把通往穗谷的驿道修成公路。",
				"当前尘值  %d    ·    可预报  %d  个月"%[g.reading(),g.forecast().size()],
				"让储煤派上用场",
				[["建库","从营建里选地区，建国家煤库。普通仓街增加民间库存容量，国库调拨要用国家仓库。"],
				["收储","在物资调度中设置目标和每月预算。先保日用，再买市场余量。异地收储还要占用运力。"],
				["开仓","选保民生可自动救济，保生产还可供工场。选封存后要手动开仓。确认货已入库再过冬。"]]]
		4:
			return ["断路与救济","pit",
				"线路受损时，点要务查看影响。先救本月缺粮缺煤的人，再恢复运输。工场停产会减税，一座前哨短缺仍有补救时间。",
				"民心归零，或连续 %d 个月有至少 %d%% 的人口生活在缺粮或缺煤的地区，全国就会失守。失守后可读最后的月初档重试。"%[f.collapse_after,f.failure_share],
				"民心  %d    ·    连续大范围断供  %d / %d  月"%[s.morale,s.streak,f.collapse_after],
				"按轻重缓急处理",
				[["抢运","有存货先开仓，再查替代路线。调陆军架设便桥，或给可用驿道临时增运。永久修复需要另行签发。"],
				["配给","紧急配给每月损失 %d 点民心。缓过来就关闭，避免长期损耗。"%f.ration_loss],
				["节支","入不敷出时可暂停研究、降低收储预算、封存空库或停运有替代的线路。再看本月试算。"]]]
		5:
			return ["读懂研究图","dome",
				"按 R 开合研究院。由摄影、电报向上看 I、II 级。方向键选题。金色是选题，青色对勾是已掌握，锁表示尚缺前置。",
				"移过课题可追踪前后关系。点选或用方向键查看效果。选中尚未解锁的课题，可一次规划整条研究路线。",
				"已掌握  %d / %d    ·    每月预算  %d  镑"%[s.learned.size(),c.tech.size(),c.academy.budget[a.grant].price],
				"联测需要什么",
				[["前置","尘带星历把预报延至 3 个月。电报校时允许重建异地观测台。两项都完成才能研究多站联测。"],
				["联网","让镜山口或黑杉谷的观测台与灯港补给相通，联测才能预报 6 个月。断联会退回星历预报。"],
				["排期","罗马数字标出次序，一次只研一项。换项保留进度。拨款按月扣除，经费不足时暂停。"]]]
		_:
			return ["案头常用操作","works",
				"拖动平移，滚轮、双指滚动或捏合缩放。国家图上按 1、2、3 切换疆域、运路、供给。点地区可进入实景。",
				"地区内按 Q、E 转动镜头，点击建筑查看用途。按 Tab 在地图与地区间往返。右键或 Esc 关闭当前页面，地图上按 Esc 打开菜单。",
				"本局天幕编号  %d"%s.seed,
				"时间与存档",
				[["时钟","空格暂停或继续，N 结算本月。日照演出与经营时间分开，锁定夜景不会影响产量。"],
				["界面","F1 打开本页，F2 隐藏界面，F3 切换调度台，M 静音。Mac 上可配合 fn 使用功能键。"],
				["存档","F5 管理手动与月初自动存档。读档后保持暂停。新局沿用同一编号可以比较不同决策。"]]]

static func body(u,x,y,width,lines):
	var line=roundf(17.*u.text_scale*1.54)
	for txt in lines:
		u.label(Rect2(x,y,width,line),txt,17,Book.INK,u.SANS,0)
		y+=line
	return y

static func left_leaf(u,r,entry):
	var y=Book.header(u,r,entry[0])
	var w=r.size.x
	var x=r.position.x
	var text=[]
	var line=roundf(17.*u.text_scale*1.54)
	var needed=0.
	for j in [2,3]:
		var lines=u.wrap_lines(entry[j],u.SANS,roundi(17.*u.text_scale),w)
		text.append(lines)
		needed+=lines.size()*line
	var room=r.end.y-y-needed-55.
	var pic=clampf(minf(w,room*1400./384.-40.),0.,610.)
	if pic>125:
		var h=pic*384./1400.
		u.tile(u.ETCHINGS[entry[1]],Rect2(x+(w-pic)*.5,y,pic,h))
		y+=h+14.
	var spacing=clampf((r.end.y-y-needed-44.)*.45,8.,34.)
	y=body(u,x,y,w,text[0])+spacing
	y=body(u,x,y,w,text[1])
	var mark=r.end.y-36.
	u.line(Vector2(x,mark),Vector2(r.end.x,mark),Book.RULE,1.)
	u.label(Rect2(x,mark+1,w,36),entry[4],16,Book.VERDIGRIS,u.SERIF,1)
	return mark-y

static func right_leaf(u,r,entry,i):
	var y=Book.header(u,r,entry[5])
	var w=r.size.x
	var x=r.position.x
	var line=roundf(17.*u.text_scale*1.54)
	var text=[]
	var needed=0.
	var tag=roundf(30.*u.text_scale)
	for part in entry[6]:
		var lines=u.wrap_lines(part[1],u.SANS,roundi(17.*u.text_scale),w)
		text.append(lines)
		needed+=lines.size()*line+tag
	var mark=r.end.y-49.
	var spacing=clampf((mark-y-needed)/3.,5.,29.)
	for j in text.size():
		var p=Vector2(x+6,y+tag*.52)
		u.diamond(p,4.65,Book.CRIMSON)
		u.diamond(p,1.6,Color("f9e6cb"))
		u.label(Rect2(x+21,y,w-23,tag),entry[6][j][0],18,Book.MARK,u.SERIF)
		y=body(u,x,y+tag,w,text[j])
		if j!=2:y+=spacing
	var actions=SHORTCUTS[i] if not u.s.result else ["ending","查看复盘","save","存档室"]
	for j in 2:
		var width=(w-15)*.5
		u.action(Rect2(x+(width+15)*j,mark,width,48.),actions[j*2],actions[j*2+1],not j)
	return mark-y

static func paint(u):
	var i=clampi(int(u.detail),0,CHAPTERS.size()-1)
	H.heading(u,"卷 "+H.roman(i+1)+"    ·    "+CHAPTERS[i]+"        /        方向键或滚轮翻页")
	var entry=text(u,i)
	var leaves=Book.spread(u)
	var left=left_leaf(u,leaves[0],entry)
	var right=right_leaf(u,leaves[1],entry,i)
	if u.hud.controller.qa_mode and minf(left,right)<1.:
		push_error("Handbook overlap at %s   %s, %s"%[CHAPTERS[i],left,right])
	u.turns=["leaf/"+str(i-1) if i>0 else "","leaf/"+str(i+1) if i<CHAPTERS.size()-1 else ""]
	var ids=[]
	for n in CHAPTERS.size():ids.append("leaf/"+str(n))
	H.shelf(u,ids,CHAPTERS,i,1200.)
