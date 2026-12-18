extends RefCounted
## The Academy is one optical chart. Its ten marks include two permanent
## skills. Hovering traces a possible path. Only a click changes the folio.
const Hall=preload("res://ui/hall.gd")
const Science=preload("res://sim/academy.gd")
const BLOOM=preload("res://art/meridian/bloom.svg")
const BOUGH=preload("res://art/meridian/bough.svg")
const PLATE=preload("res://art/meridian/caption.svg")
const INSTRUMENT=preload("res://art/meridian/declination.svg")
const FACE=preload("res://art/meridian/glass.svg")
const LENS=preload("res://art/meridian/optics.svg")
const PUNCH=preload("res://art/meridian/punches.svg")
const SILVER=Color("c3cdd2")
const CHALK=Color("f5f4e9")
const INK=Color("090d13")
const FADE=Color("949da4")
const FROST=Color("c8e7fa")
const SIGNAL=Color("ecbb79")
const ACQUIRED=Color("76d8d3")
const RULE=Color("caceca68")
const SEAT={"ephemeris":[94,-1,1],"joint":[88,0,-4],"clock":[94,-1,1],"block":[90,4,-2],
	"gauge":[86,-2,3],"lathe":[92,1,1],"vent":[90,2,1],"insulate":[88,-1,-4]}
const OPTICS=["joint","block","lathe","insulate","ephemeris","clock","gauge","vent"]
const PALE=Color("a7c5c8")
const POWER=Color("ffc374")
const LIGHT=Color("ffe9bc")
const SHADE=Color("050c10")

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


static func glow(u,p,w,h,tint):
	u.tile(BLOOM,Rect2(p-Vector2(w,h)*.5,Vector2(w,h)),tint)

static func punch(u,p,id,d,col):
	var r=Rect2((p-Vector2.ONE*d*.5).round(),Vector2.ONE*d)
	var sz=PUNCH.get_size()/Vector2(5,2)
	u.draw_texture_rect_region(PUNCH,r,Rect2(sz*Vector2(id%5,floori(id/5.)),sz),col)

static func arms(u,p,gain,clr):
	for side in [1.,-1.]:
		u.draw_set_transform(p+Vector2(side*gain,0),0,Vector2(side,1))
		u.tile(BOUGH,Rect2(0,-29,153,55),clr)
	u.draw_set_transform(Vector2.ZERO)

static func star(u,p,d,color):
	for angle in [0.,PI*.5,PI,PI*1.5]:
		var a=Vector2.from_angle(angle)
		var b=a.orthogonal()
		u.poly([p-b*d*.18,p+a*d,p+b*d*.18],color)

static func line_under(u,p,dist,col):
	for signum in [-1.,1.]:
		var rect=Rect2(p.x+9. if signum==1 else p.x-dist,p.y-.5,dist-9,1.)
		var none=Color(col,0.)
		u.fade(rect,none if signum<0 else col,col if signum<0 else none,true)
		u.disk(p+Vector2(signum*9,0),1.55,col)
	star(u,p,5.8,col)

static func nav(u,r,id,words,ls=false):
	var hot=u.hit(r,id)
	var p=r.get_center()
	if hot:glow(u,p,r.size.x*1.9,74.,Color("fcb45c40"))
	Hall.centre(u,p,r.size.x-4,r.size.y,words,16,LIGHT if hot else CHALK if ls else SILVER,u.SERIF)
	if hot:
		line_under(u,p+Vector2(0,17),minf(76.,.46*r.size.x),SIGNAL)
	return hot

