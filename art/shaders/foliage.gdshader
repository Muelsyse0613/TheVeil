shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
uniform sampler2D growth:filter_linear_mipmap_anisotropic, repeat_disable;
uniform float autumn=0.;
uniform float leaf=0.53;
uniform float snow=0.;
uniform float phase=0.;
uniform vec3 fill_sky=vec3(0.);
uniform vec3 fill_ground=vec3(0.);
varying vec3 pos;
varying float seed;
varying vec3 up_normal;
varying flat int kind;

void vertex(){
	pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	up_normal=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	kind=int(round(UV2.y*32.));
	seed=fract(sin(dot(MODEL_MATRIX[3].xz,vec2(.21,.178)))*312.44);
	if(kind==14){
		float bend=1.-fract(UV.y*2.);
		float wind=phase*.86+seed*6.+pos.x*.3+pos.z*.18;
		VERTEX.x+=bend*(.012+.014*sin(wind*1.8+pos.y))*(.21+sin(wind));
	}
}

void fragment(){
	vec3 c=COLOR.rgb;
	ROUGHNESS=.96;
	if(kind==14){
		vec4 pattern=texture(growth,UV,-.46);
		bool pine=UV.x<.5 && UV.y<.5;
		bool shrub=UV.x>.5;
		float a=pattern.a;
		if(shrub){
			a*=smoothstep(.12,.34,leaf+pattern.b-.69);
			c=mix(c,vec3(.43,.114,.031)*(.73+seed*.69),autumn*(.84+seed*.15));
		}
		c*=.46+pattern.r*1.18;
		c*=mix(vec3(.7,.78,.91),vec3(1.21,1.08,.93),pattern.g);
		c*=.73+seed*.46;
		if(pine){
			c*=.74+.51*pattern.r;
			c*=mix(vec3(.78,.87,.98),vec3(1.17,1.08,.84),seed);
		}
		float cold=smoothstep(.66,1.13,snow*.89+pattern.b*.51+pattern.r*.11);
		c=mix(c,vec3(.57,.65,.72)*(.47+pattern.r*.71),cold);
		ALPHA=a;
		ALPHA_SCISSOR_THRESHOLD=pine?.31:.46;
		BACKLIGHT=c*.27;
	} else {
		ALPHA=1.;
		ALPHA_SCISSOR_THRESHOLD=.38;
	}
	ALBEDO=c;
	EMISSION=c*mix(fill_ground,fill_sky,smoothstep(-.55,.85,up_normal.y));
}
