extends RefCounted
## The research hall is a live wiring diagram. The table below it always
## describes the pinned topic. Hovering traces a route without replacing it.
const Hall=preload("res://ui/hall.gd")
const Science=preload("res://sim/academy.gd")
const PLATE=preload("res://art/fittings/normal.png")
const ENAMEL=preload("res://art/fittings/active.png")
const SEAT={"ephemeris":[94,-1,1],"joint":[88,0,-4],"clock":[94,-1,1],"block":[90,4,-2],
	"gauge":[86,-2,3],"lathe":[92,1,1],"vent":[90,2,1],"insulate":[88,-1,-4]}
const ORBIT=preload("res://art/drafting/orbit.svg")
const GEARS=preload("res://art/drafting/transmission.svg")
const OPTICS=["joint","block","lathe","insulate","ephemeris","clock","gauge","vent"]
const PALE=Color("a7c5c8")
const WIRE=Color("86a7a9")
const POWER=Color("ffc374")
const LIGHT=Color("ffe9bc")
const GLASS=Color("0f232c")
const SHADE=Color("050c10")
const CYAN=Color("80d5cf")

static func active(u):
	if u.detail in OPTICS:return u.detail
	if u.s.academy.main:return u.s.academy.main
	for k in ["ephemeris","clock","gauge","vent","joint","block","lathe","insulate"]:
		if k not in u.s.learned and not Science.unmet(u.s,u.c,k):return k
	return "joint"

static func move(u,code):
	var n=OPTICS.find(active(u))
	match code:
		KEY_UP:n=n%4
		KEY_DOWN:n=4+n%4
		KEY_LEFT:n-=1 if n%4 else -3
		KEY_RIGHT:n+=1 if n%4<3 else -3
	return "topic/"+OPTICS[n]

static func focus(u,key):
	var hot=u.hover.get_slice("/",1)
	var pin=hot if u.hover.begins_with("topic/") and hot in OPTICS else key
	var above=[]
	for k in OPTICS:
		if pin in u.c.tech[k].requires:above.append(k)
	return {"pin":pin,"prev":u.c.tech[pin].requires,"after":above}

static func paper(u,desk):
	var w=u.size.x
	var d=minf(w*.58,desk*1.25)
	u.tile(ORBIT,Rect2(-d*.41,desk*.59-d*.5,d,d),Color("c1c8ad35"))
	u.tile(GEARS,Rect2(w-d*.62,desk*.55-d*.5,d,d),Color("b3cbc439"))
	u.fade(Rect2(0,desk-111,w,111),Hall.CLEAR,Color("071217ce"))
	u.fade(Rect2(0,0,w,150),Color("071116fa"),Hall.CLEAR)
	# The two edge rules form the left and right scales of a single sheet.
	for edge in [24.,w-24.]:
		var side=1. if edge<w*.5 else -1.
		u.line(Vector2(edge,98),Vector2(edge,desk-32),Color("afc2b742"),.8)
		for j in range(int((desk-137)/14.)):
			var p=Vector2(edge,107+j*14)
			u.line(p,p+Vector2(side*(7. if j%5==0 else 3.),0),Color("cce5cd59"),.84)

