extends Node
## Check (item 185; docs/objects.md, job 1): the kind table and the rule (core/kinds.gd), read by
## nothing in the game yet. Pure: no world is needed, so it runs on its own, in a few seconds.
##     godot --headless --path . -- --kinds
##     ... --kinds-break=bound    the light bound moved from 12 kg to 6: K2 must FAIL
##     ... --kinds-break=kind     the kind file rock.json taken away: K2 must FAIL
##     ... --kinds-break=rule     the rule returns nothing: K1 (and more) must FAIL
##   K1 every thing in every mod (props/ and street/) resolves, with every field of the record filled;
##   K2 the tables of docs/objects.md section 3 hold row for row: loose, 8 light, 11 armful, 6 heavy,
##      2 car-only, 2 static; fixed, 10 anchored, 14 static, and the reeds with nothing solid;
##   K3 a made-up thing with only a size and a mass, and two with only a "solid", get what the rule
##      promises;
##   K4 every thing within a fifth of a mass bound is printed (KINDS: near), and the three the design
##      names (crash barrier, trolley bay, field gate) are among them;
##   K5 the seats found from tops alone are on the things section 3 lists (the boat six), and the
##      kinds that place seats give them (bench, chair, sofa, seats, toilet, bed);
##   K6 the same record on two passes (the tables read again between): a digest of all is printed,
##      to be compared across runs too;
##   K7 the layers: the trash can is a bin by "like" and so metal; a rock is stone, rock C 382 kg and
##      static; the hydrant's shot is its kind's; the fence keeps its own "breaks".
## Prints one "KINDS: thing" line a thing (the table in mods/base/kinds/README.md), then
## KINDS: PASS or KINDS: FAIL (n), and quits.

const Kinds := preload("res://core/kinds.gd")

const LOOSE := {
	"light": ["ball", "cone", "skateboard", "chair", "plank", "trash_can", "tire", "shopping_trolley"],
	"armful": ["crate", "barrel", "seats", "table", "toilet", "trolley", "bunk", "bed", "bench", "cabinet", "desk"],
	"heavy": ["sofa", "stove", "locker", "shelf", "fridge", "counter"],
	"car_only": ["dumpster", "barrier"],
	"static": ["grind_rail", "glass_pane"],
}
const FIXED := {
	"anchored": ["marker_post", "sign", "hydrant", "bin", "post_box", "ticket_machine", "bench", "telegraph_pole", "field_gate", "fence"],
	"static": ["crash_barrier", "trolley_bay", "rock_c", "dry_wall_gateposts", "bus_shelter", "median_barrier", "parapet", "boat", "fencerow", "dry_wall_stile", "dry_wall", "jetty", "rock_b", "hedge", "rock_a", "bike_rack", "bike_rack_painted", "oxgate_yard_fence"],
	"none": ["reeds"],
}
## Section 3: "Seats found from tops alone".
const TOPS := ["street/bench", "street/bus_shelter", "props/bunk", "street/rock_c", "street/dry_wall_stile", "street/boat"]
const SEATED_KINDS := ["bench", "chair", "sofa", "seats", "toilet", "bed"]

var failed := 0
var verdicts := 0


func _ready() -> void:
	_run.call_deferred()


func _check(what: String, ok: bool, detail := "") -> void:
	verdicts += 1
	if not ok:
		failed += 1
	print("KINDS: %s %s%s" % ["ok  " if ok else "FAIL", what, (" (" + detail + ")") if detail != "" else ""])


