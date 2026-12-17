extends "res://ui/engraving.gd"
const Hall=preload("res://ui/hall.gd")
const POST=preload("res://art/fonts/NorthPost.ttf")
const Council=preload("res://ui/council.gd")
const Registry=preload("res://ui/registry.gd")
var background=TextureRect.new()
var broadside:TextureRect
var wide:
	get:return Hall.has(page)
var hud
var game
var exhibit=""
var photos={}
var turns=[]
var choice_page=0
var motion=0.
var last_turn=-1
var last_swipe=-1
var page=""
var detail=""
var scroll=0.
var extent=0.
var y=0.
var x=32.
var w=0.
var heading=""
var eyebrow=""
var art=""
var max_height=700.
const ETCHINGS={
	"station":preload("res://art/engravings/station.png"),
	"works":preload("res://art/engravings/works.png"),
	"scope":preload("res://art/engravings/scope.png"),
	"exchange":preload("res://art/engravings/exchange.png"),
	"dome":preload("res://art/engravings/dome.png"),
	"mill":preload("res://art/engravings/mill.png"),
	"pit":preload("res://art/engravings/pit.png")
}
const CITIES={"A":"station","B":"mill","C":"pit","D":"scope","F":"exchange","G":"scope","H":"mill","I":"scope","J":"dome","K":"works","L":"station","M":"exchange"}
var drag_scroll=false
var drag_gain=""
var disabled={}
var pages={
	"guide":"测绘局的残图","agenda":"待决事项","ledger":"国家账簿","stock":"粮煤调度","forecast":"天文台","events":"署中纪事",
	"calendar":"行事历","menu":"系统菜单","build":"营建与城务","teams":"队伍调度","research":"南岸研究院",
	"confirm":"签发命令","about":"制作与许可","reserves":"国家仓库","supply":"地方市场","projects":"承包工程","manifest":"异地调拨","route":"线路调度","network":"南岸路网","ending":"阶段复盘",
	"view":"时光与镜头","new":"更换天幕","save":"存档室","settings":"偏好设置","sound":"声音与试听"
}
var report:
	get:return hud.report
var c:
	get:return game.c
var s:
	get:return game.s

func _ready():
	Hall.setup(self)
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	mouse_filter=Control.MOUSE_FILTER_STOP
	mouse_exited.connect(func(): hover="";pressed="";queue_redraw())

