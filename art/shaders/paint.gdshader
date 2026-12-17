shader_type spatial;
render_mode specular_schlick_ggx, diffuse_burley;

uniform sampler2DArray material_color : filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2DArray surface : filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D lamplight:filter_linear_mipmap,repeat_disable;
uniform float lamps : hint_range(0.,1.)=.27;
uniform float snow : hint_range(0.,1.)=0.;
uniform float autumn : hint_range(0.,1.)=0.;
uniform float wilt : hint_range(0.,1.)=0.;
uniform float wet : hint_range(0.,1.)=.24;
uniform bool chart=false;
uniform vec3 fill_sky=vec3(0.);
uniform vec3 fill_ground=vec3(0.);
// Ground wear baked by tools/wear.gd. R road verge, G lot skirt, B trodden.
uniform sampler2D wear:filter_linear,repeat_disable;
uniform vec4 wear_rect=vec4(-88.,-88.,176.,176.);
uniform bool has_wear=false;
// Local soil and ledge growth. District palettes override these.
uniform vec3 verge_tint=vec3(.205,.168,.124);
uniform vec3 ledge_tint=vec3(.118,.132,.062);
#include "res://art/shaders/rolling.gdshaderinc"
varying vec3 pos;
varying vec3 norm;
varying flat int tint_id;
varying flat int layer;
varying flat float repeat_size;
varying flat float amount;
varying flat float mean;
varying flat float bump;
varying flat float metal;
varying flat float lamp_rand;
varying flat float house;