static func header(u,key):
	var s=u.s
	var w=u.size.x
	var mid=w*.5
	var d=u.game.date()
	var title=Hall.TITLES.research
	u.heading=title
	var home=Vector2(mid,45.)
	glow(u,home,884.,230.,Color("010307d9"))
	var word=" ".join(title.split(""))
	var wide=clampf(111.*u.text_scale,112.,145.)
	arms(u,home+Vector2(0,3),wide,Color("e7dfc6db"))
	Hall.centre(u,home,wide*2,58,word,37,CHALK,u.title_face(title))
	line_under(u,Vector2(mid,82),mid-30.,Color("cec3aca0"))
	var left=44.
	var cap=38.
	var marks=[[0,"国库","%d 镑"%s.treasury],[4,"科考资料","%d 份"%s.samples]]
	for i in 2:
		var p=Vector2(left+18.+i*168.,cap+3.)
		var c=marks[i]
		if i==0:
			u.emblem(Hall.CUTS[0],p,46.)
		else:
			var hot=u.hit(Rect2(p.x-20.,p.y-26,171,56),"teams/science")
			if hot:glow(u,p+Vector2(32,0),153,77,Color("f7db9943"))
			u.emblem(Hall.CUTS[4],p,38.)
		u.sunk(Rect2(p.x+33.,p.y-28.,112.,25.),c[1],14,SILVER,u.SANS,0)
		u.sunk(Rect2(p.x+33.,p.y-6.,121.,35.),c[2],19,LIGHT,u.SERIF,0)
	glow(u,Vector2(w-120,36),746,183,Color("010a14a3"))
	if u.page=="warrant":
		u.sunk(Rect2(w-368.,18.,212.,51.),"待确认   ·   尚未拨款",16,SILVER,u.SERIF,2)
	else:
		nav(u,Rect2(w-402.,18.,114.,51.),"forecast","天幕观测")
		if not s.result:nav(u,Rect2(w-266.,18.,132.,51.),"next","推进至月末")
	var hot=u.hit(Rect2(w-121.,18.,101.,53.),"close")
	var p=Vector2(w-53.,43.)
	u.sunk(Rect2(w-117,18,46.,51.),"返回",16,LIGHT if hot else SILVER,u.SERIF,0)
	u.ring(p,16.8,LIGHT if hot else RULE,1.15)
	u.symbol("close",p,10.6,LIGHT if hot else CHALK)
	var h=u.size.y
	var folio=Hall.folio_width(u)
	var base=h-49.
	var lane=Vector2((folio+w)*.5,base)
	var reach=clampf((w-folio)/2.-180.,219.,401.)
	var anchor=Rect2(lane.x-reach,base-20,reach*2,41.)
	var date="复兴历 %d 年  %02d 月"%[d.year,d.month]
	u.sunk(Rect2(46,h-69,folio-56,41),date+"    ·    已暂停",15,SILVER,u.SERIF,0)
	var plan=Science.pending(s)
	var text="已掌握   %d / %d       ·       选择研究课题"%[s.learned.size(),u.c.tech.size()] if s.learned.size()<u.c.tech.size() else "全部课题已完成"
	if u.page=="warrant":
		Hall.centre(u,lane,anchor.size.x+126.,42,"预览研究次序    ·    确认后从本月底起拨款",16,LIGHT,u.SERIF)
	elif plan:
		u.hit(anchor,"research/"+plan[0])
		var t=Science.terms(s,u.c,plan[0])
		var prog=s.academy.progress[plan[0]]
		var fraction=prog/float(t.total)
		var state="经费不足" if u.report.lab.hold else "主研"
		text="%s   %s      %d / %d     ·     尚需 %d 个月"%[state,u.c.tech[plan[0]].name,prog,t.total,t.months]
		var a=Vector2(lane.x-reach*.80,base+20)
		u.line(a,a+Vector2(reach*1.60,0),RULE,1.4)
		if fraction>0.:u.line(a,a+Vector2(reach*1.60*fraction,0),POWER,2.6)
		star(u,a+Vector2(reach*1.60*fraction,0),5.7,LIGHT)
		Hall.centre(u,lane-Vector2(0,6),anchor.size.x,42,text,17,Hall.RUST if u.report.lab.hold else CHALK,u.SERIF)
		nav(u,Rect2(w-212.,base-28.,184.,56.),"syllabus/"+key,"研究次序   "+str(plan.size()),true)
	else:
		Hall.centre(u,lane,anchor.size.x,42,text,16,SILVER,u.SERIF)
		nav(u,Rect2(w-222.,base-27.,194.,54.),"teams","调遣科考队")
	line_under(u,Vector2(mid,h-88.),mid-18,Color("e7e1cb73"))

static func wire(u,src,dst,mode):
	# A bifurcation is drawn once for each parent. Long diagonals take
	# their bearing from port to port, never from a label's centre.
	var focus=mode in ["selected","studied"]
	var color={"selected":Color("ffcf86"),"studied":ACQUIRED,"onward":FROST,"faint":Color("bcc5cacd"),"past":Color("6dc3c5"),"trace":FROST}[mode]
	var dy=src.y-dst.y
	var points=[src,src-Vector2(0,dy*.23),dst+Vector2(0,dy*.23),dst]
	if absf(dst.x-src.x)<1.:points=[src,dst]
	u.path(points,Color("010409a6"),5.7)
	if focus:
		u.path(points,Color(color,.105),11.)
		u.path(points,Color(color,.26),6.8)
	u.path(points,color,4.6 if focus else 3.8 if mode!="faint" else 2.65)
	u.path(points,Color("162832e6") if mode!="selected" else Color("392e1d"),1.28 if focus else .9)
	var top=dst+Vector2(0,9.)
	u.path([top+Vector2(-5.,6.),top,top+Vector2(5.,6.)],Color("0f1719af"),3.)
	u.path([top+Vector2(-5.,6.),top,top+Vector2(5.,6.)],color,1.55)
	if focus and u.hud.controller.motion_art:
		var f=fmod(Time.get_ticks_msec()*.00031,1.)
		var pos=src.lerp(dst,f)
		pos.x=lerpf(src.x,dst.x,clampf((f-.23)/.54,0.,1.))
		var strength=smoothstep(0.,.2,f)*(1.-smoothstep(.84,1.,f))
		glow(u,pos,29,35,Color(color,strength*.87))
		star(u,pos,4.6,Color(CHALK,strength))