func _draw():
	if not hud or not visible or not game:return
	w=size.x-2*x
	hits.clear()
	turns=[]
	if wide:
		scroll=0.
		extent=0.
		y=0.
		Council.paint(self)
		return
	var r=Rect2(Vector2.ZERO,size)
	tile(IRON,r)
	tile(BRASS,r.grow(-2.))
	rim(r.grow(-2.))
	draw_rect(r.grow(-5.),Color("332419"))
	tile(RAG,r.grow(-7.))
	for a in [9,size.x-9]:
		fade(Rect2(a if a==9 else a-13.,9,13.,size.y-18.),Color("55311646") if a==9 else Color("55311600"),Color("55311600") if a==9 else Color("55311646"),true)
	draw_rect(r.grow(-15),Color("8c69458f"),false,.8)
	y=100-scroll
	heading=pages.get(page,"调度室")
	eyebrow="灯港  /  行政署"
	art=""
	if page=="region" and s.regions[detail].known:art=CITIES.get(detail,"")
	if page in ["teams","guide"]:art="scope"
	if page in ["calendar","menu"]:art="station"
	if page in ["view","forecast"]:art="dome"
	if page=="place":art=CITIES.get(hud.controller.view,"")
	if art:
		var width=minf(w,420.)
		var ht=width*384./1400.
		if y+ht>83:tile(ETCHINGS[art],Rect2((size.x-width)*.5,y-5,width,ht),Color("ffffffef"))
		y+=ht+8
	if page in ["menu","new","settings","about","sound","view","restart","restore","overwrite","save","quit"]:
		Registry.paint(self)
	else:Council.paint(self)
	var full_height=y+scroll+35
	extent=0. if full_height-size.y<1.5 else full_height-size.y
	if scroll>extent:
		scroll=extent
		call_deferred("queue_redraw")
	var snug=ceilf(clampf(full_height,237. if hud.modal else 306.,max_height))
	if absf(size.y-snug)>1.:call_deferred("fit_sheet",snug,page,detail)
	# Printed title stays clear of the scroll even while the body travels behind it.
	var inner=r.grow(-7)
	draw_texture_rect_region(RAG,Rect2(7,7,inner.size.x,82),Rect2(0,0,1024,1024.*82/inner.size.y))
	var edge=Color("322116bc")
	line(Vector2(15,15),Vector2(size.x-15,15),edge,.93)
	line(Vector2(15,15),Vector2(15,94),edge,.87)
	line(Vector2(size.x-15,15),Vector2(size.x-15,94),edge,.87)
	tile(SCROLL,Rect2(13,13,53,53),Color("ffffffbf"))
	var mid=size.x*.5
	sunk_paper(Rect2(55,19,size.x-110.,22),eyebrow,14,SUBTLE,SANS,1)
	var face=title_face(heading)
	var words=" ".join(heading.split("")) if face==LETTERPRESS else heading
	sunk_paper(Rect2(46,39,size.x-92.,42),words,30 if face==LETTERPRESS else 28,SEPIA,face,1)
	divider(x,84.,w,BURNT)
	line(Vector2(x,87),Vector2(x+w,87),Color("5938125c"),.84)
	for sgn in [-1,1]:
		var sign=1 if sgn<0 else -1
		smallcap(Vector2(mid+sgn*w*.5,84.),sign,BURNT)
	var close=Rect2(size.x-59,20,41,41)
	var hot=hit(close,"close","收起    Esc")
	emblem(DRIVE,close.get_center(),39. if hot else 35.)
	symbol("close",close.get_center(),12,IVORY if hot else GOLD)
	draw_texture_rect_region(RAG,Rect2(7,size.y-23,inner.size.x,16),Rect2(0,1024.-1024.*16/inner.size.y,1024,1024.*16/inner.size.y))
	line(Vector2(15,size.y-15),Vector2(size.x-15,size.y-15),edge,.87)
	if extent>0.:
		if scroll>4.:fade(Rect2(x,89,w,13),Color("43291556"),Color("43291500"))
		if scroll<extent-2:fade(Rect2(x,size.y-55,w,32),Color("e4d4b500"),Color("e4d4b5ec"))
		var vh=size.y-115
		var length=maxf(34.,vh*vh/(vh+extent))
		var thumb=Rect2(size.x-23.,92.+(vh-length)*scroll/extent,6.,length)
		draw_rect(Rect2(size.x-21,92,2,vh),Color("7959326f"))
		draw_rect(thumb,Color("493323"))
		line(thumb.position+Vector2(2.,2.),thumb.end-Vector2(4.,2.),GOLD,.78)
		for j in [-1,0,1]:
			var p=thumb.get_center()+Vector2(0,j*2.4)
			line(p-Vector2(2,0),p+Vector2(2,0),GOLD,.64)
		hit(Rect2(size.x-31,89,24,vh+5),"scrollbar")
		if scroll<extent-8:
			var pt=Vector2(mid,size.y-23)
			path([pt+Vector2(-6,-3),pt+Vector2(0,2),pt+Vector2(6,-3)],BURNT,1.6)
	else:
		for j in [-1.,1.]:
			draw_set_transform(Vector2(14. if j<0. else size.x-14.,size.y-14.),0,Vector2(-j,-1))
			tile(SCROLL,Rect2(-1,-1,39,39),Color("ffffffa1"))
			draw_set_transform(Vector2.ZERO)
		divider(mid-42.,size.y-21.,84.,BURNT)

func fit_sheet(new_height,old_page,old_detail):
	if wide or not visible or old_page!=page or old_detail!=detail:return
	size.y=minf(max_height,new_height)
	if hud.modal:position.y=round((hud.size.y-size.y)*.5)
	hud.queue_redraw()

# Keep a quoted amount with its unit. This matters when the player enlarges
# type and a six-month forecast would otherwise break after the numeral.
static var quantity_tail=RegEx.create_from_string(r"(?:[+−-]?[0-9]+(?:[.][0-9]*)? *(?:个月?|[年月日人镑格批份座次项点包台天节站卷%])?|[IVX]+|F[0-9]*)[，。！？、；：）】」』”’…％]*$")

func wrap_lines(msg: String, font: Font, pt: int, aw: float) -> Array:
	var result=[]
	var current=""
	for ch in msg:
		if ch=="\n":
			result.append(current)
			current=""
			continue
		if _size(font,pt,current+ch).x>aw and current.length()>0:
			# Keep terminal marks and closing brackets with the preceding word.
			var cut=current.length()
			if ch in "，。！？、；：）】」』”’…％" and cut>1:cut-=1
			var amount=quantity_tail.search(current+ch)
			if amount and amount.get_start()>0:
				cut=mini(cut,amount.get_start())
			while cut>1 and current[cut-1] in "（【「『“‘":cut-=1
			result.append(current.left(cut).strip_edges())
			current=current.substr(cut)
		if ch==" " and not current:continue
		current+=ch
	if current:result.append(current)
	return result