static func header(u):
	var s=u.s
	var a=s.academy
	var w=u.size.x
	var day=u.game.date()
	var title=Hall.TITLES.research
	u.heading=title
	u.fade(Rect2(0,0,w,107),Color("04090df8"),Color("061115b2"))
	Hall.office(u,Vector2(72,51),29,6)
	u.sunk(Rect2(119,10,278,49)," ".join(title.split("")),30,Hall.WHITE,u.title_face(title),0)
	u.sunk(Rect2(120,56,260,28),"复兴历 %d 年 %02d 月    ·    已暂停"%[day.year,day.month],14,Hall.GILT,u.SERIF,0)
	var lane=Rect2(maxf(404.,w*.5-307.),12,minf(610.,w-820.),77)
	var x=lane.position.x
	var w2=lane.size.x
	if a.main:
		var t=Science.terms(s,u.c,a.main)
		var post=[a.main]+a.queue
		var plan=[]
		for k in post.slice(0,3):plan.append(u.c.tech[k].name)
		if post.size()>3:plan[-1]+="   +%d"%(post.size()-3)
		var name="  →  ".join(plan)
		var text="经费不足" if u.report.lab.hold else "正在主研"
		var label=Rect2(x+20,7,w2-40,45)
		var hot=u.hit(label,"syllabus/"+active(u))
		u.sunk(label,text+"    "+name,20,Hall.LEMON if hot else Hall.RUST if u.report.lab.hold else Hall.WHITE,u.SERIF)
		var line=Vector2(x+50,54)
		var progress=s.academy.progress[a.main]/float(t.total)
		u.line(line,line+Vector2(w2-100,0),Color("081416"),5.)
		u.line(line,line+Vector2(w2-100,0),Color("496568"),2.3)
		if progress>0.:u.line(line,line+Vector2((w2-100)*progress,0),POWER,2.8)
		u.diamond(line+Vector2((w2-100)*progress,0),4.2,LIGHT)
		u.sunk(Rect2(x,63,w2,27),"本项剩余 %d 个月     ·     每月 %d 镑     ·     科考资料 %d 份"%[t.months,t.price,s.samples],15,Hall.MIST,u.SANS)
	else:
		u.sunk(Rect2(x,11,w2,43),"选择课题立项，或指定远期目标",20,Hall.WHITE,u.SERIF)
		u.sunk(Rect2(x,53,w2,32),"已掌握  %d / %d      ·      科考资料  %d 份      ·      国库  %d 镑"%[s.learned.size(),u.c.tech.size(),s.samples,s.treasury],15,Hall.GILT,u.SANS)
	for side in [-1.,1.]:
		var pos=Vector2(lane.get_center().x+side*lane.size.x*.5,49)
		u.diamond(pos,3.9,Hall.GILT)
		for d in [-1.,1.]:u.line(pos+Vector2(0,d*9),pos+Vector2(0,d*25),Hall.HAIR,.95)
	Hall.link(u,Rect2(w-384.,28,109,46),"forecast","天幕观测",false,16)
	if not s.result:Hall.link(u,Rect2(w-261.,28,127,46),"next","推进至月末",false,16)
	var high=u.hit(Rect2(w-121,23,102,53),"close")
	var icon=Vector2(w-50,50)
	u.ring(icon,19.,Hall.LEMON if high else Hall.HAIR,1.15)
	u.symbol("close",icon,11,Hall.LEMON if high else Hall.GILT)
	u.sunk(Rect2(w-134,28,54,42),"返回",16,Hall.LEMON if high else Hall.WHITE,u.SERIF,2)
	Hall.rule(u,24,99,w-48,Color("af986683"))
	u.line(Vector2(0,101),Vector2(w,101),Color("060e15b6"),2.2)

static func cable(u,src,dst,mode,fulfilled=false):
	# The upper terminal is offset when two instruments share a parent.
	var route=[]
	var distance=src.y-dst.y
	var l=Vector2(0,maxf(13.,distance*.48))
	for j in 26:route.append(src.bezier_interpolate(src-l,dst+l,dst,j/25.))
	var active_line=mode in ["feed","lit"]
	var copper=POWER if mode=="feed" else CYAN if mode=="lit" else PALE if mode=="next" else Color("71a69d") if fulfilled else Color("627c80")
	if active_line:
		u.path(route,Color(copper,.08),13.)
		u.path(route,Color(copper,.20),7.)
	u.path(route,Color("060e15e0"),5.6)
	u.path(route,Color(copper,.78),4.2 if active_line else 2.85)
	u.path(route,LIGHT if mode=="feed" else Color("dfffff") if mode=="lit" else Color("132933"),1.3 if active_line else 1.1)
	if active_line and not u.hud.controller.qa_mode:
		var flow=fmod(Time.get_ticks_msec()*.00036,1.)
		var intensity=smoothstep(0.,.18,flow)*(1.-smoothstep(.83,1.,flow))
		for j in 4:
			var loc=src.bezier_interpolate(src-l,dst+l,dst,maxf(0.,flow-j*.021))
			u.disk(loc,5.-j*.5,Color(copper,intensity*(.11-.018*j)))
			u.disk(loc,2.2-.32*j,Color(Color("fff6dd"),intensity*(.8-.2*j)))
	for p in [src,dst]:
		u.line(p-Vector2(5,0),p+Vector2(5,0),SHADE,6.4)
		u.line(p-Vector2(4,0),p+Vector2(4,0),copper,3.7)
	var p=dst+Vector2(0,10)
	u.poly([p+Vector2(0,-6),p+Vector2(6,5),p+Vector2(0,2),p+Vector2(-6,5)],copper)

static func circuit(u,start,finish,a,b,track):
	var complete=a in u.s.learned or not a
	var mode="off"
	if b==track.pin:mode="lit" if (complete and a) or b in u.s.learned else "feed"
	elif a==track.pin:mode="next"
	elif b in track.prev or (b in u.s.academy.queue and a==u.s.academy.main):mode="lit" if b in u.s.learned or a and complete else "feed"
	cable(u,start,finish,mode,complete and a!="")

