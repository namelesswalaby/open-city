extends Node
## The weather keeper (Ada's design, Iteration 287, rule W3; built in WS3, Iteration 307): the one
## node that puts the weather's record (core/weather.gd) on the world. Each machine runs its own and
## sends nothing (W1): the record is a sum of the shared seed, day and hour.
##
## What it does, in WS3:
##   - **the record**, worked out four times a second (`record`, the pure numbers: what the game
##     decides by reads these at once, W5), and `seen`, the numbers that are only seen (light, sun,
##     cloud, sight, top), eased over a few seconds so that a host's change of the hold or a bed's
##     jump does not snap the sky. A world begun (or joined) takes the record at once.
##   - **the light**: when `seen` moves it asks core/main.gd's `apply_light` (the light's one place)
##     to set the light again; that reads `seen` and `record` (Part 4).
##   - **the haze**: `seen`'s sight and top go to core/haze.gd, which ends the air at S (Part 5).
##   - **what the fog hides whole** (W7): a near square, a middle tile or a far group wholly beyond
##     S + HIDE_OUT metres of the eye is switched to not seen, and back once its nearest edge is
##     within S + SHOW_IN (so the 40 m of slack lies outside S, and nothing within S is ever hidden).
##     At most SWITCHES a frame, nearest first. Solids are not touched: a ray meets a hidden wall.
##     Only while haze.hide_beyond is finite: an eye in the air, or a fog thinner than the haze's
##     own, hides nothing.
## Clear is today's game exactly (W6): `seen` is clear's identity, the light's sums multiply by 1,
## haze.gd takes its old path, and nothing is hidden or switched.
##   - **the sound** (WS6): its child core/weather_sound.gd, stepped here with the record: the beds
##     of rain and wind, under a roof and under the land, and the thunder of a strike.
##   - **lightning** (WS7): its child core/lightning.gd ("Lightning"), stepped here with the record:
##     the worked-out strikes, the flash, their thunder, and the host's aimed strike.
##   - **the wet and the rain seen** (Windows 117): oc_wet and oc_rain for the PC's shaders
##     (core/wet_look.gd) and the rain round the camera (core/rain.gd).
## Not here yet: far walkers.
##
## Checked by `--weathers=light` (tools/weathers.gd).

const Weather := preload("res://core/weather.gd")
const SquareFade := preload("res://core/square_fade.gd")
const WetLook := preload("res://core/wet_look.gd")

const EVERY := 0.25        # seconds between workings of the record
const EASE := 1.2          # the seen numbers close this share of the gap a second (exponentially): most of it in about 2 s
const HIDE_OUT := 60.0     # hidden once wholly beyond S + this (S + 20, and the 40 m of slack outside it)...
const SHOW_IN := 20.0      # ...and seen again once any of it is within S + this
const SWITCHES := 8        # at most this many switches a frame, nearest first
const HIDE_EVERY := 0.1    # seconds between looks at what to hide
const SEEN_KEYS := ["light", "sun", "cloud", "top"]
const READY_SECS := 2.0    # the wet passes are laid, and the rain falls unseen, at least this long before they are put away (Windows 856)
const READY_FRAMES := 20   # ...and for this many frames
const SETTLE := 0.5        # seconds after this machine's player is in the world that the record is taken whole (WS9)

var main: Node
var record: Dictionary = {}      # the pure record (W5)
var seen: Dictionary = {}        # light, sun, cloud, sight, top: eased (only what is seen)
var hidden: Dictionary = {}      # Node3D -> [kind, key]: what this keeper switched off
var sound: Node                  # core/weather_sound.gd (WS6): the beds and the thunder, made at the first step
var rain_node: Node3D            # core/rain.gd (Windows 109): the streaks round the camera, made behind the title (Windows 856)
var lightning: Node              # core/lightning.gd (WS7): the strikes, the flash, the host's aimed strike
var step_usec := 0               # the last frame's step, in microseconds
var worst_usec := 0              # the slowest since `reset_cost()`
var total_usec := 0
var steps := 0
var parts_usec := {"record": 0, "sound": 0, "lightning": 0, "light": 0, "lit": 0, "hide": 0}   # the step's parts since `reset_cost()` ("lit": times the light was set again), for tools/soak.gd (WS9)
var hide_shift := 0.0            # tests only (--weathers-break=hide): the hiding line moved by this many metres (-110: from S - 50)
var _since := INF
var _hide_since := INF
var _thick := 0.0                # 1 / sight, eased (the fog's thickness, as core/weather.gd turns it)
var _lamps_was = null
var _ready_secs := 0.0           # how long the rain's things have been drawn to get them ready; -1 once they are put away
var _ready_frames := 0
var _settled := 0.0              # seconds this machine's player has been in the world (to SETTLE)


