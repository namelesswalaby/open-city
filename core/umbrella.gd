extends RefCounted
## The umbrella a walker carries in the rain: the PC's model and pose, for the Mac to hold
## (DEVLOG Iteration 287, Part 8; Windows 100). Who carries one and when is the Mac's
## (core/npc.gd, the weather record's "umbrellas" and "rain"); this only puts one in a hand:
##     Umbrella.give(figure, number)   the figure's arm into the "umbrella" pose, the model in
##                                      its hand, the canopy tinted by the walker's own number
##     Umbrella.take(figure)           the hand emptied, the pose dropped (if it was this one)
## `figure` is core/figure.gd on a person. The numbers are data: mods/base/looks/umbrella.json.
## A look only: nothing here is sent; every machine works out the same umbrella from the
## same number.

static var _data: Dictionary = {}
static var _scene: PackedScene
static var _tinted: Dictionary = {}     # "<canopy material>/<colour>" -> the tinted copy, shared by every umbrella of that colour


static func data() -> Dictionary:
	if _data.is_empty():
		var looks: Dictionary = Mods.data("looks")
		for id in looks:
			if str(id).get_slice(":", 1) == "umbrella":
				_data.merge(looks[id], true)
	return _data


## A new umbrella, its canopy in the colour the walker's number picks (any whole number).
static func make(number: int) -> Node3D:
	if _scene == null:
		_scene = load(str(data().get("model", "res://mods/base/models/umbrella.glb"))) as PackedScene
	if _scene == null:
		return null
	var u := _scene.instantiate() as Node3D
	u.name = "Umbrella"
	var colours: Array = data().get("colours", [])
	if not colours.is_empty():
		var tint := Color.from_string(str(colours[posmod(number, colours.size())]), Color.DIM_GRAY)
		for mi: MeshInstance3D in u.find_children("*", "MeshInstance3D", true, false):
			for s in mi.mesh.get_surface_count():
				var m := mi.mesh.surface_get_material(s)
				if m is BaseMaterial3D and m.resource_name.begins_with("canopy"):
					# One tinted material per colour, kept for good (Iteration 314): a copy made for each
					# umbrella and freed with it printed `Parameter "material" is null` as it went.
					var key := "%s/%s" % [m.resource_name, tint.to_html()]
					if not _tinted.has(key):
						var own := (m as BaseMaterial3D).duplicate() as BaseMaterial3D
						own.albedo_color = tint
						_tinted[key] = own
					mi.set_surface_override_material(s, _tinted[key])
	return u


## The turn of the umbrella in the forearm's own space (data: turn_degrees).
static func turn() -> Basis:
	var t: Array = data().get("turn_degrees", [90.0, 0.0, 0.0])
	return Basis.from_euler(Vector3(deg_to_rad(float(t[0])), deg_to_rad(float(t[1])), deg_to_rad(float(t[2]))))


static func give(figure: Node, number: int) -> bool:
	var u := make(number)
	if u == null or not figure.hold(u, turn()):
		if u != null:
			u.free()
		return false
	figure.pose = str(data().get("pose", "umbrella"))
	return true


static func take(figure: Node) -> void:
	if is_instance_valid(figure.held) and str(figure.held.name) == "Umbrella":
		figure.hold(null)
	if figure.pose == str(data().get("pose", "umbrella")):
		figure.pose = ""
