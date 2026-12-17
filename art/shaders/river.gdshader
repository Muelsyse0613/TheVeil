shader_type spatial;
render_mode specular_schlick_ggx;
varying vec2 p;
uniform sampler2D reflected : source_color, filter_linear, repeat_disable;
uniform bool has_reflect=false;
uniform float flow=0.;
uniform float evening=0.;
uniform int quay=0;
uniform float gap=3.25;
uniform float lamps=0.;
uniform sampler2D lamplight:filter_linear_mipmap,repeat_disable;
uniform float cover=0.;
uniform float chart=0.;
uniform sampler2D atlas_areas:filter_linear_mipmap,repeat_disable;

float rnd(vec2 q) {
	vec3 a=fract(q.xyx*.1031);
	a+=dot(a,a.yzx+33.33);
	return fract((a.x+a.y)*a.z);
}
float noise(vec2 uv){
	vec2 f=fract(uv),i=floor(uv);
	f=f*f*(3.-2.*f);
	return mix(mix(rnd(i),rnd(i+vec2(1.,0)),f.x),mix(rnd(i+vec2(0.,1.)),rnd(i+vec2(1.)),f.x),f.y);
}
void vertex(){ p=(MODEL_MATRIX*vec4(VERTEX,1.)).xz; }
void fragment(){
	float t=flow*.32;
	float a=noise(p*vec2(.74,2.6)+vec2(t*.38,-t));
	float b=noise(p*vec2(1.2,7.3)+vec2(-t*.33,-t*.84)+a);
	float c=noise(p*vec2(1.9,13.)+vec2(t*.27,-t*.73)+b);
	float u=(b-.5)*1.2+(a-.5)*.62;
	float v=(c-.5)*.61-.35*u;
	vec3 sky=mix(vec3(.041,.126,.155),vec3(.016,.037,.061),evening);
	float glint=smoothstep(.7,.93,.28*a+.47*b+.25*c);
	if(chart<.5){
		// Short transverse ripples travel through the slower swell. Work
		// in metres to avoid stretching the ripples on a close camera.
		vec2 q=vec2(p.x+.17*p.y,p.y-.17*p.x);
		vec2 wind=vec2(.38,-.86)*t;
		float footprint=max(length(dFdx(p)),length(dFdy(p)));
		float fine=1.-smoothstep(.046,.14,footprint);
		float curl=noise(p*.82-wind);
		float wave=noise(q*vec2(2.44,7.62)+wind*1.47+vec2(curl,a))-.5;
		float crosswind=noise(vec2(q.x-.49*q.y,q.y+.49*q.x)*vec2(2.1,9.3)-vec2(t*.22,t*1.6)+vec2(wave,curl))-.5;
		float lace=noise(q*vec2(4.1,19.)+wind*2.1+vec2(a,crosswind))-.5;
		vec2 chop=vec2(crosswind*.82+(c-.5)*.45+wave*.34,wave*.83+crosswind*.32+lace*.41*fine);
		vec2 fall=vec2((a-.5)*.35+chop.x,(b-.5)*.29+chop.y);
		vec2 shift=vec2(.0071,.023)*fall;
		vec3 view=INV_VIEW_MATRIX[2].xyz;
		vec3 norm=normalize(vec3(.214*fall.x,1.,.185*fall.y));
		NORMAL=normalize((VIEW_MATRIX*vec4(norm,0.)).xyz);
		vec3 reflect_color=sky;
		if(has_reflect){
			vec3 image=texture(reflected,vec2(SCREEN_UV.x,1.-SCREEN_UV.y)+shift).rgb;
			reflect_color=mix(image,sky,.14+.08*wave);
		}
		float shore=4.;
		if(quay==1){
			float x=p.x-5.*sin(p.y*.11)*smoothstep(18.,45.,abs(p.y));
			shore=abs(abs(x)-5.57);
			shore+=smoothstep(17.,22.,abs(p.y-1.))*1.5;
		}
		if(quay==2)shore=abs(p.y-8.15);
		float bank=1.-smoothstep(.0,1.42,shore);
		float lap=(1.-smoothstep(.015,.12,abs(shore-.135-.085*sin(p.y*4.+t)-.169*wave)))*smoothstep(.2,.94,curl+crosswind*.53);
		float fresnel=.32+.23*smoothstep(.27,.78,1.-dot(view,norm));
		float crest=.4*wave+.33*crosswind+.24*lace*fine+.11*(a-.5);
		float broken=smoothstep(.193,.344,crest);
		float silver=smoothstep(.263,.398,crest);
		float shadow=1.-.46*bank;
		vec3 deep=mix(vec3(.007,.036,.042),vec3(.017,.084,.092),.43+.37*(curl-.5)+.22*chop.x);
		ALBEDO=deep*shadow;
		METALLIC=.17;
		ROUGHNESS=.368+.12*cover+.036*crosswind;
		SPECULAR=.32;
		float glow=0.;
		if(lamps>.04&&quay>0){
			// Project the virtual images of the actual quay lamps onto the
			// water. Ripples spread a reflected point into a broken column.
			vec2 mirror=p-view.xz*(gap/max(view.y,.14)+chop.y*3.)+chop*.98;
			vec2 offset=mirror/80.+.5;
			float lamp=texture(lamplight,offset).r;
			float path=texture(lamplight,offset+view.xz*(.028+.014*wave)).r;
			glow=lamps*lamps*(lamp*lamp+.38*path*path)*(.075+broken*.98+silver*1.18);
		}
		vec3 spec=vec3(.23,.28,.26)*(lap*.47+silver*.86+broken*.24);
		spec*=(1.-evening*.86)*(1.-cover*.61)*(.54+.63*curl);
		EMISSION=shadow*reflect_color*(fresnel+.15*chop.x)+sky*(.075+.076*crest)+spec+glow*vec3(1.,.497,.154);
	}
	if(chart>.5){
		vec2 xy=((p/vec2(205.16,174.8)+.5)*vec2(1784.,1520.)+.5)/vec2(1785.,1521.);
		float coast=texture(atlas_areas,xy).a;
		float heave=.017*a+.031*b+.019*c;
		float shelf=1.-smoothstep(.0,.56,coast+.083*noise(p*.75));
		float foam=1.-smoothstep(.04,.112,coast+heave);
		float tide=1.-smoothstep(.002,.015,abs(coast+heave+.033*sin(t)-.114));
		float breaker=(.37*foam+.24*tide)*(a*.37+b*.77);
		float chop=noise(p*.33)*.11+noise(p*.057)*.27+noise(p*vec2(.39,1.97))*.21+b*.17;
		ALBEDO=mix(vec3(.016,.054,.072),vec3(.054,.164,.148),shelf)*(.56+chop);
		ALBEDO=mix(ALBEDO,vec3(.149,.251,.236),breaker);
		EMISSION=vec3(.016,.046,.058)*(.34+u*.17+chop*.47)+vec3(.23,.28,.25)*breaker;
		ROUGHNESS=.54;
		METALLIC=.23;
		NORMAL=normalize((VIEW_MATRIX*vec4(.11*u,1.,.11*v,0.)).xyz);
	}
}
