extends RefCounted
## What a thing is, worked out by a rule (docs/objects.md, sections 2 and 3; item 185). Pure and
## memoised: the same files give the same record on every machine, so nothing of it is sent.
## Nothing in the game reads it yet (job 1 of the design); `tools/kinds.gd` checks it.
##
##     const Kinds := preload("res://core/kinds.gd")
##     Kinds.of("street/base:bench")      # a pavement thing: "street/" and its id in Mods.data("street")
##     Kinds.of("props/base:crate")       # a loose thing: "props/" and its id in Mods.defs
##     Kinds.keys()                       # every thing there is a record for, in that form
##
## Each field of the record comes from the first of these that says (section 2):
##   1. the thing's own file (any field of the record; and the keys already in use: mass, size,
##      solid, health, fixed, breakable, breaks, grabbable);
##   2. its kind, `mods/<mod>/kinds/<name>.json`: the one its file names with "like", or else the
##      one with the thing's own name; a kind can be "like" another;
##   3. its material, `mods/<mod>/materials/<made_of>.json`: shot, burned, health per kg, density;
##   4. the rule: the heft kinds (a kind file with "when"), by mass and by whether the thing is
##      loose or fixed; the height against the person (movement/on_foot.json); seats found from
##      flat tops ("sit" in on_foot.json);
##   5. the fallback: plain, inert.
## mods/base/kinds/README.md says every key, with a worked example.

const Movement := preload("res://core/movement.gd")

const FIELDS := ["kind", "made_of", "mass", "box", "heft", "height", "verbs", "shot", "car", "pushed", "burned", "health", "loose_at", "seats"]
## Every verb, in the order a record lists them.
const VERBS := ["step_over", "step_on", "vault", "climb", "push", "pick_up", "carry", "throw", "sit", "open", "enter", "break"]
const SIT := {"top": [0.30, 0.60], "wide": 0.40, "deep": 0.28, "each": 0.55}
## What a heft that has no rule row (one said by a kind only: part, vehicle, person) does.
const NO_ROW := {"verbs": [], "pushed": "no", "car": "stops"}
const FALLBACK := {"made_of": "plain", "shot": "nothing", "burned": "nothing", "health_per_kg": 0.0, "density": 300.0}

static var _memo: Dictionary = {}
static var _kinds: Dictionary = {}       # short name -> the kind file (a later mod's replaces an earlier's whole)
static var _mats: Dictionary = {}        # short name -> the material file
static var _rows: Array = []             # the heft kinds, in their "rank" order: [{name, def}]
static var _ready := false
## Test switches (tools/kinds.gd --kinds-break=...): the rule says nothing; a kind is left out.
static var break_rule := false
static var leave_out := ""


## The record for one thing ("props/<id>" or "street/<id>"), or {} if there is no such thing.
static func of(key: String) -> Dictionary:
	if _memo.has(key):
		return _memo[key]
	var folder := key.get_slice("/", 0)
	var id := key.substr(folder.length() + 1)
	var def: Dictionary = {}
	if folder == "props":
		def = Mods.defs.get(id, {})
		if str(def.get("kind", "")) != "prop":
			def = {}
	elif folder == "street":
		def = Mods.data("street").get(id, {})
	if def.is_empty():
		return {}
	var rec := resolve(def, folder, id.get_slice(":", 1))
	_memo[key] = rec
	return rec


## Every thing a record can be had for, as "props/<id>" and "street/<id>", sorted.
static func keys() -> Array:
	var out: Array = []
	for id: String in Mods.defs:
		if str(Mods.defs[id].get("kind", "")) == "prop":
			out.append("props/" + id)
	for id: String in Mods.data("street"):
		out.append("street/" + id)
	out.sort()
	return out


## Forget everything read (after the mods change, or between a check's two passes). Not called
## reload(): on a script that name is Godot's own, which compiles it again and empties its statics.
static func forget() -> void:
	_memo.clear()
	_kinds.clear()
	_mats.clear()
	_rows.clear()
	_ready = false


## The kind files, by short name, and the heft rows (for the check and the README's table).
static func kinds() -> Dictionary:
	_load()
	return _kinds


static func rows() -> Array:
	_load()
	return _rows


static func materials() -> Dictionary:
	_load()
	return _mats


