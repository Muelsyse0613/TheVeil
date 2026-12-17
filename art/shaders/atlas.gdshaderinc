// Continuous fields, sampled in metres on the same grid as the surveyor's sheet.
uniform sampler2D atlas_field: filter_linear_mipmap_anisotropic,repeat_disable;
uniform float season=0.;
uniform float chart_clock=0.;

vec2 chart_uv(vec2 g) {
	return ((g/vec2(205.16,174.8)+.5)*vec2(1784.,1520.)+.5)/vec2(1785.,1521.);
}

void continent(vec3 world, vec3 orig, inout vec3 col, inout vec3 emission, inout vec3 out_normal, inout float ambient) {
	vec2 p=world.xz;
	vec2 pt=chart_uv(p);
	vec4 atlas=texture(atlas_field,pt);
	vec2 v=(atlas.rg-.5)/.494;
	vec3 normal=vec3(v.x,sqrt(max(1.-dot(v,v),.013)),v.y);
	out_normal=normalize(mix(orig,normal,.82));
	float altitude=world.y;
	float slope=1.-out_normal.y;
	float wash=atlas.a;
	float broken=grain(p*.67+2.7);
	float lithology=grain(p*.163-7.3);
	float dry=grain(p*.073+21.34)*.56+grain(p*.227)*.44;
	vec3 moss=texture(material_color,vec3(p*.073,6.)).rgb;
	vec3 crag=texture(material_color,vec3((p+vec2(.16,-.48)*world.y)*.141,7.)).rgb;
	vec3 loam=texture(material_color,vec3(p*.214,11.)).rgb;
	float streak=texture(material_color,vec3((p+vec2(.96,-.18)*world.y)*vec2(.036,.178),7.)).g;
	float shrub=clamp(moss.g*1.12+loam.g*.63+.28*broken+.14*dry,.23,1.19);
	float rock=clamp((slope*2.48+.64*smoothstep(2.9,5.8,altitude))+broken*.35-.19,.0,1.);
	float blades=smoothstep(.07,.89,shrub);
	vec3 grass=mix(vec3(.063,.093,.053),vec3(.175,.146,.072),smoothstep(.028,.93,dry-.04*wash));
	grass=mix(grass,vec3(.073,.11,.103),smoothstep(.24,.98,wash+broken*.21)*.157);
	grass=mix( grass, grass*vec3(1.23,.88,.64), season);
	grass*=mix(.43,1.12,blades);
	float cold_cliff=smoothstep(.2,.73,lithology*.74+.33*broken+.21*wash);
	vec3 strata=mix(vec3(.245,.184,.136),vec3(.092,.107,.111),cold_cliff);
	strata*=vec3(.92,.95,.99)*clamp(.17+crag.g*1.46+.59*streak+.46*(atlas.b-.68),.32,1.73);
	vec3 stone=mix(strata,grass,(1.-smoothstep(1.52,4.7,altitude))*.24);
	col=mix(grass,stone,rock);
	// Fine scree and vegetation give the upper band an irregular tree line.
	float drift=broken*1.64+1.73*wash+lithology*1.15+crag.g*1.14;
	float scree=smoothstep(4.2,7.2,altitude+drift)*smoothstep(.17,.82,normal.y);
	col=mix(col,col*.57+vec3(.082,.076,.064)*clamp(1.37*streak+.42,.34,1.63),scree);
	float winter=smoothstep(9.38,11.06,altitude+drift+snow*1.32)*smoothstep(.21,.72,normal.y+.17*wash);
	float ice=texture(material_color,vec3(p*.154,9.)).g;
	col=mix(col,vec3(.52,.603,.66)*(.14+ice*.96),winter);
	float bank=1.-smoothstep(.03,.52,altitude+broken*.11);
	col=mix(col,vec3(.128,.117,.088)*(.41+loam.g*1.95),bank);
	ambient=clamp(.23+atlas.b*.96-.16*wash,.19,1.);
	float ridges=clamp(dot(out_normal,vec3(-.683,.574,.45))*.51+.64,.34,1.16);
	col*=ridges*(.021+1.32*atlas.b);
}
void channel(vec2 p,vec2 coords,inout vec3 col,inout vec3 emission){
	float speed=chart_clock*.13;
	float k=grain(vec2(coords.x*.68-speed,coords.y*6.14));
	float flow=grain(vec2(coords.x*2.26-speed*.73,coords.y*8.)+k*.62);
	float edge=abs(coords.y*2.-1.);
	float sandbar=smoothstep(.44,1.08,edge+k*.21);
	vec3 depth=mix(vec3(.015,.059,.066),vec3(.041,.117,.114),grain(p*.323)+flow*.18);
	col=mix(depth,vec3(.125,.167,.136),.73*sandbar);
	emission=vec3(.018,.043,.056)*(.61+flow*.52)+vec3(.145,.15,.126)*smoothstep(.74,1.,flow*.64+edge*.39);
}
