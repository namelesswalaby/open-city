extends Node3D
## The look of a lightning strike (Ada's design, Iteration 287, Parts 4 and 10; the PC's ask (5);
## Windows 110): the bolt, the flash, and the scorch it leaves.
##
## Who calls it: the weather keeper, once WS7 works the strikes out (`strike(place, key)` for each
## strike it finds within 8 km of this machine's eye, at the moment it falls), and the host's aimed
## strike when the rule is on. Nothing here decides where or when a bolt falls, and nothing is sent:
## every machine is handed the same strikes and draws the same bolt, because its shape is a sum of
## the strike's own `key` (W4's way: the SHA-256 of the text, never Godot's random numbers).
##
##   - **The bolt**: a forked line from the cloud's base (BASE metres up) to the place, a main
##     channel and a few branches, drawn as crossed ribbons, unshaded and added to the picture.
##     Seen while the flash is: FLASH_ON seconds, dark for GAP, then again, weaker, for AGAIN.
##   - **The flash** (Part 4): night_look's sky and the world's ambient light jump with it, by the
##     distance: full within NEAR, nothing beyond FAR. A light at the place lights what is round it.
##     **Never more than three in any second**: a strike that would be the fourth is dropped whole
##     (`strike` returns false). `flashes`, this machine's own ("full", "soft", "off"), turns the
##     flash down or out: flashing light harms some people. (Its menu line is the Mac's to add with
##     WS7, in core/options.gd; until then it stays "full".)
##   - **The scorch**: a dark burn on what the strike met, laid by a ray down from the cloud's base;
##     it fades over SCORCH_FADE seconds, at most SCORCHES at once (the oldest goes first).
##
## Until WS7 works the strikes out, `--bolts` (after --) is a stand-in to see them: a strike every
## STAND_IN seconds, 200 to 900 m in front of the eye, keyed by its count. `--bolt-hold` (pictures
## only, with --shots) strikes once, 120 m in front, and holds the first flash for good.
##
## Checked by `--skylook` (tools/sky_look.gd), S6 to S8.

const BASE := 600.0          # the cloud's base, metres above the place
const NEAR := 1500.0         # metres: a full flash within this
const FAR := 8000.0          # and none beyond
const FLASH_ON := 0.12
const GAP := 0.1
const AGAIN := 0.1
const AGAIN_SHARE := 0.45
const MOST_A_SECOND := 3
const SCORCHES := 12
const SCORCH_FADE := 90.0
const SEGMENTS := 26
const WIDTH := 1.6           # metres, the main channel
const AMBIENT_JUMP := 5.0    # before item 296 (the break): the ambient light's energy was 1 + this at a full flash
const SKY_SHARE := 0.6       # before item 296: the sky's flash was this share of the flash
const STAND_IN := 3.0        # seconds between --bolts' stand-in strikes

static var flashes := "full"

var main: Node
var flash := 0.0             # this frame's flash, 0..1, after the option and the distance
var made := 0                # strikes drawn (for the check)
var dropped := 0             # strikes dropped by the cap
var bolts: Array = []        # [MeshInstance3D, born (s), share by distance, OmniLight3D]
var scorches: Array = []     # [Decal, born (s)]
var break_cap := false       # tests only (--skylook-break): the cap of three a second left out
var _starts: Array = []      # when the last strikes began (s)
var _mat: StandardMaterial3D
var _scorch_tex: Texture2D
var _clock := 0.0
var _flash_was := 0.0
var _stand_in := false
var _hold := false
var _next_stand_in := 2.0
var _count := 0


func setup(main_node: Node) -> void:
	main = main_node
	name = "BoltLook"
	top_level = true
	_mat = StandardMaterial3D.new()
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_mat.disable_fog = true
	_mat.vertex_color_use_as_albedo = true
	_mat.albedo_color = Color(2.2, 2.3, 3.0)
	_mat.no_depth_test = false
	_mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	var args := OS.get_cmdline_user_args()
	_hold = "--bolt-hold" in args
	_stand_in = "--bolts" in args or _hold


## A strike at `place` (on the ground; the scorch goes on what a ray from above meets first).
## `key`: the strike's own text (the keeper's "bolt/<seed>/<cell x>/<cell z>/<tick>"), its shape.
## Returns false if the cap dropped it.
func strike(place: Vector3, key: String) -> bool:
	while not _starts.is_empty() and _clock - float(_starts[0]) >= 1.0:
		_starts.pop_front()
	if _starts.size() >= MOST_A_SECOND and not break_cap:
		dropped += 1
		return false
	_starts.append(_clock)
	var ground := _ground_at(place)
	var mi := MeshInstance3D.new()
	mi.mesh = shape(ground, key)
	mi.material_override = _mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.top_level = true
	add_child(mi)
	var light := OmniLight3D.new()
	light.top_level = true
	add_child(light)
	light.global_position = ground + Vector3(0, 40, 0)
	light.light_color = Color(0.8, 0.85, 1.0)
	light.omni_range = 420.0
	light.omni_attenuation = 1.2
	light.shadow_enabled = false
	light.light_energy = 0.0
	bolts.append([mi, _clock, _share(ground), light])
	_scorch(ground)
	made += 1
	return true


