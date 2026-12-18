extends Node3D
## Optional White Elm station. District instantiates this only after it receives
## the river office's public heat report. No calendar or simulation dependency.
var lead: MeshInstance3D
var follower: MeshInstance3D
var needle: MeshInstance3D
var gantry: MeshInstance3D
var extension: MeshInstance3D
var wheels := 0.
var _traffic
var _last := 0.
var _jets := []
var _marks := {}


func _point(key: String) -> Vector3:
	var p: Array = _marks[key]
	return Vector3(p[0],p[1],p[2])


func setup(district) -> void:
	name="MunicipalSteam"
	_traffic=district.traffic
	_marks=JSON.parse_string(FileAccess.get_file_as_string("res://art/models/steam03.json"))
	position=_point("origin")
	district._load_meshes(load("res://art/models/steam03.glb"))
	district._item("st_return",self,Vector3.ZERO).name="ReturnPump"
	gantry=district._item("st_gantry",self,Vector3.ZERO)
	gantry.name="Hoist"
	extension=district._item("st_twin",self,Vector3.ZERO)
	extension.name="SecondBank"
	lead=district._item("st_governor",self,_point("spindle"))
	lead.name="Governor"
	follower=district._item("st_governor",self,_point("boost"))
	follower.name="Booster"
	needle=district._item("st_hand",self,_point("hand"))
	needle.name="Pressure"
	var air=district.atmosphere
	if air:
		# The city shader uses the instance matrix, so coordinates stay local.
		var light: Array = _marks.light
		air._billboards(self,[light+[1.41,.88]],air.glows,1)
		for key in ["relief","escape"]:
			var vent: Array = _marks[key]
			var jet=air._billboards(self,[vent+[.113,.986]],air.plumes,14)
			jet.name="Relief" if key=="relief" else "Bleed"
			_jets.append(jet)
	hide()
	set_process(false)


func refresh(public: Dictionary) -> void:
	var report: Dictionary = public.get("heating",{})
	visible=not report.is_empty() and "town" in public.finished
	if not visible:
		wheels=0.
		set_process(false)
		return
	var upgraded: bool = "heating" in public.finished
	gantry.visible=not upgraded and "heating" in public.jobs
	extension.visible=upgraded
	follower.visible=upgraded
	# During the retrofit the original bank remains connected. Industrial
	# curtailment redirects steam to homes, so the mill's idle flag is irrelevant.
	var need := maxf(0.,float(report.get("load",0)))
	var served := maxf(0.,float(report.get("served",0)))
	var homes := maxf(1.,float(report.get("population",0)))
	var fraction := clampf(served/homes,0.,1.)
	var pressure := clampf(float(report.get("head",0))/550.,0.,1.)
	var running := fraction>0. and need>0.
	if running:
		wheels=(1.36+3.11*clampf(need/410.,0.,1.))*sqrt(fraction)
	else:wheels=0.
	var reading := pressure*fraction if running else 0.
	needle.rotation.z=lerpf(2.251,-2.251,reading)
	for i in _jets.size():
		var jet: MultiMeshInstance3D = _jets[i]
		jet.visible=running and (i==0 or upgraded)
		var strength := clampf(.286+wheels*.159,.286,1.)
		jet.multimesh.visible_instance_count=roundi(jet.multimesh.instance_count*strength) if jet.visible else 0
	if _traffic:_last=_traffic.elapsed
	set_process(running and _traffic!=null)


func _process(_delta: float) -> void:
	var dt := clampf(_traffic.elapsed-_last,0.,.10)
	_last=_traffic.elapsed
	if dt<=0. or not is_visible_in_tree():return
	lead.rotate_y(dt*wheels)
	if follower.visible:follower.rotate_y(-dt*wheels*.831)
