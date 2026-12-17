extends RefCounted
## Shared typographic system for the observatory, accounting hall and dispatch office.
const GILT=Color("e6bd7c")
const LEMON=Color("ffe2a3")
const WHITE=Color("fbf0db")
const MIST=Color("bac6c8")
const COOL=Color("93cfcc")
const DIM=Color("a59d8f")
const HAIR=Color("d4b47a88")
const GLASS=Color("08141bc7")
const INK=Color("08131a")
const RUST=Color("ef9873")
const CLEAR=Color("08131a00")
const SAGE=Color("70999d")
const OBS=preload("res://art/stationery/iron.png")
const PORT=preload("res://art/atlas02/world.webp")
const CUTS=[preload("res://art/cabinet/treasury.png"),
	preload("res://art/cabinet/food.png"),
	preload("res://art/cabinet/coal.png"),
	preload("res://art/cabinet/morale.png"),
	preload("res://art/cabinet/build.png"),
	preload("res://art/cabinet/teams.png"),
	preload("res://art/cabinet/research.png"),
	preload("res://art/cabinet/ledger.png"),
	preload("res://art/cabinet/agenda.png")]
const PHOTOS=["damaged","ice","petition","market","journey","observatory"]
static var photographs={}
static var apparatus={}
const IVORY_KEY=preload("res://art/fittings/action.png")
const STEEL_KEY=preload("res://art/fittings/secondary.png")
const MAT=preload("res://art/shaders/office.gdshader")
const LIGHT_BOX=preload("res://art/shaders/meridian.gdshader")
const IMAGE=preload("res://art/chamber/room.png")
const ACADEMIC=["warrant","research","forecast","syllabus"]
const OFFICES=["help","ending","ledger","events","agenda","build","network","stock","policy","brief"]
const TITLES={"syllabus":"研究次序","research":"南岸研究院","forecast":"天幕观测","ledger":"国家账簿","agenda":"待决事项","events":"署中纪事",
	"ending":"南岸复盘","build":"营建与城务","network":"南岸运路","stock":"物资调度","policy":"国家调度","help":"调度员手册","teams":"队伍调度"}

static func has(page):
	return page in ACADEMIC or page in OFFICES

static func setup(u):
	var canvas=u.background
	canvas.show_behind_parent=true
	canvas.mouse_filter=Control.MOUSE_FILTER_IGNORE
	canvas.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	var shader=ShaderMaterial.new()
	shader.shader=MAT
	canvas.material=shader
	u.add_child(canvas)
	canvas.hide()

static func resize(u):
	var bg=u.background
	if is_instance_valid(u.broadside):u.broadside.hide()
	bg.visible=u.wide and u.page!="brief"
	if not bg.visible:return
	bg.size=u.size
	var chart=u.page in ["research","syllabus","warrant"]
	var image=IMAGE if chart else OBS if u.page in ACADEMIC else PORT
	var paper=LIGHT_BOX if chart else MAT
	if bg.material.shader!=paper:bg.material.shader=paper
	bg.texture=image
	bg.material.set_shader_parameter("aspect",u.size.aspect())
	if chart:
		bg.material.set_shader_parameter("margin",folio_width(u)/u.size.x)
		bg.material.set_shader_parameter("detailed",u.page!="syllabus")
	else:bg.material.set_shader_parameter("academy",u.page in ACADEMIC)
	bg.material.set_shader_parameter("still",not u.hud.controller.motion_art)

static func folio_width(u):
	return clampf(roundf(u.size.x*.287),414.+(u.text_scale-1.)*84.,510.)

static func centre(u,pos,width,height,words,pt,col,font,scale=true):
	u.sunk(Rect2(pos-Vector2(width,height)*.5,Vector2(width,height)),words,pt,col,font,1,scale)

static func vignette(u,pos,width,height,amount:=.64):
	for i in range(5,0,-1):
		var sz=Vector2(width,height)*(.1+i*.09)
		u.fade(Rect2(pos-sz,Vector2(sz.x,2.*sz.y)),CLEAR,Color(INK,amount*.31),true)
		u.fade(Rect2(pos-Vector2(0,sz.y),Vector2(sz.x,2.*sz.y)),Color(INK,amount*.31),CLEAR,true)

