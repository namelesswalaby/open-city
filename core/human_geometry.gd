extends RefCounted
## Rigid skin. Each vertex is authored in its joint's local coordinates. The
## high and low meshes share the same bind, bone order and colour slots.
const Look := preload("res://core/look.gd")
const BONES := ["hips", "waist", "chest", "neck", "head",
	"collar_l", "upper_l", "fore_l", "hand_l", "thigh_l", "shin_l", "shoe_l",
	"collar_r", "upper_r", "fore_r", "hand_r", "thigh_r", "shin_r", "shoe_r"]
const ROLES := ["", "skin", "shirt", "trousers", "shoes", "hair", "hat"]
const HEAD_OFFSET := Vector3(0, 0.0667, 0.024)
const AUTHORED := Vector2(-1, -1)

static func shoulder_width(pair: Vector2) -> float:
	return 0.79 + 0.21 * pair.x + 0.17 * pair.y

static func hip_width(pair: Vector2) -> float:
	return 0.78 + 0.22 * pair.x + 0.055 * pair.y
const CODE := """
shader_type spatial;
render_mode cull_disabled;
uniform vec4 skin : source_color;
uniform vec4 shirt : source_color;
uniform vec4 trousers : source_color;
uniform vec4 shoes : source_color;
uniform vec4 hair : source_color;
uniform vec4 hat : source_color;
uniform vec4 light_color : source_color;
instance uniform bool hide_head = false;
instance uniform float seat_plane = -5.0;
uniform float light_amount;
void vertex(){
	// Only the hips and thighs rest on the boards. Ease out at the knees.
	if (UV.x > 15.5 && hide_head) VERTEX = vec3(0.0);
	if (UV.x > 7.5 && UV.x < 15.5 && seat_plane > 0.0) {
		VERTEX.y += max(0.0, seat_plane - VERTEX.y) * (1.0 - smoothstep(0.265, 0.38, VERTEX.z));
	}
	//@snap
	int slot = int(UV.x + 0.5) % 8;
	vec4 swatch = vec4(0.0);
	if (slot == 1) swatch = skin;
	if (slot == 2) swatch = shirt;
	if (slot == 3) swatch = trousers;
	if (slot == 4) swatch = shoes;
	if (slot == 5) swatch = hair;
	if (slot == 6) swatch = hat;
	if (swatch.a > 0.5) COLOR.rgb = swatch.rgb * UV.y * UV.y;
}
void fragment(){
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.91;
	if (int(UV.x + 0.5) % 8 == 2) EMISSION = light_color.rgb * light_amount;
}
"""
static var shader: Shader
static var cache := {}
static var wardrobe := {}
static var plain: ShaderMaterial

static func material(roles: Dictionary, painted: bool, fixed := {}) -> ShaderMaterial:
	if shader == null:
		shader = Shader.new()
		shader.code = Look.with_snap(CODE)
	var shared := not painted and fixed.is_empty()
	if shared and plain != null:
		return plain
	var mat := ShaderMaterial.new()
	mat.shader = shader
	for role in ROLES.slice(1):
		var src = roles.get(role)
		var c = src.get_shader_parameter("albedo") if src != null and (painted or fixed.has(role)) else null
		mat.set_shader_parameter(role, c if c is Color else Color.TRANSPARENT)
	if shared:
		plain = mat
	return mat

## --- A skin is shaped on another thread ---
## Reading a design's file and shaping its near and far skins takes 15 to 30 ms, and walkers and a
## train's riders used to wait for it one by one inside a step. Now `ask` works out what a person
## needs and gives the reading and shaping to a WorkerThreadPool thread; `done` says if it is ready;
## `take` gives it, waiting for the thread if need be. The thread (_shape) is handed plain data and
## writes only to its own job, read here once the pool says the task is done. The two meshes, `cache`
## and `wardrobe` are touched on the main thread only. The same skin wanted twice is shaped once.
static var jobs := {}            # key -> {"task": WorkerThreadPool id, "job": what _shape was handed, and once done its "out"}
static var stats := {"threads": 0, "waited": 0, "main": 0, "worst_wait_ms": 0.0}      # (for the checks: shaped on a thread, of those waited for, shaped on the main thread)
static var _spare: Array = []    # tasks whose skin the main thread shaped itself, still to be waited for
static var on_main := OS.get_cmdline_user_args().has("--skins-break=main")   # tests only: shaped on the main thread, as it was
static var stall_ms := 0         # tests only: each job takes this much longer, so people are taken away while it runs


