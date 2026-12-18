extends RefCounted
## One layout in two finishes. Fixed machined parts register over the same
## actions as the lighter engraved field desk. Only the middle rule stretches.
const Cabinet=preload("res://ui/cabin.gd")
const PURSE=preload("res://art/instruments/plat_esc.png")
const CALENDAR=preload("res://art/instruments/plat_date.png")
const INDEX=preload("res://art/instruments/plat_index.png")
const TRAY=preload("res://art/instruments/plat_tray.png")
const CLERK=preload("res://art/instruments/plat_clerk.png")
const HAIR=Color("e2bb7984")
const GOLD=Color("dfbe80")
const GILT=Color("ffe5a3")
const VOID=Color("07131a00")
const NIGHT=Color("081419")

static func upper(u,cabin,x):
	var w=u.size.x
	u.fade(Rect2(0,0,w,148),Color("071319fc"),VOID)
	if cabin:
		u.draw_rect(Rect2(382,0,w-764,42),Color("131718fa"))
		u.tile(u.IRON,Rect2(382,0,w-764,42),Color(1.,.94,.85,.3))
		u.gold_rule(382.,43.,w-764.)
		Cabinet.part(u,PURSE,0.,0.)
		Cabinet.part(u,CALENDAR,w-452,0.)
		Cabinet.part(u,INDEX,x-216.,0.)
		return
	u.draw_rect(Rect2(0,0,w,64),Color("0b1922c2"))
	u.tile(u.IRON,Rect2(0,0,w,64),Color(.94,1.,1.,.14))
	u.fade(Rect2(0,0,w,41),Color("061118bc"),VOID)
	var leaf=[]
	for side in [-1,1]:
		var a=Vector2(x+side*207,64)
		var b=Vector2(x+side*x,64)
		u.line(a,b,Color("1b120dc1"),2.65)
		u.line(a,b,GOLD,.88)
		u.line(a-Vector2(0,3),a+Vector2(side*129,-3),HAIR,.7)
		var band=[a,a+Vector2(-side*17,7),a+Vector2(-side*31,7),a+Vector2(-side*45,16),a+Vector2(-side*57,16),Vector2(x+side*136,87)]
		if side>0:band.reverse()
		leaf.append_array(band)
	u.poly(leaf,Color("09171dec"))
	u.path(leaf,HAIR,1.25)
	for side in [-1,1]:
		for offset in [Vector2(207,64),Vector2(176,71),Vector2(150,80),Vector2(136,87)]:
			u.diamond(Vector2(x+offset.x*side,offset.y),2.15,GOLD)
		var p=Vector2(x+side*125,24)
		u.line(p+Vector2(side*18,0),p+Vector2(side*74,0),HAIR,.95)
		u.smallcap(p,side,GOLD)
		u.smallcap(Vector2(x+side*5,87),side,GOLD)
	u.diamond(Vector2(x,87),3.,GILT)
	# Hooks at the top edge and a stepped lower lip tie the controls to the map.
	for width in [304.,243.]:
		var side=1 if width>280 else -1
		var corner=0. if side==1 else w
		var end=corner+side*width
		var outline=[Vector2(corner,66),Vector2(end+side*12,66),Vector2(end,75),Vector2(end,109),Vector2(end-9*side,117),Vector2(corner,117)]
		u.poly(outline,Color("08181eed"))
		u.path(outline.slice(1),HAIR,1.16)
		u.line(Vector2(corner,114),Vector2(end-side*9,114),Color("ba945330"),.7)
		for p in [outline[2],outline[4]]:u.diamond(p,2.2,GOLD)
		var spacing=72 if side==1 else 115
		for j in range(1,4 if side==1 else 2):
			var xx=corner+side*(10+spacing*j)
			u.line(Vector2(xx,82),Vector2(xx,105),HAIR,.7)

static func month(u,p,hot,cabin):
	var day=clampf((u.g.s.day-1.+u.g.s.part)/30.,0.,1.)
	u.disk(p,22.5,NIGHT)
	if not cabin:
		u.ring(p,26.,HAIR,1.)
		u.ring(p,28.,Color("b39e7d41"),.72)
	for i in 30:
		var v=Vector2.from_angle(TAU*i/30.-PI*.5)
		u.line(p+v*(17.7 if i%5==0 else 19.7),p+v*21.5,GILT if i/30.<day else HAIR,.92)
	if day>0.:u.ring(p,22.,GILT,1.47,-PI*.5,TAU*day-PI*.5)
	u.diamond(p+Vector2.from_angle(TAU*day-PI*.5)*22.,2.68,GILT)
	u.ring(p,16.,GILT if hot else GOLD,.91)
	if hot:u.disk(p,15.,Color("e3b57830"))

static func sill(u,cabin,left,y,width):
	var w=u.size.x
	u.fade(Rect2(0,y-96,w,234),VOID,Color("050d11fc"))
	u.fade(Rect2(0,y-47,w,94),VOID,Color("071318da"))
	if cabin:
		var belt=Rect2(left+345,y+12,width-686,128)
		u.draw_rect(belt,Color("0e1516f4"))
		u.tile(u.IRON,belt,Color(1.,.97,.92,.21))
		u.gold_rule(belt.position.x,y+10,belt.size.x,true)
		Cabinet.part(u,TRAY,left,y-4.)
		Cabinet.part(u,CLERK,left+width-421.,y-4.)
		return
	var shade=Rect2(0,y,w,137)
	u.draw_rect(shade,Color("0b171eb8"))
	u.tile(u.IRON,shade,Color(.89,.99,1.,.09))
	u.line(Vector2(0,y),Vector2(w,y),Color("151412fa"),3.)
	u.line(Vector2(0,y),Vector2(w,y),Color("b7976095"),1.)
	# A scale picked up from the surveyor's ruler, outside text and hot zones.
	var from=left+446
	var to=left+width-414
	for i in range(roundi((to-from)/6.)):
		var x=from+6*i
		u.line(Vector2(x,y+1),Vector2(x,y+(6.5 if i%5==0 else 3.)),HAIR,.72)
	for i in range(3):
		var x=left+118.+i*102.
		u.diamond(Vector2(x,y+50),2.25,GOLD)
		for j in [-1,1]:
			u.line(Vector2(x+j*4,y+50),Vector2(x+j*11,y+50),HAIR,1.)

static func socket(u,cabin,p,selected,hot):
	if cabin:
		if hot or selected:
			u.disk(p,36.,Color("18544ec2" if selected else "b8935a3e"))
			u.ring(p,36.25,GILT,1.)
			u.ring(p,43.4,GILT,1.,PI*1.13,PI*1.87)
			u.diamond(p-Vector2(0,43.6),3.85,GILT)
		return
	var radius=38. if hot or selected else 35.
	u.disk(p+Vector2(0,3),radius+2,Color("02070bcc"))
	u.disk(p,radius,Color("183739") if selected else Color("0a1419"))
	u.ring(p,radius,GOLD if selected else Color("998567"),1.25)
	u.ring(p,radius-3.,Color("c79957ac") if selected else Color("bfac7f55"),.83)
	u.ring(p,radius,GILT if selected else Color("dfca9fbc"),1.1,PI*.98,PI*1.56)
	if selected:
		u.ring(p,radius+3.4,Color("e7c583bc"),.91)
		u.ring(p,radius+2.,Color("c6843bb0"),1.52,PI*.89,PI*1.64)