static func plate(u,p,words,chosen,learned,muted,small=false):
	var scale=(.83 if small else 1.)*(1.+.42*(u.text_scale-1.))
	var size=Vector2(153.,34.)*scale
	glow(u,p+Vector2(0,3),size.x*1.48,size.y*2.5,Color("030609ce"))
	var color=LIGHT if chosen else ACQUIRED if learned else FADE if muted else CHALK
	u.tile(PLATE,Rect2(p-size*.5,size),Color(1.44,1.20,.89) if chosen else Color(.72,1.10,1.17) if learned else Color(.69,.76,.84,.92) if muted else Color.WHITE)
	Hall.centre(u,p-Vector2(0,1.),size.x*.71,size.y,words,16 if small else 18,color,u.SERIF)

static func glyph(u,p,ix,r,color,ink,lead,learned):
	glow(u,p+Vector2(0,5.),r*4.14,r*4.14,Color("01040bc8"))
	var size=Vector2(160,96)*(r/39.)
	if r>32.:
		u.tile(LENS,Rect2(p-size*Vector2(.5,44./96.),size),Color(color,.84 if lead else .34 if not learned and color!=FADE else .15))
	u.disk(p,r+1.,Color("080c11f5"))
	u.disk(p,r-2.,ink)
	u.tile(FACE,Rect2(p-Vector2.ONE*r,Vector2.ONE*r*2.),Color(1.,1.,1.,.96 if lead or learned else .59))
	if learned:
		u.ring(p,r-1.9,ACQUIRED,3.1)
		u.ring(p,r-2.9,Color("153e47ad"),1.)
	u.ring(p,r-.15,color,1.86 if lead else 1.07)
	u.ring(p,r-4.4,Color(color,.61),1.08)
	u.ring(p,r-1.78,Color(color,.77),1.,PI*1.12,PI*1.58)
	for a in [.987,1.987]:
		var p2=p+Vector2.from_angle(a*PI)*r
		u.diamond(p2,4.1,color)
		u.diamond(p2,2.1,INK)
	punch(u,p+Vector2(0,1),ix,roundf(r*1.28),Color("040609"))
	punch(u,p-Vector2(0,1),ix,roundf(r*1.28),CHALK if learned else color)

static func lock(u,p,color):
	u.ring(p+Vector2(0,-1),4.35,color,1.8,-PI,0.)
	u.draw_rect(Rect2(p-Vector2(6.1,1),Vector2(12.2,8.6)),color)
	u.line(p+Vector2(0,1),p+Vector2(0,5),SHADE,1.7)


static func seal(u,p,color,word,style=0):
	glow(u,p,51.,51.,Color("06080cbb"))
	var radius=15. if word.length()>=3 else 12.4
	u.disk(p,radius+1.3,INK)
	u.disk(p,radius,color)
	u.ring(p,radius-1.8,Color("1a222b75"),.8)
	if style==1:u.path([p+Vector2(-5,-1),p+Vector2(-1,4),p+Vector2(6,-4)],INK,2.51)
	elif style==2:lock(u,p+Vector2(0,-1),INK)
	elif style==3:star(u,p,8.,INK)
	else:u.label(Rect2(p.x-radius+1,p.y-13.,radius*2.-2,26),word,12 if word.length()>2 else 14,INK,u.DIAL,1,false)

