shader_type spatial;
// Falling water over a weir (core/falls.gd): a glassy sheet that breaks into white towards its
// foot, and the foam below it. UV.x runs along the crest, UV.y from the crest (0) to the foot (1);
// on the foam, UV.y runs from the foot (0) downstream (1). Every colour and speed is a uniform,
// so a mod sets its own look on the node (core/falls.gd's exports) without touching this file.
render_mode blend_mix, cull_disabled, depth_draw_opaque;

uniform vec4 water : source_color = vec4(0.30, 0.34, 0.26, 0.82);    // the glassy sheet: the pool's brown-green
uniform vec4 white : source_color = vec4(0.93, 0.95, 0.94, 0.95);    // broken water and foam
uniform float speed = 1.6;          // how fast the streaks fall (UV per second)
uniform float streaks = 90.0;       // streaks across the crest, per UV
uniform float foam = 0.0;           // 0: the falling sheet; 1: the foam on the water below
uniform float break_at = 0.55;      // where on the sheet it starts to turn white

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
	float t = TIME;
	if (foam < 0.5) {
		// Streaks: noise stretched down the sheet, sliding down at the water's speed.
		float s = noise(vec2(UV.x * streaks, UV.y * 3.0 - t * speed));
		s = s * 0.6 + noise(vec2(UV.x * streaks * 2.3, UV.y * 6.0 - t * speed * 1.4)) * 0.4;
		float broken = smoothstep(break_at - 0.25, 1.0, UV.y + (s - 0.5) * 0.5);
		vec3 c = mix(water.rgb * (0.8 + 0.5 * s), white.rgb, broken);
		ALBEDO = c;
		ALPHA = mix(water.a, white.a, broken) * smoothstep(0.0, 0.03, UV.y + 0.03);
		ROUGHNESS = mix(0.05, 0.6, broken);
		SPECULAR = 0.6;
	} else {
		// Foam: boils at the foot, thins out downstream into streaks of white on the water.
		vec2 p = vec2(UV.x * 36.0, UV.y * 5.0 - t * 0.5);
		float n = noise(p) * 0.5 + noise(p * 2.7 + vec2(0.0, -t * 0.8)) * 0.3 + noise(p * 6.1 + vec2(t * 0.3, -t)) * 0.2;
		float amount = (1.0 - UV.y) * (1.0 - UV.y);
		float a = smoothstep(0.42 - amount * 0.5, 0.82, n + amount * 0.55) * smoothstep(0.0, 0.08, UV.y + 0.02);
		ALBEDO = white.rgb;
		ALPHA = a * white.a;
		ROUGHNESS = 0.7;
	}
}
