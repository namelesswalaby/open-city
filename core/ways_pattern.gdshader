// The pattern a way's look lays on its road, pavement or kerb (DEVLOG, Windows 57, Part 4 (d)):
// setts, slabs or blocks, with joints and stone to stone tint, drawn from the world's x and z
// along the way's own direction. Each vertex carries its look's numbers (core/ways.gd, _quad):
//   UV.x  the kind (1 setts, 2 slabs, 3 blocks) plus the strength x 0.9 as its fraction
//   UV.y  the size in metres (a sett's length across the road, a slab's side, a block's length)
//   UV2   the way's "across" direction on the ground (x, z)
// COLOR is the look's colour in sRGB, as the plain ways' material reads it.
shader_type spatial;
render_mode cull_disabled;

varying vec3 wpos;
varying vec4 pat;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	pat = vec4(UV, UV2);
}

float h21(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

vec3 to_linear(vec3 c) {
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c));
}

void fragment() {
	vec3 col = to_linear(COLOR.rgb);
	float kind = floor(pat.x + 0.001);
	float strength = clamp(fract(pat.x + 0.0005) / 0.9, 0.0, 1.0);
	float size = max(pat.y, 0.05);
	vec2 across = pat.zw;
	across = length(across) > 0.001 ? normalize(across) : vec2(1.0, 0.0);
	vec2 along = vec2(-across.y, across.x);
	vec2 q = vec2(dot(wpos.xz, along), dot(wpos.xz, across));
	vec2 s;                                   // one stone's size, along and across, in metres
	float bond;                               // how far each course is pushed across (a share of a stone)
	if (kind < 1.5) {                         // setts: courses across the road, each a stone's length wide
		s = vec2(size * 0.55, size);
		bond = 0.5;
	} else if (kind < 2.5) {                  // slabs: a square grid
		s = vec2(size);
		bond = 0.0;
	} else {                                  // blocks: a kerb's stones, long along the way
		s = vec2(size, size * 0.45);
		bond = 0.0;
	}
	vec2 g = q / s;
	g.y += bond * mod(floor(g.x), 2.0);
	vec2 cell = floor(g);
	vec2 f = fract(g);
	vec2 d = min(f, 1.0 - f) * s;             // metres to the nearest joint, each way
	float e = min(d.x, d.y);
	float joint = clamp(size * 0.04, 0.012, 0.03);
	float aa = max(fwidth(e), 0.0001);
	float in_joint = 1.0 - smoothstep(joint - aa, joint + aa, e);
	// Far off, a pixel covers many stones: the pattern fades to its average so it does not shimmer.
	float per_px = max(fwidth(q.x) / s.x, fwidth(q.y) / s.y);
	float fade = 1.0 - smoothstep(0.25, 0.8, per_px);
	float tint = 0.82 + 0.36 * h21(cell + vec2(kind * 17.0));
	col *= mix(1.0, tint, strength * 0.55 * fade);
	col *= 1.0 - in_joint * strength * 0.6 * fade;
	col *= 1.0 - strength * 0.06 * (1.0 - fade);   // the joints' share of the colour, seen from afar
	ALBEDO = col;
	ROUGHNESS = 0.95;
}
