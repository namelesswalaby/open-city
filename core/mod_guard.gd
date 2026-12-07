extends RefCounted
## A broken mod does not break the game (P48). The checks the mod loader (core/mod_loader.gd)
## makes before it takes a mod, a spawnable thing or a data file. Each gives "" when the thing
## may be taken, or one short reason why it is refused; the loader prints it as one line,
##     Mods: refused <what> (mod <id>): <why>
## and keeps what was there before (the base game's own file or thing). Static, no state.
##
## What is refused:
## - a mod.json that cannot be read, or whose id another mod already has (the first one wins);
## - a mod that `needs` a mod that is not there or is refused, or that needs mods in a circle
##   (a mod whose needs load after it by name is moved after them: told, not refused);
## - a spawnable thing (vehicles/, props/, npcs/) that cannot be read, repeats an id its own mod
##   already gave, names a model file that is not in its mod, replaces another mod's thing with
##   a number where that one had a list (any value of another shape: shape_wrong), or is a car
##   (a vehicle without a "boat" section) with no wheels;
## - a data file that replaces the base game's file of the same name with the wrong shape;
## - a weather/states.json that adds a weather no `then` in the chain says what follows.

const NUMBER := 100     # (int and float are one type in a JSON file)


static func _type(v) -> int:
	var t := typeof(v)
	return NUMBER if t == TYPE_INT or t == TYPE_FLOAT else t


static func _type_name(t: int) -> String:
	match t:
		NUMBER: return "a number"
		TYPE_STRING: return "text"
		TYPE_BOOL: return "true or false"
		TYPE_ARRAY: return "a list"
		TYPE_DICTIONARY: return "a set of keys"
		TYPE_NIL: return "null"
	return "something else"


## "" if `mine` has the shape of `theirs` wherever both say something: a key of both has values of
## one type, a list's items have the type of the item at the same place in theirs (or their last).
## A key or item only one of them has is not judged (a mod may add keys, and a list grow).
## Otherwise where it differs and how, e.g. "start is text, not a list".
static func shape_wrong(mine, theirs, at := "") -> String:
	if theirs == null:
		return ""
	var a := _type(mine)
	var b := _type(theirs)
	if a != b:
		return "%s is %s, not %s" % [at if at != "" else "the file", _type_name(a), _type_name(b)]
	if b == TYPE_DICTIONARY:
		for k in mine:
			if (theirs as Dictionary).has(k):
				var r := shape_wrong(mine[k], theirs[k], str(k) if at == "" else "%s.%s" % [at, k])
				if r != "":
					return r
	elif b == TYPE_ARRAY and not (theirs as Array).is_empty():
		for i in (mine as Array).size():
			var r := shape_wrong(mine[i], theirs[mini(i, theirs.size() - 1)], "%s[%d]" % [at, i])
			if r != "":
				return r
	return ""


## The model files a thing's file names: its "model", and the "model" of any section of it (a
## vehicle's "driver"), each a path inside the thing's own mod.
static func models_named(def: Dictionary) -> Array:
	var out: Array = []
	if def.get("model") is String and str(def["model"]) != "":
		out.append(str(def["model"]))
	for k in def:
		var v = def[k]
		if v is Dictionary and v.get("model") is String and str(v["model"]) != "":
			out.append(str(v["model"]))
	return out


## Where a model a thing names is: a path inside the thing's own mod ("models/driver.glb"), or in
## another mod already loaded, its id before a colon ("base:models/driver.glb": the base game's
## driver, so a mod car can show one without shipping a model). mods: the loader's [{id, dir}].
## "" if it names a mod that is not loaded.
static func model_file(m: String, mod_dir: String, mods: Array) -> String:
	if m.contains(":") and not m.contains("://"):
		var other := m.get_slice(":", 0)
		for info in mods:
			if str(info["id"]) == other:
				return str(info["dir"]).path_join(m.substr(other.length() + 1))
		return ""
	return mod_dir.path_join(m)