func para(msg: String,fs: int=17,color: Color=SEPIA,font: Font=SANS):
	var ht=round(fs*text_scale*1.56)
	for a in wrap_lines(msg,font,roundi(fs*text_scale),w):
		if y+ht>81 and y<size.y:label(Rect2(x,y,w,ht),a,fs,color,font)
		y+=ht
	y+=9

func body(msg: String):
	para(msg)

func row(a: String,b: String="",color: Color=SEPIA):
	var ht=round(31*text_scale)
	var width=clampf(_size(SANS,roundi(17*text_scale),b).x+4,5,w*.68)
	label(Rect2(x,y,w-width-3,ht),a,16,SUBTLE)
	if b:label(Rect2(x+w-width,y,width,ht),b,17,color,SANS,2)
	y+=ht

func rule():
	divider(x,y+8,w,Color("5b5443"))
	y+=21

func btn(id: String,msg: String,primary: bool=false,reason: String=""):
	var h=round(43*text_scale)
	if y+h>80 and y<size.y:action(Rect2(x,y+3,w,h),id,msg,primary,reason)
	y+=h+12

func section(msg):
	para(msg,19,BURNT,SERIF)

func choices(ids: Array,names: Array,index: int):
	var count=ids.size()
	var each=(w-6*(count-1))/count
	var h=round(42*text_scale)
	if y+h>81 and y<size.y:
		for j in count:
			action(Rect2(x+j*(each+6),y,each,h),ids[j],str(names[j]),j==index)
	y+=h+12

func pair(id1,msg1,id2,msg2,primary=false):
	choices([id1,id2],[msg1,msg2],0 if primary else -1)

func switcher(id: String,caption: String,value: bool):
	var h=round(45*text_scale)
	if y+h>81 and y<size.y:
		var r=Rect2(x,y,w,h)
		var hot=hit(r,id)
		if hot:draw_rect(r,Color("67391a15"))
		label(Rect2(x+4,y,w-100,h),caption,16,SEPIA)
		var tail=Rect2(x+w-90,y+5,86,h-10)
		cut(tail,TEAL if value else IRON)
		sunk(tail,"开启" if value else "关闭",16,IVORY if value else GREY,SERIF,1)
	y+=h+3

func gain_control(key:String,caption:String):
	var h=round(42*text_scale)
	if y+h>81 and y<size.y:
		var r=Rect2(x,y,w,h)
		var hot=hit(r.grow_individual(-81.*text_scale,0.,-49.*text_scale,0.),"gain/"+key) or drag_gain==key
		var v=hud.controller.sound.levels[key]
		var start=x+94.*text_scale
		var end=x+w-62.*text_scale
		var middle=r.get_center().y+2.
		var c=Vector2(lerpf(start,end,v*.01),middle)
		var fill=Color("1e4245") if v else Color("373330")
		if hot:draw_rect(r,Color("78441112"))
		label(Rect2(x+4,y,77*text_scale,h),caption,16,SEPIA)
		label(Rect2(end+8,y,x+w-end-9,h),"%d%%"%v,16,BURNT if hot else SEPIA,SANS,2)
		# A slot in the plate, ten engraved divisions, and a chamfered brass stop.
		for j in 21:
			var pt=Vector2(lerpf(start,end,j*.05),middle-5.)
			line(pt,pt-Vector2(0,6 if j%5==0 else (3.5 if j%2==0 else 1.9)),Color("5d4027a3"),.89)
		var slot=Rect2(start-4,middle-3,end-start+8,6)
		draw_rect(slot.grow(1.2),Color("f4dfb7"))
		draw_rect(slot,Color("433328"))
		draw_rect(slot.grow(-1.2),Color("241f1a"))
		draw_rect(Rect2(start-2,middle-1.6,c.x-start+2,3.2),Color("558381") if v else GREY)
		line(Vector2(start-1,middle+4),Vector2(end+1,middle+4),Color("9c795467"),.85)
		disk(c+Vector2(1.4,2.7),11.,Color("251c1668"))
		disk(c,11.,Color("342716"))
		disk(c,10.1,Color("b6894c"))
		ring(c,9.4,BRIGHT if hot else GOLD,1.25,PI,TAU)
		disk(c,7.55,fill)
		ring(c,7.55,Color("2a1a0c"),1.)
		line(c-Vector2(0,5),c+Vector2(0,5),BRIGHT if hot else GOLD,1.95)
	y+=h

