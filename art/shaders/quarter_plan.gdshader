shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_always, cull_back, fog_disabled;

// The proposed buildings are their finished meshes. The same pane, slate and
// metal codes drive a second reading as a surveyor's cyanotype on tracing linen.
varying vec3 face;
varying vec3 point;
varying flat int finish;
varying flat float pane;

void vertex() {
	face = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	point = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	finish = int(round(UV2.y * 32.0));
	pane = UV2.x;
}

float ruling(float t, float width) {
	float scale = max(fwidth(t), 0.001);
	return (1.0 - smoothstep(0.0, scale * width, abs(fract(t + 0.5) - 0.5))) *
		(1.0 - smoothstep(0.34, 0.78, scale));
}

void fragment() {
	vec3 n = normalize(face);
	float light = dot(n, normalize(vec3(-0.47, 0.82, 0.31)));
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.6);
	float value = sqrt(dot(COLOR.rgb, vec3(0.27, 0.58, 0.15)));
	float cut = ruling((point.x * 0.91 + point.z * 0.67 + point.y * 0.78) * 6.8, 0.92);
	float course = ruling(point.y * 2.3, 0.75);
	float seams = ruling(UV.x * 3.2, 0.82);
	float frame = min(min(UV.x, 1.0 - UV.x), min(UV.y, 1.0 - UV.y));
	float edge = 1.0 - smoothstep(0.0, max(fwidth(frame) * 1.25, 0.026), frame);
	bool glass = finish == 1 || finish == 26;
	bool street = finish == 8 || finish == 19 || finish == 27;
	bool lead = finish == 9 || finish == 29 || finish == 24;
	bool roof = finish == 18 || finish == 5 || finish == 28;
	vec3 ochre = vec3(0.62, 0.325, 0.105);
	vec3 linen = vec3(0.73, 0.67, 0.42);
	float a = clamp(0.18 + 0.29 * light + 0.38 * value + 0.12 * rim, 0.0, 1.0);
	vec3 tracing = mix(vec3(0.006, 0.026, 0.032), vec3(0.072, 0.19, 0.19), a);
	float opacity = 0.67 + 0.19 * rim;
	if (roof) {
		tracing *= vec3(0.25, 0.72, 0.83);
		tracing += vec3(0.029, 0.052, 0.057) * cut + linen * seams * 0.184;
		opacity += 0.137;
	} else if (glass) {
		float lit = finish == 1 ? 0.091 + pane * 0.317 : 0.01;
		tracing = mix(vec3(0.006, 0.015, 0.019), ochre, max(lit, edge * 0.8));
		opacity = 0.79;
	} else if (lead) {
		tracing = mix(vec3(0.014, 0.04, 0.047), ochre, clamp(0.06 + 0.68 * max(n.y, 0.0) + 0.22 * rim, 0.0, 1.0));
	} else if (finish == 22 || finish == 17) {
		tracing = mix(tracing, linen, clamp(0.14 + light * 0.12 + rim * 0.26, 0.0, 0.63));
	} else if (finish == 6 || finish == 10) {
		tracing = ochre;
	} else if (street) {
		tracing = mix(vec3(0.021, 0.061, 0.074), ochre, 0.015 + 0.108 * cut);
		opacity = 0.697;
	} else {
		tracing += vec3(0.051, 0.074, 0.064) * cut + vec3(0.041, 0.061, 0.053) * course;
	}
	ALBEDO = tracing;
	ALPHA = clamp(opacity, 0.53, 0.88);
}
