extends RefCounted
## Map type is printed directly onto the relief, independently of the city scenes.
const FACE=preload("res://art/fonts/NorthLine.ttf")
const NOTES=preload("res://art/fonts/NorthPost.ttf")
const SEPIA=Color("38291d")
const CREAM=Color("fff0ca")
const OXIDE=Color("953e29")
const CAST=Color("181911")
const GOLD=Color("e9bb65")

static func ink(u,centre:Vector2,msg:String,sz:int,face:Font,fg:Color,shade:Color,weight=5):
	var ratio=clampf(u.get_viewport().get_screen_transform().get_scale().x,.5,4.)
	var scaled=not is_equal_approx(ratio,1.) and centre!=Vector2.ZERO
	if scaled:
		sz=roundi(sz*ratio)
		weight=roundi(weight*ratio)
		centre*=ratio
		u.draw_set_transform(Vector2.ZERO,0.,Vector2.ONE/ratio)
	var length=face.get_string_size(msg,HORIZONTAL_ALIGNMENT_LEFT,-1,sz).x
	var point=(centre+Vector2(-length*.5,(face.get_ascent(sz)-face.get_descent(sz))*.5)).round()
	if weight>0:
		u.draw_string_outline(face,point+Vector2(0,1),msg,0,-1,sz,weight+4,Color(shade,.24))
		u.draw_string_outline(face,point,msg,0,-1,sz,weight,shade)
	u.draw_string(face,point,msg,0,-1,sz,fg)
	if scaled:u.draw_set_transform(Vector2.ZERO)

static func rose(u,p,r,sel,unknown):
	var outline=SEPIA if unknown else CAST
	var face=Color("d8c39b") if unknown else CREAM
	u.disk(p,r+1,outline)
	u.disk(p,r-.49,face)
	u.disk(p,r-2,outline)
	if not unknown:u.disk(p,r-3.7,OXIDE if not sel else GOLD)
	if sel:u.ring(p,r+4,face,1.4)

static func clear_of(rect:Rect2,used:Array)->bool:
	for q in used:
		if q.intersects(rect):return false
	return true

# Clip a fine overprint to the live field. The ink is registered exactly to
# the tops of the modelled telegraph poles in all orientations.
static func clip_line(a:Vector2,b:Vector2,box:Rect2):
	var d=b-a
	var low=0.
	var high=1.
	for i in 2:
		if absf(d[i])<.0001:
			if a[i]<box.position[i] or a[i]>box.end[i]:return []
			continue
		var lo=(box.position[i]-a[i])/d[i]
		var hi=(box.end[i]-a[i])/d[i]
		low=maxf(low,minf(lo,hi))
		high=minf(high,maxf(lo,hi))
		if low>=high:return []
	return [a+low*d,a+high*d]

static func telegraph(u,area:Rect2):
	var main=u.controller
	if not main.game.s.wire:return
	var points=main.district.layout.props.get("poles",[])
	var alpha=.8*smoothstep(26.,68.,main.span)
	if not points or alpha<=.01:return
	var on=clampf(main.district.impression*3.78,0.,1.)*(points.size()-1)
	var prev=Vector2.ZERO
	for i in points.size():
		var knot=points[i]
		var p=main.camera.unproject_position(Vector3(knot[0],knot[1],knot[2]))
		if i:
			var tip=prev.lerp(p,clampf(on-i+1,0.,1.))
			var shown=clip_line(prev,tip,area)
			if shown:
				u.line(shown[0],shown[1],Color(CAST,alpha*.87),2.8)
				u.line(shown[0],shown[1],Color(CREAM,alpha),1.06)
			if on<i:
				if area.has_point(tip):
					u.disk(tip,5.,Color("e5aa4d7c"))
					u.diamond(tip,3.2,CREAM)
				break
		if (i%3==0 or i==13) and area.has_point(p):
			u.diamond(p,3.56,Color(CAST,alpha))
			u.diamond(p,2.28,Color(CREAM,alpha))
		prev=p