static func cell(u,k,p,key,track,rad,program):
	var s=u.s
	var a=s.academy
	var index=OPTICS.find(k)
	var r=rad
	var entry=u.c.tech[k]
	var learned=k in s.learned
	var main=k==a.main and (not program or k==program[0])
	var queued=k in program
	var missing=Science.unmet(s,u.c,k)
	var chosen=k==key
	var feed=k in track.prev
	var pos=p.round()
	var plate_h=r+12.+(u.text_scale-1.)*12.
	var hot=u.hit(Rect2(pos.x-86.,pos.y-r-10,172.,r+plate_h+42.),"topic/"+k)
	var lit=chosen or hot
	var muted=missing and not lit and not feed and not queued
	var color=LIGHT if chosen else FROST if hot else ACQUIRED if learned else SIGNAL if main or queued or feed else FADE if muted else CHALK
	var glass=Color("1b252ec4")
	if learned:glass=Color("102833")
	if chosen:glass=Color("463222")
	elif hot:glass=Color("233948")
	if lit:
		glow(u,pos,252.,233.,Color("ffbb5765") if chosen else Color("c8e7fa56"))
		glow(u,pos,r*3.37,r*3.37,Color("ffc868bc") if chosen else Color("c8e7fa93"))
		u.ring(pos,r+4.8,Color(color,.41),1.)
		for signum in [-1.,1.]:
			if not chosen:continue
			var pin=pos+Vector2((r+32.)*signum,-1.)
			u.path([pin+Vector2(6.*signum,-4.),pin,pin+Vector2(6.*signum,4.)],color,2.)
	if u.pressed=="topic/"+k:pos.y+=1.
	glyph(u,pos,index,r,color,glass,lit,learned)
	var below=pos+Vector2(0.,plate_h)
	plate(u,below,entry.name,chosen,learned,muted)
	var spot=pos+Vector2.from_angle(-.21*PI)*(r+1.5)
	var prog=a.progress[k]
	if not learned and (main or prog>0):
		var total=Science.target(s,u.c,k)
		var phase=prog/float(total)
		u.ring(pos,r+3.2,Color("0e131aeb"),3.8)
		if phase>0.:
			u.ring(pos,r+3.2,SIGNAL,3.6,-PI*.5,-PI*.5+TAU*phase)
			star(u,pos+Vector2.from_angle(-PI*.5+TAU*phase)*(r+3.2),5.3,CHALK)
	if learned:seal(u,spot,ACQUIRED,"",1)
	elif queued:seal(u,spot,SIGNAL,Hall.roman(program.find(k)+1))
	elif missing:seal(u,spot,Color("9da6ad") if not lit else color,"",2)
	elif prog>0:seal(u,spot,SIGNAL,"",3)
	if hot and not chosen:
		var at=below+Vector2(0,34.)
		glow(u,at,250,69,Color("020612fc"))
		Hall.centre(u,at,201.,32.,entry.gain,15,CHALK,u.SANS)

