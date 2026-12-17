shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, unshaded, fog_disabled;

uniform sampler2D soot:filter_linear_mipmap, repeat_enable;
uniform float seconds=0.;
uniform float night=0.;
uniform float cover=0.;
uniform float activity=1.;
uniform vec2 velocity=vec2(0.,0.);
varying float age;
varying float seed;
varying float steam;
void vertex(){
	float width=INSTANCE_CUSTOM.z;
	seed=INSTANCE_CUSTOM.y;
	steam=INSTANCE_CUSTOM.w;
	float lifetime=6.8+width*3.;
	age=fract(INSTANCE_CUSTOM.x + seconds/lifetime);
	vec3 origin=MODEL_MATRIX[3].xyz;
	float s=age*age;
	float h=width*(.68+3.81*age+2.*s);
	float off=age*width*(.12+2.11*age);
	origin.x+=width*age*(-2.9-10.3*age)+off*sin(6.*age+seed*15.45);
	origin.y+=width*age*(10.9-1.68*age)+off*.69*sin(age*13.+seed*9.);
	origin.z+=width*age*(1.09+2.6*age)+off*sin(seed*22.+age*6.);
	origin.xz-=velocity*age*lifetime*.77;
	vec4 center=(VIEW_MATRIX*vec4(origin,1.));
	float a=seed*6.28+age*(seed-.3)*2.;
	vec2 q=mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)))*VERTEX.xy;
	center.xy+=q*h*(.88+seed*.56);
	POSITION=PROJECTION_MATRIX*center;
}
void fragment(){
	vec2 p=UV-.5;
	vec2 noise_coord=UV*.34+vec2(seed*4.4,-age*.21+seed);
	float f=texture(soot,noise_coord).r*.74+texture(soot,noise_coord*1.96+vec2(age*.33,.72)).r*.26;
	float cloud=smoothstep(.15,.61,f+.42-length(p)*1.71);
	float alpha=(1.-smoothstep(.13,.99,age))*smoothstep(.0,.06,age)*cloud;
	float value=(.48+f*.69);
	vec3 warm=mix(vec3(.35,.365,.36),vec3(.78,.785,.77),steam);
	vec3 dark=mix(vec3(.054,.064,.079),vec3(.26,.308,.33),steam);
	ALBEDO=mix(mix(warm,dark,night),vec3(.66,.665,.64),cover*.15)*value;
	ALPHA=alpha*mix(.31,.35,steam)*activity;
}