static func rule(u,x,y,w,color=HAIR):
	var p=Vector2(x,y)
	u.line(p,p+Vector2(w,0),color,.89)
	for dir in [-1.,1.]:
		var a=p+Vector2(0 if dir>0 else w,0)
		u.diamond(a,2.5,color)
		u.line(a+Vector2(7*dir,3),a+Vector2(27*dir,3),color,.9)

static func flourish(u,p,dx,color=GILT):
	u.diamond(p,3.1,color)
	u.path([p+Vector2(dx*6.,0),p+Vector2(dx*16.,-4),p+Vector2(dx*25.,0),p+Vector2(dx*16.,4),p+Vector2(dx*6.,0)],color,1.)
	u.line(p+Vector2(dx*18.,0),p+Vector2(dx*77.,0),color,.9)
	u.line(p+Vector2(dx*29.,-3),p+Vector2(dx*51.,-3),Color(color,.51),.8)

static func link(u,r,id,msg,selected=false,fs=17):
	var hot=u.hit(r,id)
	var col=LEMON if hot else WHITE if selected else MIST
	if selected or hot:
		u.fade(r,CLEAR,Color(GILT,.21 if hot else .12))
		u.line(Vector2(r.position.x,r.end.y),r.end,GILT,1.3)
		u.diamond(Vector2(r.get_center().x,r.end.y),4,LEMON)
	u.sunk(r.grow(-3),msg,fs,col,u.SERIF)
	return hot

# Retain the measured end caps when stretching a cast nameplate or key.
static func fitted(u,img,r,before,after,modulate=Color.WHITE):
	var x=r.position.x
	var y=r.position.y
	var height=img.get_height()
	var l=before*4.
	var rh=after*4.
	var dx=roundf(r.size.y*l/height)
	var rx=roundf(r.size.y*rh/height)
	var right=r.end.x-rx
	var ex=img.get_width()-rh
	u.draw_texture_rect_region(img,Rect2(x,y,dx,r.size.y),Rect2(0,0,l,height),modulate,false,false)
	u.draw_texture_rect_region(img,Rect2(x+dx,y,right-x-dx,r.size.y),Rect2(l,0,ex-l,height),modulate,false,false)
	u.draw_texture_rect_region(img,Rect2(right,y,rx,r.size.y),Rect2(ex,0,rh,height),modulate,false,false)

static func button(u,r,id,title,emphasis:=true,pt:=19):
	var hot=u.hit(r,id)
	var down=hot and u.pressed==id
	var rect=Rect2(r.position.round(),r.size.round())
	if down:rect.position.y+=1.5
	if hot:
		u.fade(rect.grow(3),CLEAR,Color(LEMON,.12))
	var skin=IVORY_KEY if emphasis else STEEL_KEY
	var tint=Color(.91,.89,.88) if down else Color(1.13,1.1,1.055) if hot else Color.WHITE
	fitted(u,skin,rect,26.,26.,tint)
	var inset=roundf(rect.size.y*.475)
	var text_area=rect.grow_individual(-inset,0,-inset,-3)
	if emphasis:u.sunk_paper(text_area,title,pt,Color("2c1d18"),u.SERIF,1)
	else:u.sunk(text_area,title,pt,LEMON if hot else WHITE,u.SERIF)
	return hot

static func prose(u,pos,width,msg,pt:=16,color=MIST,font=null,limit=0):
	var face=font if font else u.SANS
	var height=roundf(pt*u.text_scale*1.55)
	var lines=u.wrap_lines(msg,face,roundi(pt*u.text_scale),width)
	if limit and lines.size()>limit:
		lines=lines.slice(0,limit)
		lines[-1]=lines[-1].left(maxi(1,lines[-1].length()-1))+"…"
	for txt in lines:
		u.sunk(Rect2(pos,Vector2(width,height)),txt,pt,color,face,0)
		pos.y+=height
	return pos.y

