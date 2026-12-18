extends Control
## Painted in logical screen units, with hit tests in the same coordinate space.
const LETTERPRESS=preload("res://art/fonts/NorthLine.ttf")
const HEADING=preload("res://art/fonts/NorthHeading.ttf")
const SERIF=preload("res://art/fonts/NorthSerif.ttf")
const SANS=preload("res://art/fonts/NorthText.ttf")
const DIAL=preload("res://art/fonts/NorthDial.ttf")
## Kesong for survey desk headings, buttons, tabs and glanced purses. NorthPost
## figures are thin lining for dense documents; date_face switches to old style.
const PRESS=preload("res://art/fonts/NorthPress.ttf")
const FIGURES=preload("res://art/fonts/NorthPost.ttf")
var date_face:=figure_style("onum")
const GOLD=Color("deb674")
const BRIGHT=Color("ffe0a4")
const INK=Color("142228")
const BLUE=Color("1b3039")
const STROKE=Color("926f48")
const PAPER=Color("eae2cd")
const TYPE=Color("2c2a23")
const DARK=Color("0c151b")
const FAINT=Color("a7b9b9")
const GOOD=Color("8ecbb2")
const BAD=Color("ff9a76")
const RUST=Color("963f2e")
const MID=Color("385358")
var text_scale:=1.0
var hover:=""
var pressed:=""
var hits: Array=[]
var debug_bounds:=false

static func figure_style(tag:String) -> FontVariation:
	var face:=FontVariation.new()
	face.base_font=FIGURES
	face.opentype_features={TextServerManager.get_primary_interface().name_to_tag(tag):1}
	return face

func title_face(title:String) -> Font:
	for ch in title:
		if not LETTERPRESS.has_char(ch.unicode_at(0)):return HEADING
	return LETTERPRESS

func _size(font: Font, point: int, value: String) -> Vector2:
	return font.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1,point)

func label(r: Rect2, value: String, fs: int=16, color: Color=PAPER, font: Font=SANS, align: int=0, scale_text: bool=true) -> void:
	# Avoid sampling a one-pixel stroke through two texels when a 1440-wide
	# layout is fitted into a smaller window. Align the baseline in device pixels.
	var ratio:=clampf(get_viewport().get_screen_transform().get_scale().x,.5,4.)
	var scaled=not is_equal_approx(ratio,1.)
	if scaled:
		r=Rect2(r.position*ratio,r.size*ratio)
		var off=global_position*ratio
		draw_set_transform((off.round()-off)/ratio,0.,Vector2.ONE/ratio)
	var pt:=roundi(fs*ratio*(text_scale if scale_text else 1.))
	for t in range(ceili(14.*ratio)):
		if _size(font,pt,value).x<=r.size.x+.5 or pt<=9.*ratio:break
		pt-=1
	var y:=roundf(r.get_center().y+(font.get_ascent(pt)-font.get_descent(pt))*.5)
	draw_string(font, Vector2(roundf(r.position.x),y),value,align,roundf(r.size.x)+1,pt,color)
	if scaled:draw_set_transform(Vector2.ZERO)

func line(a: Vector2,b: Vector2,c: Color=STROKE,w: float=1.0) -> void:
	draw_line(a,b,c,w,true)

func path(points: Array,c: Color=GOLD,w: float=1.4) -> void:
	draw_polyline(PackedVector2Array(points),c,w,true)

func poly(points: Array,c: Color=GOLD) -> void:
	draw_colored_polygon(PackedVector2Array(points),c)

func ring(p: Vector2,r: float,c: Color=GOLD,w: float=1.0,start: float=0,end: float=TAU) -> void:
	draw_arc(p,r,start,end,maxi(18,int(r*2.5)),c,w,true)

func disk(p: Vector2,r: float,c: Color) -> void:
	draw_circle(p,r,c,true,-1,true)

