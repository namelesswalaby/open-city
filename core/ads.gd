extends Node3D
## Ad spaces (item 330): one kind of thing, a frame of a given size that shows one poster from a
## list. Everything is data in every mod's ads/ folder (mods/base/ads/README.md says how to add
## posters or take the base game's away):
##   a poster   {"picture": "posters/x.png" (in its own mod), "fits": "wide" | "tall" | ...,
##              "weight": how often it is picked against the others (0: never), "what": words}
##   frames     {"frames": {kind: {"size": [w, h] metres, "fits", "change_hours", where it stands...}}}
##   taking away {"off": ["base:bank_wide", ...]}: those posters are never shown (any file may say it)
##
## Which poster a frame shows is worked out on every machine from the frame's name and the game's
## clock (the shared day and hour: Net.shared["day"], the rule base:time_of_day), so the host and
## every guest show the same picture with nothing sent; it changes every "change_hours" hours,
## each frame at its own time within them (phase()), so frames side by side do not change together.
## Where frames stand is worked out from the map alone, the same way everywhere:
##   "roadside": billboards on two posts beside the map's ways of the kinds in "along", one every
##   "every" metres, "back" metres off the road's edge, turned "angle" degrees to face oncoming
##   traffic, lit at night, with a catwalk. A place is refused if any foot or corner of the board is
##   on paving or rail (ways.paved_at), within "clear" metres of a road's edge, in a square the map
##   lists a block for (where buildings and their doors are), within "home_clear" metres of a home
##   in open country, or under water.
##   "shelter": one panel on the closed end of an existing shelter, matched by position.
## Frames are built only within their "seen_to" of the camera, and taken down past it.
##
##     main.ads.frames          every frame: {id, kind, at (foot, middle), facing (Vector3, the
##                              way the picture looks), size, corners (four points of the board,
##                              flat), feet (posts, flat)}
##     main.ads.poster_for(f)   the poster id frame f shows now
##     main.ads.posters         poster id -> its data, with "texture" once loaded

const Daylight := preload("res://core/daylight.gd")

var main: Node
var kinds: Dictionary = {}        # frame kind -> its data
var posters: Dictionary = {}      # "mod:file" -> poster data (+ "mod")
var off: Dictionary = {}          # poster id -> true: taken away by a mod
var frames: Array = []
var built: Dictionary = {}        # frame index -> its node
var refused: Array = []           # [frame name, why] for each place refused (the check reads them)
var break_mode := ""              # --ads-break=turn: the old turn, 18 degrees off square to the road (A6 must FAIL); =lean: boards tilted with the ground under their posts (A6 must FAIL); =road: places are not checked (tools/ads.gd's A4 must FAIL); =same: a guest picks with another clock (A2 must FAIL); =still: the old pick, frames never change (A5 must FAIL)
var _tick := 0.0
var _lit := false
var _mats: Dictionary = {}
var _reading: Dictionary = {}     # poster id -> its worker task (item 448: PNGs read off the main thread)
var _images: Dictionary = {}      # poster id -> {"path", "image"}: the worker's result
var sync_reads := 0               # pictures the main thread asked for before they were cached
var process_reads := 0            # of those, in a _process pass (tools/ads.gd's A7)
var most_builds := 0              # the most frames built in one _process pass (A7: no more than BUILDS_PER_PASS)
var in_process := false


func setup(m: Node) -> void:
	main = m
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ads-break="):
			break_mode += "," + a.get_slice("=", 1)   # several switches add up
	read()
	place()
	warm()


## Tests only: whether --ads-break named this made fault.
func broke(what: String) -> bool:
	return what in break_mode.split(",")


## Reads every mod's ads/ files.
func read() -> void:
	kinds.clear()
	posters.clear()
	off.clear()
	var data: Dictionary = Mods.data("ads")
	var keys := data.keys()
	keys.sort()
	for key in keys:
		var d: Dictionary = data[key]
		var mod := str(key).get_slice(":", 0)
		if d.get("frames") is Dictionary:
			for k in d["frames"]:
				kinds[str(k)] = (kinds.get(str(k), {}) as Dictionary).merged(d["frames"][k], true)
		for o in d.get("off", []):
			off[str(o)] = true
		if d.has("picture"):
			var p := d.duplicate()
			p["mod"] = mod
			posters[str(key)] = p


