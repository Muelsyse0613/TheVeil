extends RefCounted
## National registers use the same immutable projection as the local sheets.
## The rail drawing is a topological diagram of the existing public edges.
const H=preload("res://ui/hall.gd")
const Net=preload("res://sim/network.gd")
const Dispatch=preload("res://sim/dispatch.gd")
const Works=preload("res://sim/works.gd")
const Towns=preload("res://sim/towns.gd")
const MAIN=Color("d4bf98")
const PEN=Color("937e5e7f")
const MODE={"rail":Color("efc786"),"road":Color("d6d1bd"),"river":Color("88c9d4")}
const CLASSES=["all","rail","river","road"]
const VERTICES={"A":Vector2(.54,.86),"B":Vector2(.27,.68),"C":Vector2(.70,.48),"D":Vector2(.53,.09),
	"F":Vector2(.095,.45),"G":Vector2(.44,.44),"H":Vector2(.27,.275),"I":Vector2(.09,.115),
	"J":Vector2(.815,.135),"K":Vector2(.927,.51),"L":Vector2(.095,.87),"M":Vector2(.86,.87)}
const NODE_SHIFT={"B":Vector2(-4,30),"G":Vector2(-47,-14),"C":Vector2(6,-29),"A":Vector2(0,29),"F":Vector2(-4,-29),
	"J":Vector2(0,-27),"D":Vector2(-1,-26),"K":Vector2(-5,-30),"H":Vector2(6,-28),"I":Vector2(1,-26)}

static func active_assets(u):
	var m=u.hud.controller
	var owned=u.game.places("owned")
	var sites=u.game.places("known")
	var current=u.exhibit
	if current not in sites:current=m.view if m.view in sites else m.selection if m.selection in sites else "A"
	for k in sites:
		if u.hover=="projects/"+k:current=k
	u.exhibit=current
	var started=sites.filter(func(k):return u.s.regions[k].job or u.s.regions[k].private_job).size()
	H.heading(u,"自治与直辖共 %d 城    /    %d 地在建    /    国库 %d 镑"%[u.game.places("city").size(),started,u.s.treasury])
	var area=H.area(u,1470.)
	var rect=area.grow_individual(0,0,-area.size.x*.401,0)
	var view=area.grow_individual(-rect.size.x-45,0,0,0)
	H.slab(u,rect)
	var x=rect.position.x+28
	var w=rect.size.x-56
	var y=rect.position.y+15
	u.sunk(Rect2(x,y,w*.45,39),"地 方 工 程 簿",21,H.WHITE,u.SERIF,0)
	u.sunk(Rect2(x+w*.45,y,w*.55,39),"已纳管 %d 处    /    已勘明 %d 处"%[owned.size(),sites.size()],16,H.GILT,u.SERIF,2)
	y+=56
	var fractions=[0.,.192,.365,.52,.865,1.]
	line(u,Rect2(x,y,w,30),fractions,["地区","常住人口","税入","主要工程","城务"],true)
	y+=39.
	H.rule(u,x,y,w)
	var step=minf(101.,(rect.end.y-y-48.)/sites.size())
	var groups=owned.duplicate()
	for k in sites:
		if not k in groups:groups.append(k)
	for k in groups:
		var a=u.s.regions[k]
		var info=u.c.regions[k]
		var is_owned=a.owned
		var local=u.report.regions.get(k,{})
		var status=a.job if a.job else a.private_job
		var school=u.c.towns.modes[a.civic.mode] if a.city else "待设镇" if k=="C" and a.civic.petition else "据点" if a.owned else "待纳管"
		var words="暂无工程" if is_owned else "可设常驻营地"
		var accent=H.LEMON if k==current else H.WHITE
		if status:words=status.title+("    停工" if status.get("stall","") else "    余 %d 月"%status.left)
		var box=Rect2(x,y,w,step)
		var hover=u.hit(box,"projects/"+k)
		if k==current:mark(u,box,H.GILT)
		var cells=[info.name,str(a.pop) if is_owned else "—","%d 镑"%local.tax if is_owned else "—",words,school]
		var event_color=H.RUST if status.get("stall","") else H.COOL if status else H.MIST
		var colors=[accent,H.WHITE,H.WHITE,event_color,H.GILT if a.city else H.MIST]
		var details=step>=72.
		line(u,Rect2(x,y,w,step-(28 if details else 0)),fractions,cells,false,colors)
		if details:
			var note=info.role+"   ·   "+info.resource
			if a.job and a.private_job:note+="   /   地方另建 "+a.private_job.title
			u.sunk(Rect2(x+10,y+step-40,w-20,25),note,14,H.DIM,u.SANS,0)
		y+=step
		u.line(Vector2(x,y),Vector2(x+w,y),PEN,.9)
	var footer=rect.end.y-46.
	if footer-y>113:
		var end=Rect2(x,footer-102.,w,87.)
		u.sunk(end.grow_individual(-4,0,-w*.68,0),"本月维持费",16,H.MIST,u.SANS,0)
		u.sunk(end.grow_individual(-w*.26,0,-w*.5,0),"%d 镑"%u.report.maint,23,H.WHITE,u.SERIF)
		u.sunk(end.grow_individual(-w*.56,0,-w*.17,0),"地方自筹",16,H.MIST,u.SANS,0)
		var total=0
		for item in u.report.enterprises.values():total+=item.paid
		u.sunk(end.grow_individual(-w*.78,0,-4,0),"%d 镑"%total,23,H.COOL,u.SERIF,2)
		H.rule(u,x,footer-2,w)
	u.sunk(Rect2(x,footer,w,34),"点选地区查工程报价     ·     地方自筹不动用国库",15,H.DIM,u.SANS)
	portrait(u,view,current)
	H.shelf(u,["network","stock/food","policy","choose/science","guide"],["路网投资","粮煤调度","民生与配给","派出科考队","测绘局残图"])