func change_gain(at_x:float):
	if hud.toast_time>0.:
		hud.toast_time=0.
		hud.queue_redraw()
	var start=x+94.*text_scale
	var end=x+w-62.*text_scale
	var amount=roundi(100.*clampf((at_x-start)/maxf(1.,end-start),0.,1.))
	hud.controller.sound.set_level(drag_gain,amount)
	queue_redraw()

func finish_gain():
	if not drag_gain:return
	drag_gain=""
	pressed=""
	hud.controller.write_options()
	queue_redraw()

func table_line(values:Array,col=SEPIA):
	var height=round(31*text_scale)
	if y+height>81 and y<size.y:
		if col==BURNT:draw_rect(Rect2(x,y,w,height),Color("8c5e292e"))
		line(Vector2(x,y+height-.5),Vector2(x+w,y+height-.5),Color("5e392043"),.75)
		var left=round(w*.34)
		var number=(w-left)/(values.size()-1)
		label(Rect2(x+3,y,left-3,height),str(values[0]),16,col)
		for i in range(1,values.size()):
			label(Rect2(x+left+number*(i-1),y,number-5,height),str(values[i]),16,col,SANS,2)
	y+=height

func gauge(current,cap,color=BURNT):
	var r=Rect2(x+2,y+3,w-4,7)
	draw_rect(r,BAR)
	draw_rect(Rect2(r.position,Vector2(r.size.x*clampf(float(current)/maxf(cap,1.),0,1),r.size.y)),color)
	if cap<=36:
		for i in range(1,cap):
			var p=r.position+Vector2(r.size.x*i/cap,0)
			line(p,p+Vector2(0,7),BAR,1.4)
	y+=21

func turn_page(direction):
	if not wide or turns.size()!=2:return false
	var action=turns[int(direction>0)]
	if not action:return false
	hud.controller.dispatch(action)
	return true

func swipe(distance):
	var now=Time.get_ticks_msec()
	if last_swipe<0 or now-last_swipe>235 or signf(motion)!=signf(distance):motion=0.
	last_swipe=now
	if last_turn>=0 and now-last_turn<230:return
	motion+=distance
	if absf(motion)>=2.9:
		if turn_page(signf(motion)):last_turn=now
		motion=0.

func _gui_input(event):
	if drag_gain:
		if event is InputEventMouseMotion:
			# A cursor refresh can arrive without a mask between down and up.
			# Keep capture until release, lost focus or a change of panel.
			if event.button_mask&MOUSE_BUTTON_MASK_LEFT:change_gain(event.position.x)
		elif event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT and not event.pressed:
			change_gain(event.position.x)
			finish_gain()
		accept_event()
		return
	if event is InputEventPanGesture:
		if wide:
			swipe(event.delta.x if absf(event.delta.x)>absf(event.delta.y) else event.delta.y)
			accept_event()
			return
		scroll=clampf(scroll+event.delta.y*29,0,extent)
		queue_redraw()
		accept_event()
		return
	if not (event is InputEventMouseMotion or event is InputEventMouseButton):return
	var p=event.position
	var found=""
	var off=""
	for i in range(hits.size()-1,-1,-1):
		var h=hits[i]
		if h.rect.has_point(p) and (wide or p.y>=89 and p.y<size.y-22 or h.id=="close"):
			found=h.id
			if h.disabled:off=h.tip
			break
	if hover!=found:
		hover=found
		queue_redraw()
	mouse_default_cursor_shape=CURSOR_POINTING_HAND if hover and not off else CURSOR_ARROW
	if event is InputEventMouseButton:
		if event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			if wide:
				turn_page(-1 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1)
				accept_event()
				return
			scroll=clampf(scroll+(-1 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1)*42*event.factor,0,extent)
		if event.button_index==MOUSE_BUTTON_LEFT:
			if event.pressed:
				pressed=found
				drag_scroll=pressed=="scrollbar"
				if pressed.begins_with("gain/"):
					drag_gain=pressed.get_slice("/",1)
					change_gain(p.x)
			else:
				var was=pressed
				drag_scroll=false
				pressed=""
				if found and found==was and not off and found!="scrollbar":hud.controller.dispatch(found)
		queue_redraw()
	if drag_scroll:
		scroll=clampf((p.y-95)/(size.y-111),0,1)*extent
		queue_redraw()
	accept_event()