static func diagram(u,key,program):
	var h=u.size.y
	var w=u.size.x
	var folio=Hall.folio_width(u)
	var track=focus(u,key)
	var span=minf(w-folio-130.,1240.)
	var cx=(folio+w)*.5
	var mid=cx+22.
	var step=span*.25
	var cap=142.
	var height=h-cap-121.
	var y2=cap+height*.169
	var y1=cap+height*.555
	var y0=cap+height*.877
	var rad=minf(46.,height*.067)
	var offset=rad+30.+(u.text_scale-1.)*21.
	var p={}
	for j in 4:
		var b=u.c.academy.branches[j]
		var x2=mid+(j-1.5)*step*.977
		var x1=mid+(j-1.5)*step*.977
		var leaf=Vector2(x2,y2).round()
		var lower=Vector2(x1,y1).round()
		p[b.second]=leaf
		p[b.first]=lower
		var bar=Rect2(x2-step*.471,cap-50.,step*.942,50.)
		var lit=track.pin in [b.first,b.second]
		var hot=u.hit(bar,"field/"+str(j))
		var txt=" ".join(b.name.split(""))
		var xgap=u._size(u.SERIF,roundi(16*u.text_scale),txt).x*.5+14
		var col=LIGHT if lit or hot else Color("d5dce1")
		var xx=bar.get_center()
		glow(u,xx,step*1.79,122.,Color("07080b62"))
		if hot or lit:
			u.fade(bar,Color(SIGNAL,.12 if hot else .06),Color(SIGNAL,.0))
			u.line(bar.position,Vector2(bar.end.x,bar.position.y),Color(SIGNAL,.79),.96)
			star(u,xx-Vector2(0,25),5.,LIGHT)
		Hall.centre(u,xx,step*.9,44.,txt,16,col,u.SERIF)
		for a in [-1.,1.]:
			var pin=xx+Vector2(a*xgap,0)
			u.diamond(pin,2.8,Color(col,.77))
			u.line(pin+Vector2(a*6.,0),xx+Vector2(a*step*.395,0),Color(col,.31),.8)
	var side=cx-span*.5-38.
	for level in [["II",y2],["I",y1]]:
		var m=Vector2(side,level[1])
		u.ring(m,23.9,RULE,.91,PI*1.06,PI*1.94)
		u.ring(m,23.9,RULE,.91,PI*.06,PI*.94)
		Hall.centre(u,m,57.,49.,level[0],26,CHALK,u.DIAL,false)
		for signum in [-1.,1.]:
			u.diamond(m+Vector2(signum*23.,0.),2.4,SILVER)
			u.line(m+Vector2(0,signum*24),m+Vector2(0,signum*48),RULE,.8)
			star(u,m+Vector2(0,signum*52.),4.,SILVER)
	for y in [(y2+y1)*.5+20.,(y1+y0)*.5+23.]:
		var a=Vector2(side-17.,roundf(y))
		u.line(a,Vector2(cx+.5*span+8.,a.y),Color("daeaed27"),.84)
		u.diamond(a,2.,RULE)
	var rail=roundf(y0-61.)
	var roots=[Vector2(mid-step*.76,y0).round(),Vector2(mid+step*.76,y0).round()]
	u.line(Vector2(p.ephemeris.x,rail),Vector2(p.vent.x,rail),Color("080c12ac"),4.2)
	u.line(Vector2(p.ephemeris.x,rail),Vector2(p.vent.x,rail),Color("88bebf"),1.95)
	for j in 2:
		var start=roots[j]
		var a=Vector2(start.x,rail)
		u.line(a,start,Color("05080eba"),3.9)
		u.line(a,start,ACQUIRED,2.7)
		star(u,a,5.6,CHALK)
	for k in OPTICS:
		var state="studied" if k in u.s.learned else "selected"
		var from=p[k]+Vector2(0,offset-4.)
		var mode="past" if k in u.s.learned else "faint"
		if k==track.pin or k in track.prev:mode="trace" if key!=track.pin and k not in u.s.learned else state
		elif k in track.after:mode="onward"
		elif u.page=="warrant" and k in program:mode="selected"
		var awaits=u.c.tech[k].requires
		if not awaits:
			var start=Vector2(from.x,rail)
			wire(u,start,from,mode)
			u.diamond(start,4.2,SILVER)
			u.diamond(start,2.,INK)
		else:
			for parent in awaits:
				var n=awaits.find(parent)
				var start=p[parent]-Vector2(0,rad)
				var end=from
				if n==1:
					start+=Vector2(-21,5)
					end+=Vector2(34,0.)

				var kind=mode
				if k==track.pin and parent in u.s.learned:kind="studied"
				elif parent in u.s.learned and k in u.s.learned:kind="past"
				elif k in track.after and parent!=track.pin:kind="faint"
				wire(u,start,end,kind)
	for j in 2:
		var at=roots[j]
		glyph(u,at,8+j,31.,Color("b6dbda"),Color("1c3636"),false,true)
		plate(u,at+Vector2(0,39.),u.c.academy.basis[j],false,true,false,true)
		seal(u,at+Vector2(26,-17),ACQUIRED,"",1)
	# A plate's projection includes the inscription and its selection stroke.
	for k in OPTICS:cell(u,k,p[k],key,track,rad,program)

static func specimen(u,left,high,key):
	var x=left*.52
	var title=u.c.tech[key].name
	var pos=Vector2(roundf(x),roundf(high*.40+64))
	var scale=minf(1.11,(high-131.)/222.)
	var stamp=Vector2(317,247)*scale
	var d=roundf(SEAT[key][0]*scale*2.03)
	var c=(pos+Vector2(SEAT[key][1],SEAT[key][2])*scale).round()
	glow(u,pos,411,337,Color("91918235"))
	u.tile(INSTRUMENT,Rect2(pos-stamp*.5,stamp),Color("e7c999a5"))
	glow(u,c+Vector2(0,d*.42),d*1.5,d*.35,Color("020304e5"))
	var show=smoothstep(0.,.16,u.hud.specimen_time) if u.hud.controller.motion_art else 1.
	c.y+=roundf((1.-show)*7.)
	Hall.device(u,c+Vector2(3,6),d*.5,key,Color("01050a93"),true)
	Hall.device(u,c,d*.5,key,Color(.97,.95,.94,.36+.64*show),true)
	Hall.centre(u,Vector2(x,high-18),left-48.,53.," ".join(title.split("")),32,CHALK,u.SERIF)

