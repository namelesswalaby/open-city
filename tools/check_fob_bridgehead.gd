## godot --headless --path . tools/check_fob_bridgehead.tscn [-- --break=clear|--break=door]
## Read the delivered files directly, including collision triangles before editor conversion.
extends Node

const BASE := "res://mods/base/"
const SIZE := { # X, Y up, Z toward traffic
	"gatehouse": Vector3(7, 4, 5),
	"canopy": Vector3(8, 5.6, 10),
	"scanner": Vector3(4.6, 5, 1.2),
	"arm": Vector3(4.6, 1.2, 0.5),
	"arm_up": Vector3(0.7, 5, 0.5),
	"chicane": Vector3(3, 1, 1),
	"sign": Vector3(3, 3.2, 0.3),
}
const EPS := 0.002
var faults := 0


func expect(ok: bool, message: String) -> void:
	if not ok:
		print("FAIL ", message)
		faults += 1


func bounds(faces: PackedVector3Array) -> AABB:
	var box := AABB(faces[0], Vector3.ZERO)
	for p in faces:
		box = box.expand(p)
	return box


# All the openings are rectangular. A triangle's box must miss the entire swept
# volume, including triangles with both ends outside it (e.g. a closed door).
func clear(faces: PackedVector3Array, low: Vector3, high: Vector3) -> bool:
	var passage := AABB(low, high - low).grow(-EPS)
	for i in range(0, faces.size(), 3):
		if passage.intersects(AABB(faces[i], Vector3.ZERO).expand(faces[i + 1]).expand(faces[i + 2])):
			return false
	return true


func hits(faces: PackedVector3Array, a: Vector3, b: Vector3) -> bool:
	for i in range(0, faces.size(), 3):
		if Geometry3D.segment_intersects_triangle(a, b, faces[i], faces[i + 1], faces[i + 2]) != null:
			return true
	return false


func check_shape(piece: String, faces: PackedVector3Array, label: String) -> void:
	match piece:
		"canopy":
			expect(clear(faces, Vector3(-3.5, 0, -6), Vector3(3.5, 4.6, 6)), label + " lane blocked")
			for x in [-3.75, 3.75]:
				for z in [-3.75, 3.75]:
					expect(hits(faces, Vector3(x, 1, z + 1), Vector3(x, 1, z - 1)), label + " post missing")
			expect(hits(faces, Vector3(0, 6, 0), Vector3(0, 4.6, 0)), label + " roof missing")
		"scanner":
			expect(clear(faces, Vector3(-1.8, 0, -1), Vector3(1.8, 4.5, 1)), label + " arch blocked")
			for x in [-2.05, 2.05]:
				expect(hits(faces, Vector3(x, 1, 1), Vector3(x, 1, -1)), label + " upright missing")
			expect(hits(faces, Vector3(0, 6, 0), Vector3(0, 4.5, 0)), label + " header missing")
		"gatehouse":
			expect(clear(faces, Vector3(1.6, 0.025, -0.8), Vector3(2.6, 2.025, 3)), label + " doorway shut")
			expect(hits(faces, Vector3(0, 1, -3), Vector3(0, 1, -1)), label + " rear wall missing")
			if not label.ends_with("_far"):
				expect(hits(faces, Vector3(0, 2, 1.4), Vector3(0, 0.4, 1.4)), label + " counter missing")
		"arm", "arm_up":
			var x := -1.95 if piece == "arm" else 0.0
			expect(hits(faces, Vector3(x, 0.4, 1), Vector3(x, 0.4, -1)), label + " drive post missing")
			var tip := Vector3(2, 0.95, 0) if piece == "arm" else Vector3(0.2, 4.8, 0)
			expect(hits(faces, tip + Vector3.BACK, tip + Vector3.FORWARD), label + " boom missing")
		"sign":
			expect(clear(faces, Vector3(-0.8, 0, -1), Vector3(0.8, 1.1, 1)), label + " filled below sign")
			expect(hits(faces, Vector3(0, 2, 1), Vector3(0, 2, -1)), label + " panel missing")
			for x in [-1.05, 1.05]:
				expect(hits(faces, Vector3(x, 0.5, 1), Vector3(x, 0.5, -1)), label + " leg missing")
		"chicane":
			expect(hits(faces, Vector3(0, 0.6, 1), Vector3(0, 0.6, -1)), label + " block missing")
			# Probe the actual slope. A bevel and a square corner have identical triangle bounds.
			for x in [-1.32, 0, 1.32]:
				for side in [-1, 1]:
					var edge := Vector3(x, 0.955, side * 0.46)
					expect(hits(faces, edge + Vector3.UP * 0.004, edge - Vector3.UP * 0.004),
							label + " missing bevel")


