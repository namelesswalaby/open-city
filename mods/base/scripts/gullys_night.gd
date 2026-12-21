extends Node
## Elm Street Center only: at night the people in Gully's are lit like its room (walaby, 2026-12-21: "going
## into gullys at night time still shows a players night time texture?"). The room glows by its own paint
## (gullys_finish.gd, SURFACES: a night fill in EMISSION), which lights nobody standing in it, so a player
## or a person inside kept the street's night shading (Windows 622: shirt 31/34/52 in Gully's and in a dark
## plain cafe alike). Two spot lamps without shadows shine down from the ceiling's two light panels
## (art/oxgate_gullys.py, ceiling: 3.30 m up, z 1.80 and 5.40), on while the street lamps are (Daylight.lamps),
## off by day, each reaching only as far as the room so none of it falls on the street outside. Spots, not
## omni lamps: pointed down they leave the ceiling as the finish paints it (an omni lamp put a hot spot there).
## Like the door (gullys_door.gd) they hang under this node, not the block: the square's cache keeps lamps
## (core/baked.gd), and one kept there would be put back beside a new one. Made on each cell_loaded, freed
## on cell_unloaded.
const Daylight := preload("res://core/daylight.gd")
const BLOCK := "base:oxgate_strip_3e"
## In Gully's own metres: in each light panel, just under the ceiling.
const LAMPS := [Vector3(0.0, 3.2, 1.8), Vector3(0.0, 3.2, 5.4)]
const RANGE := 4.6          # the front lamp's reach stops short of the street past the door (z 9.0)
const ANGLE := 70.0         # degrees from straight down: a person at the side booths is still in it
const ENERGY := 2.0
const COLOUR := Color(1.0, 0.84, 0.66)     # the room's own warm fill (SURFACES: warm 1.0, 0.71, 0.43), a little paler
const EVERY := 1.0

var holder: Node3D
var cell := Vector2i(1 << 30, 0)
var _look := 0.0


func _ready() -> void:
	Hooks.on("cell_loaded", _on_loaded)
	Hooks.on("cell_unloaded", _on_unloaded)


func _on_loaded(info: Dictionary) -> void:
	var main := get_tree().current_scene
	if main == null or main.get("city") == null:
		return
	var c: Dictionary = main.city.cells.get(info["cell"], {})
	if c.get("block_id") != BLOCK:
		return
	var block := c.get("root") as Node3D
	var gullys := block.get_node_or_null("OutFastFoodGullys") as Node3D if block != null else null
	if gullys == null:
		return
	_drop()
	cell = info["cell"]
	holder = Node3D.new()
	holder.name = "GullysNight"
	add_child(holder)
	holder.global_transform = gullys.global_transform
	for i in LAMPS.size():
		var lamp := SpotLight3D.new()
		lamp.name = "GullysLamp%d" % i
		lamp.position = LAMPS[i]
		lamp.rotation_degrees = Vector3(-90.0, 0.0, 0.0)      # (a spot shines along its -z: now straight down)
		lamp.spot_range = RANGE
		lamp.spot_angle = ANGLE
		lamp.light_energy = ENERGY
		lamp.light_color = COLOUR
		lamp.light_specular = 0.3
		lamp.shadow_enabled = false
		lamp.add_to_group("room_lights")
		holder.add_child(lamp)
	_switch()


func _on_unloaded(info: Dictionary) -> void:
	if info["cell"] == cell:
		_drop()


func _drop() -> void:
	if is_instance_valid(holder):
		holder.queue_free()
	holder = null


func _switch() -> void:
	holder.visible = Daylight.lamps


func _process(delta: float) -> void:
	if not is_instance_valid(holder):
		return
	_look -= delta
	if _look > 0.0:
		return
	_look = EVERY
	_switch()
