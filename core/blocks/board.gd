@tool
extends Node3D
## In a station scene (the metro; DEVLOG, Iteration 228, Part 5): the board that counts down to
## the next train. Put the node where the board's face is, its middle, turned so that its -z
## looks out at whoever reads it. `size` is the face's width and height. The trains (step L5)
## write on it; until then it is a dark panel.
##
## In an office lobby (item 793): set `directory` to a file of lobbies/ ("base:sample_offices") and
## the board lists who is on each floor from it, top floor first, a floor marked "closed" outside its
## "open" hours (read by core/hours.gd, so the rule base:town_hours off shows every floor open). It
## reads the hour again every second, on every machine from the host's hour: nothing is sent.

const Hours := preload("res://core/hours.gd")
const FOLDER := "lobbies"

## Width and height of the face, metres.
@export var size := Vector2(2.0, 0.6)
## A lobby's directory: the id of a file in lobbies/ ("" for a station's board).
@export var directory := ""

## What the board shows now, one line a floor, top first (for the checks).
var lines: Array = []
## tools/lobby.gd --lobby-break=fixed: the board shows its own words, not the file's (the check must FAIL).
var fixed := false
var _label: Label3D
var _look := 0.0


func marker(at: Transform3D) -> Dictionary:
	return {"kind": "board", "at": at, "size": size, "directory": directory}


func _ready() -> void:
	if Engine.is_editor_hint() or directory == "":
		return
	var back := MeshInstance3D.new()
	back.name = "Face"
	var quad := QuadMesh.new()
	quad.size = size
	back.mesh = quad
	back.rotation.y = PI                       # (a quad faces +z; the board's face looks out along -z)
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color(0.08, 0.08, 0.09)
	back.material_override = dark
	add_child(back)
	_label = Label3D.new()
	_label.name = "Floors"
	_label.position = Vector3(0, 0, -0.01)
	_label.rotation.y = PI
	_label.pixel_size = 0.0025
	_label.font_size = 40
	_label.width = size.x / _label.pixel_size
	_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	_label.modulate = Color(0.95, 0.92, 0.8)
	add_child(_label)
	refresh()


func _process(delta: float) -> void:
	if _label == null:
		return
	_look -= delta
	if _look <= 0.0:
		_look = 1.0
		refresh()


## Read the file and the hour again, and write the board.
func refresh() -> void:
	lines = floors_at(float(Rules.get_value("base:time_of_day", 13.0)))
	if _label != null:
		_label.text = "\n".join(lines)


## The file named by `directory`, as the mods leave it ({} if none).
func file() -> Dictionary:
	var all: Dictionary = Mods.data(FOLDER)
	return all.get(directory, {})


## The board's lines at `hour`: its title, then each floor of the file, "<floor>  <who, who>", and
## "  closed" after a floor whose "open" span does not hold the hour.
func floors_at(hour: float) -> Array:
	if fixed:
		return ["Lobby", "1  Offices"]
	var f := file()
	var out: Array = []
	if f.has("title"):
		out.append(str(f["title"]))
	for fl in f.get("floors", []):
		if not fl is Dictionary:
			continue
		var line := "%s  %s" % [str(fl.get("floor", "")), ", ".join(PackedStringArray(fl.get("who", [])))]
		if fl.has("open") and not Hours.within(fl["open"], hour):
			line += "  closed"
		out.append(line)
	return out
