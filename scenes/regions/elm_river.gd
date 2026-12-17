extends Node3D
## White Elm Bend. Every movement in this script is a visual service.
## No freight, money or travel state is inferred from a ship reaching the bank.
const LEG := 44.0
const DISTANT := 36.0
const NOISE := """
float hash(vec2 q) {
	vec3 a=fract(vec3(q.xyx)*.1031);
	a+=dot(a,a.yzx+33.33);
	return fract((a.x+a.y)*a.z);
}
float noise(vec2 uv) {
	vec2 f=fract(uv),i=floor(uv);
	f=f*f*(3.-2.*f);
	return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),
			   mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.)),f.x),f.y);
}
"""
const WAKE := """
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled;
uniform float seconds;
uniform float throttle;
uniform float darkness;
varying vec2 local;
""" + NOISE + """
void vertex(){
	local=VERTEX.xz;
}
void fragment(){
	vec2 q=vec2(local.x*sign(throttle),abs(local.y));
	vec2 flow=local+vec2(seconds*throttle*3.9,0.);
	float swell=noise(flow*vec2(1.6,3.1));
	float twitch=noise(flow*vec2(6.2,9.4)+swell);
	float flakes=noise(flow*17.+twitch);
	float x=q.x+.17*(swell-.5);
	float y=q.y+.17*twitch+.28*swell-.23;
	float crest=abs(y-(4.88-x)*.336);
	float bow=(1.-smoothstep(.025,.249,crest))*smoothstep(-4.6,2.41,x);
	float pool=exp(-.62*(x+.39)*(x+.39)-8.4*(y-1.37)*(y-1.37));
	float wash=exp(-2.46*pow(abs(y-1.42+.085*x),2.))*(1.-smoothstep(-.99,.39,x));
	float fan=smoothstep(-7.34,-4.19,x)*(1.-smoothstep(2.42,3.19,y));
	float foam=smoothstep(.34,.81,twitch*.54+flakes*.41+swell*.31);
	ALBEDO=mix(vec3(.63,.72,.68),vec3(.098,.149,.192),darkness);
	ALPHA=fan*abs(throttle)*(.16+.8*foam)*min(.91,bow*.68+pool*1.06+wash*.36);
}
"""

const ICE_SKIN := """
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D lamplight:filter_linear_mipmap,repeat_disable;
uniform float lamps;
uniform float level;
varying vec3 p;
""" + NOISE + """
void vertex(){
	p=VERTEX;
}
void fragment(){
	vec2 q=p.xz;
	float wide=noise(q*.309+11.46);
	float swirl=noise(q*1.148+19.7);
	float grain=noise(q*5.36+swirl-.51);
	float rime=noise(q*17.19+grain);
	float spindrift=noise(q*vec2(1.87,12.941)+wide+swirl+.29*grain);
	vec2 wind=vec2(q.x+.281*q.y,q.y-.281*q.x)+vec2(.18*swirl,.47*wide+.12*grain);
	float dune=noise(wind*vec2(.394,1.093)+.38*swirl);
	float ridge=noise(wind*vec2(1.572,4.51)+dune*.47);
	float band=.267*wide+.15*swirl+.295*dune+.162*ridge+.131*grain+.06*spindrift;
	float snow=smoothstep(.483,.704,band)*(.613+.157*rime+.131*spindrift);
	// Fractures inside the old plate. Derivatives bound the thinnest hairlines
	// when the view pulls back to include the whole town.
	float stress=noise(q*.65+vec2(.169*swirl,.191*dune)+.039*grain);
	float width=min(.028,max(.0021,fwidth(stress)*.911));
	float vein=(1.-smoothstep(.0003,width,abs(stress-.489)))*smoothstep(.23,.82,swirl);
	float fringe=(1.-smoothstep(width,.064,abs(stress-.49)))*(1.-snow)*.19;
	float shield=smoothstep(level+.024,level+.032,p.y);
	float bubble=smoothstep(.721,.92,.761*rime+.269*spindrift);
	float refraction=clamp(.213*swirl+.249*ridge+.326*spindrift+.176*rime+.097*grain,0.,1.);
	float lum=.86+.146*refraction+.103*rime;
	vec3 base=mix(vec3(.018,.061,.081),vec3(.197,.331,.389),refraction);
	base*=.824+clamp(COLOR.r,.0,.54)*.649;
	base+=vec3(.431,.52,.536)*(fringe+.312*bubble);
	base=mix(base,vec3(.43,.679,.717),vein*.748);
	vec3 dust=mix(vec3(.351,.469,.512),vec3(.686,.826,.847),grain)*lum;
	vec3 ice=mix(vec3(.045,.117,.137)*(.5+swirl),base,shield);
	ice=mix(ice,dust,snow);
	float pool=texture(lamplight,q/80.+.5).r;
	vec2 relief=vec2(spindrift-.5+.29*(grain-.5),.74*(ridge-.5)+.22*(swirl-.5));
	vec3 normal=normalize(vec3(relief.x*.1,1.,relief.y*.13));
	NORMAL=normalize((VIEW_MATRIX*vec4(normal,0.)).xyz);
	ROUGHNESS=mix(.341+.126*grain,.907,snow);
	SPECULAR=.375;
	METALLIC=.084*(1.-snow);
	ALBEDO=ice;
	EMISSION=pool*ice*vec3(1.793,.912,.317)*lamps*lamps;
}
"""


