extends RefCounted
## A bound ledger on the superintendent's desk. Paper is an unmarked asset.
## Dispatch numbers, date stamps, graph, rules and links are typeset in-engine.
const Hope=preload("res://sim/hope.gd")
const H=preload("res://ui/hall.gd")
const Net=preload("res://sim/network.gd")
const HEAD=Color("51362a")
const VERDIGRIS=Color("1f544c")
const MARK=Color("78271b")
const INK=Color("33271d")
const RULE=Color("7a4e3364")
const CRIMSON=Color("9e3e28")
const TOPICS=["balance","waybills","invest","citizens","hope"]
const SECTIONS=["国库收支","粮煤货单","工程与研究","地方与迁居","希望"]
const FLOW={"buy":"收储","household":"民用","factory":"工场","buffer":"补货","warehouse":"调库","relief":"救济"}

# Cloth spine, stacked folios, edge gilding, opposing light at the gutter.
static func binding(u,r):
	var centre=r.get_center().x
	u.tile(u.LACQUER,r)
	u.draw_rect(r.grow(-4),Color("bb9759"),false,1.2)
	u.draw_rect(r.grow(-8),Color("a8804b"),false,.9)
	for i in 2:
		var dir=1. if i else -1.
		var l=Rect2(centre if i else r.position.x,r.position.y,r.size.x*.5,r.size.y)
		var sheet=l.grow_individual(-24 if not i else 0,-15,-24 if i else 0,-19)
		var outer=sheet.end.x if i else sheet.position.x
		for j in range(6,0,-1):
			var layer=Rect2(sheet.position+Vector2(dir*1.93*j,j*1.62),sheet.size)
			u.draw_rect(layer,Color("b9925a") if j%2 else Color("dbc796"))
			u.draw_rect(layer,Color("63472684"),false,.94)
		u.tile(u.RAG,sheet,Color("fff8e9"))
		u.draw_rect(sheet.grow(-9),Color("92644154"),false,.95)
		for pair in [[66.,.15],[31.,.24],[15.,.23],[6.,.29]]:
			var strip=Rect2(centre if i else centre-pair[0],sheet.position.y,pair[0],sheet.size.y)
			var col=Color(Color("43210d"),pair[1])
			var none=Color("45261800")
			u.fade(strip,col if i else none,none if i else col,true)
		u.line(Vector2(outer,sheet.position.y),Vector2(outer,sheet.end.y),Color("5f4229af"),1.69)
		u.fade(Rect2(outer-24 if i else outer,sheet.position.y,24,sheet.size.y),Color("58360f00") if i else Color("6137124a"),Color("6137124a") if i else Color("58360f00"),true)
	var p=Vector2(centre,r.end.y-20.)
	u.poly([p-Vector2(10,0),p+Vector2(10,0),p+Vector2(10,34),p+Vector2(0,26),p+Vector2(-10,34)],Color("782b24"))
	u.line(p-Vector2(7,0),p+Vector2(-7,29),Color("e8b56f7e"),1.)
	u.line(p+Vector2(7,0),p+Vector2(7,29),Color("e8b56f7e"),1.)

static func spread(u):
	var h=u.size.y-224.
	var w=minf(u.size.x-147.,h*2.)
	var r=Rect2((u.size.x-w)*.5,139,w,h)
	u.softshadow(r,.8,26.)
	binding(u,r)
	var result=[]
	for side in [0,1]:
		var half=Rect2(r.position+Vector2(r.size.x*.5*side,0),Vector2(r.size.x*.5,h))
		var leaf=half.grow_individual(-w*(.066 if not side else .042),-h*.092,-w*(.042 if not side else .066),-h*.11)
		result.append(leaf)
		var corner=leaf.position-Vector2(8,1) if not side else Vector2(leaf.end.x+8,leaf.position.y-1)
		u.draw_set_transform(corner,0.,Vector2(-1 if side else 1,1))
		u.tile(u.SCROLL,Rect2(-7,-17,53,53),Color("794930a1"))
		u.draw_set_transform(Vector2.ZERO)
		var p=leaf.position+Vector2(leaf.size.x*.5,leaf.size.y+21.)
		u.line(p-Vector2(34,0),p+Vector2(34,0),RULE,.89)
		u.diamond(p,3.,HEAD)
	return result