func _run() -> void:
	var brk := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--kinds-break="):
			brk = a.get_slice("=", 1)
	Kinds.forget()
	if brk == "rule":
		Kinds.break_rule = true
	elif brk == "kind":
		Kinds.leave_out = "rock"
	elif brk == "bound":
		_move_bound("light", 6.0)
	if brk != "":
		print("KINDS: break %s" % brk)

	var keys := Kinds.keys()
	var recs := {}
	for k: String in keys:
		recs[k] = Kinds.of(k)
		var r: Dictionary = recs[k]
		print("KINDS: thing %-32s %-9s %8.1f kg  %-5s %-7s seats %d  [%s]" % [k, r.get("heft", "?"), float(r.get("mass", -1)), r.get("height", "?"), r.get("made_of", "?"), r.get("seats", []).size(), ", ".join(r.get("verbs", []))])

	# K1
	var empty: Array = []
	for k: String in keys:
		var why := _unfilled(recs[k])
		if why != "":
			empty.append("%s: %s" % [k, why])
	_check("K1 every thing resolves, every field filled (%d things)" % keys.size(), empty.is_empty() and keys.size() >= 54, "; ".join(empty.slice(0, 6)))

	# K2
	var wrong: Array = []
	for table in [[LOOSE, "props"], [FIXED, "street"]]:
		var want: Dictionary = table[0]
		var have := {}
		for k: String in keys:
			if k.begins_with(table[1] + "/base:") and not k.ends_with("_knocked"):      # (a street thing's loose twin, core/knock.gd, is no row of its own)
				var h := str(recs[k].get("heft", ""))
				if not have.has(h):
					have[h] = []
				have[h].append(k.get_slice(":", 1))
		for h: String in want:
			var a: Array = want[h].duplicate()
			var b: Array = have.get(h, []).duplicate()
			a.sort()
			b.sort()
			if a != b:
				wrong.append("%s %s: want %d %s, have %d %s" % [table[1], h, a.size(), a, b.size(), b])
		for h: String in have:
			if not want.has(h):
				wrong.append("%s %s: not in the design's table: %s" % [table[1], h, have[h]])
	_check("K2 the tables of section 3 hold row for row", wrong.is_empty(), "; ".join(wrong))

	# K3
	var a3 := Kinds.resolve({"size": [0.5, 0.4, 0.5], "mass": 20}, "props", "made_up_box")
	_check("K3a a loose thing with only a size and a mass (20 kg)", a3["heft"] == "armful" and a3["pushed"] == "slides" and a3["car"] == "shoves" and "carry" in a3["verbs"] and not "throw" in a3["verbs"] and a3["height"] == "low" and a3["made_of"] == "plain" and _unfilled(a3) == "", JSON.stringify(a3))
	var b3 := Kinds.resolve({"model": "models/vending.glb", "solid": [{"size": [0.8, 1.8, 0.7]}]}, "street", "vending_machine")
	_check("K3b a fixed thing with only a model and a solid (a vending machine, 1.01 m3)", b3["heft"] == "static" and is_equal_approx(float(b3["mass"]), 302.4) and b3["car"] == "stops" and b3["pushed"] == "no" and b3["height"] == "head" and b3["verbs"] == ["climb"] and b3["seats"].is_empty() and _unfilled(b3) == "", JSON.stringify(b3))
	var c3 := Kinds.resolve({"solid": [{"size": [0.3, 0.9, 0.3]}]}, "street", "made_up_post")
	_check("K3c a small fixed thing with only a solid (24.3 kg) is anchored, loose at 3 + 0.04 a kg", c3["heft"] == "anchored" and is_equal_approx(float(c3["loose_at"]), 3.97) and c3["car"] == "comes_loose" and c3["height"] == "waist" and _unfilled(c3) == "", JSON.stringify(c3))

	# K4
	var near: Array = []
	for k: String in keys:
		var r: Dictionary = recs[k]
		var loose := k.begins_with("props/")
		for row: Dictionary in Kinds.rows():
			var w: Dictionary = row["def"]["when"]
			if bool(w.get("loose", true)) != loose or not w.has("mass_most"):
				continue
			var bound := float(w["mass_most"])
			if abs(float(r["mass"]) - bound) <= bound * 0.2:
				print("KINDS: near %s %.1f kg, the %s bound %.0f kg (now %s)" % [k, float(r["mass"]), row["name"], bound, r["heft"]])
				near.append(k.get_slice(":", 1) + "@" + row["name"])
	_check("K4 things near a bound are printed; the design's three among them", "crash_barrier@anchored" in near and "trolley_bay@anchored" in near and "field_gate@anchored" in near, "%d near" % near.size())

	# K5
	var found: Array = []
	var boat := 0
	for k: String in keys:
		if not k.contains("/base:"):
			continue
		var def: Dictionary = Mods.defs.get(k.get_slice("/", 1), {}) if k.begins_with("props/") else Mods.data("street").get(k.get_slice("/", 1), {})
		var from := k.get_slice("/", 0)
		var s := Kinds.find_seats(Kinds._boxes(def, from), Kinds._foot(def, from))
		if not s.is_empty():
			found.append(k.replace("base:", ""))
			if k == "street/base:boat":
				boat = s.size()
	found.sort()
	var tops := TOPS.duplicate()
	tops.sort()
	var no_seat: Array = []
	for n in SEATED_KINDS:
		var r: Dictionary = recs.get("props/base:" + n, {})
		if r.get("seats", []).is_empty() or not "sit" in r.get("verbs", []):
			no_seat.append(n)
	_check("K5 the seats found from tops are section 3's (boat %d along 3.4 m)" % boat, found == tops and boat == 6, "found %s" % [found])
	_check("K5b the kinds that place seats give them, and the verb sit", no_seat.is_empty() and recs["street/base:bench"]["seats"].size() == 3 and is_equal_approx(float(recs["street/base:bench"]["seats"][0]["yaw"]), snappedf(PI, 0.0001)), "none on %s" % [no_seat])

	# K6
	var first := _digest(keys)
	Kinds.forget()
	if brk == "bound":
		_move_bound("light", 6.0)
	var second := _digest(keys)
	print("KINDS: digest %s" % first)
	_check("K6 the same record on two passes", first == second, "%s, then %s" % [first, second])

	# K7
	var tc: Dictionary = recs.get("props/base:trash_can", {})
	var rc: Dictionary = recs.get("street/base:rock_c", {})
	var hy: Dictionary = recs.get("street/base:hydrant", {})
	var fe: Dictionary = recs.get("street/base:fence", {})
	_check("K7 the layers: like, kind by name, material, the file's own keys", tc.get("kind") == "bin" and tc.get("made_of") == "metal" and rc.get("made_of") == "stone" and is_equal_approx(float(rc.get("mass", 0)), 382.2) and rc.get("heft") == "static" and hy.get("shot") == "burst" and fe.get("car") == "goes_through" and float(fe.get("health", 0)) == 45.0,
		"trash can %s/%s, rock C %s %s kg %s, hydrant %s, fence %s %s" % [tc.get("kind"), tc.get("made_of"), rc.get("made_of"), rc.get("mass"), rc.get("heft"), hy.get("shot"), fe.get("car"), fe.get("health")])

	print("KINDS: %s" % ("PASS (%d verdicts)" % verdicts if failed == 0 else "FAIL (%d of %d)" % [failed, verdicts]))
	get_tree().quit(0 if failed == 0 else 1)