static func load_design(folder: String, id: int, choices: Dictionary, cabin := false, fit: Array = [], build := AUTHORED, form := 0.0, curves := Vector3.ONE, power := 1.0) -> Dictionary:
	return take(ask(folder, id, choices, cabin, fit, build, form, curves, power))


static func ask(folder: String, id: int, choices: Dictionary, cabin := false, fit: Array = [], build := AUTHORED, form := 0.0, curves := Vector3.ONE, power := 1.0) -> String:
	var stem := folder.path_join("%02d.json" % id)
	var pieces := []
	if id == 0:
		for key in ["hair", "beard"]:
			if choices.get(key, "") != "":
				pieces.append(choices[key])
	var key_name := stem + "|" + ",".join(pieces) + ("|cab" if cabin else "")
	if not fit.is_empty():
		key_name += str(fit)
	if build != AUTHORED:
		key_name += "|build" + str(build)
	form = clampf(form, 0.0, 1.0)
	if power != 1.0:
		key_name += "|power%.2f" % power
	if form > 0.0:
		key_name += "|form%.2f|%.2f,%.2f,%.2f" % [form, curves.x, curves.y, curves.z]
	if cache.has(key_name) or jobs.has(key_name):
		return key_name
	var job := {"stem": stem, "folder": folder, "pieces": pieces, "cabin": cabin, "fit": fit.duplicate(), "build": build, "form": form,
		"curves": curves, "power": power, "wardrobe": wardrobe.get(folder), "stall": stall_ms,
		"lock": Mutex.new(), "claimed": false, "out": {}}      # (every key is here from the start: a key added while the other thread looks one up is not safe)
	var task := -1
	if on_main:
		stats["main"] += 1
		_shape(job)
	else:
		stats["threads"] += 1
		task = WorkerThreadPool.add_task(_shape_on_thread.bind(job), false, "skin " + stem.get_file())
	jobs[key_name] = {"task": task, "job": job}
	_clear_spare(false)
	return key_name


static func done(key_name: String) -> bool:
	return not jobs.has(key_name) or int(jobs[key_name]["task"]) < 0 or WorkerThreadPool.is_task_completed(int(jobs[key_name]["task"]))


## The design, or {} if its files are missing or wrong.
static func take(key_name: String) -> Dictionary:
	if not jobs.has(key_name):
		return cache.get(key_name, {})
	var task := int(jobs[key_name]["task"])
	var job: Dictionary = jobs[key_name]["job"]
	if task >= 0:
		if not WorkerThreadPool.is_task_completed(task):
			var began := Time.get_ticks_usec()
			if _claim(job):                      # (still in the queue, perhaps behind a square's heights: shaped here and now)
				_shape(job)
				_spare.append(task)
			else:
				WorkerThreadPool.wait_for_task_completion(task)
			stats["waited"] += 1
			stats["worst_wait_ms"] = maxf(stats["worst_wait_ms"], (Time.get_ticks_usec() - began) / 1000.0)
		else:
			WorkerThreadPool.wait_for_task_completion(task)      # (every task is waited for once, or the pool keeps it)
	jobs.erase(key_name)
	if job["wardrobe"] is Dictionary:
		wardrobe[job["folder"]] = job["wardrobe"]
	var item: Dictionary = job["out"]
	if item.is_empty():
		return {}
	for level in ["near", "far"]:
		item[level] = _mesh_of(item[level])
	cache[key_name] = item
	return item


## None left running as the program quits (core/mod_loader.gd, _exit_tree).
static func wait_all() -> void:
	for key_name in jobs:
		if int(jobs[key_name]["task"]) >= 0:
			WorkerThreadPool.wait_for_task_completion(int(jobs[key_name]["task"]))
	jobs.clear()
	_clear_spare(true)


static func _clear_spare(wait: bool) -> void:
	for i in range(_spare.size() - 1, -1, -1):
		if wait or WorkerThreadPool.is_task_completed(_spare[i]):
			WorkerThreadPool.wait_for_task_completion(_spare[i])
			_spare.remove_at(i)


## Whoever asks first shapes it: the pool's thread, or the main thread wanting it before a thread was free.
static func _claim(job: Dictionary) -> bool:
	var lock: Mutex = job["lock"]
	lock.lock()
	var mine: bool = not job["claimed"]
	job["claimed"] = true
	lock.unlock()
	return mine


static func _shape_on_thread(job: Dictionary) -> void:
	if _claim(job):
		_shape(job)