## The posters a frame kind can show: [[id, weight], ...] in id order, none taken away.
func choices(kind: String) -> Array:
	var fits := str(kinds.get(kind, {}).get("fits", ""))
	var ids := posters.keys()
	ids.sort()
	var out: Array = []
	for id in ids:
		var p: Dictionary = posters[id]
		var w := float(p.get("weight", 1.0))
		if off.has(id) or w <= 0.0 or str(p.get("fits", "")) != fits:
			continue
		out.append([id, w])
	return out


## A 32-bit mix (murmur3's finaliser): a step of one in x turns into a wholly different number,
## the same on every machine. (item 340: String.hash of "id|step" moved by about one a step, so a
## frame kept its poster for good.)
static func mix32(x: int) -> int:
	x &= 0xFFFFFFFF
	x ^= x >> 16
	x = _mul32(x, 0x85EBCA6B)
	x ^= x >> 13
	x = _mul32(x, 0xC2B2AE35)
	x ^= x >> 16
	return x


## a * b mod 2^32 for 32-bit a and b, in halves so no product passes 2^48 (no wrap in a 64-bit int).
static func _mul32(a: int, b: int) -> int:
	return (a * (b & 0xFFFF) + (((a * (b >> 16)) & 0xFFFF) << 16)) & 0xFFFFFFFF


## How many hours frame f's steps are put back from its kind's, so that frames side by side do not
## all change at once: a part of change_hours worked out from the frame's name alone.
func phase(f: Dictionary) -> float:
	if broke("still"):
		return 0.0      # (made fault: every frame changes together)
	var every := maxf(0.25, float(kinds.get(str(f["kind"]), {}).get("change_hours", 6.0)))
	return float(mix32(str(f["id"]).hash() ^ 0x5BD1E995) % 1000) / 1000.0 * every


## The clock's step a frame kind is on: the shared day and the hour, in steps of change_hours.
func slot(kind: String, hour_shift: float = 0.0) -> int:
	var every := maxf(0.25, float(kinds.get(kind, {}).get("change_hours", 6.0)))
	var day := int(Net.shared.get("day", 0))
	var hour := float(Rules.get_value("base:time_of_day", 13.0)) + hour_shift
	if broke("same") and not multiplayer.is_server():
		hour += every       # (made fault: a guest a step ahead)
	return day * int(ceil(24.0 / every)) + int(floor(hour / every))


## The poster id frame f shows at clock step s (slot() if s < 0); "" if none fits.
func poster_for(f: Dictionary, s: int = -1) -> String:
	var list := choices(str(f["kind"]))
	if list.is_empty():
		return ""
	if s < 0:
		s = slot(str(f["kind"]), phase(f))
	var total := 0.0
	for c in list:
		total += float(c[1])
	var roll: float
	if broke("still"):
		roll = float(posmod(("%s|%d" % [f["id"], s]).hash(), 100000)) / 100000.0 * total   # (made fault: the old pick)
	else:
		var h := mix32(str(f["id"]).hash() ^ mix32(s * 0x9E3779B1))
		roll = float(h) / 4294967296.0 * total
	for c in list:
		roll -= float(c[1])
		if roll < 0.0:
			return str(c[0])
	return str(list[-1][0])


## The picture of a poster, loaded once; null if it cannot be read. The PNGs are read off the main
## thread from the mod's load (warm()); a poster asked for before its read is done waits for that read
## (counted in sync_reads; tools/ads.gd's A7 wants none in a _process frame once the posters are cached).
func texture_of(id: String) -> Texture2D:
	var p: Dictionary = posters.get(id, {})
	if p.is_empty():
		return null
	if p.has("texture"):
		return p["texture"]
	if not _reading.has(id):
		_start_read(id)       # (not warmed: a poster no frame could show, or a made fault)
	sync_reads += 1
	if in_process:
		process_reads += 1
	_finish(id)
	return p["texture"]


## Where poster id's picture is, as a path on disk: a loose mod is read as a plain file, so res:// is
## made a disk path (Image.load_from_file of a res:// path warns "this will not work on export", item
## 448; in a build a mod's folder is one already, beside the program).
func picture_path(id: String) -> String:
	var p: Dictionary = posters.get(id, {})
	var path := Mods.dir_of(str(p.get("mod", ""))).path_join("ads").path_join(str(p.get("picture", "")))      # (beside the poster's file)
	if broke("respath"):
		return path       # (made fault: the res:// path, and Godot's warning; the check's fail pattern must catch it)
	return ProjectSettings.globalize_path(path)


