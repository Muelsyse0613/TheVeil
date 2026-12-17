// Printing order: sized stock, hillshade, an incomplete northern survey,
// province wash, engraved boundaries and lastly the railway overprint.
uniform sampler2D survey_index:filter_linear,repeat_disable;
uniform sampler2D survey_folds:filter_linear_mipmap,repeat_disable;
uniform sampler2D alignment:filter_linear,repeat_disable;
uniform sampler2D fibres:filter_linear_mipmap_anisotropic,repeat_enable;
uniform float contacted=0.;
uniform float chosen_area=0.;
uniform float hover_area=0.;
uniform float target_line=0.;
uniform vec2 restored=vec2(0.);
uniform float ink_visible=1.;
float thin(float x,float w){
	return 1.-smoothstep(.0,max(.0001,w),abs(x));
}
float hatch(float d,float w,float spread){
	float f=abs(fract(d+.5)-.5);
	return (1.-smoothstep(w-spread,w+spread,f))*(1.-smoothstep(.33,.69,spread));
}

vec3 print_chart(vec2 p,vec3 paint,float px){
	vec2 xy=((p/vec2(205.16,174.8)+.5)*vec2(1784.,1520.)+.5)/vec2(1785.,1521.);
	vec4 a=texture(survey_index,xy);
	vec4 slope=texture(survey_folds,xy);
	vec4 rail=texture(alignment,xy);
	vec3 paper=texture(fibres,p*.0107).rgb;
	vec3 cloud=texture(fibres,(p.yx+17.6)*.0045).rgb;
	float grain=paper.r-.52;
	float wet=cloud.g-.5;
	float coast=max(0.,a.a-.012);
	float level=a.b*16.-2.;
	float land=smoothstep(-.072,.014,level);
	float province=floor(a.r*6.375+.5);
	float edge=a.g*4.6;
	float outside=step(4.5,province);
	float active=float(province==chosen_area && province>.5);
	float moving=float(province==hover_area && province>.5);
	float tint=max(moving*.59,active)*ink_visible;
	float angle=dot(p,vec2(.834,.551));
	float dark=dot(paint,vec3(.24,.61,.15));
	float depth=clamp((1.0-slope.b)*1.74+.04,.0,1.);
	vec2 axis=(slope.rg-.5)*2.;
	float steep=length(axis);
	float peaks=smoothstep(1.23,3.2,level);
	float tone=smoothstep(.018,.39,dark);
	float iso=level*.962+paper.g*.058;
	float etching=hatch(iso,.029,min(.4,.42*fwidth(iso)+.028));
	float easy=hatch(angle*2.43+level*.295+.17*wet,.113,.054+px*1.8);
	float ribs=hatch((p.x*.76-p.y*.65)*2.84+level*.49,.102,.061+px*2.02);
	vec3 shadow=vec3(.020,.036,.04);
	vec3 cream=vec3(.581,.44,.274);
	// A light dry brush makes a common surface for rails, fields and rocky ledges.
	vec3 col=mix(paint,vec3(dark)*vec3(1.19,1.073,.89),.108);
	col*=mix(vec3(.91,1.,.95),vec3(1.11,1.025,.91),tone);
	col+=vec3(.007,.009,.009);
	col*=.988+grain*.175+wet*.148;
	col=mix(col,shadow,(easy*.138+etching*.268+ribs*steep*.117)*peaks*.96);
	// Etched shipping chart with near-shore soundings and two families of rhumb lines.
	vec2 bay=p-vec2(19.,42.);
	float alpha=atan(bay.y,bay.x);
	float r=length(bay);
	float compass=hatch(alpha*5.09296,.0018,min(.42,.006+px*3./max(.1,r)))*smoothstep(1.1,3.,r);
	float shore=hatch(coast*5.1+.022*grain,.047,.012+px*.301)*(1.-smoothstep(.43,.91,coast));
	float marine=max(hatch(p.x/10.,.0024,px*.068),hatch(p.y/10.,.0024,px*.068));
	float water=(1.-land)*smoothstep(.0,.067,coast);
	col+=water*vec3(.034,.043,.035)*(compass*.533+shore*.76+marine*.51);
	// Last surviving plate of the far bank. The terrain remains readable while
	// the unsigned rail line vanishes into dry crosshatching near the frontier.
	float spread=distance((p-vec2(17.72,-32.80))*vec2(.87,1.),vec2(0.));
	float tide=clamp(.245+spread*.0068+.056*grain+.042*wet,.21,.899);
	float developed=smoothstep(tide-.105,tide+.10,contacted);
	float unknown=outside*(1.-developed)*land;
	float rough=smoothstep(.0,.45,edge+.22*grain)*.36+.64;
	float paper_light=.972+grain*.247+wet*.29+.097*(cloud.b-.53);
	vec3 old=vec3(.542,.412,.256)*paper_light;
	float shade=clamp(dot(axis,vec2(.73,-.39))*.47+.46+depth*.29,.0,1.);
	float cut=clamp((.18+peaks*.63)*shade+(1.-slope.b)*.32,.05,.92);
	float weft=angle*1.314+.092*wet+.045*grain;
	float oblique=hatch(weft,.064,.033+px*.93);
	float striae=hatch(weft*2.+level*.18,.103,.056+px*1.73);
	float wash=clamp(.034+cut*.38+oblique*.229+striae*cut*.38+ribs*cut*.31+etching*(.141+.29*peaks),.02,.893);
	old=mix(old,vec3(.131,.079,.046),wash);
	old*=.95+.105*smoothstep(-.19,.33,wet);
	old=mix(old,vec3(.083,.117,.107),.71*(1.-smoothstep(.17,.54,level)));
	col=mix(col,old,unknown*rough);
	col+=vec3(.072,.051,.019)*outside*land*thin(tide-contacted,.066);
	// The annealed red edge on the international boundary is independent of
	// any economic agreement. A short edge wash keeps mountain labels legible.
	vec3 tint_color=mix(vec3(.68,.445,.164),vec3(.645,.251,.107),outside);
	col=mix(col,col*1.11+tint_color*.045,tint*land);
	float margin=.9+px*6.;
	float coast_ink=1.-smoothstep(.002,.029,coast);
	col=mix(col,shadow,shore*.073*water);
	float edge_gate=.028+.635*px+outside*.056+active*.04;
	float hem=1.-smoothstep(edge_gate,edge_gate+px*.876+.045,edge);
	float centre=1.-smoothstep(max(.001,edge_gate-.054),edge_gate+.147*px,edge);
	float border=land*ink_visible;
	float dashes=smoothstep(.19,.39,rail.a);
	float weight=(.45+.195*tint+.27*outside)*border;
	col=mix(col,shadow,hem*weight);
	col=mix(col,mix(vec3(.69,.528,.304),vec3(.392,.114,.042),outside),centre*weight*(.18+.82*max(dashes,outside)));
	col=mix(col,tint_color,thin(edge,margin)*(.096+.33*tint)*border);
	// Small-scale representation of the lines is registered to the actual meshes.
	float number=round(rail.b*6.);
	float highlight=float(number>.5 && abs(number-target_line)<.1);
	float ruined=(number==3.?1.-restored.x:(number==4.?1.-restored.y:0.));
	float wide=rail.r*1.6;
	float display=clamp(smoothstep(.012,.094,px)+highlight,.0,1.)*ink_visible;
	float radius=.039+px*(.75+.67*highlight);
	float shape=1.-smoothstep(radius*.51,radius+px*.33,wide);
	float rim=1.-smoothstep(radius+px*.19,radius+px*1.31,wide);
	float on=1.-ruined*(1.-smoothstep(.264,.527,rail.g));
	float bleed=thin(wide,.713+px*3.);
	vec3 shine=mix(vec3(.54,.36,.149),vec3(.182,.169,.137),ruined);
	shine=mix(shine,vec3(.987,.652,.142),highlight);
	// Broken lines are printed as interrupted charcoal and the open way as
	// a single bronze rule. The telegraph is a separate model of fine wire.
	float amount=mix(.87,.62,unknown);
	col=mix(col,shine,bleed*highlight*.45*display);
	col=mix(col,shadow,rim*display*amount*(.52+.39*on));
	col=mix(col,shine,shape*display*amount*on);
	return col;
}