## The person's numbers for sitting ("sit" in movement/on_foot.json), each with its default.
static func sit_conf() -> Dictionary:
	var from: Dictionary = Movement.conf()
	if is_same(from, _sit_from) and not _sit_made.is_empty():
		return _sit_made              # (perf/overnight: made once for each read of the movement file)
	var out := SIT.duplicate(true)
	var c = from.get("sit", {})
	if c is Dictionary:
		for k in c:
			out[k] = c[k]
	out.make_read_only()              # (shared now: a caller that wrote to it would change every other's)
	_sit_from = from
	_sit_made = out
	return out
static var _sit_from: Dictionary = {}
static var _sit_made: Dictionary = {}


## The record for a thing's file, not looked up and not memoised: `from` is "props" (loose) or
## "street" (placed as fixed), `name` the thing's own name (for its kind by name).
static func resolve(def: Dictionary, from: String, name: String) -> Dictionary:
	_load()
	var kind_name := _kind_of(def, name)
	var kind: Dictionary = _kind_chain(kind_name)
	var loose := from != "street"
	var rec := {"kind": kind_name}
	rec["made_of"] = str(_say("made_of", def, kind, {}, FALLBACK["made_of"]))
	var mat: Dictionary = _mats.get(rec["made_of"], {})
	var boxes := _boxes(def, from)
	rec["box"] = _bounds_size(boxes)
	# The mass: the file's; for a fixed thing with none, its solid's volume times its material's density.
	if def.has("mass"):
		rec["mass"] = float(def["mass"])
	elif kind.has("mass"):
		rec["mass"] = float(kind["mass"])
	elif loose:
		rec["mass"] = 10.0                 # what core/prop.gd gives a prop with no mass
	else:
		var vol := 0.0
		for b: Dictionary in boxes:
			vol += b["size"].x * b["size"].y * b["size"].z
		rec["mass"] = snappedf(vol * float(mat.get("density", FALLBACK["density"])), 0.1)
	# Heft: said (the file's "heft", "fixed", the kind's "heft"), or the first rule row that holds.
	var heft := ""
	if def.has("heft"):
		heft = str(def["heft"])
	elif def.get("fixed", false):
		heft = "static"
	elif kind.has("heft"):
		heft = str(kind["heft"])
	elif not loose and boxes.is_empty() and not def.has("mass"):
		heft = "none"                      # nothing solid (reeds): walked through, nothing to move
	else:
		heft = _heft_by_rule(loose, rec["mass"], rec["box"])
	rec["heft"] = heft
	var row: Dictionary = NO_ROW if heft == "none" else _row(heft)
	# Height, against the person.
	var top := _top(boxes)
	rec["height"] = _height(top)
	# Seats: said (a list, a layout, or false), or found from flat tops.
	var seats_said = def.get("seats", kind.get("seats", null))
	if seats_said is Dictionary and seats_said.has("reach_edge"):
		# Distance from the sitting point to the edge a player can approach.
		rec["reach_edge"] = clampf(float(seats_said["reach_edge"]), 0.0, 0.5 * minf(rec.box[0], rec.box[2]))
	if seats_said == null:
		rec["seats"] = [] if (break_rule or heft == "none") else find_seats(boxes, _foot(def, from))
	else:
		rec["seats"] = _seats_from(seats_said, boxes, _foot(def, from))
	# The words the material or the rule gives, each overruled by the kind and then the file.
	var shot: String = "shatter" if def.has("breakable") else str(_say("shot", def, kind, mat, FALLBACK["shot"]))
	rec["shot"] = str(def.get("shot", shot))
	rec["burned"] = str(_say("burned", def, kind, mat, FALLBACK["burned"]))
	var car_rule = null if break_rule else row.get("car")
	var car: String = "goes_through" if def.has("breaks") else str(_say("car", def, kind, {"car": car_rule} if car_rule != null else {}, ""))
	rec["car"] = str(def.get("car", car))
	var pushed_rule = null if break_rule else row.get("pushed")
	rec["pushed"] = str(_say("pushed", def, kind, {"pushed": pushed_rule} if pushed_rule != null else {}, ""))
	if def.has("health"):
		rec["health"] = float(def["health"])
	elif def.get("breaks") is Dictionary and def["breaks"].has("health"):
		rec["health"] = float(def["breaks"]["health"])
	elif kind.has("health"):
		rec["health"] = float(kind["health"])
	else:
		rec["health"] = snappedf(float(rec["mass"]) * float(mat.get("health_per_kg", FALLBACK["health_per_kg"])), 0.1)
	if def.has("loose_at"):
		rec["loose_at"] = float(def["loose_at"])
	elif kind.has("loose_at") and not kind["loose_at"] is Dictionary:
		rec["loose_at"] = float(kind["loose_at"])
	elif row.get("loose_at") is Dictionary and not break_rule:
		var la: Dictionary = row["loose_at"]
		rec["loose_at"] = snappedf(float(la.get("base", 0.0)) + float(la.get("per_kg", 0.0)) * float(rec["mass"]), 0.01)
	else:
		rec["loose_at"] = 0.0
	rec["verbs"] = _verbs(def, kind, row, rec, boxes, heft)
	if break_rule:                         # the rule says nothing: what only it would fill is left empty
		for f in ["height", "car", "pushed"]:
			if not def.has(f) and not kind.has(f):
				rec[f] = ""
	return rec


