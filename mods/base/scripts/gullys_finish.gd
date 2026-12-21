extends Node
## Elm Street Center only. Apply the finish on the frame the block is shown.
## Both a fresh build and a disk read arrive here with the kit's plain palette.
## Nothing scripted or with a private material goes into the square's cache.
const Look := preload("res://core/look.gd")
const FINISH := {
	"brick": 1, "roof": 2, "tile": 3, "tile_path": 3, "counter": 4,
	"concrete": 5, "apron": 5, "blacktop": 6, "lamp_cafe": 7, "lamp_trim": 7,
	"lamp_sign": 8, "sign_gold": 9, "sign_red": 10, "sign_teal": 10,
	"gull": 11, "gull_wing": 11, "gull_bill": 11, "fries": 11,
	"chrome": 12, "steel": 12, "aluminum": 12, "bronze": 12,
	"cherry": 13, "enamel": 13, "seat": 13, "table": 13, "counter_top": 13,
	"stucco": 14, "dark": 15, "accent": 16, "sign_panel": 16, "glass": 17
}
static var materials := {}
static var opaque: Shader
static var glazing: Shader
static var hidden: ShaderMaterial

func _ready() -> void:
	Hooks.on("cell_loaded", _on_block)


func _on_block(info: Dictionary) -> void:
	var main := get_tree().current_scene
	if main == null or main.get("city") == null:
		return
	var cell: Dictionary = main.city.cells.get(info["cell"], {})
	if cell.get("block_id") != "base:oxgate_strip_3e":
		return
	var block := cell.get("root") as Node3D
	if block == null:
		return
	var cafe := block.get_node_or_null("OutFastFood")
	var sign := block.get_node_or_null("OutFastFoodGullys")
	if cafe == null or sign == null:
		return
	finish(cafe)
	finish(sign)


## Gives a model's roles this branch's look. The front door's leaves ask for it too (gullys_door.gd).
static func finish(model: Node) -> void:
	if opaque == null:
		opaque = Shader.new()
		opaque.code = Look.with_snap(SURFACES)
		glazing = Shader.new()
		glazing.code = Look.with_snap(GLASS)
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var source := part.mesh.surface_get_material(i) as BaseMaterial3D
			if source == null or not (FINISH.has(source.resource_name) or source.resource_name == "door_leaf"):
				continue
			var role := source.resource_name
			if role == "door_leaf":
				# The kit's swung-in door leaves: this branch hangs its own (gullys_door.gd).
				if hidden == null:
					hidden = ShaderMaterial.new()
					hidden.shader = Shader.new()
					hidden.shader.code = HIDDEN
				part.set_surface_override_material(i, hidden)
				continue
			if not materials.has(role):
				var m := ShaderMaterial.new()
				m.shader = glazing if role == "glass" else opaque
				if role != "glass":
					m.set_shader_parameter("paint", source.albedo_color)
					m.set_shader_parameter("kind", FINISH[role])
				materials[role] = m
			part.set_surface_override_material(i, materials[role])


# Draws nothing: every vertex is put outside the view, so the surface is clipped away.
const HIDDEN := """shader_type spatial;
render_mode unshaded;
void vertex() {
	POSITION = vec4(2.0, 2.0, 2.0, 1.0);
}
"""

# The actual room shows through the glass. A grazing highlight and a pale
# sky band stand in for the reflections, with no second view of the street.
const GLASS := """shader_type spatial;
global uniform float oc_night;
varying vec3 p;
void vertex() {
	p = VERTEX;
	//@snap
}
void fragment() {
	vec3 ray = (INV_VIEW_MATRIX * vec4(reflect(-VIEW,NORMAL),0.0)).xyz;
	float horizon = smoothstep(-0.10,0.18,ray.y);
	float edge = pow(1.0 - max(dot(NORMAL,VIEW),0.0),3.0);
	float sheen = smoothstep(0.87,0.93,sin((p.x+p.z-p.y*0.55)*1.95));
	float stripe = 1.0 - smoothstep(0.012,0.021,abs(abs(p.y-1.18)-0.031));
	ALBEDO = mix(vec3(0.065,0.14,0.19), vec3(0.95,0.58,0.18),stripe);
	EMISSION = vec3(0.45,0.62,0.78)*(0.09+0.59*horizon+0.14*sheen)*(1.0-0.91*oc_night);
	ROUGHNESS = 0.16;
	ALPHA = min(0.85,0.18+0.13*horizon+0.31*edge+stripe*0.58);
}
"""

