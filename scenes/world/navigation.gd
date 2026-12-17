extends RefCounted
## Screen projection and picking use the same atlas geometry. Geographic labels
## move with the map sheet, never with the independent district cameras.
const Atlas=preload("res://scenes/world/plate.gd")
const Coords="res://data/Tianmu_Atlas_02.json"
var controller
var sheet=Atlas.new()
var coordinates: Dictionary
var points: Dictionary
var areas: Dictionary
var lines: Dictionary
var edges: Dictionary
var names=[]
var symbols=[]
var layer="lands"
var origin=Vector2.ZERO
var anchor=Vector2.ZERO
var scale_px:=3.
var incident_view=false

func init(main):
	controller=main
	main.add_child(sheet)
	coordinates=JSON.parse_string(FileAccess.get_file_as_string(Coords))
	for r in coordinates.regions:
		var k=Atlas.IDS[r.name]
		points[k]=Vector2(r.anchor[0],r.anchor[1])
		areas[k]=_array(r.boundary)
	for key in main.game.c.routes:
		var item=main.game.c.routes[key]
		if item.has("parallel"):
			var base=lines[item.parallel]
			var path=PackedVector2Array()
			for i in base.size():
				var offset=(base[mini(i+1,base.size()-1)]-base[maxi(i-1,0)]).orthogonal().normalized()*2.8
				path.append(base[i]+(offset if i>0 and i<base.size()-1 else Vector2.ZERO))
			lines[key]=path
		elif item.has("trunk"):
			lines[key]=_array(coordinates.trunks[item.trunk].points)
		elif item.has("river"):
			lines[key]=_river(item)
		else:
			var path=PackedVector2Array([points[item.a]])
			path.append_array(_array(item.via))
			path.append(points[item.b])
			lines[key]=path
	sheet.visible=false

func _array(pts: Array) -> PackedVector2Array:
	var path=PackedVector2Array()
	for p in pts:path.append(Vector2(p[0],p[1]))
	return path

func _river(e: Dictionary) -> PackedVector2Array:
	var water=sheet.river(e.river)
	var path=PackedVector2Array()
	var a: Vector2=points[e.a]
	var b: Vector2=points[e.b]
	if water.size()<2:return PackedVector2Array([a,b])
	var i=0
	var j=0
	for k in water.size():
		if a.distance_squared_to(water[k])<a.distance_squared_to(water[i]):i=k
		if b.distance_squared_to(water[k])<b.distance_squared_to(water[j]):j=k
	if a.distance_to(water[i])>2.:path.append(a)
	var run=water.slice(mini(i,j),maxi(i,j)+1)
	if j<i:run.reverse()
	path.append_array(run)
	if b.distance_to(water[j])>2.:path.append(b)
	return path

func frame_size(size: Vector2)->float:
	return size.y/minf((size.y-171.)/760.,(size.x-60.)/1200.)

func update(size: Vector2):
	var m=controller
	m.span=clampf(m.span,size.y/7.55,frame_size(size))
	scale_px=size.y/m.span
	var half=size/scale_px*.5
	var inset=Vector2(minf(half.x-34.,600.),minf(half.y-84./scale_px,380.))
	m.pivot.x=clampf(m.pivot.x,inset.x,1200.-inset.x)
	m.pivot.z=clampf(m.pivot.z,inset.y,760.-inset.y)
	origin=Vector2(m.pivot.x,m.pivot.z)
	anchor=size*.5-Vector2(m.aside,6.)
	incident_view=m.current_page=="brief" and m.hud.visible
	if incident_view and m.selection in points:
		var trouble=m.game.issue(m.hud.panel.detail)
		var box=Rect2(points[m.selection],Vector2.ZERO)
		if trouble and trouble.route in m.game.c.routes:
			var e=m.game.c.routes[trouble.route]
			box=box.expand(points[e.a]).expand(points[e.b])
			for k in trouble.areas:box=box.expand(points[k])
		origin=box.get_center()
		anchor=size*Vector2(.247,.183)
		scale_px=clampf(minf(size.x*.405/(box.size.x+58.),size.y*.302/(box.size.y+36.)),1.57,4.22)
	sheet.pose(origin,scale_px,anchor)
	m.hud.queue_redraw()

func project(point: Vector2) -> Vector2:
	return anchor+(point-origin)*scale_px

func unproject(point: Vector2)->Vector2:
	return origin+(point-anchor)/scale_px

func focus(m):
	var g=m.game
	sheet.ink(g.places("known"),g.places("owned"),m.selection if m.hud.visible else "",m.target if m.hud.visible else "")

func pick(pos: Vector2)->String:
	var coord=unproject(pos)
	if controller.paper_labels:
		for i in range(symbols.size()-1,-1,-1):
			if symbols[i].rect.has_point(pos):return symbols[i].id
		for n in names:
			if n.rect.has_point(pos):return n.id
	for k in points:
		if project(points[k]).distance_to(pos)<clampf(6.*scale_px,9.,24.):return k
	var best=(8. if layer=="lines" else 5.)/scale_px
	var result=""
	for id in edges:
		if not edges[id].shown:continue
		var path: PackedVector2Array=lines[id]
		for i in range(1,path.size()):
			var d=Geometry2D.get_closest_point_to_segment(coord,path[i-1],path[i]).distance_to(coord)
			if d<best:
				result=id
				best=d
	if result:return result
	for k in areas:
		if Geometry2D.is_point_in_polygon(coord,areas[k]):return k
	return ""

func segment(key: String,at: float) -> Vector2:
	var pts: PackedVector2Array=lines[key]
	var length=0.
	for i in range(1,pts.size()):length+=pts[i-1].distance_to(pts[i])
	var t=length*at
	for i in range(1,pts.size()):
		var d=pts[i-1].distance_to(pts[i])
		if t<=d and d>0.:return project(pts[i-1].lerp(pts[i],t/d))
		t-=d
	return project(pts[-1])

func refresh(report):
	var m=controller
	var marked=[]
	for t in m.game.s.teams.values():
		if t.job and t.job.type=="move":
			for j in range(t.job.index,t.job.legs.size()):marked.append(t.job.legs[j].edge)
	edges={}
	for id in report.net:
		var e=report.net[id]
		edges[id]={"data":e,"active":id in marked,"shown":false,"forward":0,"back":0}
	for flow in report.flows:
		var at=flow.src
		for key in flow.path:
			var item=edges[key]
			var forward=item.data.a==at
			item["forward" if forward else "back"]+=flow.amount
			at=item.data.b if forward else item.data.a

func routes_for_draw():
	for id in edges:
		var rec=edges[id]
		var e=rec.data
		var show=e.held or (id in ["fb","ag","gd","ck"] and scale_px>1.36)
		if layer=="lines":show=scale_px>1.32 or e.held
		if e.mode=="river" and not e.held:show=layer=="lines" and e.charted
		rec.shown=rec.active or id==controller.selection or show