static func portrait(u,r,k):
	var a=u.s.regions[k]
	var info=u.c.regions[k]
	H.slab(u,r,Color("08151df7"))
	var x=r.position.x+31.
	var w=r.size.x-62.
	var photo=Rect2(r.position+Vector2(1,1),Vector2(r.size.x-2,r.size.y-335.))
	var kind={"A":3,"B":3,"C":2,"D":5,"K":2,"F":1,"J":5}.get(k,4)
	var path="res://art/survey/"+k+".png"
	if ResourceLoader.exists(path):
		var img=u.photos.get(k)
		if not img:
			img=load(path)
			u.photos[k]=img
		var sr=img.get_size()
		var span=photo.size*minf(sr.x/photo.size.x,sr.y/photo.size.y)
		u.draw_texture_rect_region(img,photo,Rect2((sr-span)*.5,span))
	else:H.scene(u,photo,kind)
	u.fade(Rect2(photo.position.x,photo.end.y-137.,photo.size.x,138.),Color("08151d00"),Color("08151dff"))
	u.sunk(Rect2(x,photo.end.y-68.,w,53),info.name,29,H.WHITE,u.title_face(info.name),0)
	u.sunk(Rect2(x,photo.end.y-12.,w,33),"测绘留影    /    "+info.role,15,H.GILT,u.SERIF,0)
	var y=photo.end.y+39.
	if a.city:
		var jobs=Towns.employment(u.c,a)
		var homes=Towns.room(u.c,a)
		H.prose(u,Vector2(x,y),w,"可住 %d 人，现有岗位 %d 个。已扩建 %d 处街区。"%[homes,jobs,a.lots.size()],17,H.WHITE)
	else:
		H.prose(u,Vector2(x,y),w,info.get("note",info.hint),17,H.WHITE,null,3)
	y=r.end.y-174.
	H.rule(u,x,y-5,w)
	if a.owned and k in u.c.towns.sites:
		H.link(u,Rect2(x,y+5,w*.5,49),"city/"+k,"市政厅" if a.city else "设镇与规划")
		H.link(u,Rect2(x+w*.5,y+5,w*.5,49),"supply/"+k,"市场与库存")
	elif a.owned:H.link(u,Rect2(x,y+5,w,49),"supply/"+k,"市场与库存")
	else:H.link(u,Rect2(x,y+5,w,49),"locate/"+k,"在大陆图上定位")
	H.button(u,Rect2(x,y+62,w,48),"survey/"+k if a.city else "projects/"+k,"营建    ·    前往选地" if a.city else "查阅地方工程")
	H.link(u,Rect2(x,y+117,w,39),"visit/"+k,"前往"+info.name,false,16)

static func line(u,r,offsets,words,header=false,colors=[]):
	for j in words.size():
		var rect=Rect2(r.position+Vector2(offsets[j]*r.size.x+9,0),Vector2(r.size.x*(offsets[j+1]-offsets[j])-14,r.size.y))
		var color=H.GILT if header else colors[j] if colors else H.WHITE
		u.sunk(rect,str(words[j]),15 if header else (18 if not j else 16),color,u.SERIF if header or not j else u.SANS,0 if not j else 1)