# Patterns use the kit's local metres. Fade the little joints before they
# shimmer. Light is painted into the materials instead of adding shadow maps.
const SURFACES := """shader_type spatial;
#include "res://core/wet.gdshaderinc"
global uniform float oc_night;
uniform vec4 paint : source_color;
uniform int kind;
varying vec3 p;
varying vec3 face;
varying vec3 world_pos;
void vertex() {
	p = VERTEX;
	face = NORMAL;
	world_pos = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;
	//@snap
}
float joint(vec2 q, vec2 width) {
	vec2 px = max(fwidth(q),vec2(0.0001));
	vec2 d = abs(fract(q+0.5)-0.5);
	vec2 a = (1.0-smoothstep(width-px*0.5,width+px*0.5,d)) * (1.0-smoothstep(vec2(0.16),vec2(0.76),px));
	return max(a.x,a.y);
}
float pool(vec2 d) {
	return 1.0/(1.0+dot(d,d));
}
void fragment() {
	vec3 col = paint.rgb;
	float night = clamp(oc_night,0.0,1.0);
	float shine = 0.0;
	float rough = 0.75;
	float u = abs(face.z)>0.5 ? p.x : p.z;
	vec2 wall = vec2(u,p.y);
	vec2 plane = abs(face.y)>0.8 ? p.xz : wall;
	vec3 warm = vec3(1.0,0.71,0.43);
	vec3 lit = vec3(0.0);
	float inside = (1.0-step(8.82,p.z))*(1.0-step(5.84,abs(p.x)));
	float pendant = pool(vec2(abs(p.x)-4.45,mod(p.z-0.30,2.60)-1.30)*1.55);
	float fill = inside*(0.14+0.19*night+0.31*pendant);
	if (kind == 1) {
		vec2 q = wall/vec2(0.365,0.135);
		vec2 edge = fwidth(q);
		q.x += mod(floor(q.y),2.0)*0.5;
		float mortar = joint(q,vec2(0.023,0.063));
		float fade = 1.0-smoothstep(0.24,0.78,max(edge.x,edge.y));
		float clay = wet_h21(floor(q));
		col = mix(vec3(0.41,0.115,0.046),vec3(0.69,0.31,0.12),mix(0.5,clay,fade));
		col = mix(col,vec3(0.73,0.53,0.31),mortar*0.84);
		col *= (0.86+0.21*wet_noise(wall*3.7))*(0.48+0.52*smoothstep(0.03,0.6,p.y));
		col *= 1.0-0.50*smoothstep(2.65,3.31,p.y);
		if (p.y<0.225) { col *= vec3(0.49,0.34,0.31); }
		if (inside>0.5 && p.y>1.06) {
			col = vec3(0.92,0.72,0.44)*(1.0-0.22*joint(wall/0.25,vec2(0.018)));
			col *= 0.66+0.34*smoothstep(0.0,0.74,min(3.32-p.y,9.78+p.z));
			if (p.y<1.25) { col = vec3(0.53,0.042,0.016); }
		}
		fill += (0.07+0.36*night)*pool(vec2(0.14*p.x,(p.z-9.1)*1.3));
	} else if (kind == 2) {
		float seam = joint(vec2(u/0.53,p.y*0.1),vec2(0.044,0.0));
		col = vec3(0.39,0.044,0.018)*(1.0-0.54*seam)*(0.80+0.32*wet_noise(wall*3.0));
		rough = 0.49-0.21*oc_wet;
		fill = 0.13 + 0.25*night;
	} else if (kind == 3) {
		vec2 q = (p.xz+vec2(0.0,0.15))/0.425;
		float checker = mod(floor(q.x)+floor(q.y),2.0);
		col = mix(vec3(0.78,0.63,0.42),vec3(0.54,0.35,0.20),checker*0.76);
		if (abs(p.x)<1.71) {
			col = mix(vec3(0.88,0.78,0.60),vec3(0.20,0.105,0.067),checker);
			if (abs(p.x)>1.54) { col=vec3(0.49,0.042,0.013); }
		}
		col *= 1.0-0.52*joint(q,vec2(0.015));
		col *= 0.43+0.57*smoothstep(0.10,0.63,min(abs(p.z-0.05),5.76-abs(p.x)));
		col *= 1.0-0.75*pool(vec2((abs(p.x)-4.45)*1.7,(mod(p.z-0.3,2.6)-1.30)*0.86));
		fill += 0.07 + 0.18*pool(vec2(p.x*0.63,(p.z-1.65)*0.72));
		rough = 0.37;
	} else if (kind == 4) {
		col = vec3(0.57,0.036,0.015)*(1.0-0.59*joint(wall/vec2(0.152,0.24),vec2(0.023,0.015)));
		if (abs(p.y-0.79)<0.041) { col = vec3(0.97,0.64,0.19); }
		fill += 0.10 + 0.51*pow(clamp(p.y,0.0,1.0),6.0);
		rough = 0.34;
	} else if (kind==5 || kind==6) {
		float grit = wet_noise(plane*55.0)-0.5;
		grit *= 1.0-smoothstep(0.012,0.05,length(fwidth(plane)));
		col *= 0.67+0.27*wet_noise(plane*2.7)+0.19*wet_noise(plane*13.1)+0.30*grit;
		if (kind==5) {
			col *= 1.0-0.55*joint((plane+vec2(0.60,0.39))/1.21,vec2(0.008));
			col *= 0.52+0.48*smoothstep(0.0,0.67,max(p.z-9.0,abs(p.x)-6.0));
			fill = (0.04+0.76*night)*pool(vec2(p.x*0.19,(p.z-9.75)*0.82));
			float reflection = 0.44+0.56*wet_noise(plane*vec2(3.0,22.0));
			lit += vec3(0.29,0.049,0.016)*night*oc_wet*reflection*pool(vec2(p.x*0.28,(p.z-11.0)*0.9));
			lit += warm*night*oc_wet*reflection*pool(vec2((abs(p.x)-5.75)*3.8,(p.z-9.85)*0.8));
		} else {
			col *= 1.0 - 0.29*pool(vec2((abs(abs(p.x)-8.49)-0.79)*8.0,0.0));
			if (abs(p.x+9.93)<0.06) { col=vec3(0.75,0.49,0.10); }
		}
		vec3 n = NORMAL;
		wet_ground(world_pos,TIME,VIEW_MATRIX,1.0,col,rough,n);
		NORMAL = n;
	} else if (kind==7 || kind==8 || kind==9) {
		lit = col*(kind==7 ? 1.65 : (kind==8 ? 0.9 : 0.70))*(1.0+0.55*night);
	} else if (kind==10) {
		col *= 1.42;
		fill = 0.29 + 0.42*night;
		rough = 0.48;
	} else if (kind==11) {
		fill = 0.17 + night*(0.28+0.27*max(-face.y,0.0));
	} else if (kind==12) {
		shine = 0.57;
		rough = 0.30;
		lit = col*(0.11+0.11*abs(face.y));
	} else if (kind==13) {
		rough = 0.37;
		fill += 0.13 + night*0.13;
	} else if (kind==14) {
		col *= 1.0-0.17*joint(plane/0.87,vec2(0.008));
		fill = 0.11 + 0.21*pendant;
	} else if (kind==16) {
		fill = 0.15 + 0.22*night;
	}
	ALBEDO = col;
	EMISSION = lit + col*warm*fill;
	ROUGHNESS = rough;
	METALLIC = shine;
}
"""