static func lock(u,p,color):
	u.ring(p+Vector2(0,-1),4.35,color,1.8,-PI,0.)
	u.draw_rect(Rect2(p-Vector2(6.1,1),Vector2(12.2,8.6)),color)
	u.line(p+Vector2(0,1),p+Vector2(0,5),SHADE,1.7)

static func cell(u,k,pos,span,pinned,track):
	var s=u.s
	var lab=s.academy
	var tech=u.c.tech[k]
	var learned=k in s.learned
	var current=k==lab.main
	var scheduled=k in lab.queue
	var missing=Science.unmet(s,u.c,k)
	var q=Science.terms(s,u.c,k)
	var progress=lab.progress[k]/float(q.total)
	var chosen=pinned==k
	var feed=k in track.prev
	var h=104.+maxf(0.,u.text_scale-1.)*41.
	var box=Rect2((pos-Vector2(span,h)*.5).round(),Vector2(span,h).round())
	var hot=u.hit(box.grow(4),"topic/"+k)
	var bright=hot or chosen or current
	var mark=CYAN if learned else LIGHT if bright else POWER if feed or scheduled else PALE if not missing else Color("91a4a7")
	var scale=box.size.y/104.
	var point=box.position+Vector2(51,52)*scale
	var right=box.end.x
	var name_x=box.position.x+roundf(109*scale)
	var inner=box.grow(-4)
	var rad=51.*scale
	if bright or feed:
		var halo=Color(POWER,.21 if chosen or hot else .085)
		u.fade(Rect2(point.x,box.position.y-13,right-point.x-13,16),Hall.CLEAR,halo)
		u.fade(Rect2(point.x,box.end.y-5,right-point.x-13,16),halo,Hall.CLEAR)
	var selected=bright or feed or learned
	var skin=ENAMEL if selected else PLATE
	var shade=Color(1.16,1.13,1.055) if hot else Color(.76,.93,.92) if learned else Color(.77,.82,.87) if missing and not selected and not scheduled else Color.WHITE
	if u.pressed=="topic/"+k:shade*=Color(.88,.86,.82)
	Hall.fitted(u,skin,box,104.,18.,shade)
	if chosen or hot:
		for j in 25:
			var d=Vector2.from_angle(PI*.5+j*PI/24.)
			u.line(point+d*(rad+1.),point+d*(rad+(6. if j%6==0 else 3.)),Color(POWER,.86),.95)
		if chosen:
			u.diamond(point-Vector2(rad+8,0),4.4,POWER)
			u.diamond(point-Vector2(rad+8,0),1.86,SHADE)
	var tone=Color(.75,.81,.91,.88) if missing and not bright and not scheduled else Color.WHITE if bright or feed else Color(.96,.98,.98)
	var seat=SEAT[k]
	var d=2.*roundf(seat[0]*scale*.5)
	var pivot=(point+Vector2(seat[1],seat[2])*scale).round()
	Hall.device(u,pivot+Vector2(1,2),d/2.05,k,Color("0000009a"),true)
	Hall.device(u,pivot,d/2.05,k,tone,true)
	var tw=right-name_x-13.*scale
	var title_col=LIGHT if chosen or hot else CYAN if learned else Hall.MIST if missing else Hall.WHITE
	u.sunk(Rect2(name_x,pos.y-h*.441,tw,34),tech.name,20,title_col,u.SERIF,0)
	u.sunk(Rect2(name_x,pos.y-14,tw,28),tech.gain,14,Hall.WHITE if not missing or bright else Hall.MIST,u.SANS,0)
	var info="%d 个月"%q.months
	var dy=pos.y+h*.267
	var lead=name_x
	var icon=Vector2(name_x+6.,dy)
	if learned:
		u.path([icon+Vector2(-5,0),icon+Vector2(-1,4),icon+Vector2(6,-4)],mark,2.3)
		info="待观测台联网" if k=="joint" and not lab.network else "已掌握"
		lead+=20
	elif current:
		info=("停拨" if u.report.lab.hold else "主研")+"  %d / %d"%[lab.progress[k],q.total]
	elif scheduled:
		var route=Science.estimate(s,u.c,Science.pending(s))
		var duration=route.stages[lab.queue.find(k)+1].months
		info="接续  "+Hall.roman(lab.queue.find(k)+2)+"   ·   %d 月"%duration
	elif missing:
		lock(u,icon,mark)
		lead+=20
		info="前置 %d 项"%missing.size()
	elif lab.progress[k]:
		info="续研  %d / %d"%[lab.progress[k],q.total]
	else:
		u.ring(icon,6.4,mark,1.2)
		u.path([icon-Vector2(0,4),icon,icon+Vector2(3,1)],mark,1.3)
		lead+=20.
	u.sunk(Rect2(lead,dy-14,tw+name_x-lead,28),info,14,mark,u.SANS,0)
	if (current or progress>0.) and not learned:
		var start=Vector2(name_x-2.,inner.end.y-5.)
		u.line(start,start+Vector2(tw,0),Color("617272"),1.55)
		if progress>0.:u.line(start,start+Vector2(tw*progress,0),POWER,2.65)

