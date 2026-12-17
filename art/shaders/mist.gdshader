shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_mix,fog_disabled;
uniform sampler2D soot:filter_linear_mipmap,repeat_enable;
uniform float seconds=0.;
uniform float density=.2;
uniform vec3 tint:source_color=vec3(.7,.83,.87);
varying vec2 sample_point;
varying float fade;
void vertex(){
	vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	sample_point=p.xz;
	fade=smoothstep(.6,12.,abs(p.z)+abs(p.x)*.19);
}
void fragment(){
	vec2 p=sample_point*vec2(.021,.036)+vec2(.008,.001)*seconds;
	float f=texture(soot,p).r*.69+texture(soot,p*2.71-vec2(.003,.0)*seconds).r*.31;
	ALBEDO=tint;
	ALPHA=fade*density*smoothstep(.33,.76,f);
}