## "" if every model the thing names is a file (model_file). Only a section's model (a vehicle's
## "driver", "passengers") may be another mod's; the thing's own "model" is in its own mod.
static func model_missing(def: Dictionary, mod_dir: String, mods: Array = []) -> String:
	var own: String = str(def["model"]) if def.get("model") is String else ""
	for m: String in models_named(def):
		var at := model_file(m, mod_dir, [] if m == own else mods)
		if at == "" or not FileAccess.file_exists(at):
			return "names the model %s, which is not in the mod" % m + (" or the mod it names" if m.contains(":") else "")
	return ""


const WHEEL_KEYS := ["wheel_radius", "wheel_base", "front_wheel_radius", "mass"]
const TRACK_KEYS := ["track", "front_track"]


## "" unless the thing is a car (a vehicle without a "boat" section) that cannot have wheels to
## stand on: a wheel size, wheel base or mass that is not a number over 0, a track below 0, "wheels" given
## as 0, false or an empty list, or a "body" that is not three sizes over 0.
static func wheels_wrong(def: Dictionary) -> String:
	if str(def.get("kind", "")) != "vehicle" or def.get("boat") is Dictionary:
		return ""
	if def.has("wheels"):
		var w = def["wheels"]
		if w == null or (w is bool and not w) or (_type(w) == NUMBER and float(w) <= 0.0) or ((w is Array or w is Dictionary) and w.is_empty()):
			return "a car with no wheels (\"wheels\": %s)" % JSON.stringify(w)
	for k: String in WHEEL_KEYS:
		if def.has(k) and (_type(def[k]) != NUMBER or float(def[k]) <= 0.0 or is_nan(float(def[k]))):
			return "a car with no wheels to stand on (\"%s\": %s)" % [k, JSON.stringify(def[k])]
	for k: String in TRACK_KEYS:       # (0 is a bike's: its wheels in one line)
		if def.has(k) and (_type(def[k]) != NUMBER or float(def[k]) < 0.0):
			return "a car with no wheels to stand on (\"%s\": %s)" % [k, JSON.stringify(def[k])]
	if def.has("body"):
		var b = def["body"]
		if not (b is Array and b.size() == 3 and b.all(func(x): return _type(x) == NUMBER and float(x) > 0.0)):
			return "a car whose \"body\" is not three sizes over 0 (%s)" % JSON.stringify(b)
	return ""


## The weathers a mod's states.json adds (not in the base game's) that no `then` of the chain the
## mods leave says what follows: such a weather could be held by the rule or drawn into, and has
## no way on. Gives the first such name, or "".
static func weather_unchained(states_file: Dictionary, base_states: Dictionary, then: Dictionary) -> String:
	var st = states_file.get("states", {})
	if not st is Dictionary:
		return ""
	for name in st:
		if not base_states.has(name) and not then.has(name):
			return str(name)
	return ""


## The order mods load in. `cands` is [{id, needs, ...}] in the order of their names (base first).
## A mod whose needs come later by name is moved after them. Gives {"order": [cand], "moved":
## [[id, need]], "refused": [[cand, why]]}: a need that is not there, or is refused, refuses the mod;
## mods left that need each other in a circle are refused.
static func load_order(cands: Array) -> Dictionary:
	var out := {"order": [], "moved": [], "refused": []}
	var pending: Array = cands.duplicate()
	var placed := {}
	var waited := {}       # id -> the first need it was found waiting for
	var progress := true
	while progress and not pending.is_empty():
		progress = false
		var alive := {}
		for c in pending:
			alive[c["id"]] = true
		for c in pending.duplicate():
			var lacking := ""
			var waiting := ""
			for n in c["needs"]:
				if placed.has(n):
					continue
				if alive.has(n):
					waiting = n
				else:
					lacking = n
					break
			if lacking != "":
				out["refused"].append([c, "needs the mod %s, which is not here or was refused" % lacking])
				pending.erase(c)
				progress = true
			elif waiting == "":
				out["order"].append(c)
				placed[c["id"]] = true
				pending.erase(c)
				progress = true
				break
			elif not waited.has(c["id"]):
				waited[c["id"]] = waiting
	for c in out["order"]:
		if waited.has(c["id"]):
			out["moved"].append([c["id"], waited[c["id"]]])
	for c in pending:
		out["refused"].append([c, "needs mods that need it back (%s)" % ", ".join(c["needs"])])
	return out