## Starts reading every poster a frame could show, each on a worker thread (item 448).
func warm() -> void:
	if broke("sync"):
		return            # (made fault: no reads ahead; tools/ads.gd's A7 must FAIL)
	var ids := posters.keys()
	ids.sort()
	for id in ids:
		if not off.has(id) and float(posters[id].get("weight", 1.0)) > 0.0:
			_start_read(str(id))


func _start_read(id: String) -> void:
	var path := picture_path(id)
	var box := {"path": path, "image": null}
	_images[id] = box
	_reading[id] = WorkerThreadPool.add_task(_read_picture.bind(box), true, "poster " + id)


## On a worker thread: reads one PNG and makes its mipmaps.
static func _read_picture(box: Dictionary) -> void:
	var path := str(box["path"])
	if FileAccess.file_exists(path):
		var img := Image.load_from_file(path)
		if img != null and not img.is_empty():
			img.generate_mipmaps()
			box["image"] = img


## Makes poster id's texture from its finished read (the main thread: an upload, no file read).
func _finish(id: String) -> void:
	WorkerThreadPool.wait_for_task_completion(int(_reading[id]))
	var box: Dictionary = _images[id]
	_reading.erase(id)
	_images.erase(id)
	var img: Image = box["image"]
	var tex: Texture2D = null
	if img != null:
		tex = ImageTexture.create_from_image(img)
	else:
		push_warning("Ads: poster %s has no picture at %s" % [id, box["path"]])
	posters[id]["texture"] = tex


## Whether every read started has become a texture.
func cached() -> bool:
	return _reading.is_empty()


func _exit_tree() -> void:
	for id in _reading:
		WorkerThreadPool.wait_for_task_completion(int(_reading[id]))
	_reading.clear()


# --- where frames stand ---

func place() -> void:
	frames.clear()
	refused.clear()
	var city = main.city
	if city == null or city.ways == null:
		return
	var homes: Array = []
	for h in city.map.get("homes", []):
		var at: Array = h.get("at", [])
		if at.size() >= 2:
			homes.append(Vector2(float(at[0]), float(at[1])))
	for kind in kinds:
		var k: Dictionary = kinds[kind]
		if not k.has("along"):
			continue
		var along: Array = k["along"]
		var every := maxf(50.0, float(k.get("every", 400.0)))
		var size: Array = k.get("size", [12.0, 4.0])
		for w in city.ways.list:
			if not along.has(str(w.get("kind", ""))):
				continue
			var run: Array = w.get("run", [])
			if run.is_empty():
				run = _run_of(city, w)
			var half := float(w.get("width", 10.0)) * 0.5
			var keys: Array = w.get("keys", [])
			var gone := every * 0.5          # (the first one half a step in)
			var n := 0
			for i in run.size() - 1:
				var a := Vector2(float(run[i][0]), float(run[i][1]))
				var b := Vector2(float(run[i + 1][0]), float(run[i + 1][1]))
				var seg := a.distance_to(b)
				if seg < 0.01:
					continue
				var t := gone
				while t < seg:
					var p := a.lerp(b, t / seg)
					var dir := (b - a) / seg
					var right := n % 2 == 0
					# Which way this side's traffic drives along the run: with it on the right (traffic
					# keeps right), against it on the left, unless the way is one way.
					var traffic := 1 if right or bool(w.get("one_way", false)) else -1
					var road_y := INF
					if keys.size() == run.size():
						road_y = city.road_height(keys[i], keys[i + 1], p.x, p.y)
					var f := _frame(city, str(kind), k, "%s:%s:%d" % [kind, w.get("name", "way"), n], p, dir, half, right, size, homes,
						run, i, t, traffic, road_y)
					if not f.is_empty():
						f["way"] = int(w.get("index", -1))
						f["traffic"] = traffic
						frames.append(f)
					n += 1
					t += every
				gone = t - seg
	# Keep the roadside indices stable. Match the map's own placement, including its turn.
	var panel: Dictionary = kinds.get("shelter", {})
	if panel.get("map") == main.map_id and not choices("shelter").is_empty():
		_place_shelter(city, panel)