static func header(u,r,caption,note=""):
	var sz=r.size
	var a=r.position
	var face=u.title_face(caption)
	u.sunk_paper(Rect2(a+Vector2(40,-4),Vector2(sz.x-80,43)),caption,24,HEAD,face,1)
	u.line(a+Vector2(0,46),a+Vector2(sz.x,46),HEAD,1.12)
	u.line(a+Vector2(0,49),a+Vector2(sz.x,49),RULE,1.)
	if note:u.label(Rect2(a+Vector2(0,53),Vector2(sz.x,35)),note,15,HEAD,u.SANS,1)
	return a.y+(95. if note else 62.)

static func ruled(u,x,y,width,height,key,value,col=INK,root=false):
	u.label(Rect2(x+5,y,width*.55,height),key,17,HEAD,u.SERIF if root else u.SANS)
	u.label(Rect2(x+width*.53,y,width*.47-6,height),value,21 if root else 18,col,u.DIAL if root and value.is_valid_int() else u.SANS,2)
	u.line(Vector2(x,y+height),Vector2(x+width,y+height),RULE,.87)

static func chart(u,leaf,r):
	var history=u.game.reports
	var trace=[]
	var start=maxi(0,r.month-12)
	for i in range(start,mini(r.month-1,history.size())):trace.append(history[i].closing)
	if not trace:trace.append(r.opening)
	trace.append(r.closing)
	var hi=trace.max()
	var lo=trace.min()
	var gap=maxf(1.,float(hi-lo))
	var pos=leaf.position
	var size=leaf.size
	u.label(Rect2(pos,Vector2(size.x,29)),"结存变化   ·   近 %d 期"%trace.size(),14,HEAD)
	var box=leaf.grow_individual(-41,-35,-12,-13)
	for j in 4:
		var p=box.position+Vector2(0,box.size.y*(j/3.))
		u.line(p,p+Vector2(box.size.x,0),RULE,.87)
		if j in [0,3]:u.label(Rect2(pos.x,p.y-13,36,26),str(hi if j==0 else lo),13,HEAD,u.DIAL)
	var points=[]
	for j in trace.size():
		var t=1.-(trace[j]-lo)/gap
		var p=box.position+Vector2(box.size.x*j/(trace.size()-1.),box.size.y*t)
		points.append(p)
		if j:
			var a=points[j-1]
			u.poly([a,p,Vector2(p.x,box.end.y+2.),Vector2(a.x,box.end.y+2.)],Color(VERDIGRIS,.12))
	u.path(points,VERDIGRIS,1.92)
	for p in points:u.diamond(p,3.1,VERDIGRIS)

static func balance(u,l,r):
	var x=l.position.x
	var y=header(u,l,"收 支 总 目")
	var w=l.size.x
	var h=clampf((l.end.y-y-120.)/10.,26.,39.)
	var rows=[
		["月初现银",r.opening],["地方税入",r.tax],["行政、军费与旧铁路",-r.base],
		["公共设施维护",-r.maint],["签发命令",-r.cost],["科研经费",-r.research],
		["国家收储",-r.purchase],["本月净额",r.delta],["月末结存",r.closing]]
	for i in rows.size():
		var n=rows[i][1]
		var sum_line=i in [0,8]
		var val=("%d" if sum_line or not n else "%+d")%n
		var color=INK if sum_line else VERDIGRIS if n>0 else MARK if n<0 else HEAD
		if i in [7,8]:u.draw_rect(Rect2(x,y,w,h),Color("8f60301a"))
		ruled(u,x,y,w,h,rows[i][0],val+" 镑",color,sum_line)
		y+=h
	chart(u,Rect2(x,y+11,w,l.end.y-y-13),r)

static func table(u,box,cells,sizes,is_head=false,danger=false):
	var x=box.position.x
	var col=MARK if danger else HEAD if is_head else INK
	if is_head:u.draw_rect(box,Color("793e1c1c"))
	u.line(Vector2(x,box.end.y),box.end,RULE,.84)
	for i in cells.size():
		var w=sizes[i]*box.size.x
		var r=Rect2(x+2,box.position.y,w-5,box.size.y)
		u.label(r,str(cells[i]),16,col,u.SERIF if is_head or not i else u.SANS,0 if not i else 2)
		x+=w

