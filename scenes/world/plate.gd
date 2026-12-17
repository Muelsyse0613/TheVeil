extends Control
## Geography uses chart coordinates throughout. The navigator owns projection,
## input and names. Territory is the union of individual surveyed districts.
const IDS = {"灯港":"A","穗谷":"B","铁松岭":"C","镜山口":"D","白榆湾":"F","长桥坪":"G",
	"芦泽":"H","松风隘":"I","黑杉谷":"J","赤岩台":"K","西岬":"L","东岬":"M"}
const DOMAIN = Rect2(0.,0.,1200.,760.)
const ORDER = ["","A","B","C","D","F","G","H","I","J","K","L","M"]
const SERIF = preload("res://art/fonts/NorthHeading.ttf")
const PRESS = preload("res://art/atlas02/press.gdshader")
const WORLD = preload("res://art/atlas02/world.webp")
const CLOSE = preload("res://art/atlas02/coast.webp")
const SHORE = preload("res://art/atlas02/littoral.png")
const TERRITORY = preload("res://art/atlas02/parishes.png")
const TOOTH = preload("res://art/atlas02/tooth.png")
var _mat := ShaderMaterial.new()
var _back := ColorRect.new()
var _reveal = {}
var _initialized := false
var _chart = {}
var _rivers = {}
var _shapes = {}
var _edges = []
var _centre := Vector2(597,438)
var _where := Vector2(720,450)
var _ratio := 3.05
var _seen = ["A","B","C"]
var _held = ["A","B","C"]
var _picked := ""
var _hot := ""

func _init():
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_chart = JSON.parse_string(FileAccess.get_file_as_string("res://data/Tianmu_Atlas_02.json"))

func _ready():
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	_register()
	_back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_back.show_behind_parent = true
	_mat.shader = PRESS
	_mat.set_shader_parameter("world",WORLD)
	_mat.set_shader_parameter("close",CLOSE)
	_mat.set_shader_parameter("coast",SHORE)
	_mat.set_shader_parameter("territory",TERRITORY)
	_mat.set_shader_parameter("cloth",TOOTH)
	var centres := PackedVector2Array()
	centres.resize(ORDER.size())
	for r in _chart.regions:centres[ORDER.find(IDS[r.name])] = Vector2(r.anchor[0],r.anchor[1])
	_mat.set_shader_parameter("centres",centres)
	_back.material = _mat
	add_child(_back)
	_back.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	resized.connect(_align)
	set_process(false)
	_align()
	_status()

func _align():
	if not is_node_ready() and not _back.is_inside_tree():return
	var corner := _centre-_where/_ratio
	_mat.set_shader_parameter("lens",Vector4(corner.x,corner.y,size.x/_ratio,size.y/_ratio))
	_mat.set_shader_parameter("zoom",_ratio)
	queue_redraw()

func pose(center:Vector2, scale_px:float, anchor:Vector2):
	if center == _centre and _ratio == scale_px and _where == anchor:return
	_centre = center
	_ratio = maxf(0.01,scale_px)
	_where = anchor
	_align()

func ink(known:Array, owned:Array, selected:String, hot:String):
	if hot==selected:hot=""
	if _initialized and _seen == known and _held == owned and _picked == selected and _hot == hot:return
	for id in _reveal.keys():
		if id not in known:_reveal.erase(id)
	if _initialized and is_visible_in_tree():
		for id in known:
			if id not in _seen:_reveal[id]=0.
	_initialized = true
	set_process(not _reveal.is_empty())
	_seen = known.duplicate()
	_held = owned.duplicate()
	_picked = selected
	_hot = hot
	_status()
	queue_redraw()

func _process(delta:float):
	for id in _reveal.keys():
		_reveal[id]+=delta/1.29
		if _reveal[id]>=1.:_reveal.erase(id)
	if _reveal.is_empty():set_process(false)
	_status()

func _status():
	if not _mat.shader:return
	var inks := PackedVector4Array()
	for key in ORDER:
		if not key:
			inks.append(Vector4.ZERO)
			continue
		var stain = _reveal.get(key,float(key in _seen))
		inks.append(Vector4(stain,float(key in _held),float(key==_picked),float(key==_hot)))
	_mat.set_shader_parameter("sectors",inks)

