shader_type spatial;
render_mode diffuse_burley,specular_disabled,skip_vertex_transform;
// Walkers are animated here, not on the CPU. Per instance (traffic.gd):
// origin = route start, basis x.x = size, y.x = rise, z.x = presence rank,
// custom = (run x, run z, seconds per leg, phase). Walkers pace the route out
// and back. Those whose rank is above `crowd` stay indoors.
uniform float seconds=0.;
uniform float crowd=1.;

vec3 turn(vec3 p,float a){
	return vec3(p.x*cos(a)+p.z*sin(a),p.y,-p.x*sin(a)+p.z*cos(a));
}

void vertex(){
	float sz=MODEL_MATRIX[0].x;
	float rise=MODEL_MATRIX[1].x;
	float rank=MODEL_MATRIX[2].x;
	vec3 start=MODEL_MATRIX[3].xyz;
	vec3 run=vec3(INSTANCE_CUSTOM.x,rise,INSTANCE_CUSTOM.y);
	float time=mod(seconds/INSTANCE_CUSTOM.z+INSTANCE_CUSTOM.w,2.);
	float at=1.-abs(time-1.);
	float walking=smoothstep(0.,.062,min(at,1.-at));
	float facing=atan(-run.z,run.x)+PI*smoothstep(.969,1.031,time)+PI*smoothstep(1.97,2.,time);
	float t=mod(time*length(run)*TAU/(.672*sz),TAU);
	int limb=int(round(UV2.x));
	float s=(limb%2==0)?1.:-1.;
	float phase=sin(t)*s;
	float swing=-.46*phase*walking;
	float lift=-.54*max(0.,s*cos(t))*walking;
	vec3 v=VERTEX;
	vec3 n=NORMAL;
	if(limb>0 && limb<=4){
		vec3 p=v;
		if(limb>=3){
			vec2 center=vec2(0.,.224);
			p.xy=center+mat2(vec2(cos(lift),sin(lift)),vec2(-sin(lift),cos(lift)))*(p.xy-center);
		}
		vec2 hip=vec2(0.,.402);
		p.xy=hip+mat2(vec2(cos(swing),sin(swing)),vec2(-sin(swing),cos(swing)))*(p.xy-hip);
		v.xy=p.xy;
	}else if(limb>4){
		swing=-swing*.92;
		vec2 pivot=vec2(0.,.63);
		v.xy=pivot+mat2(vec2(cos(swing),sin(swing)),vec2(-sin(swing),cos(swing)))*(v.xy-pivot);
	}
	v.y-=.018*walking*(1.-cos(2.*t));
	// Someone indoors collapses to a point under the pavement.
	float out_and_about=step(rank,crowd);
	vec3 world=start+run*at+turn(v*sz*out_and_about,facing)-vec3(0.,1.-out_and_about,0.);
	VERTEX=(VIEW_MATRIX*vec4(world,1.)).xyz;
	NORMAL=normalize((VIEW_MATRIX*vec4(turn(n,facing),0.)).xyz);
}
void fragment(){
	ALBEDO=COLOR.rgb*1.13;
	ROUGHNESS=.89;
}