var zone
var packet: Node3D
var crew: Node3D
var ice: MeshInstance3D
var blades: Array[MeshInstance3D]=[]
var exhaust: ShaderMaterial
var wake: MeshInstance3D
var spec: Dictionary
var clock:=0.
var wheel_angle:=0.
var mooring:=Vector2.ZERO
var active:=false
var frozen:=false
var current:=Vector2.ZERO

func setup(district) -> void:
	zone=district
	if zone.region!="F" or not zone.layout.props.has("packet"):
		set_process(false)
		return
	spec=zone.layout.props.packet
	for entry in zone.layout.props.get("annexes",[]):
		var pos:=Vector3(entry[2],entry[3],entry[4])
		var extent:=Vector3(entry[5],entry[6],entry[7])
		var token:="elm/%s/%d"%[entry[1],zone.buildings.size()]
		zone.buildings[token]={"bounds":AABB(pos-extent*.5,extent),"kind":entry[1],"group":entry[0]}
	mooring=Vector2(spec.moor[0],spec.moor[1])
	current=mooring
	ice=zone._item("bay_freeze",self,Vector3.ZERO)
	ice.visible=false
	# Exposed river ice retains fissures under the roof snow preset.
	var frost:=ShaderMaterial.new()
	frost.shader=Shader.new()
	frost.shader.code=ICE_SKIN
	frost.set_shader_parameter("level",zone.layout.water)
	frost.set_shader_parameter("lamplight",zone.paint.get_shader_parameter("lamplight"))
	ice.material_override=frost
	ice.layers=2
	ice.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	packet=Node3D.new()
	add_child(packet)
	packet.visible=false
	zone._item("bay_packet",packet,Vector3.ZERO)
	crew=Node3D.new()
	packet.add_child(crew)
	for rider in spec.get("crew",[]):
		zone._item(rider[0],crew,Vector3(rider[1],rider[2],rider[3]),rider[4])
	for side in [-1.,1.]:
		var hub=Vector3(spec.paddle[0],spec.paddle[1],spec.paddle[2]*side)
		blades.append(zone._item("bay_paddle",packet,hub))
	exhaust=zone.atmosphere.plumes.duplicate()
	var plume=spec.funnel.duplicate()
	plume.append_array([.342,.36])
	zone.atmosphere._billboards(packet,[plume],exhaust,42)
	zone.atmosphere._billboards(packet,[[1.292,3.159,0.,1.74,.92]],zone.atmosphere.glows,1)
	wake=MeshInstance3D.new()
	var plane:=PlaneMesh.new()
	plane.size=Vector2(15.,6.5)
	wake.mesh=plane
	wake.layers=2
	wake.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat:=ShaderMaterial.new()
	mat.shader=Shader.new()
	mat.shader.code=WAKE
	wake.material_override=mat
	add_child(wake)
	wake.visible=false
	set_process(false)

