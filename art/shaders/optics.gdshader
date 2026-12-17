shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled, depth_draw_never, depth_test_disabled, shadows_disabled;

// All scene samples are from the original framebuffer. Avoid a full-screen
// mip chain for each window, including the high-resolution Mac view.
uniform sampler2D scene : hint_screen_texture, filter_linear, repeat_disable;
uniform sampler2D depth_map : hint_depth_texture, filter_nearest, repeat_disable;
uniform float span=42.0;
uniform float far_clip=260.0;
uniform float contact=.8;
uniform float haze=0.0;
uniform float night=0.0;
uniform float chart=0.0;

#include "res://art/shaders/survey.gdshaderinc"
uniform vec3 focus_centre=vec3(0.);
uniform vec3 focus_extent=vec3(1.);
uniform float focus=0.;

void vertex(){
	POSITION=vec4(VERTEX.xy,1.,1.);
}

float z(vec2 p){
	return (1.-textureLod(depth_map,p,0.).r)*far_clip;
}

float occlusion(vec2 s,vec2 step_uv,float d){
	// View-space normal using the shorter of opposite depth differences.
	float l=d-z(s-vec2(step_uv.x,0.)),r=z(s+vec2(step_uv.x,0.))-d;
	float t=d-z(s-vec2(0.,step_uv.y)),b=z(s+vec2(0.,step_uv.y))-d;
	float m=step_uv.y*span;
	vec3 n=normalize(vec3(abs(l)<abs(r)?l:r,abs(t)<abs(b)?t:b,m));
	float phi=6.283185*fract(52.982*fract(dot(floor(s/step_uv),vec2(.06711056,.00583715))));
	vec2 dir=vec2(cos(phi),sin(phi));
	float ao=0.;
	float rad=chart>.5?1.83:1.06;
	for(int i=0;i<18;i++){
		float f=(float(i)+.8)/18.;
		vec2 off=dir*(1.45+f*f*rad/m);
		vec2 uv=s+round(off)*step_uv;
		vec3 v=vec3(round(off)*m,d-z(uv));
		float len=length(v);
		float atten=max(0.,1.-len/(rad*1.65));
		ao+=max(0.,(dot(n,v)-.007)/max(len,.001)-.07)*atten;
		dir=mat2(vec2(-.73737,.67549),vec2(-.67549,-.73737))*dir;
	}
	return min(.78,ao*(2.8/18.));
}
void fragment(){
	vec2 uv=SCREEN_UV;
	vec2 duv=1./VIEWPORT_SIZE;
	float d=z(uv);
	vec3 col=textureLod(scene,uv,0.).rgb;
	float ao=contact>0.?occlusion(uv,duv,d)*contact:0.;
	col*=vec3(1.)-ao*vec3(1.,.96,.89);
	float light=dot(col,vec3(.24,.64,.12));
	col=mix(vec3(light),col,.79-haze*.13);
	col*=mix(vec3(.72,.96,1.21),vec3(1.04,1.00,.985),smoothstep(.003,.3,light));
	vec2 edge_pos=uv-.5;
	vec3 world=(INV_VIEW_MATRIX*vec4(edge_pos*vec2(VIEWPORT_SIZE.x/VIEWPORT_SIZE.y,-1.)*span,-(d+.05*(1.-d/far_clip)),1.)).xyz;
	if(chart>.5){
		col=print_chart(world.xz,col,duv.y*span);
	} else if(focus>0.){
		vec3 q=abs((world-focus_centre)/focus_extent);
		float val=max(max(q.x,q.y),q.z);
		float grab=1.-smoothstep(.952,1.038,val);
		float threshold=1.-smoothstep(.12,.81,q.y);
		float line=clamp(length(vec2(dFdx(grab),dFdy(grab))),.0,1.);
		float halo=(.37+.63*threshold)*grab;
		col=mix(col,vec3(.913,.64,.233),focus*(.107*halo+.397*line));
	}
	float vig=1.-dot(edge_pos*vec2(1.,1.16),edge_pos)*.54;
	col*=vig;
	ALBEDO=max(vec3(0.),col);
	ALPHA=1.0;
}