static func cities(u,l,r):
	var y=header(u,l,"各 地 月 报")
	var h=minf(42.,(l.end.y-y-75.)/(r.regions.size()+1.))
	var w=l.size.x
	var x=l.position.x
	var columns=[.245,.175,.135,.145,.145,.155]
	table(u,Rect2(x,y,w,h),["地区","人口","税入","缺粮","缺煤","停工"],columns,true)
	for k in r.regions:
		var b=r.regions[k]
		y+=h
		var box=Rect2(x,y,w,h)
		var hot=u.hit(box,"supply/"+k)
		if hot:u.draw_rect(box,Color("9760232e"))
		table(u,box,[u.game.region_name(k),b.pop,b.tax,b.goods.food.missing,b.goods.coal.missing,b.stopped],columns,false,b.shortage or hot)
	y+=h+8.
	if l.end.y-y>156.:
		var width=minf(w,427.)
		u.tile(u.ETCHINGS.exchange,Rect2(l.get_center().x-width*.5,y+18.,width,width*.274),Color("866b45a8"))
	u.label(Rect2(x,l.end.y-46,w,32),"点地区查今日库存    ·    人口按人，货物按批",14,HEAD,u.SANS,1)

static func empty(u,l,cap,art):
	var w=minf(402.,l.size.x)
	var center=l.get_center()
	u.tile(u.ETCHINGS[art],Rect2(center.x-w*.5,center.y-w*.24,w,w*.274),Color("775c38bc"))
	u.label(Rect2(l.position.x,center.y+48,l.size.x,50),cap,18,HEAD,u.SERIF,1)

static func waybills(u,leaves,r,idx):
	var per=mini(8,floori((leaves[0].size.y-110.)/(53.*u.text_scale)))
	var pages=maxi(1,ceili(r.flows.size()/float(per*2)))
	idx=clampi(idx,0,pages-1)
	var start=idx*per*2
	for side in 2:
		var l=leaves[side]
		var at=start+side*per
		var y=header(u,l,"转 运 清 单" if not side else "转 运 续 表")
		if at>=r.flows.size():
			empty(u,l,"本月无跨地或收储货单" if not r.flows else "本月货单共 %d 笔"%r.flows.size(),"station")
			continue
		var h=(l.end.y-y-29.)/per
		for i in range(at,mini(at+per,r.flows.size())):
			var f=r.flows[i]
			var a=l.position.x
			var rect=Rect2(a,y,l.size.x,h)
			if f.path and u.hit(rect,"route/"+f.path[0]):u.draw_rect(rect,Color("7e452122"))
			var label=u.game.region_name(f.src)+" → "+u.game.region_name(f.dest) if f.src!=f.dest else u.game.region_name(f.src)+"本地"
			u.label(Rect2(a+2,y,l.size.x*.59,27),label,16,INK,u.SERIF)
			u.label(Rect2(a+l.size.x*.52,y,l.size.x*.48-3.,27),"%s   %d 批%s"%[FLOW[f.mode],f.amount,u.c.markets.goods[f.good].short],16,MARK,u.SANS,2)
			var detail=Net.route_names(u.c,f.path)
			if f.cost:detail+="    购入 %d 镑"%f.cost
			u.label(Rect2(a+3,y+28,l.size.x-6,26),detail,14,HEAD)
			y+=h
			u.line(Vector2(a,y),Vector2(l.end.x,y),RULE,.87)
	if pages>1:
		var mid=u.size.x*.5
		var y=leaves[0].end.y-14.
		for direction in [-1,1]:
			var i=(idx+direction+pages)%pages
			var rr=Rect2(mid+direction*191-114,y-14.,228,36)
			var hot=u.hit(rr,"chapter/waybills/"+str(i))
			u.label(rr,("前页" if direction<0 else "后页")+"    %d / %d"%[idx+1,pages],16,MARK if hot else HEAD,u.SERIF,1)