## On a WorkerThreadPool thread. Nothing of the scene, and none of this script's static variables: only `job`.
static func _shape(job: Dictionary) -> void:
	if int(job["stall"]) > 0:
		OS.delay_msec(int(job["stall"]))
	var stem: String = job["stem"]
	var pieces: Array = job["pieces"]
	var cabin: bool = job["cabin"]
	var fit: Array = job["fit"]
	var build: Vector2 = job["build"]
	var form: float = job["form"]
	var curves: Vector3 = job["curves"]
	var power: float = job["power"]
	if not FileAccess.file_exists(stem):
		return
	var item = JSON.parse_string(FileAccess.get_file_as_string(stem))
	if not item is Dictionary:
		return
	if not pieces.is_empty() and not job["wardrobe"] is Dictionary:
		job["wardrobe"] = JSON.parse_string(FileAccess.get_file_as_string(str(job["folder"]).path_join("pieces.json")))
		if not job["wardrobe"] is Dictionary:
			return
	# Fit once per design, before computing face normals. Keep the same
	# pivots and upper body taper across both levels of detail.
	var span_ratio := 1.0
	var sleeve := 1.0
	item.slope = 0.04
	if fit.size() == 2:
		span_ratio = float(fit[0]) / item.span
		sleeve = float(fit[1])
		item.span = float(fit[0])
		item.slope = 0.14
	# Some outfits were drawn on a lean figure, others on a broader one.
	# Measure from that cut. A design without a cut uses the full-size
	# pattern, as on the original navy suit.
	var cut := AUTHORED
	if build != AUTHORED:
		var dims = item.get("cut")
		if dims is Array and dims.size() == 2:
			cut = Vector2(clampf(float(dims[0]), 0, 1), clampf(float(dims[1]), 0, 1))
		item.span *= shoulder_width(build) / (shoulder_width(cut) if cut != AUTHORED else 1.0)
		item.hips *= hip_width(build) / (hip_width(cut) if cut != AUTHORED else 1.0)
		if fit.is_empty():
			item.slope = 0.105
		var gain := build if cut == AUTHORED else (build - cut).max(Vector2.ZERO)
		item.clearance += 0.024 * gain.x + 0.012 * gain.y
	# Body form (human_rig.forms in the figure's data): 0 is the design as drawn,
	# 1 a woman's proportions. The shoulders come in and the hips go out at the
	# joints, so the arms and legs stay on; the skin is shaped to match below.
	if form > 0.0:
		var narrower := lerpf(1.0, SHOULDERS_IN, form)
		span_ratio *= narrower
		item.span *= narrower
		item.hips *= lerpf(1.0, HIPS_OUT, form)
	# An athlete: high muscle and little fat (a build pair such as [0.12, 0.94]).
	# Broader at the shoulders, narrower at the waist; the arms go out with the
	# shoulders so they stay on. The skin is shaped to match in `athletic`.
	var ath := athlete(build) * power
	if ath > 0.0:
		var broader := 1.0 + 0.12 * ath
		span_ratio *= broader
		item.span *= broader
	for level in ["near", "far"]:
		var builder = new()
		builder.ath = ath
		builder.span_ratio = span_ratio
		builder.sleeve = sleeve
		builder.shape = build
		builder.cut_from = cut
		builder.form = form
		builder.curves = curves
		var names := BONES.duplicate()
		if cabin:
			for side in ["_l", "_r"]:
				for part in ["thigh", "shin", "shoe"]:
					names.erase(part + side)
		if not builder.add_parts(item[level], names):
			return
		if not pieces.is_empty() and not builder.add_parts(job["wardrobe"], pieces, BONES.find("head")):
			return
		if level == "near" and not cabin:
			item.bounds = builder.bounds
		item[level] = builder.finish()
	job["out"] = item

const SHOULDERS_IN := 0.9
const HIPS_OUT := 1.07
var span_ratio := 1.0
var sleeve := 1.0
var form := 0.0
## Bust (x), seat (y) and waist cinch (z) against the standard shape: 1 is as at form 1,
## 0.6 smaller, 1.5 fuller; a vixen (human_rig.curves.vixen) is fuller still and more cinched.
var curves := Vector3.ONE
## How much of an athlete's shape (0 to 1), from the build: see `athlete`.
var ath := 0.0
var shape := AUTHORED
var cut_from := AUTHORED
var bounds := {}
var points := PackedVector3Array()
var normals := PackedVector3Array()
var colors := PackedColorArray()
var tags := PackedVector2Array()
var bones := PackedInt32Array()
var weights := PackedFloat32Array()

