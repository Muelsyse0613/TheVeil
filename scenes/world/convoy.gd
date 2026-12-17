extends Node3D
## A map-scale movement diagram. Curves come from the same survey as the permanent way.
var zone
var public={}
var services=[]
var steam=ShaderMaterial.new()
var time=0.

func setup(district):
	zone=district
	steam.shader=preload("res://art/shaders/vapour.gdshader")
	steam.set_shader_parameter("soot",preload("res://art/surfaces/stratus.png"))
	steam.set_shader_parameter("activity",.82)
	steam.set_shader_parameter("velocity",Vector2(.46,-.19))
	var alignments=district.layout.props
	service("ab",alignments.ab,.4,4,true)
	service("ac",alignments.ac,.4,4,false)
	var north=alignments.ad+alignments.de.slice(1)
	service("out",north,.4,5,false)
	north.reverse()
	service("back",north,.4,5,true)

func service(key,path,sz,num,grain):
	var curve=Curve3D.new()
	curve.bake_interval=.15
	var root=Node3D.new()
	add_child(root)
	for pt in path:curve.add_point(Vector3(pt[0],pt[1]+.211,pt[2]))
	var cars=[]
	var mat=zone.paint.duplicate()
	for j in num:
		var cargo="boxcar" if j%2==0 else "graincar"
		var kind="loco" if j==0 else ("tender" if j==1 else (cargo if grain else "coal"))
		var coach=zone._item(kind,root,Vector3.ZERO)
		coach.material_override=mat
		if j==0:trail(coach)
		cars.append(coach)
	var rear=(4.885+3.77*(num-2))*sz+.15
	services.append({"key":key,"curve":curve,"size":sz,"cars":cars,"root":root,"rear":rear,"paint":mat})

func trail(coach):
	var data=MultiMesh.new()
	data.mesh=QuadMesh.new()
	data.mesh.size=Vector2.ONE
	data.transform_format=MultiMesh.TRANSFORM_3D
	data.use_custom_data=true
	data.instance_count=17
	for j in data.instance_count:
		data.set_instance_transform(j,Transform3D(Basis.IDENTITY,Vector3(1.92,2.66,0.)))
		data.set_instance_custom_data(j,Color(j/17.,fposmod(j*.618,1.),.26,.73))
	var batch=MultiMeshInstance3D.new()
	batch.multimesh=data
	batch.extra_cull_margin=10
	batch.material_override=steam
	batch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	coach.add_child(batch)

func along(job,t):
	var arc=job.curve
	var total=arc.get_baked_length()
	var d=lerpf(job.rear,total-.75,clampf(t,0.,1.))
	var sz=job.size
	job.paint.set_shader_parameter("rail_distance",d/sz)
	for j in job.cars.size():
		var coach=job.cars[j]
		var at=d-(4.885+3.77*(j-1))*sz if j else d
		var span=(2.27 if not j else 1.42)*sz
		var nose=arc.sample_baked(minf(at+span,total),true)
		var tail=arc.sample_baked(maxf(at-span,0.),true)
		var x=tail.direction_to(nose)
		var z=x.cross(Vector3.UP).normalized()
		coach.transform=Transform3D(Basis(x,z.cross(x),z).scaled(Vector3.ONE*sz),arc.sample_baked(at,true))

func animate(delta:float,phase:float,speed:float):
	if not public:return
	time+=delta
	zone.water.set_shader_parameter("flow",time)
	zone.paint.set_shader_parameter("chart_clock",time)
	steam.set_shader_parameter("seconds",time)
	steam.set_shader_parameter("activity",.53 if speed>=3. else .98)
	var r=public.report
	var delivered=not public.last.is_empty() and public.last.trade.ok
	for job in services:
		var show=false
		var t=0.
		match job.key:
			"ab":
				show=r.ab.shipped>0 and not public.ended
				t=.04+.90*smoothstep(.08,.85,phase)
			"ac":
				show=r.ac.shipped>0 and not public.ended
				t=.23+.75*smoothstep(0.,.79,phase)
			"out":
				show=public.planned and phase<.49
				t=.10+.89*smoothstep(0.,.49,phase)
			"back":
				show=(public.planned and phase>=.49) or (delivered and not public.planned and phase<.15)
				t=.95*smoothstep(.49,.97,phase) if public.planned else .97
		job.root.visible=show
		if show:along(job,t)