func _place_shelter(city, panel: Dictionary) -> void:
	var target: Array = panel.get("shelter_at", [])
	var size: Array = panel.get("size", [])
	if target.size() != 2 or size.size() != 2:
		return
	var pos := Vector3(target[0], 0, target[1])
	var cell: Vector2i = city.cell_of(pos)
	for thing in city.street_things(cell):
		if thing["id"] != "base:bus_shelter":
			continue
		var stand: Transform3D = thing["xform"]
		stand.origin += city.origin(cell)
		pos.y = stand.origin.y
		if stand.origin.distance_to(pos) > 0.1:
			continue
		frames.append({"id": "shelter:%s" % cell, "kind": "shelter", "cell": cell,
			"at": stand * Vector3(panel["panel_x"], 0, 0), "facing": -stand.basis.x,
			"size": Vector2(size[0], size[1]), "height": panel["height"], "lit": false})
		return


## The place `dist` metres from (segment i, t metres along it) along the run, backwards (sense -1,
## towards its first place) or forwards (+1), and the way the run goes there: [place, direction].
## Stops at the run's end.
static func along_run(run: Array, i: int, t: float, dist: float, sense: int) -> Array:
	var left := dist
	var j := i
	var at := t
	while true:
		var a := Vector2(float(run[j][0]), float(run[j][1]))
		var b := Vector2(float(run[j + 1][0]), float(run[j + 1][1]))
		var seg := maxf(0.001, a.distance_to(b))
		var room := at if sense < 0 else seg - at
		if left <= room or (sense < 0 and j == 0) or (sense > 0 and j == run.size() - 2):
			var d := clampf(at - left if sense < 0 else at + left, 0.0, seg)
			return [a.lerp(b, d / seg), (b - a) / seg]
		left -= room
		j += sense
		var na := Vector2(float(run[j][0]), float(run[j][1]))
		var nb := Vector2(float(run[j + 1][0]), float(run[j + 1][1]))
		at = na.distance_to(nb) if sense < 0 else 0.0
	return []


## The run of a way as places, from its keys (when the way's record keeps no "run").
func _run_of(city, w: Dictionary) -> Array:
	var out: Array = []
	for key in w.get("keys", []):
		var f: Vector2 = city.ways.flat(key)
		out.append([f.x, f.y])
	return out


func _frame(city, kind: String, k: Dictionary, id: String, p: Vector2, dir: Vector2, half: float, right: bool, size: Array, homes: Array,
		run: Array, seg_i: int, seg_t: float, traffic: int, road_y: float) -> Dictionary:
	var side := Vector2(-dir.y, dir.x) * (1.0 if right else -1.0)
	var back := float(k.get("back", 9.0))
	var centre := p + side * (half + back + 1.0)
	var look := -side
	if broke("turn"):
		# (made fault: the old turn, 18 degrees off square to the road; tools/ads.gd's A6 must FAIL)
		var turn := deg_to_rad(18.0)
		var to_traffic := dir if right else -dir
		look = (look.rotated(turn if look.cross(-to_traffic) > 0.0 else -turn)).normalized()
	else:
		# Turned to the traffic coming at it (item 385): square to a driver "aim" metres back along this
		# side's carriageway, following the road round a bend, then "toe" degrees more towards the road
		# so that it reads as well from nearer. On a straight road that comes out some 12 degrees off
		# facing straight down the road.
		var from: Array = along_run(run, seg_i, seg_t, float(k.get("aim", 200.0)), -traffic)
		var there: Vector2 = from[0]
		var there_dir: Vector2 = from[1]
		var there_side := Vector2(-there_dir.y, there_dir.x) * (1.0 if right else -1.0)
		var driver := there + there_side * half * 0.5
		if driver.distance_to(centre) > 1.0:
			look = (driver - centre).normalized()
		var toe := deg_to_rad(float(k.get("toe", 8.0)))
		var ta := look.rotated(toe)
		var tb := look.rotated(-toe)
		look = ta if ta.dot(-side) > tb.dot(-side) else tb
	var across := Vector2(-look.y, look.x)
	var w := float(size[0])
	var corners := [centre + across * w * 0.5 + look * 0.3, centre - across * w * 0.5 + look * 0.3,
		centre + across * w * 0.5 - look * 0.6, centre - across * w * 0.5 - look * 0.6]
	var feet := [centre + across * w * 0.3, centre - across * w * 0.3]
	var f := {"id": id, "kind": kind, "size": Vector2(w, float(size[1])),
		"facing": Vector3(look.x, 0.0, look.y), "corners": corners, "feet": feet,
		"lit": bool(k.get("lit", false)), "catwalk": bool(k.get("catwalk", false)), "height": float(k.get("height", 6.0))}
	if not broke("road"):
		var why := clear_of(city, corners + feet, float(k.get("clear", 4.0)), float(k.get("home_clear", 30.0)), homes)
		if why != "":
			refused.append([id, why])
			return {}
	var ground := INF
	for q in feet:
		ground = minf(ground, city.height(q.x, q.y))
	f["at"] = Vector3(centre.x, ground, centre.y)
	# Raised so the picture's foot clears the road's barrier and the verge (item 385): at least
	# "over_road" metres over the road beside it, which on an embankment or a deck is more than
	# "height" over the ground at the posts.
	if road_y < INF and not broke("turn"):
		f["height"] = maxf(float(f["height"]), road_y + float(k.get("over_road", 4.5)) - ground)
	return f


