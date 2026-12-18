extends RefCounted
## A separate leaf on the surveying desk. The plan and active camera remain
## in place while the reader turns to the local prices.
const Book=preload("res://ui/book.gd")
const Lots=preload("res://sim/parcels.gd")
const SEPIA=Color("3d2d20")
const FADED=Color("675037")
const STAMP=Color("7a3021")
const INK=Color("1a524b")
const RULE=Color("855f387d")

static func heading(u,x,y,w,main,sub):
	u.label(Rect2(x,y,w,26),sub,15,FADED,u.SERIF,1)
	u.label(Rect2(x,y+27,w,56),main,31,SEPIA,u.title_face(main),1)
	u.divider(x,y+87,w,STAMP)

static func row(u,x,y,w,symbol,words):
	u.label(Rect2(x,y,149,46),symbol,17,INK,u.SERIF,0)
	u.label(Rect2(x+151,y,w-152,46),words,16,SEPIA,u.SANS,2)
	u.line(Vector2(x,y+46),Vector2(x+w,y+46),RULE,.7)

static func draw(u):
	var w=520.
	var x=roundf(u.size.x*.5-586.)
	var y=roundf(u.size.y*.5-310.)
	var book=Rect2(x-49,y-38,1270,704)
	var shade=Rect2(Vector2.ZERO,u.size)
	u.hit(shade,"guide")
	u.draw_rect(shade,Color("030907c9"))
	u.hit(book,"bar")
	u.softshadow(book,.9,30)
	Book.binding(u,book)
	for page in [0,1]:
		u.draw_set_transform(Vector2(x+38 if not page else x+1134,y+1),0.,Vector2(-1. if not page else 1.,1.))
		u.tile(u.SCROLL,Rect2(-8,-7,58,58),Color("6e482bb1"))
		u.draw_set_transform(Vector2.ZERO)
	heading(u,x,y,w,"营 建 手 册","南岸调度署    ·    城务科")
	var a=u.g.c.towns
	var controls=[
		["单击或拖动","增选地块，从已选地起笔可擦除"],
		["1  至  4","切换住宅、商栈、货仓和轻工坊"],
		["Cmd Z  /  Ctrl Z","撤销一笔，已签合同照常履行"],
		["右键  /  Esc","撤回草案，再按一次退出营建"],
		["Shift  ＋  拖动","平移，也可按住鼠标中键拖动"],
		["滚轮  /  捏合","缩放，按 Q 或 E 旋转视角"],
		["G  /  F2","隐藏地界，或隐藏整套界面"],
		["空格  /  N","暂停或继续，或直接结算本月"]]
	if u.g.s.get("elm",{}):controls.append(["H","查看河冰、农时、供暖与改造"])
	else:controls.append(["B  /  Tab","退出营建，或返回大陆图"])
	for i in controls.size():row(u,x,y+99+i*47,w,controls[i][0],controls[i][1])
	u.label(Rect2(x,y+538,w,35),"细实线连着道路。只画四角的地块需要先接路。",16,SEPIA,u.SERIF)
	u.label(Rect2(x,y+575,w,35),"可从临路地块向外连选，一起开工。",16,INK,u.SERIF)
	x+=652.
	heading(u,x,y,w,"地 段 与 估 价",u.g.region_name(u.k)+"    ·    "+u.g.date().short)
	var line=[]
	var ward=""
	for id in u.plots:
		if u.plots[id].zone=="west" and u.plots[id].road:
			for other in u.plots[id].adj:
				if u.plots[other].zone=="west":
					line=[id,other]
					ward=u.plots[id].ward
					break
		if line:break
	if line:
		var q=Lots.price(u.g.c,u.r,line,"house")
		var name="相邻两块住宅    ·    "+ward
		u.label(Rect2(x,y+101,w,40),name,20,STAMP,u.SERIF,1)
		# An ink plan and two drives sharing their final stretch.
		for i in 2:
			var l=x+8+i*83
			u.draw_rect(Rect2(l,y+156,81,74),Color("3d605222"))
			u.draw_rect(Rect2(l,y+156,81,74),INK,false,1.)
			u.draw_rect(Rect2(l+13,y+168,53,30),INK)
			u.draw_rect(Rect2(l+24,y+196,18,10),INK)
			for n in 7:
				var d=l+17+n*6
				u.line(Vector2(d,y+194),Vector2(d+7,y+172),Color("edd5a088"),.71)
			u.path([Vector2(l+32,y+202),Vector2(l+32,y+214),Vector2(x+90,y+214)],STAMP,2.4)
		u.line(Vector2(x+90,y+213),Vector2(x+90,y+240),STAMP,2.5)
		for offset in [237,244]:u.line(Vector2(x,y+offset),Vector2(x+183,y+offset),SEPIA,1.2)
		u.label(Rect2(x+202,y+145,315,33),"分块 %d 镑    合用支路省 %d 镑"%[q.raw,q.saved],16,SEPIA,u.SANS,2)
		u.label(Rect2(x+202,y+181,315,33),"工期 %d 个月    可住 %d 人"%[q.months,q.total.homes],16,SEPIA,u.SANS,2)
		u.label(Rect2(x+187,y+218,330,38),("含紧缺加价    " if q.surcharge else "")+"合计 %d 镑"%q.cost,21,INK,u.SERIF,2)
	u.line(Vector2(x,y+271),Vector2(x+w,y+271),RULE)
	for i in 3:
		var mode=["auto","guide","take"][i]
		var text=["地方自行安排，仍可为公用设施留地。","先划用途等地方筹资，也可单独投资。","地方暂停接新单，已签工程继续施工。"][i]
		var yy=y+280+i*54
		u.label(Rect2(x+16,yy,85,49),a.modes[mode],18,STAMP if u.r.civic.mode==mode else INK,u.SERIF)
		if u.r.civic.mode==mode:u.diamond(Vector2(x+5,yy+24),3.6,STAMP)
		u.label(Rect2(x+102,yy,w-104,49),text,16,SEPIA,u.SANS,2)
	u.divider(x,y+449,w,RULE)
	u.label(Rect2(x,y+462,w,35),"月末交付房屋。有岗位、粮源和运力才会有人迁入。",16,SEPIA,u.SERIF)
	u.label(Rect2(x,y+500,w,35),"打开账簿的「希望」，可回看各城的迁居和救济。",16,SEPIA,u.SERIF)
	u.action(Rect2(x+109,y+560,302,51),"guide","返回营建    F1",true)
