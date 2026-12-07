// The wet pass laid over the plain ways' material (core/wet_look.gd puts it there as the
// material's next pass while the ground is wet, and takes it off when it is dry, so a dry
// road costs nothing). It draws no colour of its own: it darkens what is under it by the
// wet's share and adds the gloss (the sky's reflection, the lamps' and headlights' shine),
// through premultiplied blending. The look itself is core/wet.gdshaderinc, shared with
// core/ways_pattern.gdshader, so a plain road and a laid one wet alike. (Windows 100)
//
// Windows 117: the same pass is laid on the models' outdoor materials too (a platform's
// concrete and slabs, a stone wall, a slate roof: wet.json's "surfaces"), each with
// its own `pools` and `gloss`. Puddles lie only on what faces up (a wall shows none); a wall
// darkens and shines by its gloss.
shader_type spatial;
render_mode blend_premul_alpha, depth_draw_never, cull_disabled;

#include "res://core/wet.gdshaderinc"

uniform float pools = 1.0;
uniform float gloss = 1.0;

varying vec3 wpos;
varying vec3 wnormal;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnormal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 keep = vec3(1.0);              // the share of the surface's own colour that is left
	float rough = 0.95;
	vec3 n = NORMAL;
	float up = smoothstep(0.75, 0.95, abs(wnormal.y));
	wet_surface(wpos, TIME, VIEW_MATRIX, pools * up, gloss, keep, rough, n);
	ALBEDO = vec3(0.0);
	ROUGHNESS = rough;
	NORMAL = n;
	ALPHA = clamp(1.0 - keep.r, 0.0, 1.0);
	PREMUL_ALPHA_FACTOR = 0.0;
}