func diamond(p: Vector2,r: float,c: Color=GOLD) -> void:
	poly([p+Vector2(0,-r),p+Vector2(r,0),p+Vector2(0,r),p+Vector2(-r,0)],c)

func screw(p: Vector2) -> void:
	disk(p,3.1,DARK)
	disk(p+Vector2(0,-.6),2.35,STROKE)
	line(p+Vector2(-1,1),p+Vector2(1,-1),DARK,.7)

func plate(r: Rect2,fill: Color=INK,border: Color=STROKE,cut: float=5,detail: bool=false) -> void:
	var a:=r.position
	var b:=r.end
	var d:=cut
	var pts=[a+Vector2(d,0),Vector2(b.x-d,a.y),Vector2(b.x,a.y+d),b-Vector2(0,d),b-Vector2(d,0),Vector2(a.x+d,b.y),Vector2(a.x,b.y-d),a+Vector2(0,d)]
	poly(pts,fill)
	pts.append(pts[0])
	path(pts,border,1.14)
	line(a+Vector2(d,1),Vector2(b.x-d,a.y+1),Color("ffffff1b"))
	if detail:
		for x in [a.x+9,b.x-9]:
			for y in [a.y+9,b.y-9]:screw(Vector2(x,y))
		for s in [-1,1]:
			var p:=r.get_center()+Vector2(0,r.size.y*.5*s)
			diamond(p,4,border)
			diamond(p,1.9,BRIGHT)

func divider(x: float,y: float,w: float,col: Color=STROKE) -> void:
	line(Vector2(x,y),Vector2(x+w*.5-7,y),col,.8)
	line(Vector2(x+w*.5+7,y),Vector2(x+w,y),col,.8)
	diamond(Vector2(x+w*.5,y),3,col)

func hit(r: Rect2,id: String,tip: String="",disabled: bool=false) -> bool:
	hits.append({"rect":r,"id":id,"tip":tip,"disabled":disabled})
	if debug_bounds:draw_rect(r,Color("ff008e66"),false,1)
	return hover==id and not disabled

func action(r: Rect2,id: String,value: String,primary: bool=false,disabled: String="",tip: String="") -> void:
	var hot=hit(r,id,tip if not disabled else disabled,disabled!="")
	var down=pressed==id and hot
	var pos=r
	if down:pos.position.y+=1.
	if disabled:
		draw_rect(pos,Color("45311c12"))
		draw_rect(pos,Color("725a404b"),false,.85)
		var a=pos.position
		symbol("minus",a+Vector2(15,pos.size.y*.5),9,Color("7a674d"))
		label(pos.grow_individual(-26,0,-8,0),disabled,15,Color("685843"),SANS,1)
		return
	if primary:
		cut(pos,LACQUER,Color(1.31,1.24,1.17) if hot else Color.WHITE,down)
		sunk(pos.grow_individual(-9,0,-9,0),value,18,IVORY,SERIF)
		if pos.size.x>266.:
			for v in [pos.position.x+15,pos.end.x-15]:diamond(Vector2(v,pos.get_center().y),2.8,ROYAL)
	else:
		draw_rect(pos,Color("ab7e4444") if hot else Color("fff4d32b"))
		draw_rect(pos,Color("722e19") if hot else Color("735636ab"),false,1.1)
		draw_rect(pos.grow(-2.4),Color("fff8e472"),false,.67)
		line(pos.end-Vector2(pos.size.x,0),pos.end,Color("65482791"),1.42)
		label(pos.grow_individual(-7,0,-7,0),value,17,RUBY if hot else SEPIA,SERIF,1)

