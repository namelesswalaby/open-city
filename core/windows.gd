extends Node
## Building windows that break. A building's windows are painted on its walls by one shader
## (core/building_detail.gd), so a broken one is a pane laid over the painted one: the dark
## room behind, and the jagged glass still in the frame.
##
## The host decides: a bullet that lands on a pane (shot()) or a blast near one (blast())
## adds the pane's middle to `broken`, a list every machine is sent (Net.share "windows",
## so someone who joins later gets it too). Each machine shows the panes of the blocks it has
## built, and a block built later gets its own when it arrives. The sound and the falling
## glass are a message of their own (_broke), for those who were there when it happened. The newest `MOST` are kept.
## The rule "Windows break" (base:windows_break) off: nothing new breaks.
## Not yet: shop fronts and other glass that is a model of its own, and a hole to climb through.

const BuildingDetail := preload("res://core/building_detail.gd")
const Look := preload("res://core/look.gd")

const MOST := 240            # panes kept; the oldest is mended when another breaks
const MOST_PER_BLAST := 24
const KEY := "windows"

const SHADER := """
shader_type spatial;
render_mode cull_back;
instance uniform float seed = 0.0;
instance uniform vec3 glass = vec3(0.16, 0.21, 0.28);
instance uniform vec2 size = vec2(1.0, 1.0);      // the pane, in metres

void vertex() {
	//@snap
}

float hash(float n) {
	return fract(sin(n * 127.1 + seed * 311.7) * 43758.5453);
}

// The point of the hole's edge on spoke `a`, in metres from where the glass was hit (which is `from_mid` from the pane's middle).
vec2 corner(float a, float spokes, vec2 from_mid) {
	float th = ((a - hash(3.0)) / spokes - 0.5) * 6.2831853;
	vec2 way = vec2(cos(th), sin(th));
	vec2 t = (sign(way) * size * 0.5 - from_mid) / (way + sign(way) * 0.0001 + 0.00001);
	return way * min(t.x, t.y) * mix(0.42, 0.93, hash(mod(a, spokes) + 10.0));
}

void fragment() {
	// Where the stone went through, and how far the hole reaches along each of `spokes` ways out of it.
	vec2 hit = vec2(0.5) + (vec2(hash(1.0), hash(2.0)) - 0.5) * 0.3;
	vec2 d = (UV - hit) * size;
	float spokes = 11.0;
	float turn = (atan(d.y, d.x) / 6.2831853 + 0.5) * spokes + hash(3.0);
	float a = floor(turn);
	float f = fract(turn);
	// The hole's edge runs straight from one spoke's point to the next: each point is some way out towards the frame.
	vec2 from_mid = (hit - 0.5) * size;
	vec2 p0 = corner(a, spokes, from_mid);
	vec2 p1 = corner(a + 1.0, spokes, from_mid);
	vec2 side = p1 - p0;
	bool gone = side.x * (d.y - p0.y) - side.y * (d.x - p0.x) > 0.0;
	float far = length(d);
	if (gone) {
		// The room: dark, a little lighter low down where the daylight reaches the floor.
		ALBEDO = vec3(0.012, 0.012, 0.014) + vec3(0.02, 0.018, 0.016) * smoothstep(0.75, 1.0, UV.y);
		ROUGHNESS = 1.0;
	} else {
		float crack = min(f, 1.0 - f) / spokes * far * 6.2831853;      // metres from the nearest crack
		vec3 col = glass * mix(0.7, 1.15, hash(a + 50.0));
		if (crack < 0.012) {
			col = glass * 1.5 + 0.12;
		}
		ALBEDO = col;
		ROUGHNESS = 0.25;
	}
}
"""

var main: Node
var broken := PackedVector3Array()      # the middle of each broken pane, in the world (the host's list, and what every machine was last sent)
var counts := {"shot": 0, "blast": 0, "shown": 0, "bursts": 0}

var _panes: Dictionary = {}             # Vector3i (the pane's middle, in tenths of a metre) -> its MeshInstance3D
var _material: ShaderMaterial
var _since := 0.0


func setup(m: Node) -> void:
	main = m
	Net.shared_changed.connect(_on_shared)
	if Net.shared.has(KEY):
		_on_shared(KEY, Net.shared[KEY])


## The host's: a bullet has landed at `point`. Breaks the pane there, if it is on one. True if it did.
func shot(point: Vector3) -> bool:
	if not _may_break():
		return false
	for found in _lookup(point, 0.0, 1):
		if _add(found):
			counts["shot"] += 1
			_send()
			_broke.rpc(PackedVector3Array([found["world"]]))
			return true
	return false