# --- the layers ---------------------------------------------------------------------------

static func _load() -> void:
	if _ready:
		return
	_ready = true
	for key: String in Mods.data("kinds"):           # (in mod order: a later mod's file of a name replaces the earlier's)
		var n := key.get_slice(":", 1)
		if n != leave_out:
			_kinds[n] = Mods.data("kinds")[key]
	for key: String in Mods.data("materials"):
		_mats[key.get_slice(":", 1)] = Mods.data("materials")[key]
	for n: String in _kinds:
		if _kinds[n].get("when") is Dictionary:
			_rows.append({"name": n, "def": _kinds[n]})
	_rows.sort_custom(func(a, b): return float(a["def"].get("rank", 99)) < float(b["def"].get("rank", 99)))


static func _kind_of(def: Dictionary, name: String) -> String:
	if def.has("like"):
		return str(def["like"]) if _kinds.has(str(def["like"])) else ""
	if _kinds.has(name) and not _kinds[name].get("when") is Dictionary:
		return name
	return ""


## A kind with what it is "like" laid under it (a few deep at most, never round).
static func _kind_chain(name: String) -> Dictionary:
	var out: Dictionary = {}
	var seen := {}
	var n := name
	while n != "" and _kinds.has(n) and not seen.has(n) and seen.size() < 8:
		seen[n] = true
		var k: Dictionary = _kinds[n]
		for f in k:
			if not out.has(f) and f != "like" and f != "about":
				out[f] = k[f]
		n = str(k.get("like", ""))
	return out


static func _say(field: String, def: Dictionary, kind: Dictionary, below: Dictionary, fallback):
	if def.has(field):
		return def[field]
	if kind.has(field):
		return kind[field]
	if below.has(field):
		return below[field]
	return fallback


static func _heft_by_rule(loose: bool, mass: float, box: Array) -> String:
	if break_rule:
		return ""
	var side: float = max(box[0], max(box[1], box[2]))
	for r: Dictionary in _rows:
		var w: Dictionary = r["def"]["when"]
		if bool(w.get("loose", true)) != loose:
			continue
		if w.has("mass_most") and mass > float(w["mass_most"]):
			continue
		if w.has("side_most") and side > float(w["side_most"]):
			continue
		return r["name"]
	return ""


static func _row(heft: String) -> Dictionary:
	for r: Dictionary in _rows:
		if r["name"] == heft:
			return r["def"]
	return NO_ROW


# --- shape ----------------------------------------------------------------------------------

## The thing's solid as boxes [{pos, size}] in a frame whose y 0 is its foot: a street thing's
## "solid" as written (its origin is on the ground), a loose thing's shape standing on y 0.
static func _boxes(def: Dictionary, from: String) -> Array:
	var out: Array = []
	if from == "street":
		for s in def.get("solid", []):
			if s is Dictionary and s.get("size") is Array and s["size"].size() == 3:
				var p: Array = s.get("pos", [0, 0, 0])
				var size := Vector3(float(s["size"][0]), float(s["size"][1]), float(s["size"][2]))
				var pos := Vector3(float(p[0]), float(p[1]), float(p[2])) if p.size() == 3 else Vector3.ZERO
				if not s.has("pos"):
					pos.y = size.y * 0.5         # (a box with no place stands on the ground: core/square.gd)
				out.append({"pos": pos, "size": size})
		return out                         # (a street thing with no solid has nothing to bump)
	var size := _shape_size(def)
	out.append({"pos": Vector3(0, size.y * 0.5, 0), "size": size})
	return out


static func _shape_size(def: Dictionary) -> Vector3:
	var r := float(def.get("radius", 0.4))
	var h := float(def.get("height", 1.0))
	match str(def.get("shape", "box")):
		"cylinder", "capsule":
			return Vector3(r * 2.0, h, r * 2.0)
		"sphere":
			return Vector3(r * 2.0, r * 2.0, r * 2.0)
	var s = def.get("size")
	if s is Array and s.size() == 3:
		return Vector3(float(s[0]), float(s[1]), float(s[2]))
	return Vector3.ONE


