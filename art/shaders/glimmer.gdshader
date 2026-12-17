shader_type spatial;
render_mode blend_add,depth_draw_never,cull_disabled,unshaded,fog_disabled;
uniform float light=.6;
uniform float seconds=0.;
varying float luminous;
varying float flicker;
void vertex(){
	vec4 v=VIEW_MATRIX*vec4(MODEL_MATRIX[3].xyz,1.);
	v.xy+=VERTEX.xy*INSTANCE_CUSTOM.z;
	v.z+=.11;
	POSITION=PROJECTION_MATRIX*v;
	luminous=INSTANCE_CUSTOM.w;
	flicker=.97+.025*sin(3.7*seconds+INSTANCE_CUSTOM.x*6.28);
}
void fragment(){
	vec2 a=(UV-.5)*2.;
	float d=length(a);
	float aura=(exp(-d*5.)*.52+exp(-d*13.)*1.69+exp(-d*d*154.)*1.53);
	float flare=pow(max(0.,1.-abs(a.y)*27.),3.)*.1*(1.-smoothstep(.0,.95,d));
	ALBEDO=vec3(1.,.48,.105);
	ALPHA=flicker*(aura+flare)*(1.-smoothstep(.81,1.,d))*luminous*light;
}