static func diagram(u,key,desk):
	var track=focus(u,key)
	var w=u.size.x
	var mid=w*.5
	var width=minf(w-158.,1430.)
	var span=minf(296.,(width-100.)*.25-18.)
	var dx0=(width-span)*.333333
	var dx1=dx0-.029*width
	var space=desk-119.
	var tier2=119.+space*.242
	var tier1=119.+space*.642
	var root=desk-40.
	var rh=49.+maxf(0.,u.text_scale-1.)*20.5
	var ends={}
	for i in 4:
		var branch=u.c.academy.branches[i]
		var t=Vector2(mid+dx0*(i-1.5),tier2)
		var f=Vector2(mid+dx1*(i-1.5),tier1)
		ends[branch.second]=t
		ends[branch.first]=f
		var centre=Vector2(t.x,139.+maxf(0.,tier2-249.)*.4)
		var lit=track.pin in [branch.first,branch.second]
		var title=Hall.LEMON if lit else PALE
		var space_text="  ".join(branch.name.split(""))
		Hall.centre(u,centre,132,34,space_text,17,title,u.SERIF)
		for side in [-1,1]:
			var offset=u.text_scale*branch.name.length()*13.+12
			var l=centre+Vector2(side*offset,0)
			var r=centre+Vector2(side*(span*.5-13.),0)
			u.diamond(l,2.65,title)
			u.line(l,r,Color(title,.54),.87)
			u.line(r-Vector2(side*26,3),r-Vector2(0,3),Color(title,.42),.72)
	var fork=Vector2(mid,root-27.)
	var dx2=dx1*.84
	u.line(fork-Vector2(1.5*dx2,0),fork+Vector2(1.5*dx2,0),SHADE,4.3)
	u.line(fork-Vector2(1.5*dx2,0),fork+Vector2(1.5*dx2,0),WIRE,1.7)
	for i in 4:
		var branch=u.c.academy.branches[i]
		var t=ends[branch.second]
		var f=ends[branch.first]
		var collar=-7. if branch.second!="joint" else -26.
		var socket=fork+Vector2((i-1.5)*dx2,0.)
		circuit(u,socket,f+Vector2(0,rh),"",branch.first,track)
		circuit(u,f-Vector2(0,rh),t+Vector2(collar,rh),branch.first,branch.second,track)
		if branch.first=="clock":
			circuit(u,f-Vector2(41,rh),ends.joint+Vector2(51,rh),"clock","joint",track)
		u.diamond(socket,4.5,Hall.GILT)
		u.diamond(socket,2.,SHADE)
	for k in OPTICS:cell(u,k,ends[k],span,key,track)
	u.line(fork,Vector2(mid,root-13),Color("c5ba96"),1.6)
	u.diamond(fork,5.4,Hall.GILT)
	u.diamond(fork,2.,SHADE)
	Hall.centre(u,Vector2(mid,root+5.),482,32,"基础摄影     ·     有线电报",17,Hall.GILT,u.SERIF)
	for side in [-1.,1.]:Hall.flourish(u,Vector2(mid+side*174.,root+6),side,Hall.HAIR)
	var left=mid-width*.5-38.
	for level in [["I",tier1],["II",tier2]]:
		var p=Vector2(left,level[1])
		Hall.centre(u,p,40,42,level[0],24,LIGHT,u.DIAL,false)
		for side in [-1.,1.]:
			u.line(p+Vector2(0,side*22),p+Vector2(0,side*48),Hall.HAIR,1.)
			u.diamond(p+Vector2(0,side*51),2.55,Hall.GILT)
	Hall.link(u,Rect2(left,root-16,175,42),"teams/science","科考队  ·  资料",false,15)
	if u.s.academy.main:
		Hall.link(u,Rect2(w-left-209,root-17,209,43),"syllabus/"+key,"调整次序   ·   %d 项"%Science.pending(u.s).size(),false,16)
	else:Hall.centre(u,Vector2(w-left-120,root+6),253,40,"方向键选题    ·    Esc 返回",14,Hall.MIST,u.SANS)

