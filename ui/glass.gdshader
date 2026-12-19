shader_type canvas_item;
// Smoked glass behind the survey desk's panes: the world is blurred, sunk
// towards ink and given a faint grain. Rects are x0, y0, x1, y1 in the
// survey control's own coordinates; each has its own depth of shade.

uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
uniform vec4 rects[8];
uniform float shade[8];
uniform int count = 0;
uniform vec3 ink = vec3(0.047, 0.071, 0.082);
uniform float spread = 5.0;

varying vec2 local;

void vertex() {
	local = VERTEX;
}

void fragment() {
	float depth = -1.0;
	for (int i = 0; i < 8; i++) {
		if (i >= count) {
			break;
		}
		vec4 r = rects[i];
		if (local.x >= r.x && local.x <= r.z && local.y >= r.y && local.y <= r.w) {
			depth = max(depth, shade[i]);
		}
	}
	if (depth < 0.0) {
		discard;
	}
	vec3 c = vec3(0.0);
	for (int x = -2; x <= 2; x++) {
		for (int y = -2; y <= 2; y++) {
			vec2 o = vec2(float(x), float(y)) * SCREEN_PIXEL_SIZE * spread;
			c += textureLod(screen_tex, SCREEN_UV + o, 3.5).rgb;
		}
	}
	c /= 25.0;
	c = mix(c, ink, depth);
	float n = fract(sin(dot(floor(FRAGCOORD.xy), vec2(12.9898, 78.233))) * 43758.5453);
	c += (n - 0.5) * 0.03;
	COLOR = vec4(c, 1.0);
}