## "" if none of the flat points stands where a frame may not: else why.
static func clear_of(city, pts: Array, clear: float, home_clear: float, homes: Array) -> String:
	for q: Vector2 in pts:
		var paved: Dictionary = city.ways.paved_at(q.x, q.y)
		if not paved.is_empty():
			return "on %s %s" % [paved.get("kind", "?"), paved.get("part", "")]
		var r: Dictionary = city.on_road(Vector3(q.x, 0.0, q.y))
		if not r.is_empty():
			var ends: Array = r["ends"]
			var way = city.ways.way_of(ends[0], ends[1])
			var half: float = float(way["width"]) * 0.5 if way != null else 6.0
			if float(r["off"]) < half + clear:
				return "%.1f m from a road's middle" % float(r["off"])
		var cell: Vector2i = city.cell_of(Vector3(q.x, 0.0, q.y))
		if city.cells.has(cell):
			return "in the block at %s" % cell
		for h: Vector2 in homes:
			if h.distance_to(q) < home_clear:
				return "by a home"
		if city.height(q.x, q.y) < float(city.water_level) + 0.3 or city._water_of.has(cell):
			return "in water"
	return ""


# --- what is built near the camera ---

const BUILDS_PER_PASS := 2

func _process(delta: float) -> void:
	for id in _reading.keys():       # (item 448: a finished read becomes a texture, one a frame)
		if WorkerThreadPool.is_task_completed(int(_reading[id])):
			_finish(id)
			break
	_tick -= delta
	if _tick > 0.0:
		return
	_tick = 0.5
	in_process = true
	_pass()
	in_process = false


func _pass() -> void:
	var made := 0
	var cam := get_viewport().get_camera_3d()
	var eye: Vector3 = cam.global_position if cam != null else Vector3.ZERO
	for i in frames.size():
		var f: Dictionary = frames[i]
		if f.has("cell") and not main.city.is_loaded(f["cell"]):
			if built.has(i):
				built[i].queue_free()
				built.erase(i)
			continue
		var far := float(kinds.get(str(f["kind"]), {}).get("seen_to", 900.0))
		var d := Vector2(eye.x - f["at"].x, eye.z - f["at"].z).length()
		if d < far and not built.has(i):
			if made >= BUILDS_PER_PASS:      # (item 437: each new poster may read and mipmap a PNG; the rest wait for the next frame, not the next half second)
				_tick = 0.0
				continue
			build(i)
			made += 1
			most_builds = maxi(most_builds, made)
		elif d > far + 60.0 and built.has(i):
			built[i].queue_free()
			built.erase(i)
	for i in built:
		_show(i)
	if Daylight.lamps != _lit:
		_lit = Daylight.lamps
		for i in built:
			_light(built[i], bool(frames[i]["lit"]))