## The host's: something has burst at `at`. Breaks the panes within `radius`, nearest first. How many.
func blast(at: Vector3, radius: float) -> int:
	if not _may_break() or radius <= 0.0:
		return 0
	var added := 0
	var new := PackedVector3Array()
	for found in _lookup(at, radius, MOST_PER_BLAST + broken.size()):      # (those already broken do not count towards the most)
		if added >= MOST_PER_BLAST:
			break
		if _add(found):
			added += 1
			new.append(found["world"])
	if added > 0:
		counts["blast"] += added
		_send()
		_broke.rpc(new)
	return added


## The middle of the pane nearest `point` within `radius`, on the blocks this machine has built; Vector3.INF if there is none.
func nearest(point: Vector3, radius: float) -> Vector3:
	for found in _lookup(point, radius, 1):
		return found["world"]
	return Vector3.INF


## The host's: every window is whole again.
func mend() -> void:
	if multiplayer.is_server() and not broken.is_empty():
		broken = PackedVector3Array()
		_send()


## Is the pane whose middle is at `mid` broken?
func is_broken(mid: Vector3) -> bool:
	return _at(mid) != -1


## Every pane on this machine's built blocks within `radius` of `point`, as building_detail's
## pane() gives them with "mid" in the world and "on" the mesh they belong to; radius 0: only the one `point` is on.
func _lookup(point: Vector3, radius: float, most: int) -> Array:
	var out: Array = []
	var city = main.get("city")
	if city == null:
		return out
	var k: Vector2i = city.cell_of(point)
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			var c := k + Vector2i(dx, dz)
			if (radius <= 0.0 and c != k) or not city.is_loaded(c):
				continue
			for node in city.cell_at(c)["root"].get_children():
				if not node.has_meta("walls"):
					continue
				var local: Vector3 = node.global_transform.affine_inverse() * point
				var walls: Array = node.get_meta("walls")
				var got: Array = BuildingDetail.windows_near(walls, local, radius, most) if radius > 0.0 else [BuildingDetail.window_at(walls, local)]
				for pane: Dictionary in got:
					if pane.is_empty():
						continue
					pane["on"] = node
					pane["world"] = node.global_transform * pane["mid"]
					out.append(pane)
	if radius > 0.0:
		out.sort_custom(func(a, b): return a["world"].distance_squared_to(point) < b["world"].distance_squared_to(point))
		out = out.slice(0, most)
	return out


func _may_break() -> bool:
	return multiplayer.is_server() and bool(Rules.get_value("base:windows_break", true))


func _add(pane: Dictionary) -> bool:
	if _at(pane["world"]) != -1:
		return false
	broken.append(pane["world"])
	while broken.size() > MOST:
		broken.remove_at(0)
	Hooks.emit("window_broken", {"at": pane["world"]})
	return true


func _at(mid: Vector3) -> int:
	for i in broken.size():
		if broken[i].distance_squared_to(mid) < 0.01:
			return i
	return -1


func _send() -> void:
	Net.share(KEY, broken)


static func _key(p: Vector3) -> Vector3i:
	return Vector3i((p * 10.0).round())


func _on_shared(key: String, value) -> void:
	if key != KEY or not value is PackedVector3Array:
		return
	broken = value
	_show()


func _process(delta: float) -> void:
	_since += delta
	if _since >= 0.5:        # a block built since then gets its panes, quietly
		_since = 0.0
		if not broken.is_empty() or not _panes.is_empty():
			_show()


## Puts a pane over every broken window of the blocks this machine has built, and takes away
## the panes of windows no longer in the list.
func _show() -> void:
	var wanted: Dictionary = {}
	for p in broken:
		var k := _key(p)
		wanted[k] = true
		if _panes.has(k) and is_instance_valid(_panes[k]):
			continue
		_panes.erase(k)
		for pane in _lookup(p, 0.0, 1):
			_panes[k] = _make(pane)
			counts["shown"] += 1
			break
	for k in _panes.keys():
		if not wanted.has(k) or not is_instance_valid(_panes[k]):
			if is_instance_valid(_panes[k]):
				_panes[k].queue_free()
			_panes.erase(k)


## How many panes this machine is showing.
func shown() -> int:
	var n := 0
	for k in _panes:
		if is_instance_valid(_panes[k]):
			n += 1
	return n