static func folio(u,key):
	var s=u.s
	var a=s.academy
	var w=Hall.folio_width(u)
	var h=u.size.y
	var tech=u.c.tech[key]
	var x=46.
	var l=w-79.
	var gap=0.3*(h-900.)
	var high=344.+gap-(u.text_scale-1.)*106.
	specimen(u,w,high,key)
	var finished=key in s.learned
	var current=key==a.main
	var missing=Science.unmet(s,u.c,key)
	var t=Science.terms(s,u.c,key)
	var title="可立项"
	if finished:title="尚待观测台联网" if key=="joint" and not a.network else u.game.date(s.learned[key]).short+"  已掌握"
	elif current:title=("待拨款" if u.report.lab.hold else "主研进度")+"     %d / %d"%[a.progress[key],t.total]
	elif key in a.queue:title="第  "+Hall.roman(2+a.queue.find(key))+"  项"
	elif missing:title="尚缺  %d 项前置"%missing.size()
	elif a.progress[key]:title="已保留进度   %d / %d"%[a.progress[key],t.total]
	var col=ACQUIRED if finished else SIGNAL
	var pos=Vector2(x+l*.5,high+23.)
	Hall.centre(u,pos,l-15,33,title,16,col,u.SERIF)
	var gapx=u._size(u.SERIF,roundi(16*u.text_scale),title).x*.5+15.
	for side in [1.,-1.]:
		star(u,pos+Vector2(gapx*side,0),4.,col)
		u.line(pos+Vector2((gapx+8)*side,0),pos+Vector2((l*.5-12.)*side,0),Color(col,.38),.9)
	var y=Hall.prose(u,Vector2(x,high+56.),l,tech.effect,16,Color("e5e6e3"))
	var pre=tech.requires.duplicate()
	if not pre:
		for id in OPTICS:
			if key in u.c.tech[id].requires:pre.append(id)
	var row=maxf(y+7.,h-404.-(u.text_scale-1.)*30.)
	u.sunk(Rect2(x,row,59.,44.),"前置" if tech.requires else "通往",15,SILVER,u.SANS,0)
	for i in pre.size():
		var id=pre[i]
		var ready=id in s.learned
		var r=Rect2(x+59.+i*(l-58.)*.5,row,(l-58.)*.5,44.)
		var hot=u.hit(r,"topic/"+id)
		var textcolor=FROST if hot else ACQUIRED if ready else CHALK
		var at=Vector2(r.position.x+7,r.get_center().y)
		star(u,at,4.4,textcolor)
		u.sunk(Rect2(r.position.x+11,row,r.size.x-11,44.),u.c.tech[id].name,16,textcolor,u.SERIF)
		if hot:u.line(at+Vector2(12,16),at+Vector2(r.size.x-20,16),FROST,1.)
	controls(u,x,h-329.,l,key)

static func split(r):
	var half=roundf(r.size.x*.5)
	return [r.grow_individual(0,0,-half-6,0),r.grow_individual(-half-6,0,0,0)]

static func action(u,r,code,title,primary=true):
	var hot=u.hit(r,code)
	var down=hot and u.pressed==code
	var p=r.get_center()
	if down:r.position.y+=2.
	if primary:glow(u,p,r.size.x*1.62,130.,Color(SIGNAL,.35 if hot else .16))
	var color=Color("edc990") if primary else Color("ccd5d5")
	var x=r.position.x
	var y=r.position.y
	var a=r.end.x
	var b=r.end.y
	var d=10.
	var v=[Vector2(x+d,y),Vector2(a-d,y),Vector2(a,y+d),Vector2(a,b-d),Vector2(a-d,b),Vector2(x+d,b),Vector2(x,b-d),Vector2(x,y+d)]
	u.poly(v,Color("423023") if primary else Color("10161b"))
	var sheet=r.grow_individual(-10.,-2.,-10.,-2.)
	u.fade(sheet,Color(color,.29 if hot else .16),Color(color,.04 if hot else .01))
	v.append(v[0])
	u.path(v,Color("#160b05ed"),3.6)
	u.path(v,color if hot or primary else Color(color,.54),1.1)
	u.line(Vector2(x+d,y+3),Vector2(a-d,y+3),Color(color,.63 if hot else .32),.96)
	u.line(Vector2(x+d,b-3),Vector2(a-d,b-3),Color(color,.27),.8)
	for side in [-1.,1.]:
		var anchor=r.get_center()+Vector2((r.size.x*.5-12)*side,0.)
		star(u,anchor,5.1,color)
	var area=r.grow_individual(-21,0,-21,-2)
	u.sunk(area,title,20 if r.size.x>221. else 16,LIGHT if hot or primary else CHALK,u.SERIF)
	return hot

