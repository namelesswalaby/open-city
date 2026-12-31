extends Node

# Inspect the shipped GLBs before the loader removes collision-only meshes.
const HEIGHTS := {"straight": 6.0, "end": 6.0, "tower": 9.6, "flood": 8.0,
	"strobe": 1.2, "blast": 2.0}
var failures: Array[String] = []


func _check(piece: String, far: bool) -> void:
	var id := "west_ox_wall_" + piece + ("_far" if far else "")
	var file := FileAccess.open("res://mods/base/models/" + id + ".glb", FileAccess.READ)
	if file == null or file.get_buffer(4).get_string_from_ascii() != "glTF":
		failures.append(id + " missing or invalid")
		return
	file.seek(12)
	var length := file.get_32()
	file.seek(20)
	var data = JSON.parse_string(file.get_buffer(length).get_string_from_utf8())
	if typeof(data) != TYPE_DICTIONARY or data.get("materials", []).size() != 1:
		failures.append(id + " needs one painted material")
		return
	var mat: Dictionary = data.materials[0]
	if not mat.get("pbrMetallicRoughness", {}).has("baseColorTexture"):
		failures.append(id + " missing sheet")
	if piece in ["flood", "strobe"] and not mat.has("emissiveTexture"):
		failures.append(id + " missing night texture")
	var surfaces := 0
	var solids := 0
	var limit := 100 if far else (600 if piece == "tower" else 300)
	for item in data.nodes:
		if not item.has("mesh"):
			continue
		for p in data.meshes[item.mesh].primitives:
			var count := int(data.accessors[p.indices].count)
			if item.name.ends_with("-colonly"):
				solids += count
				continue
			surfaces += 1
			if count < 3 or count > 3 * limit or not p.attributes.has("TEXCOORD_0"):
				failures.append(id + " triangle budget or UVs")
			var a: Dictionary = data.accessors[p.attributes.POSITION]
			if absf(a.min[1]) > 0.001 or absf(a.max[1] - HEIGHTS[piece]) > 0.001:
				failures.append(id + " base or height")
			if piece == "straight" and (absf(a.min[2] + 5) > 0.001 or absf(a.max[2] - 5) > 0.001):
				failures.append(id + " must tile every 10 m north-south")
	if surfaces != 1 or (solids == 0) != far:
		failures.append(id + " surface or collision count")


func _ready() -> void:
	for piece in HEIGHTS:
		_check(piece, false)
		_check(piece, true)
	for problem in failures:
		print(problem)
	print("WEST_OX_WALL: ", "PASS" if failures.is_empty() else "FAIL")
	get_tree().quit(0 if failures.is_empty() else 1)