static func dial(u,c,r,key):
	u.disk(c+Vector2(0,5),r+5,Color("010508b9"))
	u.disk(c,r+4.,Color("0a1416"))
	u.ring(c,r+4.,Color("6c4b30"),2.4)
	u.ring(c,r+5.,Color("e3bd81"),1.17,PI,PI*1.56)
	Hall.device(u,c,r,key)
	for j in 3:
		var a=TAU*(j+.38)/3
		u.ring(c,r+11.,Color("bda579ab"),1.26,a,a+1.72)
		u.ring(c,r+14.,Color("e2c79472"),.9,a+.075,a+1.25)
		u.diamond(c+Vector2.from_angle(a)*(r+11.),3.,Hall.GILT)

static func detail(u,x,y,span,h,k):
	var lab=u.s.academy
	var tech=u.c.tech[k]
	var t=Science.terms(u.s,u.c,k)
	var finished=k in u.s.learned
	var reqs=tech.requires
	var state=u.game.date(u.s.learned[k]).short+"完成" if finished else "可立项"
	if k==lab.main:state="正在主研"
	elif k in lab.queue:state="已安排接续"
	elif Science.unmet(u.s,u.c,k):state="待完成前置"
	elif not finished and lab.progress[k]:state="保留进度  %d / %d"%[lab.progress[k],t.total]
	if finished and k=="joint" and not lab.network:state="等待观测台联网"
	u.sunk(Rect2(x,y+18,span*.48,44),tech.name,28,Hall.WHITE,u.title_face(tech.name),0)
	u.sunk(Rect2(x+span*.48,y+19,span*.52,44),state,16,CYAN if finished else Hall.GILT,u.SERIF,2)
	u.line(Vector2(x,y+70),Vector2(x+span,y+70),Color("a8997672"),1.)
	Hall.prose(u,Vector2(x,y+83),span,tech.effect,17,Color("dfebe9"))
	var dy=y+h-66
	var names=reqs.duplicate()
	if not reqs:
		for next in OPTICS:
			if k in u.c.tech[next].requires:names.append(next)
	u.sunk(Rect2(x,dy,88,40),"前置课题" if reqs else "后续课题",15,Hall.GILT,u.SANS,0)
	var off=x+97
	for id in names:
		var ready=id in u.s.learned
		var label=("已成  " if ready else "")+u.c.tech[id].name
		var hot=Hall.link(u,Rect2(off,dy,160.,40),"topic/"+id,label,true,16)
		u.diamond(Vector2(off+6,dy+20),3.4,CYAN if ready else Hall.LEMON if hot else Hall.GILT)
		off+=174.

static func divide(r):
	var half=roundf(r.size.x*.5)
	return [r.grow_individual(0,0,-half-8,0),r.grow_individual(-half-8,0,0,0)]

