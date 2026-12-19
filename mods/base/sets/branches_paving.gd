extends "res://core/blocks/glow.gd"
## The weather keeper adds its wet pass to named BaseMaterial3D surfaces.
## Let that pass reach the exposed paving after the block has been converted.
## The covered lobby, stairs and garage retain their dry city materials.

func _ready() -> void:
	super._ready()
	for mi: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null:
			continue
		for i in mi.mesh.get_surface_count():
			var original := mi.mesh.surface_get_material(i) as BaseMaterial3D
			if original != null and original.resource_name in ["stone", "concrete"]:
				mi.set_surface_override_material(i, null)