static func mark(u,r,color):
	u.fade(r,Color(color,.139),Color(color,.048),true)
	u.line(r.position,r.position+Vector2(0,r.size.y),color,2.)

static func eligible(u,id):
	var e=u.report.net[id]
	return e.held or e.charted or id=="gd"

static func network(u):
	var list=u.report.net
	var key=u.detail.get_slice("/",0)
	if not key in CLASSES:key="all"
	var filters=["全部","铁路","河运","陆路"]
	var modes=CLASSES.map(func(t):return "network/"+t)
	var open=[]
	var n=0
	var blocked=0
	var busy=0
	for id in list:
		var e=list[id]
		if not eligible(u,id):continue
		if e.held:
			if not e.cap:blocked+=1
			else:
				n+=1
				if e.cap==e.used:busy+=1
		if key=="all" or e.mode==key:open.append(id)
	H.heading(u,"通车通航 %d 段    /    满载 %d 段    /    货运中断 %d 段"%[n,busy,blocked])
	var r=H.area(u,1500.)
	var left=r.grow_individual(0,0,-r.size.x*.536,0)
	var right=r.grow_individual(-left.size.x-39,0,0,0)
	board(u,left,key)
	H.slab(u,right)
	var x=right.position.x+25.
	var y=right.position.y
	var w=right.size.x-50.
	H.group(u,Rect2(x,y+11,w,49),modes,filters,CLASSES.find(key))
	y+=69.
	var widths=[0.,.302,.611,.829,1.]
	line(u,Rect2(x,y,w,40),widths,["线路","起讫","当月货运","已用 / 限额"],true)
	y+=45.
	H.rule(u,x,y,w)
	var per=maxi(8,floori((right.size.y-169.)/(48.*u.text_scale)))
	var h=(right.end.y-y-53.)/per
	var pages=maxi(1,ceili(float(open.size())/per))
	var page=clampi(int(u.detail.get_slice("/",1)),0,pages-1)
	var color=H.WHITE
	if not open:
		H.centre(u,right.get_center(),w,70,"尚无已勘明的该类路线",18,H.MIST,u.SERIF)
	for j in range(page*per,mini(open.size(),(page+1)*per)):
		var id=open[j]
		var p=u.c.routes[id]
		var e=list[id]
		var origin=u.game.region_name(e.a)
		var dest=u.game.region_name(e.b)
		var rect=Rect2(x,y,w,h)
		var hot=u.hit(rect,"route/"+id)
		var accent=MODE[e.mode]
		if hot:mark(u,rect,accent)
		color=H.RUST if not e.cap or e.used>=e.cap else H.COOL if e.used else H.MIST
		var desc="已满载" if e.used==e.cap else "临时便桥" if e.temporary else "可调度"
		if not e.held:desc="未纳管" if e.charted else "待勘明"
		elif not e.cap:desc="河道封冻" if e.reason=="河面封冻" else "渡口未开" if e.reason=="渡口未开" else "停运"
		var active="%d / %d"%[e.used,e.cap] if e.held else "—"
		var route_name=p.name
		line(u,rect,widths,[route_name,origin+"  ·  "+dest,desc,active],false,[H.LEMON if hot else H.WHITE,H.MIST,color if e.held else H.DIM,color])
		var a=rect.position+Vector2(0,h*.5)
		u.diamond(a,3.2,accent)
		y+=h
		u.line(Vector2(x,y),Vector2(x+w,y),PEN,.72)
		if e.held and e.cap and e.used:
			var begin=Vector2(x+w*.83+7,y-4)
			var len=w*.17-23.
			u.line(begin,begin+Vector2(len,0),PEN,2.)
			u.line(begin,begin+Vector2(len*e.used/e.cap,0),color,2.26)
	if pages<=1:
		u.sunk(Rect2(x,right.end.y-46,w,37),"双向共用运力    ·    点选线路查货单、征运或改造",14,H.MIST,u.SANS)
	else:H.pager(u,Rect2(right.get_center().x-142,right.end.y-49,284,39),"network/"+key+"/",page,pages)
	H.shelf(u,["layers","build","policy","stock/coal","ledger"],["在图上查看","各地工程","供给优先级","粮煤盘点","查阅总账"])

