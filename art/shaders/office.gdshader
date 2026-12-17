shader_type canvas_item;
render_mode unshaded;

// A light-sensitive draughting surface. Cloth and cartography are produced by
// tools/stationery.py and tools/cartography. Both use the same paper grain.
uniform bool academy=true;
uniform float aspect=1.6;
uniform bool still=false;

float grain(vec2 pos){
	vec3 s=fract(vec3(pos.xyx)*vec3(.1031,.1030,.0973));
	s+=dot(s,s.yzx+33.33);
	return fract((s.x+s.y)*s.z);
}
float ticks(vec2 q,float size,float w){
	vec2 n=abs(fract(q/size+.5)-.5)*size;
	return 1.-smoothstep(.03,w,min(n.x,n.y));
}
// Low frequency cloud in the negative space between the copper tracings.
float plume(vec2 p){
	vec2 i=floor(p);
	vec2 f=fract(p);
	f=f*f*(3.-2.*f);
	return mix(mix(grain(i),grain(i+vec2(1.,0.)),f.x),mix(grain(i+vec2(0.,1.)),grain(i+1.),f.x),f.y);
}
void fragment(){
	vec2 uv=UV-.5;
	vec2 q=uv*vec2(aspect,1.);
	vec2 px=q*900.;
	vec3 mat=texture(TEXTURE,academy?UV:uv*min(vec2(1.),vec2(aspect/1.58,1.58/aspect))+.5).rgb;
	float z=grain(floor(px*1.3))-.5;
	float side=smoothstep(.17,.55,abs(uv.x));
	float lum=dot(mat,vec3(.297,.622,.081));
	float v=clamp(1.02-dot(uv,uv)*1.77,.15,1.);
	vec3 tint;
	if(academy){
		vec2 ray=q+vec2(.19,-.28);
		float drift=still?0.:sin(TIME*.064)*.37;
		vec2 p=mat2(vec2(6.15,2.18),vec2(-2.6,4.6))*q+vec2(.545,drift);
		float smoke=plume(p)*.55+plume(2.46*p+drift)*.28+plume(5.4*p)*.17;
		float band=exp(-12.*pow(abs(q.x+q.y*.73+.21),2.0));
		tint=vec3(.028,.054,.068)+vec3(.176,.248,.311)*lum*.78;
		tint+=vec3(.135,.208,.24)*smoothstep(.16,.8,smoke)*(.26+.58*band);
		tint+=vec3(.105,.078,.01)*smoothstep(.12,.77,-q.x+q.y*.28)*smoke;
		tint+=vec3(.067,.124,.153)*pow(max(0.,1.-length(ray*vec2(1.,1.32))),3.);
		tint+=vec3(.014,.038,.049)*v;
		tint+=vec3(.067,.085,.085)*(ticks(px,120.,1.14)*.36+ticks(px,24.,.84)*.19);
		tint*=.71+.43*v;
	} else {
		tint=vec3(.029,.064,.078)+vec3(.139,.183,.189)*lum*(.38+.6*side);
		tint+=vec3(.033,.025,.013)*pow(max(0.,1.-length(q+vec2(.63,.15))),3.);
		tint*=.60+.45*v;
	}
	tint+=z*.024;
	COLOR=vec4(tint,1.);
}