func inspect(piece: String, far: bool) -> void:
	var id := "fob_bridgehead_" + piece + ("_far" if far else "")
	var path := BASE + "models/" + id + ".glb"
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if not FileAccess.file_exists(path) or doc.append_from_file(path, state) != OK:
		expect(false, id + " missing or unreadable")
		return
	var scene := doc.generate_scene(state)
	if scene == null:
		expect(false, id + " invalid scene")
		return
	var materials := state.get_materials()
	expect(materials.size() == 1, id + " one material required")
	var drawn := PackedVector3Array()
	var solid := PackedVector3Array()
	var room := PackedVector3Array()
	var meshes := scene.find_children("*", "MeshInstance3D", true, false)
	if scene is MeshInstance3D:
		meshes.append(scene)
	for node: MeshInstance3D in meshes:
		var t := node.transform
		var parent := node.get_parent()
		while parent is Node3D:
			t = parent.transform * t
			parent = parent.get_parent()
		var mesh := node.mesh
		var faces := t * mesh.get_faces()
		if node.name == &"solid-colonly":
			solid.append_array(faces)
			continue
		expect(mesh.get_surface_count() == 1, id + " single surface per mesh")
		for i in mesh.get_surface_count():
			var mat := mesh.surface_get_material(i) as StandardMaterial3D
			expect(mat != null and materials.has(mat) and mat.albedo_texture != null
					and mesh.surface_get_format(i) & Mesh.ARRAY_FORMAT_TEX_UV != 0, id + " painted UVs")
			if piece in ["canopy", "scanner", "arm", "arm_up", "gatehouse"]:
				expect(mat != null and mat.emission_enabled and mat.emission_texture != null, id + " night texture")
		if node.name == &"inside" and piece == "gatehouse" and not far:
			room.append_array(faces)
		else:
			drawn.append_array(faces)
	var tris := int(drawn.size() / 3.0)
	var limit := 100 if far else (600 if piece == "gatehouse" else 300)
	expect(tris > 0 and tris <= limit, id + " exterior triangle count " + str(tris))
	if piece == "gatehouse" and not far:
		expect(hits(room, Vector3(0, 2, 1.4), Vector3(0, 0.4, 1.4)), id + " inside room with counter")
	drawn.append_array(room)
	if not drawn.is_empty():
		var size: Vector3 = SIZE[piece]
		var box := bounds(drawn)
		expect(box.size.distance_to(size) < EPS and box.position.distance_to(Vector3(-size.x/2, 0, -size.z/2)) < EPS,
				id + " bounds " + str(box))
		check_shape(piece, drawn, id)
		if not far:
			expect(not solid.is_empty() and bounds(solid).size.distance_to(size) < EPS
					and bounds(solid).position.distance_to(box.position) < EPS, id + " shaped solid bounds")
			var args := OS.get_cmdline_user_args() + OS.get_cmdline_args()
			if piece == "canopy" and "--break=clear" in args:
				var post := BoxMesh.new()
				post.size = Vector3(0.4, 5, 0.4)
				solid.append_array(Transform3D(Basis.IDENTITY, Vector3(1.75, 2.5, 0)) * post.get_faces())
			if piece == "gatehouse" and "--break=door" in args:
				var door := BoxMesh.new()
				door.size = Vector3(1.4, 2.3, 0.14)
				solid.append_array(Transform3D(Basis.IDENTITY, Vector3(2.1, 1.15, 2.1)) * door.get_faces())
			check_shape(piece, solid, id + " solid")
		print(id, " ", box.size, " exterior=", tris, " inside=", room.size()/3.0, " solid=", solid.size()/3.0)
	scene.free()


# core/vehicle.gd stacks the cabin on body_at + body height, then adds
# cargo-bed boxes. Sweep this envelope through both 3.5 m lanes end to end.
func check_vehicles() -> void:
	for vehicle in ["army_truck", "bus"]:
		var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(BASE + "vehicles/" + vehicle + ".json"))
		var width := maxf(spec.body[0], spec.cabin[0])
		var height := float(spec.get("body_at", 0.25)) + float(spec.body[1]) + float(spec.cabin[1])
		for extra in spec.get("solid", []):
			width = maxf(width, 2 * absf(extra.pos[0]) + extra.size[0])
			height = maxf(height, extra.pos[1] + 0.5 * extra.size[1])
		expect(width <= 3.5 and height <= 4.6, vehicle + " exceeds tested lane envelope")
		print("base:", vehicle, " collision width=", width, " height=", height)


func _ready() -> void:
	check_vehicles()
	for piece in SIZE:
		inspect(piece, false)
		inspect(piece, true)
	print("FOB_BRIDGEHEAD: ", "PASS" if faults == 0 else "FAIL (%d)" % faults)
	get_tree().quit(0 if faults == 0 else 1)
