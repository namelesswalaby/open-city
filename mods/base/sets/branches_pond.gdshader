shader_type spatial;
render_mode cull_disabled;

// In metres from the pond centre. The visit sends one fading pulse per step.
uniform vec3 ripple = vec3(0.0, 0.0, 10.0);
varying vec2 basin;

void vertex() {
	basin = VERTEX.xz;
}

void fragment() {
	float d = distance(basin, ripple.xy);
	float pulse = (1.0 - smoothstep(0.0, 1.5, ripple.z)) *
		(1.0 - smoothstep(0.0, 0.24, abs(d - ripple.z * 1.55)));
	float a = sin(basin.y * 4.7 + TIME * 1.3 + sin(basin.x * 2.3 - TIME * 0.6));
	float b = sin(basin.x * 3.9 + basin.y * 2.3 - TIME * 1.8 + a);
	float light = smoothstep(1.34, 1.92, a + b);
	float angle = 1.0 - abs(dot(NORMAL, VIEW));
	ALBEDO = mix(vec3(0.025, 0.24, 0.27), vec3(0.25, 0.54, 0.54), angle);
	ALBEDO += vec3(0.30,0.35,0.31) * (light * 0.4 + pulse);
	ROUGHNESS = 0.27;
	ALPHA = 0.32 + 0.40 * angle + 0.19 * pulse;
}