float hash(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx)*.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x+p3.y)*p3.z);
}
float grain(vec2 p){
	vec2 f=fract(p);
	f=f*f*(3.-2.*f);
	p=floor(p);
	return mix(mix(hash(p),hash(p+vec2(1,0)),f.x),mix(hash(p+vec2(0,1)),hash(p+vec2(1)),f.x),f.y);
}
#include "res://art/shaders/atlas.gdshaderinc"
void vertex(){
	if(UV2.x>=.98 && int(round(UV2.y*32.))!=1){roll_train(VERTEX,NORMAL,TANGENT,BINORMAL,UV2.x);}
	pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	norm=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	tint_id=int(round(UV2.y*32.));
	int k=tint_id;
	layer=-1;
	mean=.5;
	repeat_size=1.;
	amount=.78;
	bump=.65;
	metal=0.;
	house=hash(MODEL_MATRIX[3].xz+vec2(2.65,13.1));
	lamp_rand=fract(UV2.x+hash(MODEL_MATRIX[3].xz));
	if (k==7){layer=0; repeat_size=1.96;mean=.32;bump=1.18;amount=.95;}
	else if (k==8){layer=1;repeat_size=1.97;mean=.55;bump=1.08;}
	else if (k==5){layer=2;repeat_size=1.93; mean=.277; amount=.50;metal=.39;bump=.5;}
	else if (k==18||k==28){layer=3;repeat_size=1.96;mean=.54;bump=1.;amount=1.;}
	else if (k==16){layer=4;repeat_size=1.53;mean=.27;bump=.86;}
	else if (k==17||k==15){layer=5;repeat_size=1.48;mean=.408;bump=1.21;}
	else if(k==3 || k==12){layer=6;repeat_size=9.5;mean=.37;amount=.92;bump=1.07;}
	else if(k==20){layer=7; repeat_size=4.1;mean=.431;bump=1.29;}
	else if(k==19){layer=8; repeat_size=1.8;mean=.52;bump=.98;amount=1.;}
	else if(k==9||k==6||k==23||k==29||k==24){
		layer=10;repeat_size=2.26;mean=.27;metal=(k==6?.72:.48);
		amount=(k==6 || k==23?.14:(k==29?.59:.34));bump=amount;
	}
	else if(k==27){layer=11;repeat_size=2.43;mean=.31;bump=.91;}
	else if(k==21){layer=12;repeat_size=1.65;mean=.34;bump=1.03;}
	else if(k==22){layer=13;repeat_size=2.32;mean=.69;amount=.96;}
}
void fragment(){
	int k=tint_id;
	vec3 c=COLOR.rgb;
	float up=max(0.,norm.y);
	vec2 uv=UV/repeat_size;
	vec3 extra=vec3(0.);
	float occ=1.;
	float rough=.84;
	float metalness=metal;
	vec3 relief=vec3(.5,.5,1.);
	float depth=0.;
	float trod=0.;
	vec3 n=norm;
	if(chart && k==30){
		continent(pos,norm,c,extra,n,occ);
		rough=.94;
	}else if(chart && k==31){
		channel(pos.xz,UV,c,extra);
		rough=.43;
		metalness=.13;
	}else if(chart && k==12){
		vec3 farm=texture(material_color,vec3(pos.xz*.39,6.)).rgb;
		c*=clamp(.36+farm.g*1.42+grain(pos.xz*2.)*.17,.38,1.29);
	}
	if(layer>=0 && !chart){
		vec3 raw=texture(material_color,vec3(uv,float(layer))).rgb;
		vec4 detail=texture(surface,vec3(uv,float(layer)));
		float grey=dot(raw,vec3(.26,.62,.12));
		vec3 albedo=mix(vec3(grey),raw,(k==3?.13:(k==7?.38:.22)));
		vec3 factor=pow(max(albedo/mean,vec3(.004)),vec3(2.06));
		occ=clamp(detail.b,.06,1.);
		c*=mix(vec3(1.),min(factor,vec3(3.65)),amount)*mix(.39,1.,occ);
		rough=mix(.76,detail.a,.86);
		relief=vec3(detail.xy,1.);
		// Only the gravel source has biased tangent channels. Recenter at
		// its measured mean before wet lighting magnifies the road normal.
		if (k==19) relief.xy=vec2(.5)+clamp((detail.xy-vec2(.7212,.7189))*1.4,vec2(-.25),vec2(.25));
		depth=bump;
		if (k==8||k==17||k==19||k==15){
			float damp=wet*smoothstep(.23,.67,grain(pos.xz*.56));
			c*=1.-damp*.48;
			rough=mix(rough,.3,damp);
		}
		if (k==6||k==9||k==5||k==23||k==24||k==29){
			float corrode=smoothstep(.42,.68,raw.x-raw.b*.4);
			c=mix(c,vec3(.22,.083,.038),corrode*amount*.85);
			c*=1.13;
			rough=clamp(rough*(k==6?.49:.73),.2,.84);
		}
		if (k==3 || k==12){
			float variation=grain(pos.xz*.24);
			vec3 grass=mix(vec3(.64,.83,.77),vec3(1.16,.98,.74),variation);
			c*=grass*mix(vec3(1.),vec3(1.4,.79,.55),autumn);
			if(k==12)c=mix(c,vec3(.112,.072,.044),wilt*.74);
		}
		if(has_wear && (k==3||k==27) && up>.35){
			// One sample, grass and soil only (crops are tended to the edge).
			// Dirt verges beside roads, a darker lot skirt around standing
			// buildings and dulled grass where people walk.
			vec3 w=texture(wear,(pos.xz-wear_rect.xy)/wear_rect.zw).rgb;
			float nz=grain(pos.xz*1.9)*.62+grain(pos.xz*6.1)*.38;
			float verge=smoothstep(.22,.74,w.r*1.2+(nz-.5)*.5);
			float skirt=smoothstep(.08,.7,w.g*1.2+(nz-.5)*.45);
			float worn=smoothstep(.05,.5,w.b+(nz-.5)*.3);
			vec3 earth=verge_tint*(.82+.36*nz);
			c=mix(c,earth,verge*.66);
			c=mix(c,earth*.85,skirt*.22);
			c*=1.-skirt*.16;
			c=mix(c,c*vec3(.93,.89,.83),worn*.5);
			rough=mix(rough,.9,verge);
			trod=max(verge,skirt*.6);
		}
		if(k==20){
			// Strata on steep faces, soil and moss settling on ledges.
			float nz=grain(pos.xz*.9+pos.y*.5);
			float band=sin(pos.y*5.3+grain(pos.xz*.21)*6.)*.5+.5;
			c*=mix(1.,.87+.19*band,1.-up);
			float ledge=smoothstep(.62,.88,up+(nz-.5)*.26);
			vec3 moss=mix(ledge_tint,vec3(.19,.142,.075),autumn*.7)*(.8+.4*nz);
			c=mix(c,moss,ledge*.68*(1.-wilt*.5));
		}
		if(k==18||k==28){
			// Slate lots, soot and damp valleys break up identical roof pitches.
			float patina=grain(pos.xz*vec2(.96,.74)+pos.y*.21);
			c*=mix(vec3(.74,.80,.84),vec3(1.22,1.18,1.07),house)*(.77+.39*patina);
			rough=clamp(rough*.81+.12*patina,.38,.85);
		}
		if(k==7)c*=mix(vec3(.92,.87,.80),vec3(1.05,1.08,1.13),house);
		if(k==7||k==17||k==22){
			float m=grain(pos.xz*1.2+pos.y*.31);
			c*=mix(.73,1.06,m)*(.63+.37*smoothstep(0.,.91,pos.y));
		}
	}
	if(k==25){
		vec3 coat=texture(material_color,vec3(UV*.46,10.)).rgb;
		c*=.89+coat.r*.43;
		rough=.32+coat.g*.22;
		metalness=.26;
	}
	if(k==11){
		rough=.24;
		metalness=.08;
		c*=.94;
		extra=vec3(.021,.036,.043)*(1.-lamps*.73);
	}
	if (k==1 || k==2 || k==10 || k==26){
		float light=k==1?smoothstep(lamp_rand*.61,lamp_rand*.61+.39,lamps):lamps;
		if(k==2)light=.61+.39*lamps;
		if(k==10)light=smoothstep(.08,.55,lamps);
		if(k==26)light=0.;
		vec3 reflection=mix(vec3(.018,.028,.031),vec3(.10,.162,.175),smoothstep(.09,.85,fract(UV.y*1.24)));
		vec3 glass=mix(reflection,c*.66+vec3(.10,.04,.02),light);
		c=glass;
		extra=(k==2?c:vec3(1.,.45,.116))*light*(k==10?3.45:(k==2?.92:1.03));
		metalness=.22;
		rough=.22;
	}
	if(snow>.01 && up>.11 && !chart && k!=10 && k!=2 && k!=1){
		vec2 su=pos.xz*.37+pos.y*.14;
		float f=grain(pos.xz*1.66)*.53+grain(pos.xz*.47)*.47;
		float mask=smoothstep(.7,.87,snow*.84+f*.59)*smoothstep(.18,.76,up+f*.09);
		// Trodden verges turn to slush and bare earth first.
		mask*=1.-trod*.58;
		if(has_wear && (k==8||k==19||k==17||k==15)){
			// Streets are kept open. Wheel lanes and footways show wet setts
			// through packed snow, the margins stay white.
			float lane=texture(wear,(pos.xz-wear_rect.xy)/wear_rect.zw).r;
			float clear=smoothstep(.55,.95,lane+(f-.5)*.35);
			mask*=1.-clear*.62;
			c*=1.-clear*snow*.16;
			rough=mix(rough,.35,clear*snow*.6);
		}
		vec3 cover=texture(material_color,vec3(su,9.)).rgb;
		c=mix(c,vec3(.93,.994,1.04)*cover,mask);
		rough=mix(rough,.88,mask);
		metalness*=1.-mask;
		depth*=1.-mask*.68;
	}
	if(!chart && lamps>.035 && pos.y<3.1 && up>-.2){
		float pool=texture(lamplight,pos.xz/80.+.5).r;
		extra+=pool*c*vec3(2.41,1.14,.35)*lamps*lamps*(1.-smoothstep(.15,2.6,pos.y));
	}
	if(chart && k==30){
		NORMAL_MAP=relief;
		NORMAL_MAP_DEPTH=0.;
		NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
	} else {
		NORMAL_MAP=relief;
		NORMAL_MAP_DEPTH=depth;
	}
	ALBEDO=clamp(c,vec3(.004),vec3(1.));
	if(!chart){
		// Hemispheric fill. Sky on roofs, ground bounce under eaves.
		vec3 hemi=mix(fill_ground,fill_sky,smoothstep(-.55,.85,norm.y));
		EMISSION+=ALBEDO*hemi*occ*(1.-metalness*.7);
	}
	ROUGHNESS=rough;
	METALLIC=metalness;
	AO=occ;
	EMISSION=extra;
}
