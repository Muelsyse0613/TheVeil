shader_type canvas_item;
render_mode unshaded;

// Light transmitted through the Academy's glass negatives. Focus is on the
// enamel index marks in front of the lens, with a haze along the glass edge.
uniform bool still=false;
uniform float aspect=1.6;
uniform float margin=.278;
uniform bool detailed=true;

float grain(vec2 p) {
	vec3 r=fract(p.xyx*vec3(.1031,.11369,.13787));
	r+=dot(r,r.yzx+19.19);
	return fract((r.x+r.y)*r.z);
}
float plume(vec2 p) {
	vec2 i=floor(p);
	vec2 f=fract(p);
	f=f*f*(3.-2.*f);
	return mix(mix(grain(i),grain(i+vec2(1.,0.)),f.x),mix(grain(i+vec2(0.,1.)),grain(i+1.),f.x),f.y);
}
// Sparse illuminated particles crossing a shaft of skylight. The cells
// translate with the particles, so they never pop across cell boundaries.
float specks(vec2 uv, float t){
	vec2 spot=uv*13.+vec2(t*.103,t*-.074);
	vec2 cell=floor(spot);
	float seed=grain(cell+1.);
	vec2 center=.21+.56*vec2(grain(cell),grain(cell+7.91));
	center.x+=.124*sin(t*.39+seed*51.);
	float fall=length(fract(spot)-center);
	float r=.013+.039*seed*seed;
	float intensity=.61+.39*cos(t*.57+seed*61.);
	return intensity*(1.-smoothstep(.0,r,fall));
}
void fragment(){
	vec2 p=UV-.5;
	vec2 paper=p*vec2(aspect,1.);
	float tr=still?0.:sin(TIME*.072)*.12;
	float src=TEXTURE_PIXEL_SIZE.y/TEXTURE_PIXEL_SIZE.x;
	vec2 scale=min(vec2(1.),vec2(aspect/src,src/aspect));
	// Keep the objective and its rim clear of the last research milestone.
	vec2 st=(p*scale+.5)*.907+vec2(.010,.087);
	vec2 dx=vec2(1./(900.*aspect),1./900.)*scale;
	float lod=max(.15,log2(dx.y/TEXTURE_PIXEL_SIZE.y)+1.55);
	vec3 negative=textureLod(TEXTURE,st,lod).rgb*.33;
	vec2 o=vec2(.888,.48)*dx*2.7;
	vec2 j=vec2(-.48,.888)*dx*2.7;
	negative+=(textureLod(TEXTURE,st-o,lod).rgb+textureLod(TEXTURE,st+o,lod).rgb+
		textureLod(TEXTURE,st-j,lod).rgb+textureLod(TEXTURE,st+j,lod).rgb)*.1675;
	float light=dot(negative,vec3(.299,.587,.114));
	vec2 q=vec2(paper.x+paper.y*.53,paper.y-.36*paper.x);
	float haze=plume(q*4.-tr)*.5+plume(q*12.+tr)*.25+plume(q*36.-tr)*.14+plume(q*81.)*.077+plume(q*181.)*.033;
	vec3 room=mix(vec3(light),negative,.68)*vec3(.91,.94,.96);
	room=(room-vec3(.08))*1.05+vec3(.066,.087,.122);
	float d=length((UV-vec2(.67,.23))*vec2(1.65,.97));
	float light_beam=(1.-smoothstep(.17,.71,abs(q.x+.13-q.y*.2-.23)))*(1.-smoothstep(.05,.88,UV.y));
	vec3 tint=room*(.74-.3*smoothstep(.15,.87,d));
	tint+=vec3(.12,.16,.19)*haze*(.39+.8*light_beam);
	tint+=vec3(.213,.266,.316)*smoothstep(.3,.8,haze)*light_beam;
	if (light_beam>.1 && UV.x>.26){
		float shaft=smoothstep(.1,.92,light_beam)*smoothstep(.26,.47,UV.x);
		tint+=vec3(.26,.27,.279)*shaft*specks(paper,still?0.:TIME);
	}
	float left=detailed?1.-smoothstep(margin-.109,margin+.105,UV.x):0.;
	tint=mix(tint,tint*.195+vec3(.018,.021,.028),left);
	float edges=smoothstep(.31,.558,abs(p.y));
	tint*=1.-edges*.68;
	tint*=.57+.43*smoothstep(.028,.19,UV.y);
	tint+=vec3(.071,.034,.006)*exp(-15.*dot(q+vec2(.39,.06),q+vec2(.39,.06)));
	vec2 close=abs(p*2.);
	float fog=smoothstep(.813,1.1,max(close.x,close.y)+haze*.09-.04);
	float ash=pow(max(0.,haze),1.8)*fog;
	tint+=vec3(.485,.516,.573)*ash*(.18+UV.x*.34+(1.-UV.y)*.32);
	tint+=vec3(.1,.141,.167)*fog*.31;
	tint+=(grain(floor(paper*1390.))-.5)*.024;
	COLOR=vec4(max(vec3(.009),tint),1.);
}
