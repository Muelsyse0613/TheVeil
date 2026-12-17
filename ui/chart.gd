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

const SLATE=Color("1b3f48")
const NAMES={"A":Vector2(1,-.35),"B":Vector2(-1,.5),"C":Vector2(.9,-1),"D":Vector2(.05,-1),
	"F":Vector2(-.5,-1),"G":Vector2(-1,-.6),"H":Vector2(1,-.1),"I":Vector2(-.55,-1),
	"J":Vector2(1,.28),"K":Vector2(1,-.5),"L":Vector2(-1,-.45),"M":Vector2(1,-.5)}

static func striped(u,path,ink_color,w,segment,gap):
	var ahead=0.
	for i in range(1,path.size()):
		var a: Vector2=path[i-1]
		var b: Vector2=path[i]
		var length=a.distance_to(b)
		if length<.01:continue
		var f=0.
		while f<length-.001:
			var mark=ahead<segment-.001
			var end=minf(f+(segment if mark else segment+gap)-ahead,length)
			if mark and end>f:u.line(a.lerp(b,f/length),a.lerp(b,end/length),ink_color,w)
			ahead+=end-f
			if ahead>=segment+gap-.001:ahead=0.
			f=end

static func transport(u,n,key):
	var m=u.controller
	var rec=n.edges[key]
	if not rec.shown:return
	var e=rec.data
	var bright=m.target==key or m.selection==key
	var freight=n.layer=="lines"
	var faint=not (e.held or bright or rec.active)
	var path=PackedVector2Array()
	for p in n.lines[key]:path.append(n.project(p))
	var rail=e.mode=="rail"
	var river=e.mode=="river"
	var zoom=smoothstep(1.2,3.,n.scale_px)
	var width=lerpf(.84,1.18,zoom)
	var blocked=not e.cap and e.charted
	var bg=Color("e7d4a68e") if faint else Color("ffedcaa4")
	if bright or rec.active:
		u.draw_polyline(path,Color("ffffd7e6"),(9. if bright else 7.)*width,true)
	if rail:
		u.draw_polyline(path,bg,7.*width,true)
		u.draw_polyline(path,CAST if not blocked else OXIDE,4.*width,true)
		striped(u,path,CREAM,1.84*width,6.*width,4.*width)
	elif river:
		var tint=Color("efa465") if blocked else Color("d7fbf6")
		u.draw_polyline(path,Color("35637493"),3.8*width,true)
		striped(u,path,tint,1.57*width,3.7,4.)
	else:
		var paved=m.game.s.links.get(key)=="pave" or e.temporary
		var col=Color("633e27ac") if faint else Color("704830")
		if blocked:col=Color("b2442e")
		u.draw_polyline(path,bg,(4.7 if paved else 2.42)*width,true)
		if paved:u.draw_polyline(path,col,1.86*width,true)
		else:striped(u,path,col,1.48*width,4.25,3.8)
	if rec.active or bright:striped(u,path,OXIDE if bright else Color("ad390e"),2.4,8.,4.)
	if blocked and (not river or freight) and (e.held or bright or freight):
		var pt=n.segment(key,.47)
		for dx in [-1,1]:
			var v=Vector2(dx,1)*5.
			u.line(pt-v,pt+v,CREAM,4)
			u.line(pt-v,pt+v,OXIDE,2.3)