static func draw(u):
	var main=u.controller
	if main.view!="W" or u.hidden_map:return
	var fields=main.labels()
	var height=u.size.y
	var edge=u.size.x-(u.panel.size.x+23 if u.panel.visible and not u.modal else 0)
	var cabin=u.skin=="cabin"
	var bounds=Rect2(10,106 if cabin else 78,edge-20,height-(226 if cabin else 177))
	var scale=clampf(85./main.span,.83,2.45)
	var used=[Rect2(0,103 if cabin else 75,218,103)]
	if not u.panel.visible and u.show_advice() and (u.next_guide or u.pending_mail()):
		used.append(Rect2(u.size.x-321,101 if cabin else 83,321,94))
	if u.heading_warn:used.append(u.warning_rect().grow(8.))
	var h=123.+(10. if cabin else 0.)+round(54*u.text_scale)
	if u.toast_time>0:h=maxf(h,214.)
	used.append(Rect2(0,height-h,556 if u.toast_time>0 else 426,h))
	var pos=main.camera.unproject_position(main.district.points.corps)
	var rr=Rect2(pos.x-6,pos.y-34,46,45)
	var show_flag=bounds.encloses(rr) and clear_of(rr,used)
	if show_flag:used.append(rr.grow(5))
	telegraph(u,bounds)
	# Water names and a faint letterspaced mountain range inscription are on
	# the plate itself. They rotate with the sheet, while city names stay upright.
	if main.span>40.:
		for rec in [[Vector3(1.,0.,40.),"南    岸    湾",-.083],[Vector3(60.,0.,12.),"东    海",.87]]:
			var pt=main.camera.unproject_position(rec[0])
			if not bounds.grow(-37.).has_point(pt):continue
			var water_area=Rect2(pt-Vector2(65,39),Vector2(130,78))
			if not clear_of(water_area,used):continue
			var v=main.camera.unproject_position(rec[0]+Vector3(cos(rec[2]),0,sin(rec[2])))-pt
			var a=fposmod(v.angle()+PI*.5,PI)-PI*.5
			u.draw_set_transform(pt,a)
			ink(u,Vector2.ZERO,rec[1],roundi(19*scale),NOTES,Color("c4d5bead"),Color("14272cb5"),2)
			u.draw_set_transform(Vector2.ZERO)
	for a in fields:
		var p:Vector2=a.pos
		if not bounds.grow(5).has_point(p):continue
		var id="pin/"+a.id
		var selected=a.id==main.selection
		var hot=main.target==a.id or u.hover==id
		var lit=hot or selected
		var sz=roundi((32 if a.id=="A" else 28)*clampf(pow(scale,.29),.95,1.16)*clampf(u.text_scale,.94,1.22))
		var historical=a.unknown or (a.id=="E" and main.district.impression<.31)
		var font=NOTES if historical else FACE
		var msg=" ".join(a.text.split("")) if a.id!="A" else "  ".join(a.text.split(""))
		var length=font.get_string_size(msg,HORIZONTAL_ALIGNMENT_LEFT,-1,sz).x
		var d=42.*scale+10.
		var shifts=[Vector2(0,-d),Vector2(d+length*.6,-5),Vector2(-d-length*.6,-5),Vector2(0,d*1.27)]
		if a.id=="A":shifts=[Vector2(d+length*.52,16),Vector2(-d-length*.52,10),Vector2(0,-d),Vector2(0,d)]
		if a.id=="D":shifts=[Vector2(d+length*.61,-6),Vector2(-d-length*.61,-8),Vector2(0,-d),Vector2(0,d*1.18)]
		if historical:shifts=[Vector2(0,-30),Vector2(-length,-7),Vector2(length,-7),Vector2(0,35)]
		for udir in [Vector2(1,-1),Vector2(-1,-1),Vector2(1,1),Vector2(-1,1)]:shifts.append(udir*Vector2(length*.59+13,minf(d*.73,42.)))
		var rect=Rect2()
		for shift in shifts:
			var candidate=Rect2(Vector2.ZERO,Vector2(length+15,sz+14))
			candidate.position=(p+shift-candidate.size*.5).round()
			if not bounds.encloses(candidate):continue
			if clear_of(candidate.grow(3.),used):
				rect=candidate
				break
		if rect.size.x==0:
			# Only an active name may move farther from its survey point.
			if not lit:continue
			for dy in [0.,-56.,56.,-112.,112.]:
				var size=Vector2(length+15.,sz+14.)
				var pt=(p-size*.5+Vector2(0,dy)).clamp(bounds.position,bounds.end-size)
				var moved=Rect2(pt,size)
				if not clear_of(moved.grow(4.),used):continue
				rect=moved
				break
			if rect.size.x==0:continue
		used.append(rect.grow(3))
		var centre=rect.get_center()
		var tip="查阅北岸来讯" if a.unknown else ""
		u.hit(rect,id,tip)
		u.map_labels.append(rect)
		var anchor=p
		if lit and not historical:
			var w=length*.52
			var t=centre.y+sz*.67
			u.line(Vector2(centre.x-w,t+1),Vector2(centre.x+w,t+1),CAST,1.8)
			u.line(Vector2(centre.x-w,t),Vector2(centre.x+w,t),GOLD,1.1)
			u.diamond(Vector2(centre.x,t),3.6,GOLD)
		if historical:
			if bounds.has_point(anchor) and clear_of(Rect2(anchor-Vector2(5,5),Vector2(10,10)),used):rose(u,anchor,6.,lit,true)
			ink(u,centre,msg,sz+3,font,SEPIA,Color("eddab1bb"),3)
		else:
			ink(u,centre,msg,sz,font,Color("ffce78") if lit else CREAM,Color("231c16e9"),4)
			if scale<1.6:
				var origin=centre-(centre-p).normalized()*(sz*.83 if absf(centre.y-p.y)>25. else length*.53+10)
				rose(u,origin,6.6 if a.id=="A" else 5.,lit,false)
				if a.id=="A":u.diamond(origin,3.23,CREAM)
	# A fabric unit pennant, deliberately distinct from an administrative name.
	if show_flag:
		var active=main.target=="corps" or main.selection=="corps"
		u.hit(rr,"pin/corps","曙光工兵团")
		u.line(pos+Vector2(1,0),pos+Vector2(1,-31),CAST,3.6)
		u.line(pos,pos+Vector2(0,-31),CREAM,1.6)
		u.disk(pos+Vector2(0,-31),2.9,GOLD)
		var pts=[]
		for knot in [Vector2(1,-29),Vector2(30,-25),Vector2(24,-17),Vector2(30,-9),Vector2(1,-12),Vector2(1,-29)]:
			pts.append(pos+knot)
		u.poly(pts.slice(0,-1),Color("b76432") if active else Color("6c2b23"))
		u.path(pts,CREAM,1.1)
		for v in [-1,3]:
			u.path([pos+Vector2(6,-22+v),pos+Vector2(13,-18+v),pos+Vector2(20,-21+v)],CREAM,1.4)