func symbol(id: String,p: Vector2,r: float=13,col: Color=GOLD) -> void:
	draw_set_transform(p,0,Vector2.ONE*r/14.)
	var o:=Vector2.ZERO
	match id:
		"grain","grain_a":
			line(Vector2(-6,13),Vector2(4,-9),col,1.5)
			for i in 4:
				var a=Vector2(-4.4+2.15*i,8.5-4.56*i)
				poly([a,a+Vector2(-3.65,-3.4),a+Vector2(-3.8,-8.1),a+Vector2(-.5,-5.1)],col)
				poly([a+Vector2(.9,.19),a+Vector2(5.2,-3.),a+Vector2(9.25,-2.94),a+Vector2(5.58,.3)],col)
			poly([Vector2(3.4,-7.2),Vector2(4,-12),Vector2(7.2,-15),Vector2(6.5,-10)],col)
		"fuel","fuel_a":
			poly([Vector2(-11,5),Vector2(-9,-4),Vector2(-1,-13),Vector2(-.3,-4),Vector2(4,-9),Vector2(10,1),Vector2(8,9),Vector2(1,13),Vector2(-6,11)],col)
			poly([Vector2(-5,7),Vector2(.2,-2),Vector2(5,7),Vector2(1,11),Vector2(-3,10)],BLUE)
		"materials_a","build":
			for i in 3:
				var x=-12+(i%2)*13+(6 if i==2 else 0)
				var y=2 if i<2 else -8
				draw_rect(Rect2(x,y,11,7),col,false,1.7,true)
				line(Vector2(x+1,y+2),Vector2(x+10,y+2),col,.8)
		"morale":
			for s in [-1,1]:
				disk(Vector2(s*8,-2),3.2,col)
				ring(Vector2(s*8,8),4,col,2,PI,TAU)
			disk(Vector2(0,-6),4.3,col)
			ring(Vector2(0,9),6.6,col,3.1,PI,TAU)
		"sun","forecast","light":
			ring(o,6.6,col,1.5)
			for j in range(12):
				var v=Vector2.from_angle(j*PI/6)
				line(v*9,v*(14 if j%3==0 else 12),col,1.6)
			disk(o,3.7,col)
		"map","compass":
			ring(o,11.8,col,1.1)
			for j in range(4):
				var v=Vector2.from_angle(j*PI/2)
				line(v*10,v*14,col,1.5)
			poly([Vector2(6,-10),Vector2(3,3),Vector2(-3,-3)],col)
			path([Vector2(3,3),Vector2(-6,10),Vector2(-3,-3)],col)
			disk(o,1.2,BRIGHT)
		"telegram":
			draw_rect(Rect2(-13,-8.6,26,18),col,false,1.55,true)
			path([Vector2(-12,-7),Vector2(0,2.8),Vector2(12,-7)],col,1.7)
			for s in [-1,1]:line(Vector2(s*12,8),Vector2(s*4,.1),col,1.1)
		"ledger":
			for s in [-1,1]:
				path([Vector2(0,11),Vector2(7*s,8),Vector2(13*s,8),Vector2(13*s,-10),Vector2(7*s,-10),Vector2(0,-7),Vector2(0,11)],col)
				for y in [-5,-1,3]:line(Vector2(3*s,y+1),Vector2(10*s,y-1),col,.85)
		"policy":
			draw_rect(Rect2(-8,-11,16,22),col,false,1.4,true)
			for y in [-6,-2,2]:line(Vector2(-4,y),Vector2(4,y),col,1.35)
			disk(Vector2(6,6),4.8,col)
			diamond(Vector2(6,6),2,BLUE)
		"corps":
			path([Vector2(-11,-9),Vector2(0,-12),Vector2(11,-9),Vector2(10,4),Vector2(0,13),Vector2(-10,4),Vector2(-11,-9)],col,1.6)
			for y in [-4,1]:path([Vector2(-6,y),Vector2(0,y+4),Vector2(6,y)],col,1.9)
		"menu":
			ring(o,9,col,2)
			ring(o,4,col,1.5)
			for i in range(8):
				var a=Vector2.from_angle(PI*i/4)
				line(a*8.8,a*12.9,col,3.8)
		"pause":
			for i in [-5,5]:draw_rect(Rect2(i-2.1,-9,4.2,18),col)
		"play":poly([Vector2(-6,-10),Vector2(10,0),Vector2(-6,10)],col)
		"close":
			for s in [-1,1]:line(Vector2(-7,7*s),Vector2(7,-7*s),col,1.6)
		"plus","minus":
			line(Vector2(-7,0),Vector2(7,0),col,2)
			if id=="plus":line(Vector2(0,-7),Vector2(0,7),col,2)
		"left","right":
			var side=1 if id=="left" else -1
			ring(o,9,col,1.6,PI*.15,.89*TAU)
			poly([Vector2(9*side,-3),Vector2(9*side,-12),Vector2(2*side,-7)],col)
		"emblem":
			for j in 24:
				var v=Vector2.from_angle(j*TAU/24)
				line(v*(11.0 if j%3==0 else 12.2),v*13.6,col,.72)
			ring(o,10.1,col,.74)
			ring(o,8.4,col,.6)
			ring(o,4.4,col,.8)
			line(Vector2(-12,6),Vector2(12,-6),col,1.57)
			line(Vector2(-7,-13),Vector2(7,13),col,.55)
			diamond(Vector2(0,-10),2,col)
			disk(o,2.5,col)
	draw_set_transform(Vector2.ZERO)