## "" if every field is filled, else what is not.
func _unfilled(r: Dictionary) -> String:
	var out: Array = []
	for f in Kinds.FIELDS:
		if not r.has(f):
			out.append(f + " missing")
			continue
		var v = r[f]
		if f in ["heft", "height", "made_of", "shot", "car", "pushed", "burned"] and str(v) == "":
			out.append(f + " empty")
		elif f in ["mass", "health", "loose_at"] and not (v is float or v is int):
			out.append(f + " not a number")
		elif f == "box" and not (v is Array and v.size() == 3):
			out.append("box not three numbers")
		elif f in ["verbs", "seats"] and not v is Array:
			out.append(f + " not a list")
	return ", ".join(out)


func _digest(keys: Array) -> String:
	var all: Array = []
	for k: String in keys:
		all.append([k, Kinds.of(k)])
	return JSON.stringify(all).md5_text()


## The break "bound": a heft row's mass bound moved, in memory (as a mod's kinds/<heft>.json would).
func _move_bound(heft: String, to: float) -> void:
	Kinds.rows()
	for row: Dictionary in Kinds._rows:
		if row["name"] == heft:
			var d: Dictionary = row["def"].duplicate(true)
			d["when"]["mass_most"] = to
			row["def"] = d
			Kinds._kinds[heft] = d
