// The wet pass laid over the plain ways' material (core/wet_look.gd puts it there as the
// material's next pass while the ground is wet, and takes it off when it is dry, so a dry
// road costs nothing). It draws no colour of its own: it darkens what is under it by the
// wet's share and adds the gloss (the sky's reflection, the lamps' and headlights' shine),
// through premultiplied blending. The look itself is core/wet.gdshaderinc, shared with
// core/ways_pattern.gdshader, so a plain road and a laid one wet alike. (Windows 100)
shader_type spatial;
render_mode blend_premul_alpha, depth_draw_never, cull_disabled;

#include "res://core/wet.gdshaderinc"

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 keep = vec3(1.0);              // the share of the road's own colour that is left
	float rough = 0.95;
	vec3 n = NORMAL;
	wet_ground(wpos, TIME, VIEW_MATRIX, 1.0, keep, rough, n);
	ALBEDO = vec3(0.0);
	ROUGHNESS = rough;
	NORMAL = n;
	ALPHA = clamp(1.0 - keep.r, 0.0, 1.0);
	PREMUL_ALPHA_FACTOR = 0.0;
}
