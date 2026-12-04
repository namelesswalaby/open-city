@tool
extends Node3D
## In a block scene: a thing of the game's that the host puts here when the block comes to
## life (a car, a desk, a barrel, a pane of glass). It is one of the files in a mod's
## props/, vehicles/ or npcs/ folder, named "mod:file". Unlike a model dragged into the
## scene it can be pushed, driven, broken and carried off, and every player sees the same.
##
## The node's place is the thing's middle (a car: a hand's breadth above the ground), and
## its turn about the upright is the way it faces.

## Which thing: "base:police_car", "base:desk", ...
@export var thing := "base:crate":
	set(value):
		thing = value
		_show()
## It starts still, and costs nothing until something touches it. Parked cars are not asleep.
@export var asleep := true
## It is fixed where it stands until someone frees it.
@export var frozen := false
@export var use_color := false:
	set(value):
		use_color = value
		_show()
## Its paint, if use_color is on; otherwise the thing's own.
@export var color := Color.WHITE:
	set(value):
		color = value
		_show()
## For a thing whose size is set where it is used (a pane of glass): width, height, depth.
@export var size := Vector3.ZERO:
	set(value):
		size = value
		_show()


## What this is, as a block data file lists it. `at` is where it stands in the block.
func block_item(at: Transform3D) -> Dictionary:
	var data := {"id": thing, "pos": [at.origin.x, at.origin.y, at.origin.z], "yaw": rad_to_deg(at.basis.get_euler().y), "asleep": asleep, "frozen": frozen}
	if use_color:
		data["color"] = "#" + color.to_html(false)
	if size != Vector3.ZERO:
		data["size"] = [size.x, size.y, size.z]
	return {"list": "entities", "data": data}


func _ready() -> void:
	_show()


## In the editor only: the thing's model, or a box its size. Not saved, not used by the game.
func _show() -> void:
	if not Engine.is_editor_hint() or not is_inside_tree():
		return
	for old in get_children(true):
		if old.has_meta("oc_preview"):
			old.free()
	var mod := thing.get_slice(":", 0)
	var file := thing.get_slice(":", 1)
	var def: Dictionary = {}
	var kind := ""
	for folder in ["props", "vehicles", "npcs"]:
		def = _json("res://mods/%s/%s/%s.json" % [mod, folder, file])
		if not def.is_empty():
			kind = folder
			break
	var model := str(def.get("model", ""))
	var model_mod := mod
	if model == "" and def.has("figure"):
		model_mod = str(def["figure"]).get_slice(":", 0)
		model = str(_json("res://mods/%s/figures/%s.json" % [model_mod, str(def["figure"]).get_slice(":", 1)]).get("model", ""))
	var shown: Node3D = null
	var path := "res://mods/%s/%s" % [model_mod, model]
	if model != "" and ResourceLoader.exists(path):
		shown = (load(path) as PackedScene).instantiate() as Node3D
		var box := _bounds(shown)
		# A loose thing's middle is the node; a vehicle rides a little above the ground.
		shown.position = -box.get_center() if kind == "props" else Vector3(0, -0.3 - box.position.y, 0)
	else:
		var mesh := BoxMesh.new()
		var s = def.get("size", [0.8, 0.8, 0.8])
		mesh.size = size if size != Vector3.ZERO else (Vector3(s[0], s[1], s[2]) if s is Array and s.size() >= 3 else Vector3(0.6, float(def.get("height", 0.8)), 0.6))
		var mat := StandardMaterial3D.new()
		mat.albedo_color = color if use_color else Color.from_string(str(def.get("color", "#b0a080")), Color.GRAY)
		if mat.albedo_color.a < 1.0:
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mesh.material = mat
		shown = MeshInstance3D.new()
		shown.mesh = mesh
	shown.set_meta("oc_preview", true)
	add_child(shown, false, Node.INTERNAL_MODE_BACK)


static func _json(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else {}


static func _bounds(root: Node3D) -> AABB:
	var out := AABB()
	var first := true
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var box: AABB = (root.global_transform.affine_inverse() * m.global_transform if root.is_inside_tree() else _to_root(m, root)) * m.get_aabb()
		out = box if first else out.merge(box)
		first = false
	return out


static func _to_root(n: Node3D, root: Node3D) -> Transform3D:
	var x := Transform3D.IDENTITY
	var at: Node = n
	while at != root and at is Node3D:
		x = (at as Node3D).transform * x
		at = at.get_parent()
	return x
