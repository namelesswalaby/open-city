@tool
extends Path3D
## One road in a scene of roads (mods/<mod>/maps/<map>_roads.tscn; core/road_scene.gd says
## how the game reads it). Draw the curve with Godot's own Path3D tools; set the road's
## settings here in the inspector. The game makes a way of it, as if the map file listed it
## under "ways" (the settings mean what they mean at the top of core/ways.gd).
##
## In the editor the road is drawn as the game first draws it, a plain strip, flat, from the
## places the game will read off the curve (white dots), and a yellow ring wherever this road
## shares a place with another (a junction). None of that is saved or used by the game.
## A point at height 0 lies on the land; any other height is the road's own (a bridge).

const RoadScene := preload("res://core/road_scene.gd")
const Ways := preload("res://core/ways.gd")

## The kind of road: what draws it (mods/*/ways/<kind>.json): "motorway", "avenue",
## "street", "ramp", "country", or a mod's own.
@export var kind := "street":
	set(value):
		kind = value
		_redraw()
## All the lanes, both directions together; a lane is 3.5 m.
@export_range(1, 12) var lanes := 2:
	set(value):
		lanes = value
		_redraw()
## Metres between the two directions.
@export_range(0.0, 30.0, 0.5) var median := 0.0:
	set(value):
		median = value
		_redraw()
## Metres a second (9 is a town street, 31 a motorway).
@export_range(1.0, 60.0, 0.5) var speed := 9.0
## How it ranks where roads meet and shape the same ground: 1 a street, 2 an avenue, 3 a motorway.
@export_range(1, 4) var rank := 1
## Traffic goes from the curve's first point to its last only.
@export var one_way := false
## The last point joins the first.
@export var closed := false:
	set(value):
		closed = value
		_redraw()
## The name the game knows it by (the node's name if empty).
@export var title := ""


## The way's settings, as a map file's "ways" has them (the run is added by core/road_scene.gd).
func way_settings() -> Dictionary:
	return {
		"name": title if title != "" else str(name), "kind": kind, "lanes": lanes, "median": median,
		"speed": speed, "rank": rank, "one_way": one_way, "closed": closed,
	}


func _ready() -> void:
	if Engine.is_editor_hint():
		set_notify_transform(true)
		if not curve_changed.is_connected(_redraw):
			curve_changed.connect(_redraw)
		_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSFORM_CHANGED and Engine.is_editor_hint():
		_redraw()


func _redraw() -> void:
	if not Engine.is_editor_hint() or not is_inside_tree():
		return
	for old in get_children(true):
		if old.has_meta("oc_preview"):
			old.free()
	var top: Node = get_tree().edited_scene_root if get_tree().edited_scene_root else get_parent()
	var shown := preview(top)
	if shown:
		shown.set_meta("oc_preview", true)
		add_child(shown, false, Node.INTERNAL_MODE_BACK)
	# the other roads show where they share a place with this one
	if top:
		for r in RoadScene.roads_under(top):
			if r != self and r.has_method("redraw_alone"):
				r.redraw_alone()


## Redraws this road only (another road changed).
func redraw_alone() -> void:
	if not Engine.is_editor_hint() or not is_inside_tree():
		return
	for old in get_children(true):
		if old.has_meta("oc_preview"):
			old.free()
	var top: Node = get_tree().edited_scene_root if get_tree().edited_scene_root else get_parent()
	var shown := preview(top)
	if shown:
		shown.set_meta("oc_preview", true)
		add_child(shown, false, Node.INTERNAL_MODE_BACK)


## The drawing: a MeshInstance3D in this road's own space with the strip, a dot at each place
## and a ring at each place shared with another road; its metadata "places" and "shared"
## count them (tools/road_scene.gd reads them). `top` is the scene's root.
func preview(top: Node) -> MeshInstance3D:
	if top == null or curve == null or curve.point_count < 2:
		return null
	var mine: Dictionary = {}
	var shared := 0
	var all := RoadScene.ways_of(top)
	for way: Dictionary in all:
		if way["name"] == way_settings()["name"]:
			mine = way
	if mine.is_empty():
		return null
	# every other road's places, to find the shared ones
	var theirs: Array = []
	for way: Dictionary in all:
		if way["name"] != mine["name"]:
			for p: Array in way["run"]:
				theirs.append(Vector2(float(p[0]), float(p[1])))
	var to_own := _scene_transform(top).affine_inverse()
	var run := PackedVector3Array()
	for p: Array in mine["run"]:
		run.append(Vector3(float(p[0]), 0.0, float(p[1])))
	var half := (lanes * Ways.LANE + median) * 0.5 + Ways.VERGE
	var mesh := ImmediateMesh.new()
	var lift := Vector3(0.0, 0.05, 0.0)
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES, _material(Color(0.22, 0.22, 0.25)))
	var edges: Array = Ways.flat_strip(run, half, closed)
	var count := edges.size() + (1 if closed and edges.size() > 2 else 0)
	for i in count - 1:
		var a: Array = edges[i]
		var b: Array = edges[(i + 1) % edges.size()]
		for v: Vector3 in [a[0], b[0], a[1], a[1], b[0], b[1]]:
			mesh.surface_add_vertex(to_own * (v + lift))
	mesh.surface_end()
	mesh.surface_begin(Mesh.PRIMITIVE_LINES, _material(Color.WHITE))
	for p in run:
		_ring(mesh, to_own, p + lift * 2.0, 1.0)
	mesh.surface_end()
	var meets: Array = []
	for p in run:
		for q: Vector2 in theirs:
			if Vector2(p.x, p.z).distance_to(q) <= Ways.JOIN:
				meets.append(p)
				break
	shared = meets.size()
	if shared > 0:
		mesh.surface_begin(Mesh.PRIMITIVE_LINES, _material(Color(1.0, 0.85, 0.1)))
		for p: Vector3 in meets:
			_ring(mesh, to_own, p + lift * 3.0, half + 2.0)
		mesh.surface_end()
	var shown := MeshInstance3D.new()
	shown.mesh = mesh
	shown.set_meta("places", run.size())
	shown.set_meta("shared", shared)
	return shown


func _scene_transform(top: Node) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var n: Node = self
	while n != null and n != top:
		if n is Node3D:
			xf = (n as Node3D).transform * xf
		n = n.get_parent()
	return xf


static func _ring(mesh: ImmediateMesh, xf: Transform3D, at: Vector3, r: float) -> void:
	for s in 16:
		for t in [s, s + 1]:
			var a: float = TAU * t / 16.0
			mesh.surface_add_vertex(xf * (at + Vector3(cos(a) * r, 0.0, sin(a) * r)))


static func _material(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.no_depth_test = false
	return m