static func controls(u,x,y,l,key):
	var s=u.s
	var a=s.academy
	var learned=key in s.learned
	var missing=Science.unmet(s,u.c,key)
	var route=Science.program(s,u.c,key)
	if key in a.queue:
		route=Science.estimate(s,u.c,Science.pending(s).slice(0,2+a.queue.find(key)))
	var mid=x+l*.5
	line_under(u,Vector2(mid,y-9),l*.54,RULE)
	var label="每月拨款"
	u.sunk(Rect2(x,y,93,43),label,15,SILVER,u.SANS,0)
	var n=a.grant
	var budgets=u.c.academy.budget
	var amount="每月  %d  点进度"%budgets[n].rate
	u.sunk(Rect2(x+94.,y,l-94.,43),amount,15,CHALK,u.SERIF,2)
	var width=l/3.
	for j in 3:
		var budget=budgets[j]
		var cell=Rect2(x+width*j,y+39,width,42)
		var hot=u.hit(cell,"do/grant///"+str(j))
		var p=cell.get_center()
		var col=LIGHT if n==j or hot else SILVER
		if n==j or hot:
			u.fade(cell,Color(col,.004),Color(col,.145 if n==j else .081))
			u.line(Vector2(cell.position.x+2.,y+81),Vector2(cell.end.x-2.,y+81),col,1.1)
			if n==j:star(u,p+Vector2(0,21.),5.3,LIGHT)
		if j:u.line(Vector2(cell.position.x,y+49),Vector2(cell.position.x,y+74),RULE,1.)
		Hall.centre(u,p,cell.size.x-7,39,"%s %d 镑"%[budget.name,budget.price],16,col,u.SERIF)
	var estimate="至本项完成" if key in a.queue else "全程" if missing else "剩余" if a.progress[key] else "预计"
	if not learned:
		estimate+="   %d 个月     ·     %d 镑"%[route.months,route.cost]
	elif a.main:estimate="当前主研   "+u.c.tech[a.main].name
	else:estimate="本项研究已结束"
	var button=Rect2(x,y+134,l,53)
	var note="按月扣款，换项保留进度"
	if route.using:note="可抵用  %d  份科考资料"%route.using
	elif key=="ephemeris" and not learned:note="底片已归档，工期已折减" if s.plates else "镜山口旧底片可抵 %d 点进度"%u.c.academy.plate
	if learned:
		var page="forecast" if key in ["ephemeris","joint"] else "network" if key=="block" else "build"
		action(u,button,page,{"forecast":"查看天幕预报","network":"查看线路调度","build":"查看可用工程"}[page],false)
		note="累计拨款   %d 镑"%a.spent
	elif key in a.queue:
		var parts=split(button)
		action(u,parts[0],"syllabus/"+key,"调整次序",true)
		action(u,parts[1],"do/detach","撤销后续",false)
		note="撤销后只保留   "+u.c.tech[a.main].name
	elif a.main==key:
		action(u,button,"do/shelve","暂缓研究",false)
		note="保留进度，清空后续课题" if a.queue else "保留进度，停止拨款"
		if u.report.lab.hold:note="经费不足，待国库恢复后自动续研"
	elif missing:
		if a.main and route.path.slice(0,1+a.queue.size())!=Science.pending(s):
			var parts=split(button)
			if action(u,parts[0],"plan/append/"+key,"追加路线",true):
				var extended=Science.program(s,u.c,key,true)
				estimate="合计   %d 个月      ·      %d 镑"%[extended.months,extended.cost]
			action(u,parts[1],"plan/program/"+key,"改按此路线",false)
			note="确认次序后开始研究"
		else:
			action(u,button,"plan/program/"+key,"规划研究路线")
			note=route.name
	elif a.main:
		var parts=split(button)
		if action(u,parts[0],"plan/append/"+key,"排在后面",true):
			var extended=Science.program(s,u.c,key,true)
			estimate="合计   %d 个月      ·      %d 镑"%[extended.months,extended.cost]
		action(u,parts[1],"do/study/"+key,"立即改研",false)
		note="改研保留进度"+("，并撤销后续课题" if a.queue else "")
	else:action(u,button,"do/study/"+key,"继续研究" if a.progress[key] else "开始研究")
	Hall.centre(u,Vector2(mid,y+107),l,36,estimate,17,CHALK,u.SERIF)
	u.sunk(Rect2(x-10,y+191,l+20.,37),note,14,Hall.RUST if a.main==key and u.report.lab.hold else SILVER,u.SANS)