static func investments(u,leaves,r,idx):
	var l=leaves[0]
	var y=header(u,l,"本 月 签 发")
	var per=11
	var pages=maxi(1,ceili(r.expenses.size()/float(per)))
	var at=clampi(idx,0,pages-1)*per
	if not r.expenses:empty(u,l,"本月没有签发支出","works")
	for i in range(at,mini(at+per,r.expenses.size())):
		var row=r.expenses[i]
		var name=u.c.regions[row.id].name if row.id in u.c.regions else u.c.routes[row.id].name if row.id in u.c.routes else ""
		ruled(u,l.position.x,y,l.size.x,35.,name+"   "+row.text,"−%d 镑"%row.cost,MARK)
		y+=35.
	if pages>1:
		var rr=Rect2(l.position.x,l.end.y-46,l.size.x,41)
		var hot=u.hit(rr,"chapter/invest/"+str((idx+1)%pages))
		u.label(rr,"下一页    %d / %d"%[idx+1,pages],17,MARK if hot else HEAD,u.SERIF,1)
	l=leaves[1]
	y=header(u,l,"科 研 与 维 护")
	var values=[["研究课题",u.c.tech[r.lab.key].name if r.lab.key else "无"],["科研拨款","%d 镑"%r.research],["本月进度","%d 点"%(r.lab.points+r.lab.bonus)],["其中科考资料","%d 点"%r.lab.bonus]]
	for k in r.regions:
		var m=r.regions[k].maint
		if m:values.append([u.game.region_name(k)+"维护","%d 镑"%m])
	for k in r.deliveries:
		var row=r.deliveries[k]
		values.append([u.game.region_name(k)+"交付",row.name])
	var h=minf(42,(l.end.y-y)/values.size())
	for row in values:
		ruled(u,l.position.x,y,l.size.x,h,row[0],row[1])
		y+=h
	if r.lab.hold:u.label(Rect2(l.position.x,y,l.size.x,30),"本月经费不足，课题暂停",15,MARK)

static func civic(u,leaves,r):
	var l=leaves[0]
	var y=header(u,l,"地 方 自 筹")
	var cols=[.27,.2,.15,.18,.2]
	table(u,Rect2(l.position.x,y,l.size.x,37.),["市镇","上期","筹得","支出","结存"],cols,true)
	y+=37.
	for k in r.enterprises:
		var b=r.enterprises[k]
		table(u,Rect2(l.position.x,y,l.size.x,39.),[u.game.region_name(k),b.opening,b.income,b.paid,b.closing],cols)
		y+=39.
		if b.done or b.work:
			var both=[]
			if b.done:both.append("竣工  "+b.done)
			if b.work:both.append("动工  "+b.work)
			u.label(Rect2(l.position.x+5,y,l.size.x-10,28),"    ·    ".join(both),15,VERDIGRIS)
			y+=28.
	u.label(Rect2(l.position.x,l.end.y-60,l.size.x,32),"以上款项由地方商会承担，另册登记。",15,HEAD,u.SANS,1)
	l=leaves[1]
	y=header(u,l,"户 籍 迁 移")
	if not r.migration:empty(u,l,"本月没有居民迁移","exchange")
	for a in r.migration:
		var msg=u.game.region_name(a.from)+"  →  "+u.game.region_name(a.to)
		ruled(u,l.position.x,y,l.size.x,43,msg,"%s   %d 人"%[a.reason,a.amount],VERDIGRIS)
		y+=43.

