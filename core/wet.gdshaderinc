// The wet ground (DEVLOG Iteration 287, Part 6; Windows 100): darker, glossier, puddles that
// grow as the ground wets, and rings in them while it rains. Two numbers every shader reads,
// set by the weather's keeper (core/wet_look.gd says how): oc_wet, 0 dry to 1 soaked, and
// oc_rain, how hard it falls. Both 0 is a dry road, exactly as before. The looks' numbers
// come from mods/base/looks/wet.json, put on the material by core/wet_look.gd; the defaults
// here are that file's. Included by core/ways_pattern.gdshader and the plain ways' wet pass.
//
// A puddle is a pattern in the world's own metres, so it is the same on every machine and
// lies still as the camera moves; it does nothing to a car or a foot (a look only). A road
// under a bridge is drawn as wet as the open road: a shader cannot ask what is above it.

global uniform float oc_wet;
global uniform float oc_rain;

uniform float wet_darken = 0.6;
uniform float wet_roughness = 0.22;
uniform float puddle_size = 7.0;
uniform float puddles = 0.3;
uniform float puddle_darken = 0.42;
uniform float rings = 2.0;
uniform float ring_speed = 0.55;
uniform float grass_gloss = 0.15;
uniform float gutter = 0.0;          // the water run along a kerb (the squares' ground; Windows P79), 0 none to 1 a full film
uniform float gutter_width = 0.7;    // metres out from the kerb it reaches
uniform float wall_gloss = 0.35;     // the city's buildings (core/building_detail.gd's one shader): a wall's gloss...
uniform float wall_runs = 0.18;      // ...how much darker the runs of water down it are...
uniform float roof_pools = 0.35;     // ...and a flat roof's puddles and gloss
uniform float roof_gloss = 0.7;

// How much a colour is grass, 0 to 1: green over both red and blue (the verges, a park's lawn).
float wet_grassy(vec3 col) {
	return smoothstep(0.02, 0.07, col.g - max(col.r, col.b));
}

float wet_h21(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float wet_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(wet_h21(i), wet_h21(i + vec2(1.0, 0.0)), f.x),
		mix(wet_h21(i + vec2(0.0, 1.0)), wet_h21(i + vec2(1.0, 1.0)), f.x), f.y);
}

// How much of a puddle this spot is, 0 to 1 (0 everywhere while the ground is dry).
float wet_puddle(vec2 xz) {
	float n = wet_noise(xz / puddle_size) * 0.65 + wet_noise(xz / (puddle_size * 0.37) + vec2(7.3, 1.9)) * 0.35;
	float level = 1.0 - puddles * smoothstep(0.35, 1.0, oc_wet);   // the water rises as it wets
	return smoothstep(level, level + 0.05, n);
}

// The slope of the rain's rings at a spot of puddle, in the world's x and z: a ring every
// cell of 1 / sqrt(rings) metres, each born at its own moment, growing and fading.
vec2 wet_rings(vec2 xz, float time) {
	if (oc_rain <= 0.0) {
		return vec2(0.0);
	}
	vec2 slope = vec2(0.0);
	float cell = 1.0 / sqrt(max(rings, 0.01));
	for (int layer = 0; layer < 2; layer++) {
		vec2 p = xz / cell + vec2(float(layer) * 0.5);
		vec2 c = floor(p);
		vec2 centre = (c + vec2(0.2) + 0.6 * vec2(wet_h21(c + 3.1), wet_h21(c + 9.7))) * cell;
		float period = 0.9 + 0.6 * wet_h21(c + 5.3);
		float age = fract(time / period + wet_h21(c + 1.7)) * period;
		float born = step(wet_h21(c + floor(time / period) * 0.13), oc_rain);   // fewer rings in a drizzle
		vec2 d = xz - centre;
		float r = length(d);
		float front = age * ring_speed;
		float wave = sin((r - front) * 40.0) * exp(-pow((r - front) * 14.0, 2.0)) * (1.0 - age / period);
		slope += (r > 0.001 ? d / r : vec2(0.0)) * wave * born * 0.35;
	}
	return slope;
}