func reset_cost() -> void:
	worst_usec = 0
	total_usec = 0
	steps = 0
	for k in parts_usec:
		parts_usec[k] = 0


func _process(delta: float) -> void:
	var began := Time.get_ticks_usec()
	var settling := _settling(delta)
	_since += delta
	var worked := false
	if _since >= EVERY or settling:
		_since = 0.0
		record = Weather.now()
		worked = true
	if record.is_empty():
		return
	var t := Time.get_ticks_usec()
	parts_usec["record"] += t - began
	if sound == null:
		sound = load("res://core/weather_sound.gd").new()
		sound.keeper = self
		add_child(sound)
	sound.step(delta, record)
	var t2 := Time.get_ticks_usec()
	parts_usec["sound"] += t2 - t
	if lightning == null:
		lightning = load("res://core/lightning.gd").new()
		lightning.keeper = self
		add_child(lightning)
	lightning.step(delta, record)
	_get_ready(delta, settling)
	_wet_and_rain(worked)
	t = Time.get_ticks_usec()
	parts_usec["lightning"] += t - t2
	var moved := _ease(delta, settling)
	if moved or record.get("lamps") != _lamps_was:
		_lamps_was = record.get("lamps")
		if main and main.has_method("apply_light"):
			main.apply_light(float(Rules.get_value("base:time_of_day", 13.0)), false)
			parts_usec["lit"] += 1
	t2 = Time.get_ticks_usec()
	parts_usec["light"] += t2 - t
	var haze: Node = main.haze if main else null
	if haze:
		haze.weather_sight = float(seen.get("sight", 0.0))
		haze.weather_top = float(seen.get("top", 0.0))
	_hide_since += delta
	if _hide_since >= HIDE_EVERY:
		_hide_since = 0.0
		_hide(haze)
	step_usec = Time.get_ticks_usec() - began
	parts_usec["hide"] += step_usec - (t2 - began)
	worst_usec = maxi(worst_usec, step_usec)
	total_usec += step_usec
	steps += 1


## Everything the first rain needs is drawn once behind the title (Windows 856), so that the graphics
## card's driver has built it before play: the wet passes lie on what wears them while the title
## shows, and the rain falls for READY_SECS with nothing of it to be seen. A game begun without a
## title does it in its first seconds. With no window nothing is drawn, and the rain node is only made.
func _get_ready(delta: float, settling: bool) -> void:
	if _ready_secs < 0.0 or main == null:
		return
	if WetLook.break_unready:
		_ready_secs = -1.0
		return
	if DisplayServer.get_name() == "headless":
		if rain_node == null:
			_make_rain()                       # (made all the same: some 35 ms of work)
		_ready_secs = -1.0
		return
	if get_viewport().get_camera_3d() == null:
		return
	if rain_node == null:
		_make_rain()
		rain_node.get_ready(true)
		WetLook.getting_ready = true
	_ready_secs += delta
	_ready_frames += 1
	if _ready_secs >= READY_SECS and _ready_frames >= READY_FRAMES:
		rain_node.get_ready(false)
		if not settling:
			WetLook.getting_ready = false
			_ready_secs = -1.0


func _exit_tree() -> void:
	WetLook.getting_ready = false


func _make_rain() -> void:
	rain_node = load("res://core/rain.gd").new()
	rain_node.name = "Rain"
	main.add_child(rain_node)


## The PC's looks (Windows 109, wired in Windows 117): the record's wet and rain go to every
## shader (core/wet_look.gd: the ground, the ways, and what the wet pass is laid on), and one rain
## node (core/rain.gd) round the camera takes the rain, the wind and the ear's `land` (0 under the
## land: the metro's box, a tunnel). Clear sets both to 0 and the rain node stands idle, so a dry
## day draws what it drew before (W6). The record changes only when it is worked (`worked`, four
## times a second); `land` is eased every frame, so only that is set on the frames between.
## Not the ear's `open` (W10) since 2026-12-19: under an awning, a bus shelter or a car's roof
## `open` is 0, and that faded out all the rain, the rain falling beyond the roof included. A roof
## stops the streaks itself (rain.gd's height field), so only the land switches the rain off.
func _wet_and_rain(worked: bool) -> void:
	if worked:
		var rain_now := float(record.get("rain", 0.0))
		WetLook.apply(main.city if main else null, float(record.get("wet", 0.0)), rain_now)
		if rain_node == null and rain_now > 0.0 and main:
			_make_rain()
		if rain_node:
			rain_node.rain = rain_now
			rain_node.wind = float(record.get("wind", 0.0))
	WetLook.step()
	if rain_node:
		rain_node.open = float(sound.land) if sound else 1.0