func _make(pane: Dictionary) -> MeshInstance3D:
	if _material == null:
		var shader := Shader.new()
		shader.code = Look.with_snap(SHADER)
		_material = ShaderMaterial.new()
		_material.shader = shader
	var u: Vector3 = pane["u"]
	var v: Vector3 = pane["v"]
	var n: Vector3 = pane["n"]
	var quad := QuadMesh.new()
	quad.size = Vector2(u.length(), v.length()) + Vector2(0.08, 0.08)      # a little over the painted glass all round, so a lit window's edge does not show past it
	var mi := MeshInstance3D.new()
	mi.name = "BrokenWindow"
	mi.add_to_group("broken_windows")
	mi.mesh = quad
	mi.material_override = _material
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# The quad faces along its own z, its x across the window and its y up it. A hair proud of the wall.
	var x := u.normalized()
	if x.cross(v.normalized()).dot(n) < 0.0:
		x = -x
	mi.transform = Transform3D(Basis(x, v.normalized(), n), pane["mid"] + n * 0.012)
	var where: Vector3 = pane["world"]
	var glass: Color = (pane["glass"] as Color).srgb_to_linear()
	mi.set_instance_shader_parameter("seed", fposmod(where.x * 1.31 + where.y * 2.17 + where.z * 0.73, 97.0))
	mi.set_instance_shader_parameter("glass", Vector3(glass.r, glass.g, glass.b))
	mi.set_instance_shader_parameter("size", quad.size)
	pane["on"].add_child(mi)
	return mi


## From the host, to everyone in the game at that moment: these panes have just broken.
@rpc("authority", "call_local", "reliable")
func _broke(mids: PackedVector3Array) -> void:
	for i in mids.size():
		for pane in _lookup(mids[i], 0.0, 1):
			_burst(pane, i < 4)      # (a blast's two dozen panes at once are four voices, not twenty-four)
			break


## The sound of it, and the glass falling out into the street.
func _burst(pane: Dictionary, heard: bool = true) -> void:
	counts["bursts"] += 1
	var at: Vector3 = pane["world"]
	var out: Vector3 = (pane["on"] as Node3D).global_basis * pane["n"]
	var sound: AudioStream = Mods.sound(Mods.dir_of("base").path_join("sounds/glass.wav"))
	if sound != null and heard:
		var voice := AudioStreamPlayer3D.new()
		voice.stream = sound
		voice.volume_db = -2.0
		voice.unit_size = 10.0
		voice.max_distance = 90.0
		voice.pitch_scale = randf_range(0.82, 1.0)       # a bigger sheet than a car's
		if AudioServer.get_bus_index("Effects") != -1:
			voice.bus = "Effects"
		add_child(voice)
		voice.global_position = at
		voice.play()
		voice.finished.connect(voice.queue_free)
	if DisplayServer.get_name() == "headless":
		return
	var w: float = pane["u"].length()
	var h: float = pane["v"].length()
	var bits := CPUParticles3D.new()
	bits.one_shot = true
	bits.emitting = false
	bits.amount = clampi(int(w * h * 26.0), 14, 70)
	bits.lifetime = 2.2
	bits.explosiveness = 1.0
	bits.local_coords = false
	bits.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	bits.emission_box_extents = Vector3(w * 0.5, h * 0.5, 0.02)
	var piece := PrismMesh.new()                    # a thin three-cornered sliver
	piece.size = Vector3(0.13, 0.16, 0.006)
	var c: Color = pane["glass"]
	piece.material = Look.mat(c.lightened(0.45), {"rough": 0.1})
	bits.mesh = piece
	bits.direction = Vector3(0, 0.15, 1)            # out of the wall (the node looks along the wall's way out)
	bits.spread = 50.0
	bits.initial_velocity_min = 0.5
	bits.initial_velocity_max = 3.6
	bits.gravity = Vector3(0, -9.8, 0)
	bits.angle_min = 0.0
	bits.angle_max = 360.0
	bits.angular_velocity_min = -400.0
	bits.angular_velocity_max = 400.0
	add_child(bits)
	var up := Vector3.UP if absf(out.dot(Vector3.UP)) < 0.9 else Vector3.RIGHT
	bits.global_transform = Transform3D(Basis.looking_at(-out, up), at + out * 0.08)
	bits.emitting = true
	get_tree().create_timer(bits.lifetime + 0.5).timeout.connect(bits.queue_free)
