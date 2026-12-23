extends Node
## Occluders from buildings (card H02): a tall plain building hides what stands behind it, so the
## renderer need not draw that. The engine culls against what it is told is solid and nothing else, so
## each such building gets one box, a little inside its own walls and never above them (the far view's
## box is taller than the walls, for the roof, and would hide things seen over the eaves).
##
## core/city.gd adds one of these to the city (setup). It listens for a square being shown (the
## "cell_loaded" hook, on every machine: built, read from its kept file or put back from memory) and
## hangs the square's boxes on the square's own "Buildings" mesh. So they go wherever those walls go:
## hidden with them, taken down, kept in memory, freed. They are made after the square is
## whole, from outside the scripts that shape a square (core/baked.gd, SHAPERS), so they are never in a kept file
## and no kept square's stamp knows them. While a square fades in (core/square_fade.gd) its walls are
## see-through, so its boxes wait until it is whole.
##
## Numbers and places are data: mods/<mod>/occluders/<name>.json, one file a map (a later mod's file
## for the same map adds its squares and has the last word on the numbers):
##     { "map": "base:region",
##       "walls_high": 12, "walls_wide": 10,    metres: a lower building, or one narrower either way, gets none
##       "inset": 0.5,                          metres the box stays inside the walls and under their top
##       "squares": [[-3, -6]] }                the squares whose buildings get one
## What gets none, whatever its size: a building that is a model (a block scene's piece: its walls are
## not a plain box), and one you can walk into (its walls have openings, and the camera goes inside).
##
## --occluders-off (any run): no boxes at all. set_on() does the same while the game runs (tools/occluders.gd).

const SquareFade := preload("res://core/square_fade.gd")
const GROUP := "building_occluders"
const LEAST_INSET := 0.1         # whatever a data file says: a box on the walls' own plane would fight them

static var fault := ""           # --occluders-break=... (tools/occluders.gd's made faults: big, stale, fade)

var on := true
var high := 12.0
var wide := 10.0
var inset := 0.5
var squares: Dictionary = {}     # Vector2i -> true

@onready var city: Node = get_parent()


func _ready() -> void:
	name = "Occluders"
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--occluders-break="):
			fault = a.get_slice("=", 1)
	on = not "--occluders-off" in OS.get_cmdline_user_args()
	var files: Dictionary = Mods.data("occluders")
	for id: String in files:
		var d: Dictionary = files[id]
		if str(d.get("map", "")) != str(city.main.map_id):
			continue
		high = float(d.get("walls_high", high))
		wide = float(d.get("walls_wide", wide))
		inset = maxf(float(d.get("inset", inset)), LEAST_INSET)
		for at: Array in d.get("squares", []):
			squares[Vector2i(int(at[0]), int(at[1]))] = true
	if not squares.is_empty():
		Hooks.on("cell_loaded", _on_cell_loaded)


## Square k is shown: its boxes made, unless it was put back from memory with them.
func _on_cell_loaded(info: Dictionary) -> void:
	var k: Vector2i = info["cell"]
	if not squares.has(k):
		return
	var root: Node3D = city.cell_at(k)["root"]
	var walls := root.get_node_or_null("Buildings") as MeshInstance3D
	if walls == null:
		return
	var holder := walls.get_node_or_null("Occluders") as Node3D
	if holder == null:
		holder = _make(city._on_land(k), root)
		if fault == "stale":
			holder.position = root.position
			city.add_child(holder)
			return
		walls.add_child(holder)
		root.child_entered_tree.connect(_on_child)
		if root.has_node("SquareFade"):
			_on_child(root.get_node("SquareFade"))
	for o: Node3D in holder.get_children():
		o.visible = on                    # (switched while it was out of the tree)


## Whoever makes a square fade in (city.gd as it is shown, weather_keeper.gd as the fog lets go of it)
## puts a SquareFade under it: its walls are see-through until that goes, so its boxes wait as long.
func _on_child(node: Node) -> void:
	if node.get_script() != SquareFade or fault == "fade":
		return
	var holder := node.get_parent().get_node_or_null("Buildings/Occluders") as Node3D
	if holder != null:
		holder.hide()
		node.tree_exited.connect(holder.show, CONNECT_ONE_SHOT)


## The boxes of the buildings on `land` (the square's block stood on its land, city._on_land: what its
## walls were built from), each named after its building, in the square's own space.
func _make(land: Dictionary, root: Node3D) -> Node3D:
	var holder := Node3D.new()
	holder.name = "Occluders"
	holder.add_to_group(GROUP)
	for b: Dictionary in land.get("buildings", []):
		if b.get("piece", false) or b.get("enterable", false):
			continue
		var s: Array = b.get("size", [10, 4, 10])
		var size := Vector3(s[0], s[1], s[2])
		if size.y < high or minf(size.x, size.z) < wide:
			continue
		var p: Array = b.get("pos", [0, 0, 0])
		var foot := Vector3(p[0], p[1], p[2])
		var id := str(b.get("id", "building"))
		var stood := root.get_node_or_null(NodePath(id)) as Node3D
		if stood == null or not stood.position.is_equal_approx(foot):
			continue                      # (its stand-in is not where the walls should be: no box for walls that may not be there)
		var shape := BoxOccluder3D.new()
		shape.size = size - Vector3(inset * 2.0, inset, inset * 2.0)
		var o := OccluderInstance3D.new()
		o.name = id
		o.occluder = shape
		o.position = foot + Vector3.UP * shape.size.y * 0.5
		if fault == "big":
			shape.size = size + Vector3.ONE * 2.0
			o.position = foot + Vector3.UP * size.y * 0.5
		holder.add_child(o)
	return holder


## Every box on or off, now and for the squares that come after (to measure what they are worth).
func set_on(value: bool) -> void:
	on = value
	for holder: Node in get_tree().get_nodes_in_group(GROUP):
		for o: Node3D in holder.get_children():
			o.visible = on