// What the wet does to a spot of open ground: its colour, its roughness and its normal (in
// view space, as the fragment's NORMAL is). `pools` is how readily water lies here, 0 to 1:
// 1 on a road, less on paving and on grass (where it soaks in), 0 for no puddles at all.
// `gloss`: how far a surface goes towards the soaked road's darkening and shine, 0 to 1
// (Windows 117). Asphalt, paving and planks hold a film of water and shine (1); grass soaks it
// up and stays matt, only a little darker (wet.json's "grass_gloss"): at 1 a wet lawn read as a
// sheet of grey plastic under a storm's sky. wet_ground() below is the same at gloss 1.
void wet_surface(vec3 wpos, float time, mat4 view, float pools, float gloss, inout vec3 albedo, inout float roughness, inout vec3 normal) {
	if (oc_wet <= 0.0) {
		return;
	}
	float p = wet_puddle(wpos.xz) * pools;
	albedo *= mix(1.0, wet_darken, oc_wet * mix(0.45, 1.0, gloss));
	albedo *= mix(1.0, puddle_darken / max(wet_darken, 0.01), p);
	roughness = mix(roughness, mix(roughness, wet_roughness, gloss), oc_wet);
	roughness = mix(roughness, 0.03, p);
	vec2 s = wet_rings(wpos.xz, time) * p;
	if (p > 0.0) {
		vec3 n_world = normalize(vec3(-s.x, 1.0, -s.y));
		normal = normalize(mix(normal, normalize((view * vec4(n_world, 0.0)).xyz), p));
	}
}

// The water along a kerb (Windows P79): `edge` is the metres from this spot of road to the kerb.
// A film that fills as the ground soaks, a little broken at its outer edge, rings in it while it
// rains. Darkens and smooths as a puddle does.
void wet_gutter(vec3 wpos, float time, mat4 view, float edge, inout vec3 albedo, inout float roughness, inout vec3 normal) {
	if (oc_wet <= 0.0 || gutter <= 0.0) {
		return;
	}
	float reach = gutter_width * (0.55 + 0.45 * wet_noise(wpos.xz * 0.6 + vec2(3.1, 8.2)));
	float g = (1.0 - smoothstep(reach * 0.6, reach, edge)) * gutter * smoothstep(0.3, 1.0, oc_wet);
	albedo *= mix(1.0, puddle_darken / max(wet_darken, 0.01), g);
	roughness = mix(roughness, 0.03, g);
	vec2 s = wet_rings(wpos.xz, time) * g;
	if (g > 0.0) {
		vec3 n_world = normalize(vec3(-s.x, 1.0, -s.y));
		normal = normalize(mix(normal, normalize((view * vec4(n_world, 0.0)).xyz), g));
	}
}

// A building's face in the wet (Windows P79; the city's one building shader, put in by
// core/wet_look.gd): `up` is how much the face looks up (1 a flat roof, 0 a wall). A roof
// darkens, shines and holds puddles; a wall darkens less, shines a little, and the water runs
// down it in darker streaks.
void wet_building(vec3 wpos, float up, float time, mat4 view, inout vec3 albedo, inout float roughness, inout vec3 normal) {
	if (oc_wet <= 0.0) {
		return;
	}
	wet_surface(wpos, time, view, roof_pools * up, mix(wall_gloss, roof_gloss, up), albedo, roughness, normal);
	float run = smoothstep(0.45, 0.85, wet_noise(vec2((wpos.x + wpos.z) * 3.0, wpos.y * 0.12)));
	albedo *= 1.0 - wall_runs * oc_wet * run * (1.0 - up);
}

void wet_ground(vec3 wpos, float time, mat4 view, float pools, inout vec3 albedo, inout float roughness, inout vec3 normal) {
	wet_surface(wpos, time, view, pools, 1.0, albedo, roughness, normal);
}