static func research(u):
	var key=active(u)
	var review=u.page=="warrant"
	var q=u.hud.controller.review_draft() if review else {}
	var program=q.route.path if review and not q.error else Science.pending(u.s)
	header(u,key)
	diagram(u,key,program)
	if review:
		# The place and path stay in view. No order can be sent accidentally
		# by clicking the dimmed navigation while the signature is pending.
		u.hits=u.hits.filter(func(h):return h.id=="close")
		warrant(u,q)
	else:folio(u,key)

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
	Hall.centre(u,center+Vector2(0,r+63.),430,47,"穗谷减产 %d   ·   白榆湾按气温供暖"%v.loss[now] if s.get("elm",{}) else "穗谷减产 %d   ·   各城增耗煤 %d"%[v.loss[now],v.heat[now]],17,Hall.WHITE,u.SERIF)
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
	var ice=g.Elm.outlook(s,g.c)
	for j in 6:
		var col=x+46.+step*(j+.5)
		var date=g.date(s.month+j+1)
		Hall.centre(u,Vector2(col,y0+35.),step-.5,36,"%02d 月"%date.month,17,Hall.WHITE if j<horizon.size() else Hall.DIM,u.SERIF)
		if date.ice and (not ice or j<ice.size()):
			var caption="可能封河" if ice and ice[j].possible else "封河"
			Hall.centre(u,Vector2(col,y0+62.),step-.5,25,caption,14,Hall.COOL,u.SANS)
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
	if s.get("elm",{}):msg+="河冰消融受积冷影响。请查看白榆湾河务局的通航预报。"
	elif closed:msg+="12 月至次年 2 月河面封冻，请提前安排储煤与陆路运输。"
	Hall.prose(u,Vector2(left,bottom+73),w-left*2.-362,msg,16,Hall.MIST)
	Hall.button(u,Rect2(w-left-292,bottom+29,292,55),"research","南岸研究院",true)
	Hall.button(u,Rect2(w-left-292,bottom+99,292,49),"teams/science","科考记录",false,17)

static func syllabus(u):
	var s=u.s
	var plan=Science.estimate(s,u.c,Science.pending(s))
	var ordered=plan.path
	var total=ordered.size()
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

static func warrant(u,quote):
	var w=Hall.folio_width(u)
	var s=u.s
	var h=u.size.y
	var x=43.
	var l=w-78.
	var p=x+l*.5
	if quote.error:
		Hall.prose(u,Vector2(x,180),l,quote.error,17)
		action(u,Rect2(x,h-184,l,56),"cancel","返回选题",false)
		return
	var route=quote.route
	var n=route.stages.size()
	var prev=Science.pending(s)
	var replace=prev and route.path.slice(0,prev.size())!=prev
	var word="改订研究次序" if replace else "追加研究课题" if prev else "研究次序"
	Hall.centre(u,Vector2(p,134),l,48,word,29,CHALK,u.title_face(word))
	Hall.centre(u,Vector2(p,179.),l-6,34,"预计至  "+u.game.date(s.month+route.months-1).short,16,LIGHT,u.SERIF)
	line_under(u,Vector2(p,207.),l*.55,RULE)
	var span=h-318.-219.
	var step=minf(79.,span/float(n))
	var y=219.+(span-step*n)*.36
	for i in n:
		var r=route.stages[i]
		var at=Vector2(x+15,y+step*.5)
		var current=i==0
		var col=LIGHT if current else CHALK
		if i<n-1:u.line(at+Vector2(0,14),at+Vector2(0,step-14),RULE,1.)
		if current:glow(u,at+Vector2(70,0),270.,step*1.4,Color(SIGNAL,.16))
		u.ring(at,14.,SIGNAL if current else RULE,1.)
		Hall.centre(u,at,28,32,Hall.roman(i+1),14,col,u.DIAL,false)
		var use_icon=step>51.
		if use_icon:punch(u,at+Vector2(43,0),OPTICS.find(r.key),31,col)
		var dx=82. if use_icon else 42.
		u.sunk(Rect2(x+dx,y,l*.53-dx,step),u.c.tech[r.key].name,18,col,u.SERIF,0)
		u.sunk(Rect2(x+l*.53,y,l*.47-2.,step),"%d 个月    %d 镑"%[r.months,r.cost],15,col,u.SANS,2)
		y+=step
	var foot=h-315.
	line_under(u,Vector2(p,foot),l*.55,RULE)
	Hall.centre(u,Vector2(p,foot+32.),l,44.,"共   %d 个月     ·     %d 镑"%[route.months,route.cost],20,LIGHT,u.SERIF)
	var note="每月拨款  %d 镑"%u.c.academy.budget[s.academy.grant].price
	note+="    ·    抵用资料  %d 份"%route.using if route.using else "    ·    无需预付"
	Hall.centre(u,Vector2(p,foot+71.),l,33.,note,15,SILVER,u.SANS)
	Hall.centre(u,Vector2(p,foot+109.),l+4,38,"现有排期将被替换，保留各项进度" if replace else "经费不足时暂停，进度保留",15,Hall.RUST if replace else SILVER,u.SERIF)
	var buttons=split(Rect2(x,h-170.,l,54))
	action(u,buttons[0],"cancel","返回选题",false)
	action(u,buttons[1],"send","确认安排",true)