# Shared original surfaces. Use mipmaps so the smallest width and the Retina
# rendering sample the same engraved strokes, with no crawly one-pixel detail.
const IRON=preload("res://art/stationery/iron.png")
const BRASS=preload("res://art/stationery/brass.png")
const RAG=preload("res://art/stationery/rag.png")
const LACQUER=preload("res://art/stationery/claret.png")
const TEAL=preload("res://art/stationery/teal.png")
const INSIGNIA=preload("res://art/insignia/seal.svg")
const SCROLL=preload("res://art/insignia/corner.svg")
const DRIVE=preload("res://art/gauges/drive.svg")
const ROSE=preload("res://art/insignia/compass.svg")
const ROYAL=Color("ebc786")
const RUBY=Color("782c23")
const BURNT=Color("724222")
const SEPIA=Color("33261b")
const SUBTLE=Color("594633")
const VERDE=Color("225548")
const BAR=Color("bfab85")
const ETCH=Color("9b8156")
const LETTER=Color("f2e4c6")
const SHADE=Color("151311")
const IVORY=Color("ffedbd")
const GREY=Color("c9c5b3")

func tile(tex:Texture2D,r:Rect2,shade:Color=Color.WHITE):
	draw_texture_rect(tex,r,false,shade)

static var reduced={}
func emblem(tex:Texture2D,p:Vector2,d:float,rot:=0.,shade:=Color.WHITE):
	var goal=roundi(d*get_viewport().get_screen_transform().get_scale().x)
	if tex.get_width()>goal*1.5:
		var key=tex.resource_path+"#"+str(goal)
		if not reduced.has(key):
			var img=tex.get_image()
			img.clear_mipmaps()
			img.resize(goal,goal,Image.INTERPOLATE_LANCZOS)
			reduced[key]=ImageTexture.create_from_image(img)
		tex=reduced[key]
	draw_set_transform(p,rot)
	tile(tex,Rect2(-Vector2.ONE*d*.5,Vector2.ONE*d),shade)
	draw_set_transform(Vector2.ZERO)

func fade(r:Rect2,a:Color,b:Color,along:bool=false):
	draw_polygon(PackedVector2Array([r.position,Vector2(r.end.x,r.position.y),r.end,Vector2(r.position.x,r.end.y)]),
		PackedColorArray([a,b,b,a] if along else [a,a,b,b]))

func softshadow(r:Rect2,opacity:=.69,d:=13.):
	var shadow=Color(.022,.015,.01,opacity)
	var clear=Color(shadow,0.)
	fade(Rect2(r.position-Vector2(d,0.),Vector2(d,r.size.y)),clear,shadow,true)
	fade(Rect2(r.end.x,r.position.y,d,r.size.y),shadow,clear,true)
	fade(Rect2(r.position.x-d,r.end.y,r.size.x+d*2.,d),shadow,clear)

