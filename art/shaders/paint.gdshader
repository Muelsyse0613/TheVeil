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
	else if(k==19 || (k==27 && UV2.x>.035 && UV2.x<.93)){layer=8; repeat_size=1.8;mean=.52;bump=.98;amount=1.;}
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
	// Pane size on screen, taken before any branch. Under about four pixels a
	// pane shows only the average of its room and curtains.
	float pane_far=smoothstep(.2,.3,max(fwidth(UV.x),fwidth(UV.y)));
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
		if (layer==8) relief.xy=vec2(.5)+clamp((detail.xy-vec2(.7212,.7189))*1.4,vec2(-.25),vec2(.25));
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
			vec4 w=texture(wear,(pos.xz-wear_rect.xy)/wear_rect.zw);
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
			// Scree. Spalls and grit gather round the foot of boulders.
			float rubble=smoothstep(.1,.5,w.a+(nz-.5)*.42);
			vec3 grit=mix(verge_tint*1.12,vec3(.19,.18,.165),.5)*(.66+.62*grain(pos.xz*9.3));
			c=mix(c,grit,rubble*.62);
			rough=mix(rough,.88,rubble);
		}
		if(layer==8 && UV2.x>.035 && UV2.x<.93){
			// Ruts follow surveyed curves. Dust pockets bury sections of the
			// grooves, groundcover reaches into the shoulders and the centre.
			float lane=(UV2.x-.48)/.41;
			float low=grain(pos.xz*1.63);
			float grit=grain(pos.xz*7.9);
			float chip=grain(pos.xz*21.8);
			float wobble=(low-.5)*.17+(grit-.5)*.088+(chip-.5)*.053;
			float s=abs(lane+wobble);
			float pressure=.12+.88*smoothstep(.18,.76,grain(pos.xz*.88+4.7)+wobble*2.);
			float rut=(1.-smoothstep(.036,.149,abs(s-.55)))*pressure;
			float verge=smoothstep(.56,.92,s+wobble*1.76+(chip-.5)*.38);
			float crown=(1.-smoothstep(.04,.43,s))*smoothstep(.26,.76,low+(grit-.5)*.89+(chip-.5)*.74);
			float sprouts=clamp(verge+.75*crown,0.,1.);
			vec3 base=verge_tint*vec3(.615,.574,.412);
			vec3 mud=base*(.29+.38*low+.69*grit+.59*chip)*(.71+.54*grey/.52);
			vec3 stalks=texture(material_color,vec3(pos.xz/9.5,6.)).rgb;
			vec3 grass=mix(vec3(.034,.031,.016),vec3(.109,.109,.044),grit)*(.46+.88*chip)*mix(.39,1.63,stalks.g/.73);
			grass*=mix(vec3(1.),vec3(1.35,.77,.51),autumn);
			grass=mix(grass,base,.57*wilt);
			c=mix(mud,c,.147);
			c=mix(c,grass,sprouts*.91);
			// Return to the colour of the baked earth at the feather edge.
			float trim=smoothstep(.735,1.018,abs(lane)+(grit-.5)*.23);
			vec3 skirt=base*vec3(.94,1.037,.92)*(.56+.86*grit+.32*chip);
			c=mix(c,skirt,trim*.87);
			c*=1.-rut*(.483+wet*.213);
			rough=mix(rough,.73-.39*wet,rut);
			trod=max(trod,clamp(.2+.81*rut-.31*sprouts,0.,1.));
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
		if((k==18||k==28) && up>.2){
			// Slate and shingle courses from the roof's own metre coordinates
			// (u along the ridge, v down the slope). Staggered units, a shadow
			// line under each course, per-unit tone. Fades before it can shimmer.
			float course=k==18?.19:.145;
			float unit_w=k==18?.27:.17;
			vec2 ru=UV/repeat_size*repeat_size;
			float row=floor(ru.y/course);
			float fy=fract(ru.y/course);
			float fx=fract(ru.x/unit_w+.5*mod(row,2.));
			float id=hash(vec2(row,floor(ru.x/unit_w+.5*mod(row,2.)))+house*17.3);
			float fade=1.-smoothstep(.22,.55,fwidth(ru.y/course));
			float lap=smoothstep(.7,1.,fy);
			float joint=smoothstep(.88,1.,abs(fx*2.-1.));
			float tone=.84+.3*id;
			c*=mix(1.,tone*(1.-lap*.38)*(1.-joint*.3),fade);
			rough=mix(rough,rough+.1*(id-.5),fade);
		}
		if(k==5 && up>.2){
			// Standing seams on sheet roofs, highlit on one flank.
			float s=fract(UV.x/.43);
			float fade=1.-smoothstep(.25,.6,fwidth(UV.x/.43));
			float seam=smoothstep(.9,.94,s)-smoothstep(.96,1.,s);
			float lee=smoothstep(.96,1.,s)*(1.-smoothstep(0.,.05,s));
			float sheet=.93+.12*hash(vec2(floor(UV.x/.43),floor(UV.y/2.4))+house*5.);
			c*=mix(1.,sheet*(1.+seam*.32)*(1.-lee*.3),fade);
		}
		if((k==18||k==28||k==5) && up>.2){
			// Runoff streaks down the slope and lichen patches. Darken only.
			vec3 ridge=normalize(cross(vec3(0.,1.,0.),norm)+vec3(1e-4));
			float along=dot(pos,ridge);
			float runoff=grain(vec2(along*5.3,pos.y*.7));
			float lichen=grain(pos.xz*.8+pos.y)*grain(pos.xz*2.3+7.1);
			c*=1.-.1*smoothstep(.45,.9,runoff);
			c=mix(c,c*vec3(.86,.9,.8),smoothstep(.25,.6,lichen)*.32*(1.-snow));
		}
		if((k==7||k==22||k==17||k==16) && up<.3){
			// Rain runs on walls, stretched vertically.
			vec3 course=normalize(cross(vec3(0.,1.,0.),norm)+vec3(1e-4));
			float along=dot(pos,course);
			float run=grain(vec2(along*4.1,pos.y*.45))*grain(vec2(along*9.7,pos.y*.9+3.));
			c*=1.-.13*smoothstep(.2,.6,run);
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
	if (k==2 || k==10 || ((k==1 || k==26) && chart)){
		// Beacons, lamps, and the national chart's miniature glazing as before.
		float light=k==1?smoothstep(lamp_rand*.61,lamp_rand*.61+.39,lamps):lamps;
		if(k==2)light=.61+.39*lamps;
		if(k==10)light=smoothstep(.08,.55,lamps);
		if(k==26)light=0.;
		vec3 reflection=mix(vec3(.018,.028,.031),vec3(.10,.162,.175),smoothstep(.09,.85,fract(UV.y*1.24)));
		c=mix(reflection,c*.66+vec3(.10,.04,.02),light);
		extra=(k==2?c:vec3(1.,.45,.116))*light*(k==10?3.45:(k==2?.92:1.03));
		metalness=.22;
		rough=.22;
	}
	if ((k==1 || k==26) && !chart){
		// Panes. UV is 0-1 across each pane (u right, v down), set by forge.py.
		vec2 q=UV;
		float r=lamp_rand;
		float edge=min(min(q.x,1.-q.x),min(q.y,1.-q.y));
		float bead=1.-smoothstep(.035,.07,edge);
		bool roof=abs(norm.y)>.5;
		// Occupied rooms light up through the evening, some stay dark all night.
		float light=k==1?smoothstep(r*.61,r*.61+.39,lamps)*step(.1,fract(r*5.71)):0.;
		vec3 room;
		vec3 glow;
		// Average room for small panes: papered walls, part curtained, lamp lit.
		vec3 lamp_far=mix(vec3(1.,.44,.12),vec3(1.,.64,.3),fract(r*3.7))*(.85+.6*fract(r*11.3));
		vec3 paper_far=mix(mix(vec3(.30,.22,.12),vec3(.13,.19,.14),step(.5,fract(r*3.1))),vec3(.32,.28,.22),step(.72,fract(r*7.9)));
		if(roof){
			room=vec3(.03,.035,.04);
			glow=c*.6;
		}else if(pane_far>.999){
			room=paper_far*.45;
			glow=lamp_far*(paper_far*2.+.42)*.9;
		}else{
			// A small room behind the glass, seen through the pane at this angle.
			vec3 tn=normalize(cross(vec3(0.,1.,0.),norm)+vec3(1e-4));
			vec3 dn=cross(tn,norm);
			vec3 ray=-(INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz;
			vec3 d=vec3(dot(ray,tn)/.5,dot(ray,dn)/.7,max(.05,-dot(ray,norm))/.5);
			float deep=2.2;
			float t_back=deep/d.z;
			float t_side=d.x>0.?(1.5-q.x)/d.x:(q.x+.5)/max(1e-4,-d.x);
			float t_low=d.y>0.?(1.15-q.y)/d.y:(q.y+.6)/max(1e-4,-d.y);
			float t=min(t_back,min(t_side,t_low));
			vec2 hit=q+d.xy*t;
			vec3 paper=mix(mix(vec3(.30,.22,.12),vec3(.13,.19,.14),step(.5,fract(r*3.1))),vec3(.32,.28,.22),step(.72,fract(r*7.9)));
			vec3 boards=vec3(.16,.09,.05)*(.8+.4*grain(hit*vec2(2.,14.)));
			room=paper*(.82+.18*sin(hit.x*31.+r*9.));
			if(t==t_side)room=paper*.62;
			if(t==t_low)room=d.y>0.?boards:paper*1.08;
			// Furniture against the back wall.
			if(t==t_back && hit.y>.62 && abs(hit.x-.5+fract(r*2.3)-.5)<.42)room=vec3(.07,.045,.03);
			room*=exp(-t*.28);
			// Lamp in the middle of the room.
			// Lamp of this room: deep oil-lamp orange to paler gas light.
			vec3 lamp=mix(vec3(1.,.44,.12),vec3(1.,.64,.3),fract(r*3.7))*(.85+.6*fract(r*11.3));
			float near=.5+.8/(1.+dot(hit-vec2(.5,.45),hit-vec2(.5,.45))*1.4);
			glow=lamp*(room/max(exp(-t*.28),.2)*2.4+.42)*near;
			// Curtains, drawn to a different width in each window.
			// Drawn fabric sits just inside the wall. The tied middle bows
			// away from the opening. Keep its apparent position when orbiting.
			vec2 rail=q+d.xy*(.093/d.z);
			float width=mix(.077,.39,fract(r*7.3))*(.66+1.26*abs(rail.y-.65));
			float drape=1.-smoothstep(width-.025,width+.025,min(rail.x,1.-rail.x));
			vec3 cloth=fract(r*17.)<.25?vec3(.26,.045,.035):(fract(r*17.)<.5?vec3(.05,.11,.065):(fract(r*17.)<.75?vec3(.42,.34,.22):vec3(.06,.075,.14)));
			cloth*=.77+.23*cos(rail.x*61.+r*20.+rail.y*1.2);
			float sheer=step(.82,fract(r*13.1))*.55;
			room=mix(room,cloth,max(clamp(drape,0.,1.),sheer));
			// Drawn curtains glow with the lamp behind them.
			glow=mix(glow,lamp*(.27+cloth*1.97),max(clamp(drape,0.,1.),sheer));
			// Calico roller blinds and turned wooden hems sit behind the
			// mullions. Their heights and oil lamps belong to a single room.
			float rolled=fract(r*19.61);
			float bottom=.046+smoothstep(.38,1.,rolled)*.63;
			float blind=1.-smoothstep(bottom-.014,bottom+.013,rail.y);
			float hem=1.-smoothstep(.012,.031,abs(rail.y-bottom));
			vec3 linen=mix(vec3(.235,.167,.109),vec3(.36,.348,.294),fract(r*4.41));
			linen*=.84+.23*rail.y+.16*grain(rail*9.);
			room=mix(room,linen,blind);
			glow=mix(glow,lamp*(linen+.25),blind);
			float transom=1.-.63*hem-.23*(1.-smoothstep(0.,.13,edge));
			vec2 lamp_pos=vec2(.23+.52*fract(r*13.4),.19+fract(r*5.2)*.58);
			vec2 delta=rail-lamp_pos;
			float oil=(1.-max(drape,blind))/(1.+dot(delta,delta)*35.);
			room*=transom;
			glow=glow*(.66+.56*oil)*transom+lamp*oil*.27;
			room=mix(room,paper_far*.45,pane_far);
			glow=mix(glow,lamp_far*(paper_far*2.+.42)*.9,pane_far);
		}
		// Sky in the glass. Brighter towards the top of each pane.
		vec3 sky=mix(fill_ground*.9+vec3(.015),fill_sky*1.6+vec3(.02,.03,.035),smoothstep(.95,.05,q.y));
		vec3 facing=(INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz;
		float glancing=pow(1.-clamp(abs(dot(facing,norm)),0.,1.),3.);
		float fres=roof?.55:mix(.213+.29*glancing,.38,pane_far);
		c=mix(room*(.505-.085*pane_far),sky,fres);
		// A lit room also warms the glass itself, so half-lit rooms at dusk
		// still read as lit from a distance.
		c=mix(c,min(glow*.5,vec3(1.)),light*.85);
		c=mix(c,vec3(.03,.035,.032),bead);
		extra=glow*light*(1.-bead)*1.2;
		metalness=0.;
		rough=roof?.4:.16;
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
		// Drifts lie deeper on lee slopes of roofs and banks.
		float lee=.5+.5*dot(normalize(norm.xz+vec2(1e-4)),vec2(.6,.8));
		mask=clamp(mask*mix(.8,1.14,lee),0.,1.);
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
		extra+=ALBEDO*hemi*occ*(1.-metalness*.7)*.44;
	}
	ROUGHNESS=rough;
	METALLIC=metalness;
	// Panes keep a narrower highlight. Flat sun-facing roof lights no longer
	// turn into white plates.
	if((k==1||k==26) && !chart)SPECULAR=abs(norm.y)>.5?.18:.4;
	AO=occ;
	EMISSION=extra;
}
