extends Node

const BASE := "res://mods/base/models/west_ox_checkpoint_"
const LIMITS := {"booth": 600, "canopy": 600, "gate": 300, "block": 300, "sandbags": 300, "sign": 300}
var failures := 0


func require(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		print("WEST_OX_CHECKPOINT: ", message)


# All fixed geometry is in model coordinates. Probe each triangle separately
# so a single mesh surrounding an opening doesn't count as a closed wall.
func clear_of(mesh: Mesh, space: AABB) -> bool:
	var faces := mesh.get_faces()
	for i in range(0, faces.size(), 3):
		var bounds := AABB(faces[i], Vector3.ZERO)
		if bounds.expand(faces[i + 1]).expand(faces[i + 2]).intersects(space):
			return false
	return true


func inspect(piece: String, far: bool) -> void:
	var id := piece + ("_far" if far else "")
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(BASE + id + ".glb", state) != OK:
		require(false, id + " missing or unreadable")
		return
	var root := doc.generate_scene(state)
	if root == null:
		require(false, id + " could not instantiate")
		return
	var count := 0
	var paint: Material
	var solid := false
	for child in root.find_children("*", "MeshInstance3D", true, false):
		var part := child as MeshInstance3D
		var mesh := part.mesh
		var collision := str(part.name).ends_with("-colonly")
		if collision:
			solid = solid or mesh.get_faces().size() > 0
		else:
			require(mesh.get_surface_count() == 1, id + " surface count")
			var mat := mesh.surface_get_material(0) as StandardMaterial3D
			require(mat != null and mat.albedo_texture != null, id + " paint missing")
			require(paint == null or paint == mat, id + " extra material")
			paint = mat
			if part.name != &"inside":
				count += int(mesh.get_faces().size() / 3.0)
		if not far and piece == "booth":
			require(clear_of(mesh, AABB(Vector3(-0.5, 0.09, -0.35), Vector3(1, 2, 2.1))), "blocked entrance")
		if piece == "canopy":
			require(clear_of(mesh, AABB(Vector3(-7, 0, -4), Vector3(14, 4.5, 8))), "road obstructed")
	require(count > 0 and count <= (100 if far else int(LIMITS[piece])), id + " exterior triangles %d" % count)
	require(solid != far, id + " collision")
	if piece == "booth" and not far:
		require(root.find_child("inside", true, false) is MeshInstance3D, "booth interior")
	if piece == "gate" and not far:
		var arm := root.find_child("boom", true, false) as MeshInstance3D
		require(arm != null, "missing boom")
		if arm:
			var hit := arm.get_node_or_null("boom-colonly") as MeshInstance3D
			require(hit != null, "missing boom solid")
			for part in [arm, hit]:
				if part == null:
					continue
				var bounds: AABB = part.get_aabb()
				var tip := Vector3(bounds.end.x, 0, 0)
				require((arm.transform * tip).x > 3.1, "short arm")
				arm.rotation.z = PI / 2
				require((arm.transform * tip).y > 4.2 and absf((arm.transform * tip).x) < 0.05, "bad hinge")
				arm.rotation.z = 0
	root.free()


func _ready() -> void:
	for piece in LIMITS:
		inspect(piece, false)
		inspect(piece, true)
	print("WEST_OX_CHECKPOINT: ", "PASS" if failures == 0 else "FAIL")
	get_tree().quit(0 if failures == 0 else 1)