func rim(r:Rect2,down=false):
	var a=r.position
	var b=r.end
	draw_rect(r,Color("1e1109"),false,1.)
	line(a,Vector2(b.x,a.y),Color("301c1099") if down else Color("f6daa3ce"),1.4)
	line(a,Vector2(a.x,b.y),Color("271507cc") if down else Color("d59e56ab"),1.)
	line(Vector2(a.x,b.y),b,Color("ffdd98a3") if down else Color("1a100bdd"),1.6)
	line(Vector2(b.x,a.y),b,Color("e9c7868a") if down else Color("352215fa"),1.2)

func cut(r:Rect2,skin:Texture2D,shade:Color=Color.WHITE,pressed_down=false):
	draw_rect(r.grow(1.8),Color("1e140ece"))
	tile(BRASS,r)
	rim(r,pressed_down)
	tile(skin,r.grow(-2.6),shade)
	draw_rect(r.grow(-2.7),Color("1c1712"),false,1.2)
	draw_rect(r.grow(-4.8),Color("fdd29352"),false,.75)
	var bevel=Color("00000037") if pressed_down else Color("fff5d41f")
	fade(Rect2(r.position+Vector2(4,4),Vector2(r.size.x-8,r.size.y*.42)),bevel,Color(bevel,0.))

func sunk(r:Rect2,value:String,fs:int,col:Color,font:Font,alignment:=1,stretch:=true):
	label(Rect2(r.position+Vector2(.2,1.4),r.size),value,fs,Color("0c0807ea"),font,alignment,stretch)
	label(r,value,fs,col,font,alignment,stretch)

func gold_rule(x:float,y:float,w:float,upper:=false):
	var a=Vector2(x,y)
	var b=Vector2(x+w,y)
	var tilt=Vector2(0,1. if upper else -1.)
	line(a,b,Color("100b08"),2.6)
	line(a+tilt*1.8,b+tilt*1.8,Color("e3b574"),1.15)
	line(a+tilt*3.,b+tilt*3.,Color("624022"),1.45)
	line(a+tilt*5.,b+tilt*5.,Color("b2885493"),.75)

func smallcap(p:Vector2,flip:float=1.,color=GOLD):
	var knots=[Vector2(0,0),Vector2(8*flip,0),Vector2(15*flip,-4),Vector2(26*flip,0)]
	for i in knots.size():knots[i]+=p
	path(knots,color,1.)
	diamond(p+Vector2(9*flip,0),3.,color)
	line(p+Vector2(13*flip,0),p+Vector2(29*flip,0),color,.8)

func sunk_paper(r:Rect2,value:String,fs:int,c:Color,font:Font,alignment:=0):
	label(Rect2(r.position+Vector2(0,1.),r.size),value,fs,Color("fff6e25c"),font,alignment)
	label(r,value,fs,c,font,alignment)

func shade_corner(r:Rect2,opacity:float,open_top=true):
	# Feather into the scenery instead of obscuring it with rectangular labels.
	var cols=6
	var rows=6
	for j in rows:
		var y1=r.position.y+j*r.size.y/rows
		var y2=r.position.y+(j+1)*r.size.y/rows
		for i in cols:
			var x1=r.position.x+i*r.size.x/cols
			var x2=r.position.x+(i+1)*r.size.x/cols
			var points=PackedVector2Array([Vector2(x1,y1),Vector2(x2,y1),Vector2(x2,y2),Vector2(x1,y2)])
			var colors=PackedColorArray()
			for p in points:
				var f=(p-r.position)/r.size
				var a=(1.-smoothstep(.16,.995,f.x))*(1.-smoothstep(.38 if open_top else .71,1.,f.y))
				if not open_top:a*=smoothstep(.0,.31,f.y)
				colors.append(Color(.048,.048,.042,a*opacity))
			draw_polygon(points,colors)
