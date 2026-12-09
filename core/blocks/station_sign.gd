@tool
extends Node3D
## In a station scene (item 352): the lit sign at a street entrance's top, the line's mark (a roundel in the
## line's colour) beside the station's name, on a panel held up on two posts, with a lamp on each post. Put the
## node at the panel's middle, its -z looking out at whoever comes to the stair. The words are the station's
## "title" and the mark's colour the line's "color" (mods/base/maps/<map>.json, "lines"), read when the game
## stands the scene (core/lines.gd names it Station_<name>), so one scene serves every station of its kind. In
## the editor it reads "Station". Nothing of it is solid: it stands over the railings' ends, out of the way in.

## The panel's width and height, metres.
@export var size := Vector2(3.6, 0.7)
## How high the panel's middle is over the node's feet (the street), metres: the posts are this tall.
@export var height := 2.7
## The panel's glow and the lamps' light, at every hour (it is a lit sign; the street lamps keep the hours).
@export var glow := Color(0.97, 0.96, 0.92)
@export var lamp := Color(1.0, 0.92, 0.75)

var title := "Station"
var line_color := Color("#2f6fd0")


func _ready() -> void:
	if not Engine.is_editor_hint():
		_read_station()
	_build()


func _read_station() -> void:
	var n: Node = get_parent()
	while n != null and not str(n.name).begins_with("Station_"):
		n = n.get_parent()
	if n == null:
		return
	var nm := str(n.name).trim_prefix("Station_")
	var main: Node = get_tree().root.get_node_or_null("Main")
	var city: Object = main.get("city") if main != null else null
	var ways: Object = city.get("ways") if city != null else null
	var lines: Object = ways.get("lines") if ways != null else null
	if lines == null:
		return
	for rec: Dictionary in (lines.get("list") as Dictionary).values():
		for st: Dictionary in rec.get("stations", []):
			if str(st.get("name", "")) == nm:
				title = str(st.get("title", nm))
				line_color = Color.from_string(str(rec.get("color", "#2f6fd0")), line_color)
				return


func _box(at: Vector3, sz: Vector3, mat: Material) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = sz
	m.mesh = b
	m.material_override = mat
	m.position = at
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m, false, Node.INTERNAL_MODE_BACK)
	return m


func _mat(c: Color, lit: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 0.5
	if lit > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = lit
	return m


func _build() -> void:
	var steel := _mat(Color(0.17, 0.23, 0.21), 0.0)
	var half := size.x * 0.5 + 0.12
	# two posts, the panel between them, a dark frame round it
	for sx in [-1.0, 1.0]:
		_box(Vector3(sx * half, (height + size.y * 0.5 + 0.35) * 0.5, 0.0), Vector3(0.1, height + size.y * 0.5 + 0.35, 0.1), steel)
		# a lamp on each post's top: a lit globe and its light
		_box(Vector3(sx * half, height + size.y * 0.5 + 0.5, 0.0), Vector3(0.3, 0.3, 0.3), _mat(lamp, 4.0))
		var l := OmniLight3D.new()
		l.light_color = lamp
		l.light_energy = 1.2
		l.omni_range = 7.0
		l.position = Vector3(sx * half, height + size.y * 0.5 + 0.5, 0.0)
		add_child(l, false, Node.INTERNAL_MODE_BACK)
	_box(Vector3(0, height, 0), Vector3(size.x + 0.14, size.y + 0.14, 0.1), steel)
	_box(Vector3(0, height, 0), Vector3(size.x, size.y, 0.14), _mat(glow, 1.6))
	# the line's mark at the panel's left on both faces, and the station's name beside it
	for face in [-1.0, 1.0]:
		var mark := MeshInstance3D.new()
		var disc := CylinderMesh.new()
		disc.top_radius = size.y * 0.38
		disc.bottom_radius = size.y * 0.38
		disc.height = 0.02
		mark.mesh = disc
		mark.material_override = _mat(line_color, 1.2)
		mark.rotation = Vector3(PI * 0.5, 0, 0)
		mark.position = Vector3(face * (size.x * 0.5 - size.y * 0.5), height, face * -0.08)
		add_child(mark, false, Node.INTERNAL_MODE_BACK)
		var bar := _box(Vector3(face * (size.x * 0.5 - size.y * 0.5), height, face * -0.095), Vector3(size.y * 0.95, size.y * 0.16, 0.01), _mat(Color(0.12, 0.14, 0.2), 0.0))
		bar.name = "Bar"
		var words := Label3D.new()
		words.text = title.to_upper()
		words.font_size = 64
		words.pixel_size = 0.0055
		words.outline_size = 0
		words.modulate = Color(0.1, 0.12, 0.18)
		words.double_sided = false
		words.shaded = false
		words.position = Vector3(-face * (size.y * 0.45), height, face * -0.08)
		words.rotation = Vector3(0, 0.0 if face < 0.0 else PI, 0)     # (turned so it reads from the face it is on: seen in the pictures)
		words.name = "Words"
		add_child(words, false, Node.INTERNAL_MODE_BACK)