# Fit in joint space once, before normals and bounds. Waist and chest
# share a height axis across the belt. Keep the wrists and ankles fixed.
func dimensions(part: String, y: float, pair: Vector2) -> Vector2:
	var fat := pair.x
	var muscle := pair.y
	var width := 1.0
	var depth := 1.0
	match part:
		"waist", "chest":
			var h := y + (0.18 if part == "chest" else 0.0)
			var ribs := smoothstep(0.14, 0.42, h)
			var collar := smoothstep(0.41, 0.49, h)
			width = lerpf(0.63 + 0.37 * fat + 0.045 * muscle, 0.75 + 0.23 * fat + 0.19 * muscle, ribs)
			depth = lerpf(0.53 + 0.49 * fat + 0.06 * muscle, 0.72 + 0.27 * fat + 0.21 * muscle, ribs)
			width = lerpf(width, 1.0, collar)
			depth = lerpf(depth, 1.0, collar)
		"hips":
			width = hip_width(pair)
			depth = 0.80 + 0.20 * fat + 0.09 * muscle
		"collar":
			width = shoulder_width(pair)
			depth = 0.80 + 0.20 * fat + 0.14 * muscle
		"upper", "fore":
			var t := smoothstep(-0.26, 0.0, y) if part == "fore" else 1.0
			width = lerpf(0.92, 0.69 + 0.24 * fat + 0.25 * muscle, t)
			depth = width
		"thigh", "shin":
			var t := smoothstep(-0.36, 0.0, y) if part == "shin" else 1.0
			width = lerpf(1.0, 0.78 + 0.21 * fat + 0.12 * muscle, t)
			depth = lerpf(1.0, 0.80 + 0.20 * fat + 0.18 * muscle, t)
		"neck":
			width = 0.76 + 0.22 * fat + 0.16 * muscle
			depth = width
		"head":
			width = lerpf(0.88 + 0.12 * fat + 0.04 * muscle, 1.0, smoothstep(0.03, 0.125, y))
	return Vector2(width, depth)

## 1 at `centre`, falling smoothly to 0 at `reach` either side of it.
static func bell(y: float, centre: float, reach: float) -> float:
	return 1.0 - smoothstep(0.0, reach, absf(y - centre))

# A woman's shape, by `form` (0 to 1), in each part's joint space (+Z forward,
# +Y up the part). The joints themselves are moved in load_design. Every
# change is a smooth band, so the authored folds, collars and hems survive.
func shaped(part: String, v: Vector3) -> Vector3:
	var f := form
	match part:
		"chest":
			# A narrower ribcage under the shoulders, tapering in towards the
			# waist at its foot, and a bust on the front.
			v.x *= lerpf(1.0, 0.94, f * (1.0 - smoothstep(0.18, 0.28, v.y)))
			v.x *= lerpf(1.0, 1.0 - 0.14 * curves.z, f * (1.0 - smoothstep(-0.04, 0.09, v.y)))
			if v.z > 0.0:
				# A wide, soft band: low-poly fronts have few rings, so a narrow
				# one pulls single points into cones. Past the standard size a
				# fuller bust grows round, wider and a little lower, rather than
				# further forward (walaby: "way too long, it would be rounder").
				var more := maxf(0.0, curves.x - 1.0)
				var band := bell(v.y, 0.12 - 0.018 * more, 0.12 + 0.03 * more)
				var side := 1.0 - smoothstep(0.06 + 0.02 * more, 0.2 + 0.02 * more, absf(v.x)) * 0.85
				var depth := minf(curves.x, 1.0) + 0.45 * more
				var on_front := clampf(v.z / 0.11, 0.0, 1.0)
				v.z += f * 0.052 * depth * band * side * on_front
				v.x *= 1.0 + f * 0.07 * more * band * on_front
		"waist":
			# In at the natural waist, out again towards the hips.
			var w := 1.0 - smoothstep(0.02, 0.2, v.y)
			var low := 1.0 - smoothstep(-0.08, 0.0, v.y)
			v.x *= lerpf(1.0, 1.0 - 0.18 * curves.z, f * w * (1.0 - low))
			v.z *= lerpf(1.0, 1.0 - 0.08 * curves.z, f * w * (1.0 - low))
			v.x *= lerpf(1.0, 1.06, f * low)
		"hips":
			# Wider, and fuller behind low down, nothing at the belt.
			# Past the standard seat the extra goes into width and is spread over
			# two cheeks, not one centre line, so it rounds rather than points
			# (walaby: "butts are a little too pointy").
			var more := maxf(0.0, curves.y - 1.0)
			var seat := minf(curves.y, 1.0) + 0.45 * more
			v.x *= 1.0 + f * (0.09 + 0.05 * minf(curves.y, 1.0) + 0.06 * more) * (1.0 - smoothstep(0.04, 0.14, v.y) * 0.5)
			if v.z < 0.0:
				var behind := clampf(-v.z / 0.1, 0.0, 1.0)
				var low := 1.0 - smoothstep(-0.08, 0.1, v.y)
				var cheeks := 0.55 + 0.45 * bell(absf(v.x), 0.085, 0.1)
				v.z -= f * 0.038 * seat * low * behind * cheeks
				v.x *= 1.0 + f * 0.05 * more * low * behind
		"thigh":
			var top := smoothstep(-0.24, 0.02, v.y)
			v.x *= lerpf(1.0, 1.1, f * top)
			v.z *= lerpf(1.0, 1.06, f * top)
			if v.z < 0.0:
				var full := minf(curves.y, 1.0) + 0.45 * maxf(0.0, curves.y - 1.0)
				v.z -= f * 0.03 * full * smoothstep(-0.2, 0.04, v.y) * clampf(-v.z / 0.09, 0.0, 1.0)
		"upper", "fore":
			v.x *= lerpf(1.0, 0.86, f)
			v.z *= lerpf(1.0, 0.86, f)
		"neck":
			v.x *= lerpf(1.0, 0.85, f)
			v.z *= lerpf(1.0, 0.88, f)
	return v