static func volumes(u,n,key,area,used):
	var item=n.edges[key]
	var e=item.data
	if not e.held:return
	var bright=key in [u.controller.selection,u.controller.target]
	var tint=OXIDE if not e.cap or e.used==e.cap else SLATE
	if not e.used and e.cap:tint=SEPIA
	for forward in [true,false]:
		if not (item.forward if forward else item.back):continue
		var ratio=.73 if forward else .27
		var mark=n.segment(key,ratio)
		var dir=(n.segment(key,ratio+.02)-n.segment(key,ratio-.02)).normalized()
		if not forward:dir=-dir
		for col in [CREAM,tint]:
			u.path([mark-dir*3.+dir.orthogonal()*4.,mark+dir*3.,mark-dir*3.-dir.orthogonal()*4.],col,4.3 if col==CREAM else 2.1)
	var msg="%d/%d"%[e.used,e.cap] if e.cap else ("封河" if e.mode=="river" and e.reason=="河面封冻" else "停运")
	var face=u.DIAL if e.cap else u.SERIF
	var pt=roundi((17 if e.cap else 14)*lerpf(1.,u.text_scale,.55))
	var dim=face.get_string_size(msg,0,-1,pt).ceil()+Vector2(7,3)
	var mid=n.segment(key,.47)
	var norm=(n.segment(key,.55)-n.segment(key,.39)).normalized().orthogonal()
	for sign1 in [1.,-1.,0.,1.65,-1.65]:
		var pos=(mid+norm*sign1*(13.+absf(norm.x)*7.)).round()
		var rect=Rect2(pos-dim*.5,dim)
		if not area.encloses(rect) or not clear_of(rect,used):continue
		if absf(sign1)>1.:
			u.line(mid,pos,CREAM,2.)
			u.line(mid,pos,tint,1.)
		ink(u,pos,msg,pt,face,OXIDE if bright else tint,CREAM,5)
		n.symbols.append({"id":key,"rect":rect})
		used.append(rect)
		break

static func stocks(u,k):
	var loc=u.report.regions[k]
	var msg=[]
	for item in ["food","coal"]:
		var bill=loc.goods[item]
		var missing=bill.missing+bill.stopped
		msg.append(u.game.c.markets.goods[item].short+("缺%d"%missing if missing else " %d"%bill.stock))
	return "   ".join(msg)

static func person(u,n,team,offset):
	var unit=u.game.s.teams[team]
	var at=n.project(n.points[unit.at])
	var point=at+offset
	var scientific=team=="science"
	var travelling=unit.job and unit.job.type=="move"
	if travelling:
		var leg=unit.job.legs[unit.job.index]
		var d=unit.job.rem
		var t=clampf(1.-(d-(u.game.s.day-1)/30.)/leg.time,.17,.88)
		var key=u.game.Net.passage(u.report.net,leg)
		if key:point=n.segment(key,t if leg.from==u.game.c.routes[key].a else 1.-t)+Vector2(0,-15)
	var r=Rect2(point-Vector2(14,15),Vector2(28,30))
	var code="unit/"+team
	var lit=u.controller.target==code
	var col=Color("244d50") if scientific else OXIDE
	var height=15 if lit else 13
	u.line(point+Vector2(0,16),point+Vector2(0,6),CREAM,3.)
	u.line(point+Vector2(0,16),point+Vector2(0,6),SEPIA,1.4)
	u.disk(point,height+1.4,Color("272012d2"))
	u.disk(point,height,CREAM)
	u.disk(point,height-1.7,col)
	if scientific:
		u.symbol("compass",point,9.4,CREAM)
	else:
		for j in [-2.,2.]:
			u.path([point+Vector2(-6,j-1),point+Vector2(0,j+2.5),point+Vector2(6,j-1)],CREAM,1.7)
	n.symbols.append({"id":code,"rect":r})
	return r