## Is this machine still coming into its world? True until its own player has stood in the world
## for SETTLE seconds (the title, a host reading its world's clock back, a guest before the host's
## seed, day and rules have all come). While it is, the record is worked every frame and taken
## whole: a world begun or joined starts in its weather, not eased from the title's clear sky.
## (Weather WS9, Iteration 325: tools/storm.gd found a guest joining a storm under clear light,
## easing down for seconds, and a held storm still clear on a guest's first frame in the game.)
func _settling(delta: float) -> bool:
	var playing: bool = main != null and bool(main.get("in_game")) and main.has_method("local_player") and main.local_player() != null
	if not playing:
		_settled = 0.0
		return true
	if _settled < SETTLE:
		_settled += delta
		return true
	return false


## Close the seen numbers on the record's; true if any moved. The first time, and whole (while
## settling), take it at once.
func _ease(delta: float, whole := false) -> bool:
	var want_thick := 1.0 / float(record["sight"]) if float(record.get("sight", 0.0)) > 0.0 else 0.0
	if whole and not seen.is_empty():
		var changed := _thick != want_thick
		for k in SEEN_KEYS:
			if float(seen[k]) != float(record[k]):
				seen[k] = float(record[k])
				changed = true
		_thick = want_thick
		seen["sight"] = float(record["sight"])
		return changed
	if seen.is_empty():
		for k in SEEN_KEYS:
			seen[k] = float(record[k])
		_thick = want_thick
		seen["sight"] = float(record["sight"])
		return true
	var share := 1.0 - exp(-EASE * delta)
	var moved := false
	for k in SEEN_KEYS:
		var was := float(seen[k])
		var to := float(record[k])
		if was == to:
			continue
		var now := lerpf(was, to, share)
		if absf(now - to) < 0.002:
			now = to
		seen[k] = now
		moved = true
	if _thick != want_thick:
		_thick = lerpf(_thick, want_thick, share)
		if absf(_thick - want_thick) < 0.00002:     # (a sight of 50 km: no fog to see)
			_thick = want_thick
		seen["sight"] = 1.0 / _thick if _thick > 0.0 else 0.0
	return moved


## The eye's place on the ground: the camera's, or with none (no window) the player's; null with neither.
func eye():
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	if cam:
		return Vector2(cam.global_position.x, cam.global_position.z)
	var p: Node3D = main.local_player() if main and main.has_method("local_player") else null
	return Vector2(p.global_position.x, p.global_position.z) if p else null


static func rect_gap(r: Rect2, p: Vector2) -> float:
	var dx := maxf(maxf(r.position.x - p.x, 0.0), p.x - r.end.x)
	var dz := maxf(maxf(r.position.y - p.y, 0.0), p.y - r.end.y)
	return sqrt(dx * dx + dz * dz)


## The near squares, middle tiles and far groups as [node, kind, key, rect], each drawn on its own.
func pieces() -> Array:
	var out: Array = []
	var city: Node = main.city if main else null
	if city == null:
		return out
	var cs: float = city.cell_size
	for k: Vector2i in city._up:
		var cell = city._have(k)
		if not (cell is Dictionary) or cell.has("building"):
			continue
		var root = cell.get("root")
		if root is Node3D and is_instance_valid(root):
			# Some blocks own several hundred metres of connected rooms,
			# each with its own fading lights. Toggling their whole parent at
			# the nominal cell boundary can hide the floor under the player
			# and unpair hundreds of lights at once. Let depth fog do its job.
			if not cell.get("block",{}).get("fog_cull",true):
				continue
			out.append([root, "near", k, Rect2(Vector2(k) * cs - Vector2(cs, cs) * 0.5, Vector2(cs, cs))])
	var tiles: Dictionary = city.middle.get("tiles", {})
	for t in tiles:
		var e: Array = tiles[t]
		var node = e[0]
		if node is Node3D and is_instance_valid(node):
			out.append([node, "middle", t, _rect_of(node, e[1], cs)])
	for g in city.far_groups:
		var by_cell = city.far_groups[g][0]
		if by_cell is Node3D and is_instance_valid(by_cell) and by_cell.get_parent() is Node3D:
			out.append([by_cell.get_parent(), "far", g, _rect_of(by_cell.get_parent(), city.far_groups[g][2], cs)])
	return out


