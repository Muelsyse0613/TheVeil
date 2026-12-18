extends RefCounted
## Classify a missed pick against the land and the *visible* road decks.
## Single-surface district meshes use UV2.y for the forge paint number.
## This never authorises an order. The cadastral polygon always wins.
const TARMAC=8
const FIELD=12
const STONE=17
const GRAVEL=19
const ROCK=20
const SURFACES={"site":"","done_town":"done_town","bay_hill":"bay_upper_lane","pit_streets":"done_town"}
var layers=[]

func _init(zone):
	for key in SURFACES:
		if key not in zone.meshes:continue
		var mesh:Mesh=zone.meshes[key]
		var raw=mesh.surface_get_arrays(0)
		layers.append({"shape":mesh.generate_triangle_mesh(),"group":SURFACES[key],
			"faces":raw[Mesh.ARRAY_INDEX],"paint":raw[Mesh.ARRAY_TEX_UV2]})

func sample(zone,p:Vector2,camera:Camera3D)->String:
	var origin=camera.project_ray_origin(p)
	var ray=camera.project_ray_normal(p)
	var depth=INF
	var mat=-1
	var rut=false
	var slope=0.
	var height=-INF
	var deck=false
	for layer in layers:
		if layer.group and not zone.groups[layer.group].visible:continue
		var contact=layer.shape.intersect_ray(origin,ray)
		if not contact:continue
		var dist=origin.distance_squared_to(contact.position)
		if dist>=depth:continue
		depth=dist
		var vertex=layer.faces[3*contact.face_index]
		var uv:Vector2=layer.paint[vertex]
		mat=roundi(uv.y*32)
		rut=mat in [GRAVEL,27] and uv.x>.035 and uv.x<.93
		slope=absf(contact.normal.y)
		height=contact.position.y
		deck=not layer.group.is_empty()
	if mat==-1:return "outside"
	if height<zone.layout.water:return "water"
	if rut or mat==TARMAC or (deck and mat in [STONE,GRAVEL]):return "road"
	if mat==FIELD and zone.region=="B":return "field"
	if slope<.81 or mat==ROCK:return "slope"
	if height<zone.layout.water+.80:return "shore"
	return "outside"
