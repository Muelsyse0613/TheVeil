extends RefCounted
## Secondary structures share their baked mesh bounds. They never place a
## label in a city. A click opens the relevant account in the inspector.
const BUILDINGS={
	"bridge":"bridge","harbor_tug":"tug","harbor_lighter":"lighter","harbor_derrick":"derrick",
	"valley_barn":"barn","valley_stall":"market","valley_stokehouse":"stove",
	"water_tower":"water","water_column":"water","pit_winder":"pit","pit_tipple":"tipple",
	"pass_horse_bridge":"road","north_light":"light","north_bond":"warehouse","north_aisles":"warehouse",
	"mill":"factory","valley_elevator":"barn","valley_shed":"barn"
}
const NAMES={
	"street":"沿街住屋","bridge":"灯港铁路桥","tug":"蒸汽拖轮","lighter":"河运驳船",
	"derrick":"码头吊机","barn":"谷物仓库","market":"谷物集市","stove":"温室锅炉房",
	"water":"机车给水站","pit":"矿井绞车房","tipple":"装煤栈桥","road":"镜山驿桥",
	"light":"北汀引航灯塔","warehouse":"北汀粮栈","factory":"机修工场"
}

static func register(zone,group:String,key:String,transform:Transform3D,idx:int):
	if zone.region=="W" or (group and group!="done_town"):return
	var kind="street" if key.begins_with("row") else BUILDINGS.get(key,"")
	if not kind:return
	if zone.region=="B" and key=="valley_elevator":return
	if zone.region=="E" and kind in ["barn","factory"]:kind="warehouse"
	var local=zone.meshes[key].get_aabb()
	var box=transform*local
	var token="%s:%s:%d"%[group,key,idx]
	zone.buildings[token]={"bounds":box,"kind":kind,"group":group}

static func pick(zone,o:Vector3,ray:Vector3)->String:
	var closest=""
	var best=INF
	for token in zone.buildings:
		var rec=zone.buildings[token]
		if rec.group and not zone.groups[rec.group].visible:continue
		var point=rec.bounds.intersects_ray(o,ray)
		if point==null:continue
		var d=o.distance_squared_to(point)
		if d<best:
			best=d
			closest=token
	return closest