static func accounts(u):
	var m=u.hud.controller
	var g=u.game
	var index=m.selected_ledger
	var last=g.reports.size()
	var h=u.size.y
	var w=u.size.x
	var old=index>=1 and index<=last
	var r=g.reports[index-1] if old else u.report
	var day=g.date(r.month).short+"   ·   "+("已结账" if old or u.s.result else "月末试算")
	H.heading(u,"")
	var tab=TOPICS.find(u.detail.get_slice("/",0))
	var sub=int(u.detail.get_slice("/",1))
	if tab<0:tab=0
	H.group(u,Rect2(w*.5-471,81,942,45),TOPICS.map(func(id):return "chapter/"+id),TOPICS.map(func(id):return H.roman(TOPICS.find(id)+1)+"   "+SECTIONS[TOPICS.find(id)]),tab,17)
	var leaves=spread(u)
	match tab:
		0:
			balance(u,leaves[0],r)
			cities(u,leaves[1],r)
		1:waybills(u,leaves,r,sub)
		2:investments(u,leaves,r,sub)
		3:civic(u,leaves,r)
		4:chronicle(u,leaves,r)
	var center=Vector2(w*.5,h-43)
	var prev=maxi(1,index-1) if old else last
	var following=index+1 if old and index<last else 0
	H.centre(u,center,290,48,day,17,H.WHITE,u.SERIF)
	if last:
		u.turns=["report/"+str(prev) if not old or index>1 else "", "report/"+str(following) if old else ""]
		if not old or index>1:H.link(u,Rect2(center.x-281,h-67,126,48),"report/"+str(prev),"←   上月")
		if old:H.link(u,Rect2(center.x+155,h-67,126,48),"report/"+str(following),"下月   →" if following else "本月   →")
	H.link(u,Rect2(60,h-67,133,48),"stock/food","粮食盘点")
	H.link(u,Rect2(217,h-67,133,48),"stock/coal","煤炭盘点")
	H.link(u,Rect2(w-365,h-67,138,48),"policy","民生与配给")
	H.link(u,Rect2(w-199,h-67,138,48),"network","线路与运力")

# The national ledger records the consequences already present in each
# statement. The small district index refers to the historical period.
static func chronicle(u,leaves,r):
	var data=Hope.collect(u.game.reports,r)
	var l=leaves[0]
	var title=u.game.date(data.start).short+"   —   "+u.game.date(data.end).short
	var y=header(u,l,"希   望",title)
	var width=minf(l.size.x,436.)
	var etch="station" if data.reopened else "exchange" if data.settled else "mill"
	u.tile(u.ETCHINGS[etch],Rect2(l.get_center().x-width*.5,y,width,width*.274),Color("6b542dd1"))
	y+=width*.274+9.
	var rows=[
		["设市与招工迁入","%d 人次"%data.settled,VERDIGRIS],
		["开仓与跨区救济","%d 批"%data.relief,VERDIGRIS],
		["大宗补给恢复","%d 次"%data.reopened,VERDIGRIS],
		["有居民未领足粮煤","%d 个月"%data.unserved,MARK if data.unserved else INK],
		["断供后外迁","%d 人次"%data.left,MARK if data.left else INK]]
	var h=minf(52.,(l.end.y-y-12)/rows.size())
	for line in rows:
		ruled(u,l.position.x,y,l.size.x,h,line[0],line[1],line[2])
		y+=h
	l=leaves[1]
	y=header(u,l,"地 方 纪 事","按所选月回溯至多十二个月")
	h=minf(112.,(l.end.y-y-2.)/maxi(1,data.places.size()))
	for k in data.places:
		var entry=data.places[k]
		var x=l.position.x
		var w=l.size.x
		var flags=[]
		if entry.lack:flags.append("断供 %d 月"%entry.lack)
		if entry.apart:flags.append("断路 %d 月"%entry.apart)
		if entry.restored:flags.append(u.game.date(entry.restored).short+"复通")
		if entry.exposed:flags.append("失暖 %d 人月"%entry.exposed)
		if not flags:flags.append("粮煤按时发放" if entry.months else "本月设市")
		var notes=[]
		if entry.joined:notes.append("迁入 %d 人"%entry.joined)
		if entry.fled:notes.append("外迁 %d 人"%entry.fled)
		if entry.relief:notes.append("救济 %d 批"%entry.relief)
		if entry.jobs:notes.append("缺工 %d 人"%entry.jobs)
		if not notes:notes.append("空房可住 %d 人"%entry.empty if entry.empty else "住房已满")
		var block=Rect2(x,y,w,h)
		var hot=u.hit(block,"region/"+k)
		if hot:u.draw_rect(block,Color("57342112"))
		u.label(Rect2(x+4,y+2,94,h*.49),u.game.region_name(k),18,MARK if hot else HEAD,u.SERIF)
		u.label(Rect2(x+101,y+2,w-106,h*.49),"    ·    ".join(flags),15,MARK if entry.lack or entry.disconnected or entry.exposed else VERDIGRIS,u.SANS,2)
		u.label(Rect2(x+5,y+h*.48,w-10,h*.47),"    ·    ".join(notes),15,INK)
		y+=h
		u.line(Vector2(x,y),Vector2(x+w,y),RULE,.85)
