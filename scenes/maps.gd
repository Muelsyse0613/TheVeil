extends RefCounted
## Mouse interaction is independent of labels, graphics presets and language.
const VIEWS={
	"A":[2.65,2.6,-5.5,42.,-.38],
	"B":[-.6,2.,-4.8,42.,-.38],
	"C":[1.6,4.9,-3.4,46.,-.36],
	"D":[3.5,2.7,-2.2,42.,-.38],
	"W":[592.,0.,439.,321.,0.]
}
const BOXES={
	"home":[8.4,10.,8.6],"station":[12.,9.,4.8],"observatory":[8.,9.,8.],"grain":[5.65,5.4,3.6],"train":[6.3,3.2,1.8],
	"farm":[11.,4.,8.],"hub":[9.,4.,6.1],"town":[16.,5.,11.],"slope":[15.,11.,11.],"mill":[8.,7.,6.],"windmill":[6.,10.,6.],
	"survey":[7.8,8.6,8.2],"plate":[6.7,8.,7.1],"ad":[13.,5.5,4.9],"de":[8.,6.4,6.],"trade":[14.,8.3,8.],"exchange":[13.,9.7,7.9],"silo":[13.,7.1,7.]
}
static func bounds(district,key:String)->AABB:
	if district.buildings.has(key):return district.buildings[key].bounds
	var p:Vector3=district.points[key]
	var b=district.layout.props.get("boxes",{}).get(key,BOXES.get(key,[5.,4.,5.]))
	if district.region=="B" and key in ["station","grain"]:b=[7.1,6.4,4.9]
	if district.region=="C" and key=="station":b=[12.,4.,4.1]
	var dims=Vector3(b[0],b[1],b[2])
	return AABB(p-dims*Vector3(.5,.82,.5),dims)

static func pick(screen:Vector2,district,camera:Camera3D)->String:
	var o:Vector3=camera.project_ray_origin(screen)
	var ray:Vector3=camera.project_ray_normal(screen)
	var chosen=""
	var depth=INF
	for key in district.points:
		if not district.allows(key):continue
		if key=="train" and (not district.train or not district.train.visible):continue
		if key=="station" and district.region=="C" and not district.groups.done_town.visible:continue
		var point=bounds(district,key).intersects_ray(o,ray)
		if point!=null and o.distance_to(point)<depth:
			chosen=key
			depth=o.distance_to(point)
	if chosen:return chosen
	chosen=district.Landmarks.pick(district,o,ray)
	if chosen:return chosen
	if district.region=="C":
		var rock=Plane(Vector3.UP,4.5).intersects_ray(o,ray)
		if rock and rock.z< -6. and rock.z> -23. and absf(rock.x)<27. and (rock.x<4. or rock.z< -15.):return "slope"
	return chosen