## Where y 0 of _boxes() is in the thing's own space: a loose thing's middle is its origin.
static func _foot(def: Dictionary, from: String) -> float:
	if from == "street":
		return 0.0
	return -_shape_size(def).y * 0.5


static func _bounds_size(boxes: Array) -> Array:
	if boxes.is_empty():
		return [0.0, 0.0, 0.0]
	var lo := Vector3(INF, INF, INF)
	var hi := -lo
	for b: Dictionary in boxes:
		lo = lo.min(b["pos"] - b["size"] * 0.5)
		hi = hi.max(b["pos"] + b["size"] * 0.5)
	var s := hi - lo
	return [snappedf(s.x, 0.001), snappedf(s.y, 0.001), snappedf(s.z, 0.001)]


static func _top(boxes: Array) -> float:
	var top := 0.0
	for b: Dictionary in boxes:
		top = max(top, b["pos"].y + b["size"].y * 0.5)
	return top


static func _height(top: float) -> String:
	if break_rule:
		return ""
	var c := Movement.conf()
	if top <= float(c["step"]["height"]):
		return "low"
	if top <= float(c["climb"]["least"]):
		return "knee"
	if top <= float(c["climb"]["vault"]):
		return "waist"
	if top <= float(c["climb"]["most"]):
		return "head"
	return "tall"


# --- verbs ----------------------------------------------------------------------------------

static func _verbs(def: Dictionary, kind: Dictionary, row: Dictionary, rec: Dictionary, boxes: Array, heft: String) -> Array:
	var on := {}
	if not break_rule and heft != "none":
		var thin: float = min(rec["box"][0], rec["box"][2])
		match str(rec["height"]):
			"low":
				on["step_over" if thin < 0.6 else "step_on"] = true
			"knee":
				on["step_on"] = true
			"waist":
				on["vault" if thin <= float(Movement.conf()["climb"]["over"]) else "climb"] = true
			"head":
				on["climb"] = true
		for v in row.get("verbs", []):
			on[str(v)] = true
		if rec["pushed"] != "no" and rec["pushed"] != "":
			on["push"] = true
		if not rec["seats"].is_empty():
			on["sit"] = true
		if float(rec["health"]) > 0.0 or rec["shot"] in ["break", "shatter"] or rec["car"] == "goes_through":
			on["break"] = true
	for layer in [kind, def]:                  # a list adds; {"verb": false} takes one away
		var v = layer.get("verbs")
		if v is Array:
			for w in v:
				on[str(w)] = true
		elif v is Dictionary:
			for w in v:
				on[str(w)] = bool(v[w])
	if def.get("grabbable", true) == false:
		on["carry"] = false
		on["pick_up"] = false
	var out: Array = []
	for w in VERBS:
		if on.get(w, false):
			out.append(w)
	for w in on:                               # a mod's own verb, after the known ones
		if on[w] and not w in VERBS:
			out.append(w)
	return out


# --- seats ----------------------------------------------------------------------------------

## A seat: {pos: [x, y, z] in the thing's own space, yaw: radians (the sitter looks along -Z
## turned by it, Godot's way), any: true when nothing says which way (they face where they came from)}.
static func _seat(p: Vector3, look: Vector3) -> Dictionary:
	var s := {"pos": [snappedf(p.x, 0.001), snappedf(p.y, 0.001), snappedf(p.z, 0.001)], "yaw": 0.0, "any": look == Vector3.ZERO}
	if look != Vector3.ZERO:
		var yaw := atan2(-look.x, -look.z)
		if yaw < -PI + 0.0001:
			yaw = PI                       # (one way to write a half turn, on every machine: atan2 of -0 is -PI)
		s["yaw"] = snappedf(yaw, 0.0001)
	return s


const BACKS := {"-z": Vector3(0, 0, 1), "+z": Vector3(0, 0, -1), "-x": Vector3(1, 0, 0), "+x": Vector3(-1, 0, 0)}