## The bolt's mesh for a strike at `ground`: the same `key` gives the same shape on every machine.
static func shape(ground: Vector3, key: String) -> ArrayMesh:
	var r := Draw.new(key)
	var top := ground + Vector3(r.signed() * 120.0, BASE, r.signed() * 120.0)
	var points: Array = []
	for i in SEGMENTS + 1:
		var t := float(i) / SEGMENTS
		var p := top.lerp(ground, t)
		if i > 0 and i < SEGMENTS:
			var wander := 18.0 * (1.0 - t * 0.6)
			p += Vector3(r.signed() * wander, r.signed() * 6.0, r.signed() * wander)
		points.append(p)
	var verts := PackedVector3Array()
	var colours := PackedColorArray()
	_ribbon(points, WIDTH, 1.0, verts, colours)
	var forks := 3 + int(r.next() * 3.0)
	for f in forks:
		var from := 3 + int(r.next() * (SEGMENTS - 10))
		var p: Vector3 = points[from]
		var dir := Vector3(r.signed(), -0.9 - r.next() * 0.6, r.signed()).normalized()
		var fork: Array = [p]
		var steps := 5 + int(r.next() * 5.0)
		var step := 26.0 * (1.0 - float(from) / SEGMENTS) + 8.0
		for s in steps:
			dir = (dir + Vector3(r.signed() * 0.5, -0.1, r.signed() * 0.5)).normalized()
			p += dir * step
			if p.y < ground.y + 3.0:
				break
			fork.append(p)
		if fork.size() > 1:
			_ribbon(fork, WIDTH * 0.45, 0.55, verts, colours)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_COLOR] = colours
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## Two crossed quads along each piece of a line (seen from any side but straight down it).
static func _ribbon(points: Array, width: float, bright: float, verts: PackedVector3Array, colours: PackedColorArray) -> void:
	var c := Color(bright, bright, bright, 1.0)
	for i in points.size() - 1:
		var a: Vector3 = points[i]
		var b: Vector3 = points[i + 1]
		var along := (b - a).normalized()
		for side: Vector3 in [Vector3.RIGHT, Vector3.FORWARD]:
			var w := along.cross(side).normalized() * width * 0.5
			if w.length() < 0.01:
				w = side * width * 0.5
			for v in [a - w, a + w, b + w, a - w, b + w, b - w]:
				verts.append(v)
				colours.append(c)


func _process(delta: float) -> void:
	_clock += delta
	if _stand_in and _clock >= _next_stand_in:
		_next_stand_in = INF if _hold else _clock + STAND_IN
		var cam := get_viewport().get_camera_3d()
		if cam:
			var ahead := -cam.global_transform.basis.z
			ahead.y = 0.0
			ahead = ahead.normalized() if ahead.length() > 0.01 else Vector3.FORWARD
			var r := Draw.new("stand-in/%d" % _count)
			var far := 120.0 if _hold else 200.0 + r.next() * 700.0
			var side := ahead.cross(Vector3.UP) * r.signed() * far * (0.15 if _hold else 0.5)
			var at := cam.global_position + ahead * far + side
			strike(Vector3(at.x, cam.global_position.y - 60.0, at.z), "stand-in/%d" % _count)
			_count += 1
	var level := 1.0 if flashes == "full" else (0.3 if flashes == "soft" else 0.0)
	var most := 0.0
	var toward := Vector3.ZERO
	for i in range(bolts.size() - 1, -1, -1):
		var b: Array = bolts[i]
		var age := 0.0 if _hold else _clock - float(b[1])
		var e := envelope(age)
		var mi: MeshInstance3D = b[0]
		var light: OmniLight3D = b[3]
		if age > FLASH_ON + GAP + AGAIN + 0.05:
			mi.queue_free()
			light.queue_free()
			bolts.remove_at(i)
			continue
		# With the flash off the bolt is still seen, steady and dim, for as long as a flash lasts.
		mi.visible = e > 0.0 if level > 0.0 else age < FLASH_ON + GAP + AGAIN
		light.light_energy = 14.0 * e * level
		if e * float(b[2]) > most:
			most = e * float(b[2])
			toward = light.global_position
	flash = most * level
	# Item 296: lightning is seen in the sky, not as the ground flickering. The sky takes the flash
	# round the strike's bearing ("flash_sky", night_look's flash_dir), and the ambient light jumps
	# only by "flash_ambient" (it was 5: the whole ground lit as if by day, wherever the bolt fell);
	# the bolt's own light still lights what is near it.
	var nl: Node = main.night_look if main else null
	var old: bool = nl != null and nl.get("bolt_break") == true
	var sky: Dictionary = nl.data if nl and nl.get("data") is Dictionary else {}
	var jump := AMBIENT_JUMP if old else float(sky.get("flash_ambient", 1.2))
	if nl:
		nl.flash = flash * (SKY_SHARE if old else float(sky.get("flash_sky", 1.0)))
		var cam := get_viewport().get_camera_3d()
		if cam and toward != Vector3.ZERO:
			var flat := Vector3(toward.x - cam.global_position.x, 0.0, toward.z - cam.global_position.z)
			if flat.length() > 1.0:
				nl.flash_dir = flat.normalized()
	if main and main.env and flash != _flash_was:
		_flash_was = flash
		main.env.ambient_light_energy = 1.0 + jump * flash
	for i in range(scorches.size() - 1, -1, -1):
		var s: Array = scorches[i]
		var age := _clock - float(s[1])
		var d: Decal = s[0]
		if age > SCORCH_FADE:
			d.queue_free()
			scorches.remove_at(i)
		else:
			d.modulate.a = 1.0 - smoothstep(SCORCH_FADE * 0.5, SCORCH_FADE, age)