static func heading(u,subtitle):
	var w=u.size.x
	var x=w*.5
	var title=TITLES[u.page]
	u.heading=title
	var face=u.title_face(title)
	u.fade(Rect2(0,0,w,150),Color("050d15d4"),CLEAR)
	var s=u.s
	var d=u.game.date()
	var close=Rect2(w-137.,24,111,53)
	var hi=u.hit(close,"close")
	var icon=Vector2(w-52,50)
	u.ring(icon,19.,LEMON if hi else HAIR,1.1)
	u.symbol("close",icon,11,LEMON if hi else GILT)
	u.sunk(Rect2(w-139,29,62,42),"返回",16,LEMON if hi else WHITE,u.SERIF,2)
	var l=Vector2(52,51)
	office(u,l,25.,6 if u.page in ACADEMIC else 7 if u.page=="ledger" else 4 if u.page in ["build","network"] else 8)
	u.sunk(Rect2(90.,23.,300.,27.),"复兴历 %d 年   %02d 月 %02d 日"%[d.year,d.month,s.day],16,GILT,u.SERIF,0)
	u.sunk(Rect2(90.,51.,290.,24.),"已暂停" if not s.result else "本局结束",14,MIST,u.SANS,0)
	centre(u,Vector2(x,45),470,55," ".join(title.split("")),34,WHITE,face)
	var dx=clampf(22.*title.length()*u.text_scale+51.,126.,240.)
	for side in [-1.,1.]:flourish(u,Vector2(x+dx*side,46),side)
	centre(u,Vector2(x,87),650,33,subtitle,15,GILT,u.SERIF)
	if not s.result and u.page!="help":
		var advance=Rect2(w-323.,27,153,49)
		link(u,advance,"next","推进至月末",false,16)

static func group(u,r,ids,names,index,pt=16):
	var step=r.size.x/ids.size()
	for i in ids.size():
		var item=Rect2(r.position+Vector2(step*i,0),Vector2(step,r.size.y))
		link(u,item,ids[i],names[i],i==index,pt)
		if i:u.line(item.position+Vector2(0,11),item.position+Vector2(0,r.size.y-11),HAIR,.9)


static func roman(n:int)->String:
	var result=""
	for pair in [[1000,"M"],[900,"CM"],[500,"D"],[400,"CD"],[100,"C"],[90,"XC"],[50,"L"],[40,"XL"],[10,"X"],[9,"IX"],[5,"V"],[4,"IV"],[1,"I"]]:
		while n>=pair[0]:
			result+=pair[1]
			n-=pair[0]
	return result

static func device(u,p,r,key,tint=Color.WHITE,cutout=false):
	var name=key+("_object" if cutout else "")
	if not name in apparatus:apparatus[name]=load("res://art/dies/"+name+".png")
	u.emblem(apparatus[name],p,2.05*r,0.,tint)

static func office(u,p,r,id,hot=false,tint=Color.WHITE):
	u.disk(p+Vector2(0,2),r+1.,Color("010509b7"))
	u.disk(p,r,Color("0a171e"))
	u.ring(p,r-.3,LEMON if hot else Color("a58a5d"),.96)
	u.ring(p,r-2.4,Color("d9b16b57"),.84)
	u.ring(p,r-.5,Color("eddbb3b8"),1.,PI*1.01,PI*1.46)
	if hot:u.ring(p,r+3.,HAIR,.96)
	u.emblem(CUTS[id],p,r*(1.79 if id in [0,1,3,5] else 1.86),0.,tint)

static func photo(key):
	if key not in photographs:
		var path="res://art/survey/"+key+".png"
		if not ResourceLoader.exists(path):return null
		photographs[key]=load(path)
	return photographs[key]

