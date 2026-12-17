extends RefCounted
## Mouse interaction is independent of labels, graphics presets and language.
const VIEWS={
	"A":[2.65,2.6,-5.5,42.,-.38],
	"B":[-.6,2.,-4.8,42.,-.38],
	"C":[1.6,4.9,-3.4,46.,-.36],
	"D":[3.5,2.7,-2.2,42.,-.38],
	"E":[0.,2.,-3.,42.,.36],
	"W":[0.,1.,-5.5,85.,0.]
}
const BOXES={
	"home":[8.4,10.,8.6],"station":[12.,9.,4.8],"observatory":[8.,9.,8.],"grain":[5.65,5.4,3.6],"train":[6.3,3.2,1.8],
	"farm":[11.,4.,8.],"hub":[9.,4.,6.1],"town":[16.,5.,11.],"slope":[15.,11.,11.],"mill":[8.,7.,6.],"windmill":[6.,10.,6.],
	"survey":[7.8,8.6,8.2],"plate":[6.7,8.,7.1],"ad":[13.,5.5,4.9],"de":[8.,6.4,6.],"trade":[14.,8.3,8.],"exchange":[13.,9.7,7.9],"silo":[13.,7.1,7.]
}
const PROVINCES=["","A","B","C","D","E"]
const RAILS=["","ab","ac","ad","de"]

static func bounds(district,key:String)->AABB:
	if district.buildings.has(key):return district.buildings[key].bounds
	var p:Vector3=district.points[key]
	var b=[6.7,4.2,6.7] if district.region=="W" else BOXES.get(key,[5.,4.,5.])
	if district.region=="B" and key in ["station","grain"]:b=[7.1,6.4,4.9]
	if district.region=="C" and key=="station":b=[12.,4.,4.1]
	if district.region=="W" and key=="corps":b=[3.,2.7,3.]
	var dims=Vector3(b[0],b[1],b[2])
	return AABB(p-dims*Vector3(.5,.82,.5),dims)

static func location(origin:Vector3, ray:Vector3, img:Image)->String:
	# Intersect the camera ray with the surveyed height field at the first visible
	# hillside. Reproject a smaller interval before reading the province number.
	var u=Vector3.ZERO
	var above=14.5
	for n in 34:
		var y=14.-n*.44
		u=origin+ray*((y-origin.y)/ray.y)
		if absf(u.x)>102.56 or absf(u.z)>87.37:continue
		var v=img.get_pixel(roundi(u.x/.115)+892,roundi(u.z/.115)+760)
		if y<=v.b*16.-2.:
			var lo=y
			for j in 4:
				var t=(above+lo)*.5
				var q=origin+ray*((t-origin.y)/ray.y)
				var a=img.get_pixel(clampi(roundi(q.x/.115)+892,0,1784),clampi(roundi(q.z/.115)+760,0,1520))
				if t<=a.b*16.-2.:
					v=a
					lo=t
				else:above=t
			return PROVINCES[clampi(roundi(v.r*6.375),0,5)] if v.a<.014 and v.b>.119 else ""
		above=y
		if y<-.06:break
	return ""

static func pick(screen:Vector2,district,camera:Camera3D)->String:
	var world=district.region=="W"
	var o:Vector3=camera.project_ray_origin(screen)
	var ray:Vector3=camera.project_ray_normal(screen)
	var chosen=""
	var depth=INF
	for key in district.points:
		if world and key in RAILS:continue
		if key=="train" and (not district.train or not district.train.visible):continue
		if key=="station" and district.region=="C" and not district.groups.done_town.visible:continue
		var point=bounds(district,key).intersects_ray(o,ray)
		if point!=null and o.distance_to(point)<depth:
			chosen=key
			depth=o.distance_to(point)
	if chosen:return chosen
	if world:
		var at=o+ray*((1.-o.y)/ray.y)
		var dist=maxf(.55,camera.size*.0118)
		var best=dist*dist
		for route in ["ab","ac","ad","de"]:
			for v in district.layout.props[route]:
				var dx=v[0]-at.x
				var dz=v[2]-at.z
				var sq=dx*dx+dz*dz
				if sq<best:
					chosen=route
					best=sq
		if not chosen:
			chosen=location(o,ray,district.index_image)
	if not world:
		chosen=district.Landmarks.pick(district,o,ray)
		if chosen:return chosen
	if district.region=="C":
		var rock=Plane(Vector3.UP,4.5).intersects_ray(o,ray)
		if rock and rock.z< -6. and rock.z> -23. and absf(rock.x)<27. and (rock.x<4. or rock.z< -15.):return "slope"
	return chosen

static func labels(main)->Array:
	if main.view!="W":return []
	var list=[]
	var s=main.game.s
	var points=main.district.points
	for k in main.game.c.regions:
		list.append({"id":k,"text":main.game.c.regions[k].name,"pos":main.camera.unproject_position(points[k]),
			"unknown":k=="E" and not s.wire,"weight":0 if k==main.selection else (1 if k=="A" else 2)})
	list.sort_custom(func(a,b):return a.weight<b.weight)
	return list
