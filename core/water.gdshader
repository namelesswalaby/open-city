shader_type spatial;
// The city's still water: the sea, the rivers and every lake (core/city.gd). Two sheets of ripples slide over each other, it is
// clear at the shore and deep farther out, it foams wherever it meets something solid, and rain and splashes mark it. Colours
// come from the map ("water_color", a lake's own "color", "water_night"); the rest are uniforms with these defaults.
// Left out on purpose: a mirror (the city's water stands at several heights) and reflections read off the screen (they tear at its edges).
render_mode blend_mix, cull_back, depth_draw_opaque;

global uniform float oc_night;
global uniform float oc_rain;
uniform vec4 albedo : source_color = vec4(0.16, 0.37, 0.48, 0.8);
uniform float night_keep = 1.0;      // the share of that colour left at full night: it stands in for daylight scattered in the water (item 365)
uniform float rough = 0.08;
uniform float metal = 0.2;
uniform sampler2D ripples : hint_normal, filter_linear_mipmap, repeat_enable;     // made at the start (core/water_view.gd)
uniform sampler2D depth_picture : hint_depth_texture, filter_nearest, repeat_disable;
uniform float ripple = 0.35;         // how steep the ripples are
uniform float clear_to = 2.5;        // metres of water at which it has its whole colour
uniform float foam_to = 0.8;         // metres from a shore, a pier or a hull that foam reaches
uniform vec4 rings[8];               // splashes: x, z, seconds since, strength (0: none)
varying vec3 at;

float hash(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }

void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec3 eye = CAMERA_POSITION_WORLD;
	float far = distance(eye, at);
	float side = eye.y >= at.y ? 1.0 : -1.0;
	float near = 1.0 - smoothstep(60.0, 400.0, far);
	vec2 a = texture(ripples, at.xz * 0.11 + TIME * vec2(0.021, 0.013)).xy - 0.5;
	vec2 b = texture(ripples, at.zx * 0.037 - TIME * vec2(0.009, 0.012)).xy - 0.5;
	vec2 slope = (a + b) * ripple * mix(0.35, 1.0, near);
	// Rain: a drop in each half-metre square, at a moment of its own.
	if (oc_rain > 0.01 && far < 45.0) {
		vec2 cell = floor(at.xz * 2.2);
		float t = TIME * 1.6 + hash(cell) * 9.0;
		vec2 off = fract(at.xz * 2.2) - 0.5 - 0.3 * (vec2(hash(cell + floor(t)), hash(cell.yx - floor(t))) - 0.5);
		float d = length(off);
		slope += off / max(d, 0.02) * sin((d - fract(t) * 0.5) * 38.0) * smoothstep(0.09, 0.0, abs(d - fract(t) * 0.5)) * (1.0 - fract(t)) * 1.1 * oc_rain * (1.0 - far / 45.0);
	}
	float white = 0.0;
	for (int i = 0; i < 8; i++) {
		if (rings[i].w > 0.0) {
			vec2 off = at.xz - rings[i].xy;
			float d = length(off);
			float wave = smoothstep(0.7, 0.0, abs(d - rings[i].z * 1.7)) * rings[i].w * max(0.0, 1.0 - rings[i].z / 2.5);
			slope += off / max(d, 0.05) * sin((d - rings[i].z * 1.7) * 9.0) * wave * 0.6;
			white = max(white, wave * 0.35);
		}
	}
	// What stands behind the surface: how far under it, and how near.
	float cover = 1.0;
	if (side > 0.0) {
		float z = textureLod(depth_picture, SCREEN_UV, 0.0).r;
		vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0);
		vec3 bed = z <= 0.000001 ? at - vec3(0.0, 1000.0, 0.0) : (INV_VIEW_MATRIX * vec4(v.xyz / v.w, 1.0)).xyz;
		float deep = min(max(at.y - bed.y, 0.0), distance(at, bed) * 0.7);
		cover = mix(0.3, 1.0, 1.0 - exp(-deep * 2.3 / clear_to));
		float edge = foam_to * (0.55 + 0.45 * sin(TIME * 0.9 + (a.x + b.y) * 14.0));
		white = max(white, (1.0 - smoothstep(edge * 0.4, edge, deep)) * (0.7 + (a.y + b.x) * 1.5) * (1.0 - smoothstep(90.0, 160.0, far)));
	}
	white = clamp(white, 0.0, 0.8);
	vec3 up = normalize(vec3(slope.x, side, slope.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
	float graze = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	float day = mix(1.0, night_keep, clamp(oc_night, 0.0, 1.0));
	ALBEDO = mix(albedo.rgb * day, vec3(0.80, 0.85, 0.85) * mix(1.0, 0.12, clamp(oc_night, 0.0, 1.0)), white);
	ALPHA = clamp(mix(albedo.a * cover, 1.0, max(graze * 0.8, white)), 0.0, 1.0);
	ROUGHNESS = mix(rough + (1.0 - near) * 0.10, 0.8, white);
	METALLIC = metal * (1.0 - white);
}
