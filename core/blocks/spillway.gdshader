shader_type spatial;
render_mode cull_disabled;

void fragment() {
	float across = UV.x * 6.2831853;
	float t = UV.y * 26.0 - TIME * 4.0;
	float folds = sin(across * 17.0 + sin(t)) + 0.45 * sin(across * 33.0 - t);
	float crest = smoothstep(0.65, 1.0, sin(t + folds * 0.72));
	float froth = mix(0.08, 0.48, smoothstep(0.28, 0.96, UV.y)) * crest;
	ALBEDO = mix(vec3(0.027, 0.145, 0.19) + vec3(0.012, 0.033, 0.04) * folds,
		vec3(0.65, 0.83, 0.86), froth);
	ROUGHNESS = 0.23 + froth;
	NORMAL = normalize(mat3(VIEW_MATRIX) * vec3(folds * 0.035, 1.0, 0.06 * sin(t)));
}
