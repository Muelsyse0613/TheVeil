shader_type spatial;
render_mode diffuse_burley,specular_disabled,skip_vertex_transform;
// Carts and horse carts drive here, not on the CPU (traffic.gd). Each road is a
// row of `road`: points at equal spacing along its centre line. Per instance:
// basis x.x = size, x.z = body length behind the origin, origin.x = segments
// in the row, y.x = lane offset from the centre line, z.x = presence rank;
// custom = (row, length, speed, phase).
// A vehicle keeps to one side of the road. A long cart cannot turn about on a
// street, so at the far end it leaves the road (into a yard or gate) and some
// seconds later comes back on the other side. It is shown only while the whole
// body is on the road. Those whose rank is above `traffic` stay off the road.
uniform float seconds=0.;
uniform float traffic=1.;
uniform float lamps=0.;
uniform float snow=0.;
uniform sampler2D road:filter_nearest,repeat_disable;
varying float glow;
varying float settle;

vec3 turn(vec3 p,float a){
	return vec3(p.x*cos(a)+p.z*sin(a),p.y,-p.x*sin(a)+p.z*cos(a));
}

vec2 spin(vec2 p,vec2 pivot,float a){
	vec2 q=p-pivot;
	return pivot+vec2(q.x*cos(a)-q.y*sin(a),q.x*sin(a)+q.y*cos(a));
}

vec3 along(int row,float n,float len,float s){
	float f=clamp(s,0.,len)/len*n;
	int i=int(min(floor(f),n-1.));
	vec3 a=texelFetch(road,ivec2(i,row),0).xyz;
	vec3 b=texelFetch(road,ivec2(i+1,row),0).xyz;
	return mix(a,b,f-float(i));
}

vec3 heading(int row,float n,float len,float s){
	vec3 d=along(row,n,len,s+.3)-along(row,n,len,s-.3);
	d.y=0.;
	return normalize(d+vec3(1e-5,0.,0.));
}

// Units of travel spent off the road at each end.
const float AWAY=4.;

// Position after d units of travel: out along one side, away, back along the
// other side, away again.
vec3 route(int row,float n,float len,float lane,float d){
	d=mod(d,2.*len+2.*AWAY);
	float s=d<len+AWAY?clamp(d,0.,len):clamp(2.*len+AWAY-d,0.,len);
	float side=d<len+AWAY?1.:-1.;
	vec3 h=heading(row,n,len,s);
	return along(row,n,len,s)+vec3(-h.z,0.,h.x)*lane*side;
}

// Whether the whole body is on the road: front short of the far end, tail
// clear of the near end.
float shown(float len,float body,float d){
	d=mod(d,2.*len+2.*AWAY);
	if(d<len+AWAY)return step(body,d)*step(d,len-.7);
	float s=2.*len+AWAY-d;
	return step(.7,s)*step(s,len-body);
}

void vertex(){
	float sz=MODEL_MATRIX[0].x;
	float n=MODEL_MATRIX[3].x;
	float lane=MODEL_MATRIX[1].x;
	float rank=MODEL_MATRIX[2].x;
	int row=int(INSTANCE_CUSTOM.x+.5);
	float len=INSTANCE_CUSTOM.y;
	float body=MODEL_MATRIX[0].z*sz;
	float travel=seconds*INSTANCE_CUSTOM.z+INSTANCE_CUSTOM.w*(2.*len+2.*AWAY);
	vec3 front=route(row,n,len,lane,travel);
	// The body follows its own track a little behind the front, so that it
	// follows the bends and pitches with the road.
	vec3 back=route(row,n,len,lane,travel-.9*sz);
	vec3 dir=front-back+vec3(1e-5,0.,0.);
	float facing=atan(-dir.z,dir.x);
	float pitch=atan(dir.y,length(dir.xz));
	int limb=int(round(UV2.x));
	vec3 v=VERTEX;
	if(limb>=1 && limb<=6){
		// A walking figure, the same stride as passengers.gdshader.
		float t=mod(travel*TAU/(.672*sz),TAU);
		float s=(limb%2==0)?1.:-1.;
		float phase=sin(t)*s;
		float swing=-.46*phase;
		float lift=-.54*max(0.,s*cos(t));
		if(limb<=4){
			if(limb>=3)v.xy=spin(v.xy,vec2(0.,.224),lift);
			v.xy=spin(v.xy,vec2(0.,.402),swing);
		}else v.xy=spin(v.xy,vec2(0.,.63),-swing*.92);
		v.y-=.018*(1.-cos(2.*t));
	}else if(limb==7){
		// Wheels roll about the axle stored in UV. Axle height is the radius.
		v.xy=spin(v.xy,UV,-travel/(UV.y*sz));
	}else if(limb>=9 && limb<=12){
		// Four-beat walk: near hind, near fore, off hind, off fore.
		float beat=limb==9?.25:(limb==10?.75:(limb==11?0.:.5));
		float t=travel*TAU/(.94*sz)+TAU*beat;
		bool fore=limb<=10;
		vec2 pivot=fore?vec2(.2,.63):vec2(-.33,.65);
		float reach=fore?.3:.26;
		v.xy=spin(v.xy,pivot,reach*sin(t));
		v.y+=.045*max(0.,cos(t))*clamp((pivot.y-VERTEX.y)/pivot.y,0.,1.);
	}
	float on_road=step(rank,traffic)*shown(len,body,travel);
	v.xy=spin(v.xy,vec2(0.),pitch);
	vec3 world=front+turn(v*sz*on_road,facing)-vec3(0.,1.-on_road,0.);
	VERTEX=(VIEW_MATRIX*vec4(world,1.)).xyz;
	vec3 nw=turn(vec3(spin(NORMAL.xy,vec2(0.),pitch),NORMAL.z),facing);
	NORMAL=normalize((VIEW_MATRIX*vec4(nw,0.)).xyz);
	glow=(abs(UV2.y*32.-10.)<.5)?lamps:0.;
	settle=snow*smoothstep(.55,.95,nw.y);
}

void fragment(){
	vec3 c=COLOR.rgb*1.13;
	c=mix(c,vec3(.80,.83,.86),settle*.75);
	ALBEDO=c;
	ROUGHNESS=.87;
	EMISSION=COLOR.rgb*glow*2.4;
}