static func scene(u,r,index,focal=.47,shade=Color.WHITE):
	var img=photo(PHOTOS[index])
	if not img:
		u.tile(u.IRON,r)
		var etch=u.ETCHINGS[["station","exchange","pit","mill","scope","dome"][index]]
		var w=minf(r.size.x,r.size.y*3.66)
		u.tile(etch,Rect2(r.get_center()-Vector2(w*.5,w*.137),Vector2(w,w*.274)),shade)
		return
	var size=img.get_size()
	var sz=r.size*minf(size.x/r.size.x,size.y/r.size.y)
	u.draw_texture_rect_region(img,r,Rect2((size-sz)*Vector2(.5,focal),sz),shade)

static func cameo(u,p,r,index,tint):
	var img=photo(PHOTOS[index])
	if not img:
		office(u,p,r,8,false,tint)
		return
	var points=PackedVector2Array()
	var uv=PackedVector2Array()
	var k=Vector2(1./img.get_size().aspect(),1.)*.49
	for j in 72:
		var d=Vector2.from_angle(j*TAU/72.)
		points.append(p+d*r)
		uv.append(Vector2(.5,.5)+k*d)
	u.draw_polygon(points,PackedColorArray([tint]),uv,img)

static func area(u,caps=1440.,y=140.,foot=106.):
	var width=minf(caps,u.size.x-152.)
	return Rect2(roundf((u.size.x-width)*.5),y,width,u.size.y-y-foot)

static func slab(u,r,col=Color("08151de6")):
	u.softshadow(r,.56,20.)
	u.draw_rect(r,col)
	u.tile(u.IRON,r,Color(1.,1.,1.,.09))
	rule(u,r.position.x,r.position.y,r.size.x)
	u.line(Vector2(r.position.x,r.end.y),r.end,HAIR,.89)

static func shelf(u,ids,labels,sel=-1,space=1140.):
	var w=minf(space,u.size.x-188.)
	var h=u.size.y
	u.fade(Rect2(0,h-119,u.size.x,119),CLEAR,Color("061219f9"))
	group(u,Rect2((u.size.x-w)*.5,h-70,w,48),ids,labels,sel,17)

static func pager(u,r,pre,num,total):
	if total<2:return
	u.turns=[pre+str(num-1) if num>0 else "",pre+str(num+1) if num<total-1 else ""]
	var c=r.get_center()
	var left=Rect2(r.position,Vector2(69,r.size.y))
	var right=Rect2(r.end-left.size,left.size)
	if num>0:link(u,left,pre+str(num-1),"上页",false,15)
	if num<total-1:link(u,right,pre+str(num+1),"下页",false,15)
	centre(u,c,r.size.x-139,r.size.y,"%d  /  %d"%[num+1,total],15,GILT,u.DIAL)

static func nautical(u,p,r,die=0,rot=0.,tint=Color.WHITE,window=1.):
	if die==0:
		u.emblem(u.ROSE,p,r*1.94,rot,tint*Color("dfd5c8"))
		return
	if die==2:
		u.disk(p,r*.49,Color("422f1e"))
		for i in 16:
			var v=Vector2.from_angle(TAU*i/16)
			var n=v.orthogonal()
			u.poly([p+v*r*.47+n*1.7,p+v*r*(1. if i%2==0 else .81),p+v*r*.47-n*1.7],GILT*tint)
		u.disk(p,r*.41,LEMON*tint)
		u.ring(p,r*.3,GILT,.89)
		return
	u.disk(p,r,Color("081219"))
	for pair in [[r,GILT,1.4],[r-2,Color("574331"),1.75],[r-5,HAIR,1.14],[r-12,Color("5c553e"),.85]]:
		u.ring(p,pair[0],pair[1],pair[2])
	for i in 60:
		var v=Vector2.from_angle(TAU*i/60)
		u.line(p+v*(r-5),p+v*(r-(11. if i%5==0 else 8.)),GILT if i%5==0 else HAIR,.95)
	for i in 29:
		var v=Vector2.from_angle(i*2.3996)*sqrt((i+.6)/29.)*(r-14.)
		u.diamond(p+v,.53+fmod(i*1.24,.6),Color("e5e5da5d"))
	u.ring(p,r-2,Color("e3dac895"),1.,PI*1.05,PI*1.55)