## The ground a list of squares covers (kept on the node: worked out once).
func _rect_of(node: Node3D, squares, cs: float) -> Rect2:
	if node.has_meta("oc_fog_rect"):
		return node.get_meta("oc_fog_rect")
	var r := Rect2()
	var first := true
	for k in squares:
		var sq := Rect2(Vector2(k) * cs - Vector2(cs, cs) * 0.5, Vector2(cs, cs))
		r = sq if first else r.merge(sq)
		first = false
	node.set_meta("oc_fog_rect", r)
	return r


## Switch what the fog hides whole off, and back on as it comes near (nearest first, SWITCHES a frame).
func _hide(haze: Node) -> void:
	var limit: float = haze.hide_beyond if haze else INF
	if is_inf(limit) and hidden.is_empty():
		return
	var at = eye()
	if at == null:
		return
	var todo: Array = []           # [gap, node, show?, kind, key]
	var city: Node = main.city if main else null
	for node in hidden.keys():
		if not is_instance_valid(node):
			hidden.erase(node)
			continue
		var kind: String = hidden[node][0]
		var key = hidden[node][1]
		if not _still_current(city, node, kind, key):
			hidden.erase(node)        # (taken down, or replaced: never shown again by the keeper)
			continue
		var gap := rect_gap(hidden[node][2], at)
		if is_inf(limit) or gap < limit + SHOW_IN + hide_shift:
			todo.append([gap, node, true, kind, key])
	if not is_inf(limit):
		for p in pieces():
			if hidden.has(p[0]) or not (p[0] as Node3D).visible:
				continue
			var gap := rect_gap(p[3], at)
			if gap > limit + HIDE_OUT + hide_shift:
				todo.append([gap, p[0], false, p[1], p[2], p[3]])
	if todo.is_empty():
		return
	todo.sort_custom(func(a, b): return a[0] < b[0])
	for i in mini(SWITCHES, todo.size()):
		var t: Array = todo[i]
		var node: Node3D = t[1]
		if t[2]:
			# In flight a batch can wake after the camera has passed the fog line,
			# or the cloud layer can lift. Ease those exposed pieces back in.
			# Leave nearby ground, still-opaque pieces and existing fades alone.
			if haze and haze.air > 0.0 and city != null and t[0] < limit:
				var secs := float(city.stream.get("square_fade", 0.0))
				if secs > 0.0 and t[0] > float(city.stream["square_fade_beyond"]) and not node.has_node("SquareFade"):
					var fade := SquareFade.new()
					fade.name = "SquareFade"
					fade.secs = secs
					node.add_child(fade)
			node.visible = true
			hidden.erase(node)
		else:
			node.visible = false
			hidden[node] = [t[3], t[4], t[5]]


func _still_current(city: Node, node: Node, kind: String, key) -> bool:
	if city == null:
		return false
	match kind:
		"near":
			var cell = city._have(key)
			return cell is Dictionary and cell.get("root") == node
		"middle":
			var e = city.middle.get("tiles", {}).get(key)
			return e is Array and e[0] == node
		"far":
			var g = city.far_groups.get(key)
			return g is Array and is_instance_valid(g[0]) and g[0].get_parent() == node
	return false


## Show everything this keeper hid (tests, and a world left).
func show_all() -> void:
	for node in hidden:
		if is_instance_valid(node) and _still_current(main.city if main else null, node, hidden[node][0], hidden[node][1]):
			(node as Node3D).visible = true
	hidden.clear()


## How many of each kind are drawn just now, and how many this keeper hides: {"near": [drawn, hidden], ...}
func counts() -> Dictionary:
	var out := {"near": [0, 0], "middle": [0, 0], "far": [0, 0]}
	for p in pieces():
		if hidden.has(p[0]):
			out[p[1]][1] += 1
		elif (p[0] as Node3D).visible:
			out[p[1]][0] += 1
	return out