static func place_name(u,n,k,used,area,zoom):
	var m=u.controller
	var r=m.game.s.regions[k]
	var known=r.known
	var chosen=m.selection==k or m.target==k
	var p=n.project(n.points[k])
	if not area.has_point(p):return
	if zoom<1.19 and not (k=="A" or chosen):return
	if zoom<1.69 and not (r.owned or chosen):return
	var title=m.game.region_name(k)
	var face=u.title_face(title) if r.owned else (u.SERIF if known else NOTES)
	var base=(26 if k=="A" else (23 if r.city else 20)) if known else 19
	var pt=roundi(base*clampf(zoom/2.46,.72,1.16)*lerpf(1.,u.text_scale,.55))
	if zoom<1.4:pt=18
	var msg=" ".join(title.split("")) if (r.owned and zoom>2.1) or chosen else title
	var dim=face.get_string_size(msg,HORIZONTAL_ALIGNMENT_LEFT,-1,pt).ceil()+Vector2(6,4)
	var details=n.layer=="goods" and r.owned and zoom>=1.74
	var sub=stocks(u,k) if details else ""
	var subpt=roundi(15*lerpf(1.,u.text_scale,.7))
	var extra=0.
	if sub:
		extra=subpt+6.
		dim.x=maxf(dim.x,u.SERIF.get_string_size(sub,0,-1,subpt).x+5.)
		dim.y+=extra
	var col=OXIDE if chosen else (Color("271f16") if r.owned else SEPIA if known else Color("493926"))
	var shade=Color("fff1d5e6") if known else Color("f9ecd0ef")
	var gap=9. if not r.owned else 14.
	for ax in [NAMES[k],Vector2(1,0),Vector2(-1,0),Vector2(0,-1),Vector2(0,1),Vector2(.9,.9),Vector2(-.9,-.9),Vector2(.9,-.9),Vector2(-.9,.9)]:
		var pt2=(p+(dim*.5+Vector2.ONE*gap)*ax).round()
		var box=Rect2(pt2-dim*.5,dim)
		if not area.encloses(box) or not clear_of(box,used):continue
		ink(u,pt2-Vector2(0,extra*.5),msg,pt,face,col,shade,4 if r.owned else 3)
		if sub:
			var attention="缺" in sub
			ink(u,pt2+Vector2(0,(dim.y-extra)*.5),sub,subpt,u.SERIF,OXIDE if attention else SLATE,CREAM,4)
		n.names.append({"id":k,"rect":box})
		used.append(box.grow(3.))
		break

static func draw(u):
	var m=u.controller
	var n=m.atlas
	n.names.clear()
	n.symbols.clear()
	if m.view!="W":return
	n.routes_for_draw()
	for id in n.edges:transport(u,n,id)
	if u.hidden_map:return
	var area=Rect2(13.,81.,u.size.x-26.,u.size.y-193.)
	var used=[]
	if n.incident_view:
		area=Rect2(20.,20.,u.size.x*.49-40.,u.size.y*.36-38.)
	else:
		if u.panel.visible and not u.modal:used.append(u.panel.get_rect().grow(10.))
		elif u.next_guide and n.scale_px>=1.39:used.append(u.advice_rect().grow(7.))
		used.append(Rect2(0,75,245,161))
		used.append(Rect2(u.size.x*.5-59,0,118,113))
	for k in n.points:
		var p=n.project(n.points[k])
		var r=m.game.s.regions[k]
		if not r.owned and n.scale_px<1.36 and m.selection!=k:continue
		var chosen=m.selection==k or m.target==k
		var radius=clampf(n.scale_px/2.,.56,1.)*(8.4 if r.city else (6.5 if r.owned else 5.))
		if chosen:
			u.ring(p,radius+8,Color("f4e6c8"),2.)
			u.ring(p,radius+8,OXIDE,1.)
		if not r.known:
			u.ring(p,radius,Color("4b3827"),1.2)
			u.disk(p,1.44,SEPIA)
		else:
			rose(u,p,maxf(4.7,radius),chosen,not r.owned)
			if r.city:u.ring(p,radius+3,SEPIA,1.)
		used.append(Rect2(p-Vector2.ONE*(radius+2),Vector2.ONE*2.*(radius+2)))
	if n.scale_px>1.36:
		used.append(person(u,n,"science",Vector2(-16,-24)))
		used.append(person(u,n,"army",Vector2(16,-24)))
	for k in [m.selection,m.target,"A","B","C","D","F","G","H","I","J","K","L","M"]:
		if not k in n.points:continue
		if n.names.any(func(l):return l.id==k):continue
		place_name(u,n,k,used,area,n.scale_px)
	if n.layer=="lines" and n.scale_px>1.75:
		for active in [true,false]:
			for id in n.edges:
				var e=n.edges[id].data
				if active==(e.used>0 or not e.cap):volumes(u,n,id,area,used)
	u.map_labels=n.names.duplicate()
