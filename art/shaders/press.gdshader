shader_type canvas_item;
render_mode unshaded;

// Letterpress over paper. The printing plate samples an unmodified exposure
// of a built district. The canvas supplies the white of the paper and folds.
uniform vec2 dimensions=vec2(560.,272.);
float grain(vec2 p){
	vec3 s=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
	s+=dot(s,s.yzx+33.33);
	return fract((s.x+s.y)*s.z);
}
void fragment(){
	float ratio=dimensions.x/dimensions.y*.5;
	vec2 position=(UV-.5)*min(vec2(1.),vec2(ratio,1./ratio))+.5;
	vec2 px=dimensions*UV;
	vec3 rgb=texture(TEXTURE,position).rgb;
	vec3 weights=vec3(.25,.62,.13);
	float value=dot(rgb,weights);
	vec2 delta=1.18*TEXTURE_PIXEL_SIZE;
	vec3 edges=texture(TEXTURE,position+delta).rgb+texture(TEXTURE,position-delta).rgb;
	float etch=dot(rgb-.5*edges,weights);
	float light=smoothstep(.045,.71,value+etch*.32);
	vec2 grid=mat2(vec2(.88,.5),vec2(-.5,.88))*px;
	float tone=(sin(grid.x*2.3)+sin(grid.y*2.3))*.036;
	float white=.058*(grain(floor(px))-.5);
	float ink=clamp(1.-light*.82+tone+white,.0,1.);
	vec3 carbon=mix(vec3(.092,.091,.081),vec3(.207,.163,.116),light);
	COLOR=vec4(carbon,ink*.96);
}