static func _points(raw:Array)->PackedVector2Array:
	var vertices := PackedVector2Array()
	for p in raw:vertices.append(Vector2(p[0],p[1]))
	return vertices

## Preserve the exact control points and their downstream order. These Hermite
## bends are registered to the river engraving in tools/cartography/geodesy.py.
func river(index:int)->PackedVector2Array:
	if index < 0 or index >= _chart.rivers.size():return PackedVector2Array()
	if _rivers.has(index):return _rivers[index]
	var s := _points(_chart.rivers[index])
	var route := PackedVector2Array()
	for j in range(s.size()-1):
		var a := s[j]
		var b := s[j+1]
		var u := (b-s[maxi(j-1,0)])*.5
		var v := (s[mini(j+2,s.size()-1)]-a)*.5
		var delta := b-a
		var n := Vector2(-delta.y,delta.x).normalized()*minf(3.2,delta.length()*.115)
		var count := ceili(delta.length()*2.1)
		var ph := 1.72*j + 2.64*index + .41
		for k in count:
			var t := float(k)/count
			var bend := sin(TAU*t+ph) + .34*sin(4.8*PI*t+ph*.87) + .13*sin(9.9*PI*t-ph)
			var q := a+delta*(t*t*(3.-2.*t)) + t*(1.-t)*(u*(1.-t)-v*t)
			route.append(q+n*(pow(sin(t*PI),2.)*bend))
	route.append(s[-1])
	_rivers[index] = route
	return route

func _register():
	var links = {}
	for region in _chart.regions:
		var k = IDS[region.name]
		var points = _points(region.boundary)
		_shapes[k] = points
		for i in range(1, points.size()):
			var a = points[i-1]
			var b = points[i]
			if not a in links:links[a] = {}
			if not b in links:links[b] = {}
			links[a][b] = k
	for k in _shapes:
		var points = _shapes[k]
		var start = 0
		for i in range(1, points.size()):
			var other = links[points[i]].get(points[i-1],"")
			if i+1==points.size() or other!=links[points[i+1]].get(points[i],""):
				if not other or k<other:
					var side:PackedVector2Array = points.slice(start,i+1)
					_edges.append([k,other,side,_dash(side,1.63,.75)])
				start = i

## The shared edge is engraved once regardless of which adjoining district
## happens to be under the pointer. Keep spacing continuous across vertices.
static func _dash(path:PackedVector2Array,inked:float,blank:float)->PackedVector2Array:
	var lines := PackedVector2Array()
	var remaining := inked
	var marking := true
	for j in range(1,path.size()):
		var delta := path[j]-path[j-1]
		var length := delta.length()
		var t := 0.
		while t<length-.0001:
			var step := minf(remaining,length-t)
			if marking:
				lines.append(path[j-1]+delta*(t/length))
				lines.append(path[j-1]+delta*((t+step)/length))
			t += step
			remaining -= step
			if remaining < .0001:
				marking=not marking
				remaining=inked if marking else blank
	return lines

func _frontiers():
	var weight := clampf(pow(_ratio,.36),.84,1.87)/_ratio
	draw_set_transform(_where-_centre*_ratio,0.,Vector2.ONE*_ratio)
	for e in _edges:
		var border = (e[0] in _held)!=(e[1] in _held)
		if border:
			draw_polyline(e[2],Color("f5e1b5c9"),weight*2.18,true)
			draw_polyline(e[2],Color("802922"),weight*1.29,true)
			draw_multiline(e[3],Color("d6824fc7"),weight*.57,true)
		elif not e[1]:
			draw_polyline(e[2],Color("f2debdb5"),weight*2.03,true)
			draw_polyline(e[2],Color("3a4039d6"),weight*1.23,true)
			draw_multiline(e[3],Color("ddb77ae3"),weight*.78,true)
		elif _ratio>1.03:
			draw_multiline(e[3],Color("f2e1bd9f"),weight*1.65,true)
			draw_multiline(e[3],Color("45392ab2"),weight*.75,true)
	for key in [_picked,_hot]:
		if not _shapes.has(key):continue
		if key==_picked:
			draw_polyline(_shapes[key],Color("562d12e8"),weight*3.55,true)
			draw_polyline(_shapes[key],Color("ffcf70"),weight*2.22,true)
			draw_polyline(_shapes[key],Color("fff1b4"),weight*.89,true)
		else:
			draw_polyline(_shapes[key],Color("50351da9"),weight*2.21,true)
			draw_polyline(_shapes[key],Color("ffedb5"),weight*1.29,true)
	draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)