## Builds frame i: posts, the board, its catwalk and lamps, and the picture.
func build(i: int) -> Node3D:
	if built.has(i):
		return built[i]
	var f: Dictionary = frames[i]
	var k: Dictionary = kinds.get(str(f["kind"]), {})
	var root := Node3D.new()
	root.name = "Ad_%d" % i
	add_child(root)
	root.position = f["at"]
	var look: Vector3 = f["facing"]
	root.basis = Basis.looking_at(-look, Vector3.UP)      # (local +z is the way the picture looks; upright and level whatever the ground does, item 385)
	if broke("lean") and main.city != null and f.has("feet"):
		# (made fault: the board leans with the ground between its posts; tools/ads.gd's A6 must FAIL)
		var fa: Vector2 = f["feet"][0]
		var fb: Vector2 = f["feet"][1]
		var rise: float = main.city.height(fa.x, fa.y) - main.city.height(fb.x, fb.y)
		root.basis = root.basis.rotated(look.normalized(), atan2(rise, fa.distance_to(fb)) + deg_to_rad(3.0))
	var size: Vector2 = f["size"]
	var h := float(f["height"])
	var frame_c := Color.from_string(str(k.get("frame_colour", "#3a3d40")), Color.DIM_GRAY)
	var post_c := Color.from_string(str(k.get("post_colour", "#55595c")), Color.GRAY)
	if f["kind"] == "shelter":
		_box(root, Vector3(0, h + size.y * 0.5, -0.02), Vector3(size.x + 0.06, size.y + 0.06, 0.035), frame_c)
	else:
		for x in [-size.x * 0.3, size.x * 0.3]:
			_box(root, Vector3(x, (h + 0.2) * 0.5, -0.3), Vector3(0.45, h + 0.2, 0.45), post_c)
		_box(root, Vector3(0, h + size.y * 0.5, -0.12), Vector3(size.x + 0.4, size.y + 0.4, 0.2), frame_c)
	if bool(f.get("catwalk", false)):
		_box(root, Vector3(0, h - 0.15, 0.45), Vector3(size.x, 0.08, 0.9), post_c)
		_box(root, Vector3(0, h + 0.85, 0.88), Vector3(size.x, 0.05, 0.05), post_c)
	var poster := MeshInstance3D.new()
	poster.name = "Poster"
	var q := QuadMesh.new()
	q.size = size
	if f["kind"] == "shelter" and broke("shelter"):
		q.size = Vector2(size.y, size.x)
	poster.mesh = q
	poster.position = Vector3(0, h + size.y * 0.5, 0.0)
	var mat := StandardMaterial3D.new()
	mat.roughness = 0.8
	mat.emission_enabled = true
	mat.emission_energy_multiplier = 0.0
	poster.material_override = mat
	root.add_child(poster)
	if bool(f.get("lit", false)):
		for x in [-size.x * 0.33, 0.0, size.x * 0.33]:
			var lamp := _box(root, Vector3(x, h + size.y + 0.35, 0.9), Vector3(0.6, 0.15, 0.25), Color(0.2, 0.2, 0.2))
			lamp.set_meta("lamp", true)
	root.set_meta("poster", "")
	built[i] = root
	_show(i)
	_light(root, bool(f.get("lit", false)))
	return root


func _show(i: int) -> void:
	var root: Node3D = built[i]
	var id := poster_for(frames[i])
	if str(root.get_meta("poster", "")) == id:
		return
	if in_process and _reading.has(id):
		_tick = 0.0      # (item 448: its picture is still being read; shown on a later pass, never waited for in a frame)
		return
	root.set_meta("poster", id)
	var mat: StandardMaterial3D = (root.get_node("Poster") as MeshInstance3D).material_override
	var tex := texture_of(id)
	mat.albedo_texture = tex
	mat.emission_texture = tex


func _light(root: Node3D, lit: bool) -> void:
	var on := lit and Daylight.lamps
	var mat: StandardMaterial3D = (root.get_node("Poster") as MeshInstance3D).material_override
	mat.emission_energy_multiplier = 0.9 if on else 0.0
	for n in root.get_children():
		if n.has_meta("lamp") and n is MeshInstance3D:
			var lm: StandardMaterial3D = n.material_override
			lm.emission_enabled = on
			lm.emission = Color(1.0, 0.95, 0.8)
			lm.emission_energy_multiplier = 3.0


func _box(root: Node3D, at: Vector3, size: Vector3, colour: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = size
	mi.mesh = b
	mi.position = at
	var m := StandardMaterial3D.new()
	m.albedo_color = colour
	m.roughness = 0.7
	mi.material_override = m
	root.add_child(mi)
	return mi
