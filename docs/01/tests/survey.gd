extends SceneTree
## Cartography round-trip: spot x/z -> terrain texel -> picked city and rail.
const Maps=preload("res://scenes/maps.gd")
var errors=0
var checks=0
func check(title,expected,found):
	checks+=1
	if expected!=found:
		printerr("制图 ",title," 期望 ",expected," 实际 ",found)
		errors+=1

func texel(x,z):
	return Vector2i(roundi(x/.115)+892,roundi(z/.115)+760)

func _initialize():
	var survey=load("res://art/surfaces/survey_index.png").get_image()
	var terrain=load("res://art/surfaces/terrain_field.png").get_image()
	var ways=load("res://art/surfaces/alignment.png").get_image()
	var layout=JSON.parse_string(FileAccess.get_file_as_string("res://art/models/region_W.json"))
	for img in [survey,terrain,ways]:
		if img.is_compressed():img.decompress()
		check("网格尺寸",Vector2i(1785,1521),img.get_size())
	for pt in layout.points:
		if not pt[0] in Maps.PROVINCES:continue
		var q=texel(pt[1],pt[3])
		var v=survey.get_pixelv(q)
		check("辖区编码 "+pt[0],pt[0],Maps.PROVINCES[roundi(v.r*6.375)])
		check("矢量与地表对齐",true,v.a<.014 and v.b>.119)
		for j in 8:
			var dir=Vector3(cos(j*PI*.25)*.67,-1.,sin(j*PI*.25)*.67).normalized()
			var p=Vector3(pt[1],v.b*16.-2.,pt[3])
			check("斜向取点 "+str(j),pt[0],Maps.location(p-dir*110.,dir,survey))
	for k in ["ab","ac","ad","de"]:
		var seq=layout.props[k]
		var recorded=Maps.RAILS.find(k)
		check("线形长度 "+k,true,seq.size()>8)
		for t in [.22,.4,.61,.76]:
			var xyz=seq[roundi(t*(seq.size()-1))]
			var at=ways.get_pixelv(texel(xyz[0],xyz[2]))
			check(k+" 套印",recorded,roundi(at.b*6.))
			check(k+" 印痕",true,at.r<.12)
	var poles=layout.props.poles
	check("电杆",true,poles.size()>16)
	for j in range(1,poles.size()):
		check("线路向北",true,poles[j][2]<poles[j-1][2])
	check("海面不误选","",Maps.location(Vector3(57,105,47),Vector3.DOWN,survey))
	print("SURVEY_CHECKS=",checks," FAILURES=",errors)
	quit(1 if errors or checks<95 else 0)