## 0 to 1: how much of an athlete a build is. Muscle above about 0.6 counts,
## and fat takes it away again (a strong heavy man is not a jock).
static func athlete(build: Vector2) -> float:
	if build == AUTHORED:
		return 0.0
	return smoothstep(0.6, 0.95, build.y) * clampf(1.0 - 1.4 * build.x, 0.0, 1.0)

# An athlete's shape, by `ath`, in each part's joint space, as `shaped` is.
# The V from shoulders to waist, a chest, arms and neck: no change at all
# below muscle 0.6, so the other builds are as they were.
func athletic(part: String, v: Vector3) -> Vector3:
	var a := ath
	match part:
		"chest":
			v.x *= 1.0 + 0.14 * a * smoothstep(0.06, 0.24, v.y)
			v.x *= 1.0 - 0.12 * a * (1.0 - smoothstep(-0.04, 0.12, v.y))
			if v.z > 0.0:
				var side := 1.0 - smoothstep(0.1, 0.21, absf(v.x)) * 0.8
				v.z += 0.04 * a * (1.0 - form) * bell(v.y, 0.17, 0.1) * side * clampf(v.z / 0.11, 0.0, 1.0)
		"waist":
			var w := bell(v.y, 0.08, 0.16)
			v.x *= 1.0 - 0.16 * a * w
			v.z *= 1.0 - 0.05 * a * w
		"upper":
			var arm := 1.0 + 0.3 * a * bell(v.y, -0.17, 0.15)
			v.x *= arm
			v.z *= arm
		"fore":
			var fore := 1.0 + 0.14 * a * smoothstep(-0.22, 0.0, v.y)
			v.x *= fore
			v.z *= fore
		"neck":
			v.x *= 1.0 + 0.2 * a
			v.z *= 1.0 + 0.15 * a
		"thigh":
			var top := smoothstep(-0.3, 0.0, v.y)
			v.x *= 1.0 + 0.12 * a * top
			if v.z > 0.0:
				v.z += 0.02 * a * bell(v.y, -0.15, 0.15) * clampf(v.z / 0.09, 0.0, 1.0)
	return v

# The visible neck is a rigid part. A short sleeve inside it follows the
# skull at its upper edge, even where the far mesh cuts the nape short.
func join_neck(tone: Color, tag: Vector2) -> void:
	for i in 8:
		for corner in [0, 2, 1, 1, 2, 3]:
			var top: bool = corner >= 2
			var a := ((i + int(corner) % 2) % 8) * TAU / 8.0
			var radial := Vector3(sin(a), 0, cos(a))
			var point := radial * (0.055 if top else 0.046)
			point += Vector3(0, 0.156, 0.012) - HEAD_OFFSET if top else Vector3(0, 0.012, 0)
			points.append(point)
			normals.append(radial)
			colors.append(tone)
			tags.append(tag + Vector2(16, 0))
			bones.append_array(PackedInt32Array([BONES.find("head" if top else "neck"), 0, 0, 0]))
			weights.append_array(PackedFloat32Array([1, 0, 0, 0]))

