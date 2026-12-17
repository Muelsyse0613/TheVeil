extends Control
## Geography uses chart coordinates throughout. The navigator owns projection,
## input and names. Territory is the union of individual surveyed districts.
const IDS = {"灯港":"A","穗谷":"B","铁松岭":"C","镜山口":"D","白榆湾":"F","长桥坪":"G",
	"芦泽":"H","松风隘":"I","黑杉谷":"J","赤岩台":"K","西岬":"L","东岬":"M"}
const DOMAIN = Rect2(0.,0.,1200.,760.)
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
	queue_redraw()

func pose(center:Vector2, scale_px:float, anchor:Vector2):
	if center == _centre and _ratio == scale_px and _where == anchor:return
	_centre = center
	_ratio = maxf(0.01,scale_px)
	_where = anchor
	queue_redraw()

func ink(known:Array, owned:Array, selected:String, hot:String):
	if _seen == known and _held == owned and _picked == selected and _hot == hot:return
	_seen = known.duplicate()
	_held = owned.duplicate()
	_picked = selected
	_hot = hot
	queue_redraw()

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
				if not other or k<other:_edges.append([k,other,points.slice(start,i+1)])
				start = i

func _draw():
	if not _chart:return
	draw_set_transform(_where-_centre*_ratio,0.,Vector2.ONE*_ratio)
	draw_rect(DOMAIN.grow(3000.),Color("2e5962"))
	for raw in [_chart.mainland]+_chart.islands:
		var p = _points(raw)
		draw_colored_polygon(p,Color("d3c09a"))
		draw_polyline(p,Color("695338"),.85,true)
	for raw in _chart.lakes:draw_colored_polygon(_points(raw),Color("51848b"))
	for key in _shapes:
		draw_colored_polygon(_shapes[key],Color("b6bd8d") if key in _seen else Color("e6d2ad"))
	for row in _chart.ridges:
		draw_polyline(_points(row),Color("73654961"),6.,true)
	for i in _chart.rivers.size():
		draw_polyline(river(i),Color("45767a"),1.1,true)
	for key in _shapes:
		if key == _picked or key == _hot:
			draw_colored_polygon(_shapes[key],Color("ffea9688") if key == _picked else Color("fff8c155"))
	for e in _edges:
		var border = (e[0] in _held)!=(e[1] in _held)
		var major = border or e[1]==""
		draw_polyline(e[2],Color("9c4728") if border else (Color("876629") if major else Color("57472588")),(2.2 if border else 1.25)/_ratio,true)
	for key in [_picked,_hot]:
		if _shapes.has(key):draw_polyline(_shapes[key],Color("774c1a"),1.8/_ratio,true)