## Seats said by a file or a kind: a list of {pos, yaw}, a layout {height, each | count, back, edge}, or false.
static func _seats_from(said, boxes: Array, foot: float) -> Array:
	if said is Array:
		var out: Array = []
		for s in said:
			if s is Dictionary and s.get("pos") is Array and s["pos"].size() == 3:
				out.append({"pos": s["pos"].map(func(x): return float(x)), "yaw": float(s.get("yaw", 0.0)), "any": not s.has("yaw")})
		return out
	if not said is Dictionary or boxes.is_empty():
		return []
	var lo := Vector3(INF, INF, INF)
	var hi := -lo
	for b: Dictionary in boxes:
		lo = lo.min(b["pos"] - b["size"] * 0.5)
		hi = hi.max(b["pos"] + b["size"] * 0.5)
	var along_x := (hi.x - lo.x) >= (hi.z - lo.z)
	var length: float = (hi.x - lo.x) if along_x else (hi.z - lo.z)
	var each := float(said.get("each", sit_conf()["each"]))
	var n: int = int(said["count"]) if said.has("count") else maxi(1, int(floor(length / each + 0.0001)))
	var look: Vector3 = BACKS.get(str(said.get("back", "")), Vector3.ZERO)
	var mid := (lo + hi) * 0.5
	var cross := Vector3(mid.x, 0, mid.z)
	if said.has("edge") and look != Vector3.ZERO:      # sat on the front edge (a bed), this far in from it
		var half := (hi - lo) * 0.5
		cross += look * (abs(look.x) * half.x + abs(look.z) * half.z - float(said["edge"]))
	var y := float(said.get("height", 0.45)) + foot
	var out: Array = []
	for i in n:
		var t: float = -length * 0.5 + length * (i + 0.5) / n
		var p := cross + (Vector3(t, 0, 0) if along_x else Vector3(0, 0, t))
		out.append(_seat(Vector3(p.x, y, p.z), look))
	return out


## Seats found from the shape alone (section 5): a flat top of a box between sit.top above the
## foot, at least sit.wide by sit.deep, one every sit.each along it, each where no higher box of
## the same thing is over it. The sitter looks away from a higher box just behind the top.
static func find_seats(boxes: Array, foot: float) -> Array:
	var c := sit_conf()
	var out: Array = []
	for b: Dictionary in boxes:
		var top: float = b["pos"].y + b["size"].y * 0.5
		if top < float(c["top"][0]) - 0.0001 or top > float(c["top"][1]) + 0.0001:
			continue
		var sx: float = b["size"].x
		var sz: float = b["size"].z
		if max(sx, sz) < float(c["wide"]) or min(sx, sz) < float(c["deep"]):
			continue
		var along_x := sx >= sz
		var length := sx if along_x else sz
		var n: int = max(1, int(floor(length / float(c["each"]) + 0.0001)))
		var look := _away_from_back(b, boxes, along_x, top)
		for i in n:
			var t := -length * 0.5 + length * (i + 0.5) / n
			var p: Vector3 = b["pos"] + (Vector3(t, 0, 0) if along_x else Vector3(0, 0, t))
			if _covered(p, top, boxes):
				continue
			out.append(_seat(Vector3(p.x, top + foot, p.z), look))
	return out


static func _covered(p: Vector3, top: float, boxes: Array) -> bool:
	for o: Dictionary in boxes:
		var o_top: float = o["pos"].y + o["size"].y * 0.5
		if o_top <= top + 0.02:
			continue
		var h: Vector3 = o["size"] * 0.5
		if abs(p.x - o["pos"].x) < h.x and abs(p.z - o["pos"].z) < h.z:
			return true
	return false


static func _away_from_back(b: Dictionary, boxes: Array, along_x: bool, top: float) -> Vector3:
	var h: Vector3 = b["size"] * 0.5
	for o: Dictionary in boxes:
		if o == b or o["pos"].y + o["size"].y * 0.5 < top + 0.1:
			continue
		var oh: Vector3 = o["size"] * 0.5
		if along_x:
			if abs(o["pos"].x - b["pos"].x) >= h.x + oh.x:
				continue                   # not beside it along its length
			var gap: float = abs(o["pos"].z - b["pos"].z) - h.z - oh.z
			if gap <= 0.15 and abs(o["pos"].z - b["pos"].z) > 0.001:
				return Vector3(0, 0, -sign(o["pos"].z - b["pos"].z))
		else:
			if abs(o["pos"].z - b["pos"].z) >= h.z + oh.z:
				continue
			var gap: float = abs(o["pos"].x - b["pos"].x) - h.x - oh.x
			if gap <= 0.15 and abs(o["pos"].x - b["pos"].x) > 0.001:
				return Vector3(-sign(o["pos"].x - b["pos"].x), 0, 0)
	return Vector3.ZERO