static func controls(u,x,y,w,h,key):
	var s=u.s
	var lab=s.academy
	var learned=key in s.learned
	var missing=Science.unmet(s,u.c,key)
	var route=Science.program(s,u.c,key)
	if key in lab.queue:
		route=Science.estimate(s,u.c,Science.pending(s).slice(0,2+lab.queue.find(key)))
	var names=[]
	var ids=[]
	for i in u.c.academy.budget.size():
		var b=u.c.academy.budget[i]
		names.append("%s  %d 镑"%[b.name,b.price])
		ids.append("do/grant///"+str(i))
	u.sunk(Rect2(x,y+18,93,41),"每月拨款",15,Hall.GILT,u.SANS,0)
	Hall.group(u,Rect2(x+92,y+13,w-92,47),ids,names,lab.grant,16)
	var estimate="至本项完成" if key in lab.queue else "全程" if missing else "剩余" if lab.progress[key] else "本项"
	if not learned:
		estimate+="  %d 个月    ·    共 %d 镑"%[route.months,route.cost]
		if route.using:estimate+="    ·    抵用 %d 份资料"%route.using
	elif lab.main:estimate="主研   "+u.c.tech[lab.main].name
	else:estimate="研究院正等候新的课题"
	var info=Rect2(x,y+67,w,35)
	u.sunk(info,estimate,17,LIGHT,u.SERIF)
	var rect=Rect2(x+5.,y+h*.486,w-10.,56)
	var note="下令后按月拨款，换项保留进度"
	if key=="ephemeris" and not learned:
		note="镜山底片已归档，工期已折减" if s.plates else "取回镜山底片可抵 %d 点进度"%u.c.academy.plate
	if learned:
		var dest="forecast" if key in ["ephemeris","joint"] else "network" if key=="block" else "build"
		Hall.button(u,rect,dest,{"forecast":"查看天幕预报","network":"投资铁路闭塞所","build":"查看可用工程"}[dest],false)
		note="国库余额   %d 镑"%s.treasury
	elif key in lab.queue:
		var parts=divide(rect)
		Hall.button(u,parts[0],"syllabus/"+key,"调整次序",false,17)
		Hall.button(u,parts[1],"do/detach","撤销全部后续",false,16)
		note="撤销后继续主研  ·  "+u.c.tech[lab.main].name
	elif lab.main==key:
		Hall.button(u,rect,"do/shelve","暂缓研究",false)
		note="保留进度，清空后续课题" if lab.queue else "暂缓后保留进度，停止拨款"
		if u.report.lab.hold:note="经费不足，待国库恢复后自动续研"
	elif missing:
		if lab.main and not route.path.slice(0,1+lab.queue.size())==Science.pending(s):
			var parts=divide(rect)
			Hall.button(u,parts[0],"plan/append/"+key,"追加路线",true,17)
			Hall.button(u,parts[1],"plan/program/"+key,"改按此路线",false,16)
			var extended=Science.program(s,u.c,key,true)
			if u.hover=="plan/append/"+key:
				note="追加后总计   %d 个月   ·   %d 镑"%[extended.months,extended.cost]
			else:note=route.name
		else:
			Hall.button(u,rect,"plan/program/"+key,"安排路线     ·     "+u.c.tech[key].name)
			note=route.name
	else:
		if lab.main:
			var parts=divide(rect)
			Hall.button(u,parts[0],"plan/append/"+key,"排在后面",true,17)
			Hall.button(u,parts[1],"do/study/"+key,"立即改研",false,16)
			note="改研保留进度"+("，并撤销后续课题" if lab.queue else "")
		else:Hall.button(u,rect,"do/study/"+key,("续研" if lab.progress[key] else "主研")+"     "+u.c.tech[key].name)
	u.sunk(Rect2(x,y+h-48,w,35),note,14,Hall.RUST if lab.main==key and u.report.lab.hold else PALE,u.SANS)

static func research(u):
	var key=active(u)
	var w=u.size.x
	var h=224.+maxf(0.,u.text_scale-1.)*125.
	var desk=u.size.y-h
	paper(u,desk)
	header(u)
	diagram(u,key,desk)
	var lower=Rect2(0,desk,w,h)
	u.tile(u.IRON,lower)
	u.draw_rect(lower,Color("0b1319df"))
	u.fade(lower,Color("16222935"),Color("030910d6"))
	u.tile(GEARS if key in ["gauge","lathe","vent","block"] else ORBIT,Rect2(-142,desk-3,544,544),Color("e6cb9645"))
	u.gold_rule(0.,desk,w,true)
	var margin=maxf(46.,(w-1430.)*.5)
	var split=roundf(lerpf(margin,w-margin,.605))
	var centre=Vector2(margin+94,desk+h*.5)
	dial(u,centre,79.,key)
	var width=split-margin-254
	detail(u,margin+215,desk,width,h,key)
	var m=Vector2(split,desk+h*.5)
	u.line(m-Vector2(0,h*.387),m+Vector2(0,h*.387),Hall.HAIR,.89)
	u.diamond(m,6.,Hall.GILT)
	u.diamond(m,3.4,Hall.INK)
	controls(u,split+36,desk,w-margin-split-36,h,key)

