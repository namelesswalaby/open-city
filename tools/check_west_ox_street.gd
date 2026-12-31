extends Node

const PREFIX := "res://mods/base/models/west_ox_street_"
var failed := false


func require(ok: bool, label: String) -> void:
	if not ok:
		print("WEST_OX_STREET missing or invalid ", label)
		failed = true


func inspect(kind: String, far: bool) -> AABB:
	var id := kind + ("_far" if far else "")
	var root := Mods._model_read(PREFIX + id + ".glb")
	require(root != null, id)
	if not root:
		return AABB()
	var drawn := 0
	var surfaces := 0
	var solids := 0
	var collision_tris := 0
	var bounds := AABB()
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = node.mesh
		if node.name.ends_with("-colonly"):
			solids += 1
			collision_tris += mesh.get_faces().size() / 3
			require(mesh.get_faces().size() >= 36, id + " solid")
			continue
		bounds = mesh.get_aabb()
		drawn += mesh.get_faces().size() / 3
		surfaces += mesh.get_surface_count()
		var mat := mesh.surface_get_material(0) as StandardMaterial3D
		require(mat != null and mat.albedo_texture != null, id + " paint")
		if kind.begins_with("pole"):
			var direction := 1 if kind == "pole_a" else -1
			var ends := {}
			var starts := {}
			for v in mesh.get_faces():
				if absf(v.x) < 0.01 and absf(v.y - (6.9 if roundi(v.z) == 0 else 8.72)) < 0.04:
					starts[roundi(v.z)] = true
				if absf(v.x * direction - 12.0) < 0.01:
					ends[roundi(v.z)] = v.y
			for z in [-1, 0, 1]:
				require(starts.has(z), id + " conductor attachment")
				require(ends.has(z) and absf(ends[z] - (5.6 if z == 0 else 7.4)) < 0.08, id + " sag")
		elif mat:
			require(mat.emission_enabled and mat.emission_texture != null, id + " night")
			if mat.emission_texture:
				var img := mat.emission_texture.get_image()
				var peak := 0.0
				var low := 1.0
				for y in img.get_height():
					for x in img.get_width():
						var red := img.get_pixel(x, y).r
						peak = maxf(peak, red)
						low = minf(low, red)
				require(peak > 0.5 and low < 0.01, id + " selective glow")
	require(surfaces == 1 and solids == (0 if far else 1), id + " surfaces/solids")
	require(drawn > 0 and drawn + collision_tris <= (100 if far else 300), id + " budget")
	print(id, " triangles=", drawn, " collision=", collision_tris, " bounds=", bounds)
	root.free()
	return bounds


func _ready() -> void:
	for kind in ["pole_a", "pole_b", "sodium", "sign"]:
		var near_box := inspect(kind, false)
		var far_box := inspect(kind, true)
		require(near_box.position.distance_to(far_box.position) < 0.15 and
				near_box.end.distance_to(far_box.end) < 0.15, kind + " far alignment")
	print("WEST_OX_STREET: ", "FAIL" if failed else "PASS")
	get_tree().quit(1 if failed else 0)
