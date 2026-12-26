extends Node3D
## In a block scene: one poster of a mod's ads/ folder (mods/base/ads/README.md), always the same one,
## on a board. Put the node on the ground (or where the board's foot is), its +z the way the picture
## looks out. The picture is the ads' own (core/ads.gd): a mod that swaps or takes away a poster does so
## here as well, and the board is then bare.

## Which: "base:tolvermill_fest_tall", ...
@export var ad := ""
## The picture's height, metres; its width follows from what the poster "fits" (tall 2 : 3, wide 3 : 1).
@export var high := 1.8
## How high the middle of the picture is over the node.
@export var middle := 1.6
## On two posts of its own; false: it hangs on something that is already there.
@export var legs := true

const SEEN_TO := 160.0
var shown := ""              # the poster on the board now ("" if it is bare), for the checks


func _ready() -> void:
	var ads: Node = get_tree().current_scene.get("ads") if get_tree().current_scene != null else null
	var p: Dictionary = ads.posters.get(ad, {}) if ads != null else {}
	var wide := high * (3.0 if str(p.get("fits", "tall" if ad.ends_with("tall") else "wide")) == "wide" else 2.0 / 3.0)
	_box(Vector3(wide + 0.12, high + 0.12, 0.06), Vector3(0, middle, -0.05), Color("#5a4330"), legs)
	if legs:
		for side in [-1.0, 1.0]:
			_box(Vector3(0.1, middle + 0.3, 0.1), Vector3(side * (wide * 0.5 - 0.1), (middle - 0.3) * 0.5, -0.12), Color("#5a4330"), true)
	if p.is_empty() or ads.off.has(ad):
		return
	var tex: Texture2D = ads.texture_of(ad)
	if tex == null:
		return
	var quad := QuadMesh.new()
	quad.size = Vector2(wide, high)
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = tex
	mat.roughness = 0.9
	quad.material = mat
	var mi := MeshInstance3D.new()
	mi.name = "Picture"
	mi.mesh = quad
	mi.visibility_range_end = SEEN_TO
	add_child(mi)
	mi.position = Vector3(0, middle, 0)
	shown = ad


func _box(size: Vector3, at: Vector3, colour: Color, solid: bool) -> void:
	var mesh := BoxMesh.new()
	mesh.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = colour
	mat.roughness = 0.9
	mesh.material = mat
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.position = at
	mi.visibility_range_end = SEEN_TO
	add_child(mi)
	if solid:
		var body := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		cs.shape = BoxShape3D.new()
		(cs.shape as BoxShape3D).size = size
		body.add_child(cs)
		body.position = at
		add_child(body)