static func sky(u):
	var g=u.game
	var s=u.s
	var v=u.c.veil
	var a=s.academy
	var now=g.grade()
	var horizon=g.forecast()
	var size=u.size
	var w=size.x
	var h=size.y
	Hall.heading(u,v.forecast[s.forecast]+"    ·    预报未来 %d 个月"%horizon.size())
	var left=maxf(88.,(w-1340.)*.5)
	var split=w*.39
	var cx=(left+split)*.5
	var mid=h*.447
	var r=minf(157.,(split-left)*.39)
	var center=Vector2(cx,mid-10)
	Hall.vignette(u,center,r*2.98,r*3.52,.98)
	for x in [r-31,r-6,r+4,r+17]:
		u.ring(center,x,Hall.HAIR,1.1)
	for i in 100:
		var d=Vector2.from_angle(i*TAU*.8/100.+PI*.7)
		var color=Hall.COOL if i<v.limits[0] else Hall.LEMON if i<v.limits[1] else Hall.RUST
		u.line(center+(r-10.)*d,center+(r-10.-(16. if i%5==0 else 7.))*d,color,2.0 if i%5==0 else 1.)
	for i in [0,15,35,100]:
		var dir=Vector2.from_angle(i*TAU*.8/100.+PI*.7)
		Hall.centre(u,center+(r+29)*dir,52,28,str(i),15,Hall.GILT,u.DIAL)
	var unit=Vector2.from_angle(clampi(g.reading(),0,100)*TAU*.8/100.+PI*.7)
	u.diamond(center+unit*(r-17.),9.,Hall.WHITE)
	u.ring(center,r-39.,Hall.GILT,2.7,PI*.7,PI*.7+maxf(.003,minf(1.,g.reading()/100.))*TAU*.8)
	Hall.centre(u,center-Vector2(0,68),150,42,"当前尘值",17,Hall.GILT,u.SERIF)
	Hall.centre(u,center-Vector2(0,3),178,92,"%02d"%g.reading(),69,Hall.WHITE,u.DIAL,false)
	Hall.centre(u,center+Vector2(0,63),134,40,v.grade[now],23,Hall.LEMON,u.SERIF)
	Hall.centre(u,center+Vector2(0,r+63.),430,47,"穗谷减产 %d   ·   各城增耗煤 %d"%[v.loss[now],v.heat[now]],17,Hall.WHITE,u.SERIF)
	var x=split+39.
	var space=w-x-left
	var top=mid-220.
	var deep=362.
	u.draw_rect(Rect2(x-28.,top-13.,space+56.,deep+87.),Color("071620ac"))
	Hall.rule(u,x,top+47,space)
	u.sunk(Rect2(x,top,space,40),"天幕厚度区间",20,Hall.WHITE,u.SERIF,0)
	u.sunk(Rect2(x+space*.48,top,space*.52,40),"尘值 %d 薄幕   /   %d 浓幕"%v.limits,15,Hall.GILT,u.SANS,2)
	var ymax=60.
	for a1 in horizon:ymax=maxf(ymax,a1.high+4)
	var y0=top+deep-8.
	var height=deep-163.
	for level in [0,15,35,int(ymax)]:
		var y0a=y0-height*level/ymax
		u.sunk(Rect2(x,y0a-13.,36,26),str(level),15,Hall.MIST,u.DIAL,0)
		u.line(Vector2(x+41,y0a),Vector2(x+space,y0a),Color(Hall.HAIR,.38),.85)
	var step=(space-46.)/6.
	var closed=false
	for j in 6:
		var col=x+46.+step*(j+.5)
		var date=g.date(s.month+j+1)
		Hall.centre(u,Vector2(col,y0+35.),step-.5,36,"%02d 月"%date.month,17,Hall.WHITE if j<horizon.size() else Hall.DIM,u.SERIF)
		if date.ice:
			Hall.centre(u,Vector2(col,y0+62.),step-.5,25,"封河",14,Hall.COOL,u.SANS)
			closed=true
		if j>=horizon.size():
			Hall.centre(u,Vector2(col,y0-height*.5),step,50,"—",21,Hall.DIM,u.SANS)
			continue
		var item=horizon[j]
		var lo=y0-item.low/ymax*height
		var hi=y0-(item.high+1)/ymax*height
		var color=Hall.RUST if item.z1==2 else Hall.LEMON if item.z1==1 else Hall.COOL
		var travel=Rect2(col-13,hi,26,lo-hi)
		u.fade(travel,Color(color,.85),Color(color,.26))
		u.draw_rect(travel,Color(color,.88),false,1.)
		u.diamond(Vector2(col,(lo+hi)*.5),3.7,color)
		Hall.centre(u,Vector2(col,hi-26.),step-.5,32,"%d – %d"%[item.low,item.high],17,color,u.SANS)
	var bottom=h-181.
	u.fade(Rect2(0,bottom-80.,w,81.),Hall.CLEAR,Color("08121bee"))
	u.draw_rect(Rect2(0,bottom,w,h-bottom),Color("08121bee"))
	Hall.rule(u,left,bottom,w-left*2.)
	var network="、".join(a.network.map(func(k):return g.region_name(k))) if a.network else "尚未接通"
	u.sunk(Rect2(left,bottom+22,w*.55,42),"国内联测站    "+network,21,Hall.LEMON,u.SERIF,0)
	var lines=["研究尘带星历可将预报延长至三个月。","完成多站联测，使镜山口或黑杉谷的观测台与灯港保持补给畅通，即可预报半年。","联测结果按六格一档公布，实际尘值在每月初观测。"]
	var msg=lines[s.forecast]
	if closed:msg+="12 月至次年 2 月河面封冻，请提前安排储煤与陆路运输。"
	Hall.prose(u,Vector2(left,bottom+73),w-left*2.-362,msg,16,Hall.MIST)
	Hall.button(u,Rect2(w-left-292,bottom+29,292,55),"research","南岸研究院",true)
	Hall.button(u,Rect2(w-left-292,bottom+99,292,49),"teams/science","科考记录",false,17)