func _streets() -> void:
	# An early settlement occupies only uncontracted land. Keep the public
	# project status unchanged when the appearance of a vacant parcel changes.
	var town:bool=zone.groups.has("done_town") and zone.groups.done_town.visible
	if zone.groups.has("bay_canvas"):
		var camp:bool=zone.groups.done_camp.visible
		zone.groups.bay_canvas.visible=camp and not town
		zone.groups.bay_survey.visible=camp and town
		var height:=4.36 if town and camp else 2.4
		zone.points.camp.y=height*.82
		zone.layout.props.boxes.camp[1]=height
	for i in [0,1,3]:
		var group:="bay_pioneers"+str(i)
		if not zone.groups.has(group):continue
		var plot:="block"+str(i)
		var vacant:bool=not zone.visible_projects.has(plot) and not plot in zone.site_jobs
		zone.groups[group].visible=vacant and town
		zone.groups["lot_"+plot].visible=vacant and not town
	if zone.groups.has("bay_upper_lane"):
		var uphill:=false
		for key in ["farm","mill","block3","block4"]:
			if zone.visible_projects.has(key) or key in zone.site_jobs:uphill=true
		zone.groups.bay_upper_lane.visible=town and uphill
	if town and zone.layout.props.has("tower"):
		var point=zone.layout.props.tower
		zone.points["bay_belfry"]=Vector3(point[0],point[1],point[2])
	else:
		zone.points.erase("bay_belfry")

func apply_traffic(is_frozen:bool,is_active:bool,idle:=false) -> void:
	if packet==null:return
	_streets()
	var mill:bool=zone.groups.has("done_mill") and zone.groups.done_mill.visible
	if zone.groups.has("bay_engine"):zone.groups.bay_engine.visible=mill and not idle
	if zone.groups.has("bay_idle"):zone.groups.bay_idle.visible=mill and idle
	var changed:=active!=is_active or frozen!=is_frozen
	if changed:
		clock=0.
		current=mooring
	frozen=is_frozen
	active=is_active
	packet.visible=active
	crew.visible=active and not frozen
	ice.visible=frozen
	set_process(active or frozen)
	if frozen:_frost()
	if not active:
		zone.points.erase("bay_packet")
		wake.visible=false
		return
	if changed:_place(0.)

func _centre(x:float) -> float:
	var u:=clampf((x-float(spec.path[0][0]))*2.,0.,float(spec.path.size()-1)-.0001)
	var i:=floori(u)
	return lerpf(spec.path[i][1],spec.path[i+1][1],u-i)

func _river(x:float) -> float:
	var ease:=smoothstep(.25,9.7,absf(x-mooring.x))
	return lerpf(mooring.y,_centre(x),ease)

func _place(dt:float) -> void:
	# A double-ended vessel can steam out in either direction. The two paddle
	# shafts are geared to one another. Signed distance includes the river bend.
	var tick:=fposmod(clock,LEG)
	var sign_x:=1. if fposmod(clock,LEG*2.)<LEG else -1.
	var x:=mooring.x+sign_x*DISTANT*smoothstep(5.,21.5,minf(tick,LEG-tick))
	var next:=Vector2(x,_river(x))
	var shift:=next-current
	var velocity:=shift/dt if dt>.00001 else Vector2.ZERO
	var travel:=shift.length()*signf(shift.x)
	wheel_angle=wrapf(wheel_angle-travel/float(spec.radius),-PI,PI)
	for blade in blades:blade.rotation.z=wheel_angle
	current=next
	var yaw:=-atan2(_river(x+.51)-_river(x-.51),1.02)
	var roll:=0. if frozen else .009*sin(clock*1.4)
	var heave:=0. if frozen else .022*sin(clock*1.73)
	packet.transform=Transform3D(Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,roll),Vector3(next.x,zone.layout.water+heave,next.y))
	zone.points["bay_packet"]=packet.position+Vector3(0.,2.68,0.)
	wake.visible=absf(velocity.x)>.07 and not frozen
	if wake.visible:
		wake.transform=Transform3D(Basis(Vector3.UP,yaw),Vector3(next.x,zone.layout.water+.012,next.y))
		wake.material_override.set_shader_parameter("seconds",clock)
		wake.material_override.set_shader_parameter("throttle",clampf(velocity.x*.287,-1.,1.))
		wake.material_override.set_shader_parameter("darkness",zone.atmosphere.night)
	exhaust.set_shader_parameter("velocity",velocity*.29)
	exhaust.set_shader_parameter("night",zone.atmosphere.night)
	exhaust.set_shader_parameter("cover",zone.atmosphere.sky_value)
	exhaust.set_shader_parameter("seconds",clock)
	exhaust.set_shader_parameter("activity",0. if frozen else (.74+minf(velocity.length()*.185,.513)))

func _frost() -> void:
	ice.material_override.set_shader_parameter("lamps",zone.atmosphere.lamps)
	ice.material_override.set_shader_parameter("lamplight",zone.paint.get_shader_parameter("lamplight"))

func _process(delta:float) -> void:
	if frozen:
		_frost()
	elif active:
		clock=fposmod(clock+minf(delta,.1),2.*LEG)
		_place(delta)
