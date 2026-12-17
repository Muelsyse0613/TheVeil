extends SceneTree
## Topology, map registration and actual rendered changes. No game instance,
## save directory or simulated calendar is required by the plate.
const Plate=preload("res://scenes/world/plate.gd")
const HOME=["A","B","C"]
const SHOTS="res://.work/south/chart/tests"
var sheet
var anchors={}
var checks:=0
var errors:=0
var frames:=0
var file_output:=false

func _initialize():call_deferred("run")

func check(ok:bool,msg:String):
	checks+=1
	if not ok:
		errors+=1
		if errors<=18:printerr("PLATE ",msg)

func area(vertices:PackedVector2Array)->float:
	var value:=0.
	for i in range(1,vertices.size()):value+=vertices[i-1].cross(vertices[i])
	return absf(value)*.5

func topology():
	var regions:Dictionary=sheet._shapes
	var domain=Plate._points(sheet._chart.south_02)
	var registration:=0.
	check(regions.size()==12,"地区数")
	check("E" not in regions,"旧剧本编号")
	for row in sheet._chart.regions:
		var code=Plate.IDS[row.name]
		var points=regions[code]
		var city=Vector2(row.anchor[0],row.anchor[1])
		anchors[code]=city
		check(points[0]==points[-1],"区界闭合 "+code)
		check(code in Plate.ORDER,"颜色索引 "+code)
		check(Geometry2D.is_point_in_polygon(city,points),"锚点 "+code)
		registration+=area(points)
		var count:=0
		for edge in sheet._edges:
			if code in [edge[0],edge[1]]:count+=edge[2].size()-1
		check(count==points.size()-1,"无漏刻 "+code)
	check(absf(registration-area(domain))<.6,"可勘察轮廓面积")
	var coast=0
	var shared=0
	for edge in sheet._edges:
		var key=edge[0]
		var other=edge[1]
		if other:
			shared+=1
			check(key<other,"共边去重")
		for p in edge[2]:
			check(p in regions[key],"区界顶点")
			if other:check(p in regions[other],"邻区顶点")
			else:check(p in domain,"可探索区顶点")
		if not other:coast+=edge[2].size()-1
	check(shared==17,"17 条地区间共边")
	check(coast==domain.size()-1,"可探索区外缘")
	check(sheet.river(-1).is_empty() and sheet.river(19).is_empty(),"非法河号")
	for i in sheet._chart.rivers.size():
		var channel:PackedVector2Array=sheet.river(i)
		var last:=-1
		for pt in Plate._points(sheet._chart.rivers[i]):
			var j:=channel.find(pt,last+1)
			check(j>last,"水文控制点次序 %s"%i)
			last=j
		var gap:=0.
		for j in range(1,channel.size()):gap=maxf(gap,channel[j].distance_to(channel[j-1]))
		check(gap<1.8,"河曲采样 %s %s"%[i,gap])
		check(channel==sheet.river(i),"水文线重读")
	check(sheet.mouse_filter==Control.MOUSE_FILTER_IGNORE and sheet._back.mouse_filter==Control.MOUSE_FILTER_IGNORE,"地图不拦截导航")

func registered_colours():
	var plate:Image=Plate.TERRITORY.get_image()
	check(plate!=null and not plate.is_empty(),"套色图像")
	if not plate:return
	var density=Vector2(plate.get_size())/Vector2(360,264)
	var origin=Vector2(424,312)
	for key in anchors:
		var point=Vector2i((anchors[key]-origin)*density)
		var sample=plate.get_pixelv(point)
		check(roundi(sample.r*15.)==Plate.ORDER.find(key),"地区掩膜 "+key)
	var random=RandomNumberGenerator.new()
	random.seed=10298
	for key in sheet._shapes:
		var poly:PackedVector2Array=sheet._shapes[key]
		var anchor:Vector2=anchors[key]
		for i in range(1,poly.size()):
			var p=anchor.lerp(poly[i-1].lerp(poly[i],random.randf()),random.randf_range(.16,.9))
			if not Geometry2D.is_point_in_polygon(p,poly):continue
			var sample=plate.get_pixelv(Vector2i((p-origin)*density))
			check(roundi(sample.r*15.)==Plate.ORDER.find(key),"图色错位 "+key)
			check(roundi(sample.g*15.)!=Plate.ORDER.find(key),"边界邻区 "+key)