static func syllabus(u):
	var s=u.s
	var plan=Science.estimate(s,u.c,Science.pending(s))
	var ordered=plan.path
	var total=ordered.size()
	paper(u,u.size.y)
	Hall.heading(u,"尚需  %d 个月     ·     每月 %d 镑     ·     合计 %d 镑     ·     科考资料抵用 %d 份"%[plan.months,u.c.academy.budget[s.academy.grant].price,plan.cost,plan.using])
	var r=Hall.area(u,1330.,134.,114.)
	Hall.slab(u,r)
	var left=r.position.x+29
	var w=r.size.x-58
	var y=r.position.y+13
	var xs=[0.,.07,.262,.39,.495,.603,.775,1.]
	var titles=["次序","课题","进度","资料","经费","预计完成","调整安排"]
	for col in titles.size():
		u.sunk(Rect2(left+w*xs[col],y,w*(xs[col+1]-xs[col]),42.),titles[col],16,Hall.GILT,u.SERIF)
	y+=51.
	Hall.rule(u,left,y,w)
	var step=minf(90.,(r.size.y-135.)/maxi(total,1))
	var months=0
	var warning=""
	for n in total:
		var key=ordered[n]
		var stage=plan.stages[n]
		var row=Rect2(left,y,w,step)
		var hot=u.hit(Rect2(left,y,w*xs[6],step),"research/"+key)
		if n==0 or hot:u.fade(row,Color(POWER,.15 if hot else .09),Color(POWER,.01),true)
		var name=u.c.tech[key].name
		var label=Rect2(left+w*xs[1]+step*.9,y,w*(xs[2]-xs[1])-step*.92,step)
		u.sunk(label,name,19,Hall.LEMON if hot or not n else Hall.WHITE,u.SERIF,0)
		Hall.device(u,Vector2(left+xs[1]*w+step*.42,y+.5*step),step*.379,key)
		months+=stage.months
		var pts=Science.target(s,u.c,key)
		var cells=[Hall.roman(n+1),name,"%d / %d"%[s.academy.progress[key],pts],"%d 份"%stage.using,"%d 镑"%stage.cost,u.game.date(s.month+months-1).short]
		for col in [0,2,3,4,5]:
			var cell=Rect2(left+w*xs[col],y,w*(xs[col+1]-xs[col]),step)
			u.sunk(cell,cells[col],18 if not col else 16,Hall.GILT if not col else Hall.WHITE if hot else Hall.MIST,u.DIAL if not col else u.SANS)
		var action_w=w*(1.-xs[6])/3.
		for i in 3:
			var op=["earlier","later","omit"][i]
			var button=Rect2(left+w*xs[6]+i*action_w,y+step*.5-20,action_w,40)
			var err=Science.revise(s,u.c,op,key).error
			var text=["提前","顺延","撤下"][i]
			var id="do/"+op+"/"+key
			if err:
				u.hit(button,id,err,true)
				if u.hover==id:warning=err
				u.sunk(button,text,15,Color("7d8584"),u.SANS)
			else:Hall.link(u,button,id,text,false,16)
		y+=step
		u.line(Vector2(left,y),Vector2(left+w,y),Color("98afb54e"),.9)
	if not ordered:
		Hall.centre(u,r.get_center(),w-120,53,"当前没有待研课题",23,Hall.WHITE,u.SERIF)
	elif y+117.<r.end.y:
		Hall.centre(u,Vector2(left+w*.5,(y+r.end.y-68.)*.5),w-54,53,"主研   ·   "+u.c.tech[ordered[0]].name+"      /      "+("款项不足，等待拨付" if u.report.lab.hold else "本月末拨付 %d 镑"%u.report.research),19,Hall.WHITE,u.SERIF)
	var foot=warning if warning else "点课题回到研究院。调整次序保留进度。预计完成时间按现有资料与足额月款计算。"
	u.sunk(Rect2(left,r.end.y-58,w,47),foot,15,Hall.RUST if warning else PALE,u.SANS)
	var action="research/"+active(u)
	if total>1:
		Hall.shelf(u,[action,"do/detach","forecast"],["返回研究院","撤销全部后续","天幕观测"],-1,856.)
	else:Hall.shelf(u,[action,"forecast"],["返回研究院","天幕观测"],-1,600.)
