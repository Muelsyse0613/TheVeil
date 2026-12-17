shader_type canvas_item;
render_mode unshaded,blend_disabled;

uniform sampler2D world : source_color,filter_linear_mipmap,repeat_disable;
uniform sampler2D close : source_color,filter_linear_mipmap,repeat_disable;
uniform sampler2D coast : filter_linear,repeat_disable;
uniform sampler2D territory : filter_nearest,repeat_disable;
uniform sampler2D cloth : filter_linear_mipmap,repeat_enable;
uniform vec4 lens;
uniform float zoom;
uniform vec4 sectors[13];
uniform vec2 centres[13];

const vec3 ink = vec3(.115,.133,.121);
const vec3 ivory = vec3(.941,.862,.679);

// Paper is registered to the chart, not the screen, so the engraved and
// washed plates cannot slide out from under one another during a pinch.
float ruled(vec2 p,float freq,float weight){
    float t=dot(p,vec2(.74,.672))*freq;
    float a=max(.016,fwidth(t)*.6);
    return (1.-smoothstep(weight-a,weight+a,abs(fract(t)-.5)))*(1.-smoothstep(.34,.85,a));
}
float crease(float d,float w){
    float k=d/w;
    return .027*exp(-abs(k)*.31)*sin(k*1.77)-.053*exp(-abs(k)*2.33);
}
float field(vec2 p,vec2 origin,vec2 span) {
    vec2 z = min(p-origin,origin+span-p);
    return min(z.x,z.y);
}

void fragment(){
    vec2 p = lens.xy + UV*lens.zw;
    vec2 atlas = p/vec2(1200.,760.);
    vec2 uv = (p-vec2(366.,246.))/vec2(468.,396.);
    float outer = field(p,vec2(0.),vec2(1200.,760.));
    vec3 noise = texture(cloth,p/118.).rgb-.5;
    vec3 grain = texture(cloth,p/52.3).rgb-.5;
    vec3 mottling=texture(cloth,p/465.).rgb-.5;
    float ribs=ruled(p,.619,.052);
    float embossed=ruled(p,.157,.026)+ruled(vec2(p.x,-p.y),.157,.026);
    float resolution=1./max(.0001,abs(dFdx(p.x)));
    if (outer < 0.) {
        float radius=max(0.,-outer);
        float falloff=exp(-radius*.12);
        vec3 plush = mix(vec3(.051,.085,.091),vec3(.093,.157,.157),.5+mottling.b*1.42+noise.b*.31);
        plush+=grain.r*.082+noise.g*.061+noise.r*.032;
        plush+=embossed*.014;
        COLOR=vec4(plush*(1.-falloff*.71),1.);
    } else {
        float inset=smoothstep(.1,21.2,field(p,vec2(366.,246.),vec2(468.,396.)));
        float weight=inset*smoothstep(1.53,2.84,resolution);
        float level=max(0.,log2(4./resolution)-.44);
        vec3 rgb = textureLod(world,atlas,level).rgb;
        rgb += (rgb-textureLod(world,atlas,level+1.06).rgb)*.17;
        if (weight>.001){
            float index=max(0.,log2(10./resolution)-.73);
            vec3 here=textureLod(close,uv,index).rgb;
            here += (here-textureLod(close,uv,index+1.26).rgb)*.29;
            rgb=mix(rgb,here,weight);
        }
        float continental = smoothstep(.25,.72,texture(coast,atlas).r);
        float density=dot(rgb,vec3(.297,.593,.11));
        vec3 toned=mix(ink,vec3(1.,.929,.775),density*.856+.146);
        float continental_zoom=smoothstep(1.27,2.96,zoom);
        vec3 exterior=mix(rgb,toned,.54+.22*continental_zoom);
        exterior=mix(exterior,vec3(.202,.226,.205),.07+.15*continental_zoom);
        vec3 paper=mix(rgb,exterior,continental);
        vec2 address=(p-vec2(424.,312.))/vec2(360.,264.);
        vec3 room=texture(territory,address).rgb;
        int county=clamp(int(room.r*15.+.5),0,12);
        if(county>0){
            int across=clamp(int(room.g*15.+.5),0,12);
            float edge=room.b*15.9375;
            vec4 status=sectors[county];
            // A newly delivered survey blooms outward from the local anchor.
            float delay=length(p-centres[county])+.67*noise.r+2.64*noise.b+7.1*mottling.b;
            float reveal=1.-smoothstep(-6.,7.,delay+13.-status.x*161.);
            float wash=clamp(density*.519+.363+noise.b*.053+mottling.b*.071,.0,1.);
            vec3 faded=mix(vec3(.23,.176,.116),vec3(1.,.94,.808),wash);
            faded=mix(faded,rgb,.081);
            float river=smoothstep(.043,.15,rgb.b-rgb.r);
            faded=mix(faded,vec3(.354,.433,.416),river*.69);
            faded-=ribs*.073;
            paper=mix(faded,rgb,reveal);
            // Inside a national frontier the colourist pulls a short wash
            // inward. A change of ownership removes it only on the shared edge.
            float border=status.y*(1.-sectors[across].y);
            float wash_edge=1.-smoothstep(.1,5.37,edge+noise.b*.42);
            paper=mix(paper,vec3(.592,.192,.096),border*wash_edge*.38);
            paper=mix(paper,vec3(.963,.728,.289),status.z*(.11+.38*wash_edge));
            paper=mix(paper,vec3(1.,.894,.605),status.w*(.09+.23*wash_edge));
        }
        float stains=grain.r*.098+noise.r*.058+noise.g*.094+noise.b*.084+mottling.b*.094;
        paper+=stains*vec3(1.,.94,.92);
        paper*=1.-smoothstep(.157,.47,noise.b)*.102;
        float fx=mod(p.x+145.,300.)-150.;
        float fy=mod(p.y+115.,251.)-125.;
        paper+=crease(fx,.57)*.43+crease(fy,.47)*.46;
        paper*=1.-.22*exp(-outer*.034);
        paper+=smoothstep(.1,.26,noise.r)*.07*exp(-outer*.125);
        COLOR=vec4(paper,1.);
    }
}
