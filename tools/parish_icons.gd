extends SceneTree
## Render the four native building groups like gilt architectural reliefs.
## Run with the Metal renderer, after importing the quarter models.
const MODELS={"house":"qm_house_2","market":"qm_market_0","store":"qm_store_1","workshop":"qm_workshop_2"}
const RELIEF="""
shader_type spatial;
render_mode unshaded, cull_back;
varying flat int finish;
varying vec3 tone;
varying vec3 xyz;
void vertex(){
	finish=int(round(UV2.y*32.0));
	tone=COLOR.rgb;
	xyz=VERTEX;
}
void fragment(){
	vec3 n=normalize(NORMAL);
	vec3 sunlight=normalize(vec3(.63,.63,.43));
	float shade=dot(sunlight,n)*.42+.51;
	float gild=pow(clamp(dot(n,normalize(VIEW+sunlight)),0.,1.),9.);
	float ink=clamp((dot(tone,vec3(.3,.6,.1))-.21)*.57+.21,.065,.66);
	float grain=fract(sin(dot(floor(xyz*135.),vec3(13.14,72.17,11.36)))*418.51);
	vec3 metal=mix(vec3(.043,.023,.011),vec3(1.46,.98,.47),ink);
	if(finish==18||finish==5||finish==28)metal=mix(metal,vec3(.065,.185,.172),.84);
	if(finish==1||finish==26||finish==10)metal=vec3(.033,.043,.042);
	float pattern=dot(xyz.xy,vec2(3.,-1.));
	float dark=sin(pattern*83.)<-.82?.87:1.;
	float key=pow(1.-clamp(dot(n,VIEW),0.,1.),4.0);
	ALBEDO=(metal*shade*dark+vec3(1.,.78,.51)*(.28*gild+.07*key))*(.98+grain*.21);
}
"""

func _initialize():call_deferred("render")

func render():
	var viewport=SubViewport.new()
	viewport.size=Vector2i(768,768)
	viewport.transparent_bg=true
	viewport.own_world_3d=true
	viewport.msaa_3d=Viewport.MSAA_4X
	root.add_child(viewport)
	var cm=Camera3D.new()
	viewport.add_child(cm)
	cm.projection=Camera3D.PROJECTION_ORTHOGONAL
	cm.current=true
	var model=MeshInstance3D.new()
	viewport.add_child(model)
	var metal=ShaderMaterial.new()
	metal.shader=Shader.new()
	metal.shader.code=RELIEF
	model.material_override=metal
	var source=load("res://art/models/quarters.glb").instantiate()
	var basis=Basis(Vector3.UP,-.47)*Basis(Vector3.RIGHT,-.41)
	for kind in MODELS:
		model.mesh=source.find_child(MODELS[kind],true,false).mesh
		var aabb=AABB()
		var i=0
		for surface in model.mesh.get_surface_count():
			for p in model.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]:
				var pt=basis.inverse()*p
				aabb=AABB(pt,Vector3.ZERO) if not i else aabb.expand(pt)
				i+=1
		cm.size=maxf(aabb.size.x,aabb.size.y)*1.03
		cm.transform=Transform3D(basis,basis*aabb.get_center()+basis.z*22.)
		viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
		await process_frame
		RenderingServer.force_draw(false)
		var frame=viewport.get_texture().get_image()
		frame.resize(384,384,Image.INTERPOLATE_LANCZOS)
		frame.fix_alpha_edges()
		var err=frame.save_png("res://art/dies/parcel_%s.png"%kind)
		print("MODEL ",kind," ",aabb.size," ",err)
	source.free()
	quit()