func add_parts(src: Dictionary, names: Array, mount := -1) -> bool:
	var palette := []
	var uv := []
	for row in src.colors:
		palette.append(Color.html(row[0]).srgb_to_linear())
		uv.append(Vector2(row[1], row[2]))
	for name in names:
		if not src.parts.has(name):
			return false
		var data: Array = src.parts[name]
		var xyz: Array = data[0]
		var triangles: Array = data[1]
		var joint := mount if mount >= 0 else BONES.find(name)
		var plane := Vector2(8, 0) if name in ["hips", "thigh_l", "thigh_r"] else Vector2.ZERO
		if joint == BONES.find("head"):
			plane = Vector2(16, 0)
		var vertices := PackedVector3Array()
		var part := str(name).trim_suffix("_l").trim_suffix("_r")
		var box := AABB()
		for i in range(0, xyz.size(), 3):
			var v := Vector3(xyz[i], xyz[i+1], xyz[i+2]) * 0.0001
			if span_ratio != 1.0:
				match part:
					"collar":
						v.x *= span_ratio
					"chest":
						v.x *= lerpf(1.0, maxf(0.85, span_ratio), smoothstep(0.06, 0.23, v.y))
					"upper", "fore":
						var width := sleeve if part == "upper" else lerpf(1.0, sleeve, smoothstep(-0.26, 0.0, v.y))
						v.x *= width
						v.z *= width
			if shape != AUTHORED and shape != cut_from:
				var scale_xz := dimensions(part, v.y, shape)
				if cut_from != AUTHORED:
					scale_xz /= dimensions(part, v.y, cut_from)
				v.x *= scale_xz.x
				v.z *= scale_xz.y
			if ath > 0.0:
				v = athletic(part, v)
			if form > 0.0:
				v = shaped(part, v)
			vertices.append(v)
			box = AABB(v, Vector3.ZERO) if i == 0 else box.expand(v)
		bounds[name] = box
		var first := points.size()
		var end := first + (triangles.size() >> 2) * 3
		points.resize(end)
		normals.resize(end)
		colors.resize(end)
		tags.resize(end)
		bones.resize(end * 4)
		weights.resize(end * 4)
		var k := first
		var rounded := (shape != AUTHORED or form > 0.0) and part in ["head", "neck", "chest", "waist", "upper", "fore", "thigh", "shin"]
		var sums := PackedVector3Array()
		if rounded:
			sums.resize(vertices.size())
		for j in range(0, triangles.size(), 4):
			var material_id := int(triangles[j])
			var a := vertices[int(triangles[j+1])]
			var b := vertices[int(triangles[j+2])]
			var c := vertices[int(triangles[j+3])]
			var normal := (c-a).cross(b-a).normalized()
			points[k] = a
			points[k+1] = b
			points[k+2] = c
			for t in 3:
				if rounded:
					sums[int(triangles[j+1+t])] += normal
				normals[k] = normal
				colors[k] = palette[material_id]
				tags[k] = uv[material_id] + plane
				bones[4*k] = joint
				weights[4*k] = 1.0
				k += 1
		if rounded:
			# Keep hard folds, rims and facial details. Only soften shallow
			# angles sharing an authored vertex, once on the cached skin.
			k = first
			for j in range(0, triangles.size(), 4):
				var skin: bool = uv[int(triangles[j])].x == 1
				for t in 3:
					var avg := sums[int(triangles[j+1+t])].normalized()
					if normals[k].dot(avg) > 0.72 and (part != "head" or skin):
						normals[k] = normals[k].lerp(avg, 0.85 if skin else 0.54).normalized()
					k += 1
		if name == "neck" and mount < 0 and not triangles.is_empty():
			var tone := int(triangles[0])
			join_neck(palette[tone], uv[tone])
	return true

func finish() -> Array:
	var array := []
	array.resize(Mesh.ARRAY_MAX)
	array[Mesh.ARRAY_VERTEX] = points
	array[Mesh.ARRAY_NORMAL] = normals
	array[Mesh.ARRAY_COLOR] = colors
	array[Mesh.ARRAY_TEX_UV] = tags
	array[Mesh.ARRAY_BONES] = bones
	array[Mesh.ARRAY_WEIGHTS] = weights
	return array

static func _mesh_of(array: Array) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, array)
	return mesh