# Inscribed features may extend outside the playable area. The names of the
# twelve regions, their establishments, and their connections are left to the HUD.
const NOTES = [
	# inscription, centre, inclination, length, bow, em, at sea, opacity
	["横天山系",Vector2(624,246),.073,204.,-18.,18.,false,.76],
	["霜星海",Vector2(272,34),-.024,111.,-3.5,16.,true,.78],
	["灰鲸湾",Vector2(79,203),-.29,55.,4.7,12.,true,.86],
	["鹭影湖",Vector2(250,302),-.23,48.,-.9,12.,true,.89],
	["星镜内海",Vector2(825,232),-.02,73.,1.3,13.,true,.89],
	["风蚀高地",Vector2(965,326),.31,114.,-7.3,14.,false,.78],
	["沉钟海",Vector2(826,686),-.13,93.,-4.,15.,true,.87],
	["碎星群岛",Vector2(608,678),.02,87.,2.6,13.,true,.79],
	["回光洋",Vector2(1092,667),-.30,91.,5.,17.,true,.78],
	["白壁山岭",Vector2(299,428),1.09,85.,-6.,12.,false,.75],
	["秋水原",Vector2(262,126),-.07,85.,-5.,14.,false,.79],
	["黑潮滩",Vector2(195,538),-.24,65.,-1.2,13.,true,.76],
	["风语丘陵",Vector2(819,147),.25,129.,-6.6,15.,false,.78],
	["远钟海峡",Vector2(879,558),.96,72.,-9.8,11.,true,.81],
	["雾墙山脉",Vector2(403,424),1.49,109.,6.,12.,false,.78],
	["赤铜山地",Vector2(824,411),1.24,91.,-7.,12.,false,.76],
	["南岸湾",Vector2(594,558),-.066,53.,2.,13.,true,.93],
]

func _lettering():
	var density := clampf(get_viewport().get_screen_transform().get_scale().x,.5,4.)
	var clip := Rect2(Vector2.ZERO,size).grow(54.)
	for note in NOTES:
		var centre:Vector2 = _where+(note[1]-_centre)*_ratio
		var extent:float=note[3]*_ratio
		if not clip.grow(extent*.65).has_point(centre):continue
		var letters:String=note[0]
		var direction := Vector2.from_angle(note[2])
		var bend:float=note[4]*_ratio
		var pt := roundi(clampf(note[5]*pow(_ratio,.46),12.5,28.)*density)
		var em := float(pt)/density
		var step := extent/(letters.length()-1)
		var opacity:float=note[7]*smoothstep(.78,1.28,step/em)
		if opacity<.08:continue
		var colour := Color("ffedc3") if note[6] else Color("2c2116")
		var border := Color("103244") if note[6] else Color("f4dfb7")
		colour.a=minf(1.,opacity*1.21)
		border.a=minf(1.,opacity*1.12)
		for i in letters.length():
			var t := float(i)/(letters.length()-1)-.5
			var where:Vector2=centre+direction*(t*extent)+direction.orthogonal()*(4.*bend*t*t)
			if not clip.has_point(where):continue
			var ang:float=note[2]-atan2(8.*bend*t,extent)
			ang=clampf(ang-roundf(ang/(PI*.5))*(PI*.5),-.31,.31)
			var left=Vector2(-pt*.5,(SERIF.get_ascent(pt)-SERIF.get_descent(pt))*.5)
			if absf(ang)<.065:
				ang=0.
				where=(where*density).round()/density
				left=left.round()
			draw_set_transform(where,ang,Vector2.ONE/density)
			draw_string_outline(SERIF,left,letters[i],HORIZONTAL_ALIGNMENT_LEFT,-1,pt,maxi(2,roundi(pt*.36)),Color(border,opacity*.28))
			draw_string_outline(SERIF,left,letters[i],HORIZONTAL_ALIGNMENT_LEFT,-1,pt,maxi(1,roundi(pt*.173)),border)
			draw_string(SERIF,left,letters[i],HORIZONTAL_ALIGNMENT_LEFT,-1,pt,colour)
	draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)

func _draw():
	if not _edges:return
	_frontiers()
	_lettering()