func exposure(name:String)->Image:
	await process_frame
	RenderingServer.force_draw(false)
	var image=root.get_texture().get_image()
	check(image!=null and image.get_width()>800,"实际帧 "+name)
	frames+=1
	if file_output:
		check(image.save_png(SHOTS.path_join(name+".png"))==OK,"输出 "+name)
	return image

func position(sample:Image,coord:Vector2)->Vector2:
	return (sheet._where+(coord-sheet._centre)*sheet._ratio)*Vector2(sample.get_size())/sheet.size

func difference(a:Image,b:Image,coord:Vector2,radius:int=16)->float:
	var p=Vector2i(position(a,coord))
	var d=0.
	if not Rect2i(Vector2i.ZERO,a.get_size()).grow(-radius).has_point(p):
		check(false,"样本可见 "+str(coord))
		return 0.
	for y in range(p.y-radius,p.y+radius,2):
		for x in range(p.x-radius,p.x+radius,2):
			var color=a.get_pixel(x,y)-b.get_pixel(x,y)
			d+=absf(color.r)+absf(color.g)+absf(color.b)
	return d/(radius*radius)

func rendering():
	var focus=Vector2(597,438)
	sheet.pose(focus,3.05,sheet.size*.5)
	sheet.ink(HOME,HOME,"","")
	var initial:Image=await exposure("opening")
	var found=HOME+["F"]
	sheet.ink(found,HOME,"","")
	sheet.set_process(false)
	found.append("H")
	check(not sheet._seen.has("H"),"渲染持有独立快照")
	check(sheet._held==HOME,"勘明不等于纳管")
	check(sheet._reveal.has("F"),"新测绘套色")
	sheet._process(.16)
	var wet:Image=await exposure("etching")
	sheet._process(2.)
	var surveyed:Image=await exposure("surveyed")
	check(not sheet.is_processing(),"静止图无需逐帧更新")
	check(difference(initial,surveyed,anchors.F)>.081,"勘明有色差")
	check(difference(initial,wet,anchors.F)>.02,"锚点先显影")
	check(difference(initial,wet,anchors.F+Vector2(-21.,4.))<.001,"远处随后显影")
	for k in ["A","B","C","D","G","H","I","J","K","L","M"]:
		check(difference(initial,surveyed,anchors[k])<.001,"勘明不串色 "+k)
	sheet.ink(HOME+["F"],HOME+["F"],"","")
	var held=await exposure("joined")
	check(difference(surveyed,held,anchors.F)<.001,"地区内部保留套色")
	for edge in sheet._edges:
		if "F" in [edge[0],edge[1]]:
			check(difference(surveyed,held,edge[2][4])>.021,"新旧国界 "+edge[0]+edge[1])
	sheet.ink(HOME+["F"],HOME+["F"],"F","G")
	var lit=await exposure("selected")
	for k in ["F","G"]:check(difference(held,lit,anchors[k])>.025,"选择与悬停 "+k)
	check(difference(held,lit,anchors.B)<.001,"高亮不串色")
	sheet.ink(HOME,HOME,"","")
	sheet.pose(Vector2(600,380),minf((sheet.size.x-60.)/1200.,(sheet.size.y-171.)/760.),sheet.size*.5)
	await exposure("world")
	for key in anchors:
		sheet.pose(anchors[key],7.55,sheet.size*.5)
		sheet.ink(HOME,HOME,key,"")
		var shot=await exposure("close-"+key)
		check(position(shot,anchors[key]).distance_to(Vector2(shot.get_size())*.5)<.01,"高倍锚点 "+key)
	sheet.ink(Plate.ORDER.slice(1),Plate.ORDER.slice(1),"","")
	sheet._process(2.)
	sheet.pose(focus,3.05,sheet.size*.5)
	var full=await exposure("administered")
	for k in anchors:
		if k not in HOME:check(difference(initial,full,anchors[k])>.055,"十二地区全图 "+k)
	sheet.ink(HOME,HOME,"","")
	var restored=await exposure("restored")
	check(initial.get_data()==restored.get_data(),"还原首图逐像素一致")

func run():
	file_output="shots" in OS.get_cmdline_user_args()
	if file_output:DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SHOTS))
	sheet=Plate.new()
	root.add_child(sheet)
	await process_frame
	topology()
	if DisplayServer.get_name()!="headless":
		registered_colours()
		await rendering()
	print("PLATE regions=%s edges=%s frames=%d checks=%d errors=%d"%[anchors.size(),sheet._edges.size(),frames,checks,errors])
	quit(1 if errors else 0)
