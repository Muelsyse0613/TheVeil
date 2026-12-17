shader_type spatial;
render_mode diffuse_burley,specular_disabled;
void vertex(){
	int limb=int(round(UV2.x));
	float t=INSTANCE_CUSTOM.x;
	float walking=INSTANCE_CUSTOM.y;
	float s=(limb%2==0)?1.:-1.;
	float phase=sin(t)*s;
	float swing=-.46*phase*walking;
	float lift=-.54*max(0.,s*cos(t))*walking;
	if(limb>0 && limb<=4){
		vec3 p=VERTEX;
		if(limb>=3){
			vec2 center=vec2(0.,.224);
			p.xy=center+mat2(vec2(cos(lift),sin(lift)),vec2(-sin(lift),cos(lift)))*(p.xy-center);
		}
		vec2 hip=vec2(0.,.402);
		p.xy=hip+mat2(vec2(cos(swing),sin(swing)),vec2(-sin(swing),cos(swing)))*(p.xy-hip);
		VERTEX.xy=p.xy;
	}else if(limb>4){
		swing=-swing*.92;
		vec2 pivot=vec2(0.,.63);
		VERTEX.xy=pivot+mat2(vec2(cos(swing),sin(swing)),vec2(-sin(swing),cos(swing)))*(VERTEX.xy-pivot);
	}
	VERTEX.y-=.018*walking*(1.-cos(2.*t));
}
void fragment(){
	ALBEDO=COLOR.rgb*1.13;
	ROUGHNESS=.89;
}
