extends Node3D
## The block loader flattens each named role to one colour. Restore the
## upholstery's individual vertex colours once the room enters the tree.
const Look := preload("res://core/look.gd")
static var finish: ShaderMaterial


func _ready() -> void:
	if finish == null:
		var shader := Shader.new()
		shader.code = Look.with_snap("""shader_type spatial;
void vertex() {
	//@snap
}
void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.92;
	EMISSION = COLOR.rgb * vec3(0.12, 0.10, 0.08);
}
""")
		finish = ShaderMaterial.new()
		finish.shader = shader
	for mesh: MeshInstance3D in $Furniture.find_children("*", "MeshInstance3D", true, false):
		for i in mesh.mesh.get_surface_count():
			if mesh.mesh.surface_get_material(i).resource_name == "woven":
				mesh.set_surface_override_material(i, finish)