## The flash's shape in time: on, dark, on again weaker, gone.
static func envelope(age: float) -> float:
	if age < 0.0:
		return 0.0
	if age < FLASH_ON:
		return 1.0
	if age < FLASH_ON + GAP:
		return 0.0
	if age < FLASH_ON + GAP + AGAIN:
		return AGAIN_SHARE
	return 0.0


## How much of a full flash a strike at `place` gives this machine's eye.
func _share(place: Vector3) -> float:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	var eye: Vector3 = cam.global_position if cam else (main.local_player().global_position if main and main.local_player() else place)
	var d := Vector2(place.x - eye.x, place.z - eye.z).length()
	if d >= FAR:
		return 0.0
	return 1.0 if d <= NEAR else pow(1.0 - (d - NEAR) / (FAR - NEAR), 1.5)


## What a ray down from the cloud's base meets first at `place` (the place itself if nothing).
func _ground_at(place: Vector3) -> Vector3:
	if not is_inside_tree():
		return place
	var space := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(place + Vector3(0, BASE, 0), place - Vector3(0, 50, 0))
	var hit := space.intersect_ray(q)
	return hit["position"] if hit else place


func _scorch(at: Vector3) -> void:
	if _scorch_tex == null:
		_scorch_tex = _make_scorch()
	while scorches.size() >= SCORCHES:
		(scorches[0][0] as Decal).queue_free()
		scorches.remove_at(0)
	var d := Decal.new()
	d.top_level = true
	d.size = Vector3(7.0, 3.0, 7.0)
	d.texture_albedo = _scorch_tex
	d.albedo_mix = 1.0
	d.cull_mask = 1
	add_child(d)
	d.global_position = at
	d.rotation.y = fposmod(at.x * 0.37 + at.z * 0.11, TAU)
	scorches.append([d, _clock])


## A burn: black in the middle, ragged at its edge, with a few streaks thrown out.
static func _make_scorch() -> ImageTexture:
	var n := 96
	var img := Image.create(n, n, false, Image.FORMAT_RGBA8)
	var r := Draw.new("scorch")
	var rays: Array = []
	for i in 9:
		rays.append([r.next() * TAU, 0.6 + r.next() * 0.4])
	for y in n:
		for x in n:
			var p := Vector2(x + 0.5, y + 0.5) / n * 2.0 - Vector2.ONE
			var d := p.length()
			var ang := atan2(p.y, p.x)
			var edge := 0.55 + 0.08 * sin(ang * 5.0 + 1.3) + 0.05 * sin(ang * 11.0)
			var a := 1.0 - smoothstep(edge * 0.55, edge, d)
			for ray in rays:
				var off := absf(wrapf(ang - float(ray[0]), -PI, PI))
				if off < 0.09 and d < float(ray[1]):
					a = maxf(a, (1.0 - off / 0.09) * (1.0 - d / float(ray[1])) * 0.8)
			var shade := 0.03 + 0.05 * smoothstep(0.0, edge, d)
			img.set_pixel(x, y, Color(shade, shade * 0.95, shade * 0.9, clampf(a, 0.0, 1.0) * 0.92))
	return ImageTexture.create_from_image(img)


## W4's draws: the SHA-256 of the key, its digits taken eight at a time, then the hash of that again.
class Draw:
	var _hex := ""
	var _at := 0

	func _init(key: String) -> void:
		_hex = key.sha256_text()

	func next() -> float:
		if _at + 8 > _hex.length():
			_hex = _hex.sha256_text()
			_at = 0
		var v := _hex.substr(_at, 8).hex_to_int()
		_at += 8
		return float(v) / 4294967296.0

	func signed() -> float:
		return next() * 2.0 - 1.0