static func board(u,r,filter):
	H.slab(u,r,Color("0a1b23ee"))
	var mid=r.get_center().x
	var field=r.grow_individual(-40,-89,-40,-116)
	var title=r.position.y+38.
	var graph=u.report.net
	H.centre(u,Vector2(mid,title),r.size.x-55,46,"南 岸 联 运 图",23,H.WHITE,u.SERIF)
	for i in [-1,1]:H.flourish(u,Vector2(mid+142*i,title),i,H.HAIR)
	for i in range(1,9):
		var p=field.position+Vector2(field.size.x*i/9.,-10)
		var q=field.position+Vector2(-10,field.size.y*i/9.)
		u.line(p,p+Vector2(0,field.size.y+20),Color("86b5b911"),.92)
		u.line(q,q+Vector2(field.size.x+20,0),Color("86b5b911"),.92)
	var nodes={}
	var focus=u.hover.trim_prefix("route/") if u.hover.begins_with("route/") else ""
	for id in VERTICES:nodes[id]=field.position+field.size*VERTICES[id]
	for pass_id in 2:
		for k in graph:
			if (k==focus)!=(pass_id==1):continue
			var e=graph[k]
			if not e.exists:continue
			var a=nodes[e.a]
			var b=nodes[e.b]
			var delta=(b-a).normalized().orthogonal()
			var in_service=(e.held and e.cap>0) or k==focus
			var visible=filter=="all" or e.mode==filter
			var urgent=e.held and not e.cap
			var ink=H.LEMON if k==focus else H.RUST if urgent else MODE[e.mode] if in_service else H.SAGE
			var col=Color(ink,1. if k==focus else .92 if visible and (in_service or urgent) else .37 if visible and e.charted else .16 if visible else .062)
			var bend=15. if u.c.routes[k].mode=="rail" else -15. if u.c.routes[k].mode=="river" else 0.
			var path=[a,a.lerp(b,.26)+delta*bend,a.lerp(b,.74)+delta*bend,b]
			var thick=4.5 if k==focus else 2.75 if e.mode=="rail" else 2.
			if k==focus:u.path(path,Color(H.LEMON,.14),9.)
			if not in_service:
				for i in 3:u.draw_dashed_line(path[i],path[i+1],col,1.54,5.,true,true)
			else:
				u.path(path,col,thick)
				if e.mode=="rail":
					u.draw_dashed_line(path[1],path[2],Color("071016ce"),1.,4.,true,true)
			if urgent and visible:
				var p=(path[1]+path[2])*.5
				u.disk(p,8.,H.INK)
				u.symbol("close",p,6.8,H.RUST)
	for k in nodes:
		var p=nodes[k]
		var a=u.s.regions[k]
		var ink=H.LEMON if focus in graph and k in [graph[focus].a,graph[focus].b] else H.WHITE if a.owned else H.MIST if a.known else Color("939897")
		var rad=9. if a.city else 5. if a.owned else 4.
		var pos=p+NODE_SHIFT.get(k,Vector2(0,29))
		var rect=Rect2(pos-Vector2(40,17),Vector2(80,34))
		var hot=u.hit(rect,"locate/"+k)
		u.disk(p,rad+2.,H.INK)
		u.ring(p,rad,ink,1.6)
		if a.owned:u.disk(p,rad*.47,H.GILT)
		if a.city:u.ring(p,rad+3.,Color(H.GILT,.58),.87)
		H.centre(u,pos,88.,32.,u.game.region_name(k),17,H.LEMON if hot else ink,u.SERIF)
	var x=r.position.x+32
	var y=r.end.y-90.
	H.rule(u,x,y,r.size.x-64)
	for j in 3:
		var p=Vector2(mid+(j-1)*r.size.x*.27,y+30.)
		var key=CLASSES[j+1]
		u.line(p-Vector2(52.,0),p-Vector2(18.,0),MODE[key],2.6)
		H.centre(u,p+Vector2(27,0),77,31,u.c.modes[key],15,H.WHITE,u.SERIF)
	var note="虚线为待通道路    ·    点地名可回到大陆图"
	if focus in graph:
		var e=graph[focus]
		note=u.c.routes[focus].name+"    /    "+(e.reason if e.reason else "余 %d 批运力"%Net.remaining(e) if e.held else "尚未纳管")
	H.centre(u,Vector2(mid,y+62),r.size.x-60,30,note,15,H.RUST if focus in graph and graph[focus].reason else H.MIST,u.SANS)
