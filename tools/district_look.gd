extends Node
## Check: districts read (core/districts.gd; DEVLOG Windows 57, Part 4, rules 1, 2, 6 and 7;
## Iteration 185). Both copies run it, the host and one guest:
##     host:  -- --host --map=base:region --districtlook --port=N
##     guest: -- --join=127.0.0.1 --map=base:region --districtlook --port=N [--districtlook-fault]
## python3 tools/districts.py runs the two and ends with DISTRICTLOOK: PASS or FAIL.
##   D0 the base map as it is (no "districts" yet): every piece of way is drawn as its kind,
##      and mods/base/districts/industry.json is read (year 1880).
##   D1 rule 1 on made-up pieces: a kind the district names wears its look; a kind it does not
##      name, its own; motorway, ramp and country their own whatever the file says; a look
##      that is not installed falls back to the kind.
##   D2 rule 2: a piece on the edge between two districts wears the older one's look; a tie in
##      year goes to the id first in the alphabet; open country beside a district loses.
##   D3 the map's faults are said: a letter not in the legend, a district not installed.
##   D6 rule 6, on the real map's ways with a made-up districts map laid over them (the same
##      on both copies: the tool makes it from the squares the ways cross): the host shares a
##      digest of (square, piece, kind, look) for every piece, and the guest, which worked
##      its own out from its own files, must have the same digest. Nothing else is sent.
##      --districtlook-fault on the guest turns rule 2 round there: D6 must FAIL.
## Rule 7 (a town is a district) is a matter of form: nothing in core/districts.gd tells a town
## from a district, so there is nothing to tell apart here.

const Districts := preload("res://core/districts.gd")

const TEST_DEFS := {
	"test:old": {"year": 1850, "ways": {"avenue": "main_street", "motorway": "street", "country": "street"}},
	"test:new": {"year": 1950, "ways": {"avenue": "street"}},
	"test:twin": {"year": 1850, "ways": {"avenue": "no_such_look"}},
}

var main: Node
var failed := 0
var checks := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null or main.city == null or main.city.ways == null:
		await get_tree().physics_frame
	var city: Node = main.city
	var host: bool = multiplayer.is_server()
	if host:
		_base(city)
		_rules(city)
	var mine := _digest(city)
	if host:
		Net.share("districtlook", mine)
		var waited := 0.0
		var seen := [multiplayer.get_peers().size() > 0]     # (an array, so the signal's function can set it)
		multiplayer.peer_connected.connect(func(_id): seen[0] = true)
		while waited < 40.0 and not seen[0]:
			await get_tree().create_timer(0.25).timeout
			waited += 0.25
		var joined: bool = seen[0]
		_check(joined, "D6 a guest joined (waited %.1f s)" % waited)
		if joined:
			await get_tree().create_timer(6.0).timeout      # (the guest reads the shared digest and says its verdict)
		print("DISTRICTLOOK host: %s (%d checks)" % ["PASS" if failed == 0 else "FAIL (%d)" % failed, checks])
	else:
		var t := 0.0
		while not Net.shared.has("districtlook") and t < 20.0:
			await get_tree().create_timer(0.1).timeout
			t += 0.1
		var theirs: Dictionary = Net.shared.get("districtlook", {})
		_check(not theirs.is_empty(), "D6 the host's digest reached the guest (%.1f s)" % t)
		if not theirs.is_empty():
			_check(theirs["digest"] == mine["digest"] and theirs["pieces"] == mine["pieces"],
				"D6 the guest names the same look as the host for every piece: %d pieces on the host, %d on the guest, %d between two districts, %d dressed by a district; digests %s / %s" % [theirs["pieces"], mine["pieces"], mine["between"], mine["dressed"], str(theirs["digest"]).left(10), str(mine["digest"]).left(10)])
			_check(int(mine["between"]) >= 20 and int(mine["dressed"]) >= 20,
				"D6 the made-up map puts pieces between districts (%d) and dresses pieces (%d), so rule 2 is in the digest (20 each)" % [mine["between"], mine["dressed"]])
		print("DISTRICTLOOK guest: %s (%d checks)" % ["PASS" if failed == 0 else "FAIL (%d)" % failed, checks])
		await get_tree().create_timer(2.0).timeout      # (stay a moment, so the host sees the guest arrive)
	get_tree().quit(0 if failed == 0 else 1)


# --- D0: the base map as it is ---

func _base(city: Node) -> void:
	var defs: Dictionary = city.districts.defs
	_check(defs.has("base:industry") and float(defs["base:industry"].get("year", 0)) == 1880.0,
		"D0 mods/base/districts/industry.json is read as base:industry, year %s" % str((defs.get("base:industry", {}) as Dictionary).get("year", "missing")))
	# (Windows 86: the map's first districts are Stanehollow's 16 squares, whose two main streets
	# wear quarry_town's look; until then this said the base map had none. Now: every piece a
	# district dresses wears the look a district file names for its kind, and only main streets
	# and streets are dressed.)
	var n := 0
	var own := 0
	var by_way := 0
	var stray: Array = []
	var named := {}
	for id in defs:
		var ways_of = (defs[id] as Dictionary).get("ways", {})
		if ways_of is Dictionary:
			for kind in ways_of:
				named["%s>%s" % [kind, ways_of[kind]]] = true
	for k: Vector2i in city.ways.in_cell:
		for p: Dictionary in city.ways.strips(k):
			n += 1
			var look := str(city.districts.look_name(p))
			var given := str(city.districts.own_look(p))
			if given != "":
				by_way += 1
				if look != given and stray.size() < 4:
					stray.append("%s as %s, though its way names %s" % [p["kind"], look, given])
			elif look == str(p["kind"]):
				own += 1
			elif not named.has("%s>%s" % [p["kind"], look]) and stray.size() < 4:
				stray.append("%s as %s" % [p["kind"], look])
	_check(n > 100 and stray.is_empty() and (own + by_way == n) == (city.districts.count() == 0) and city.districts.faults.is_empty(),
		"D0 the base map's districts (%d squares in one, faults %s): of its %d pieces of way %d are drawn as their kind, %d the look their way names for itself (item 282), %d a district's look, each one a district file names for that kind (not: %s)" % [city.districts.count(), str(city.districts.faults), n, own, by_way, n - own - by_way, str(stray)])


# --- D1 to D3: the rules on made-up pieces ---

func _made(rows: Array, legend: Dictionary, city: Node) -> RefCounted:
	var d := Districts.new()
	d.setup({"origin": [0, 0], "legend": legend, "rows": rows}, TEST_DEFS.duplicate(true), 100.0,
		func(n: String) -> bool: return not city.ways.look_of(n).is_empty())
	return d


## A piece of way of this kind, along x, its middle at z (square (0, 0) runs from z -50 to 50).
func _piece(kind: String, z: float) -> Dictionary:
	return {"kind": kind, "width": 7.0, "line": PackedVector3Array([Vector3(-10, 0, z), Vector3(10, 0, z)]),
		"across": PackedVector3Array([Vector3(0, 0, 1), Vector3(0, 0, 1)])}


func _rules(city: Node) -> void:
	var on := {"o": "test:old", "n": "test:new", "t": "test:twin"}
	var d := _made(["o", "n"], on, city)
	_check(d.look_name(_piece("avenue", 0.0)) == "main_street", "D1 an avenue in the middle of an old square wears the old district's main_street (got %s)" % d.look_name(_piece("avenue", 0.0)))
	_check(d.look_name(_piece("street", 0.0)) == "street", "D1 a street there, which the file does not name, wears street (got %s)" % d.look_name(_piece("street", 0.0)))
	var kept := []
	for kind in ["motorway", "ramp", "country"]:
		kept.append(d.look_name(_piece(kind, 0.0)))
	_check(kept == ["motorway", "ramp", "country"], "D1 motorway, ramp and country keep their own looks though the file names two (got %s)" % str(kept))
	_check(d.look_name(_piece("avenue", 100.0)) == "street", "D1 an avenue in the middle of a new square wears the new district's street (got %s)" % d.look_name(_piece("avenue", 100.0)))
	var edge: String = d.look_name(_piece("avenue", 50.0))
	_check(edge == "main_street" and d.beside(_piece("avenue", 50.0)).size() == 2,
		"D2 an avenue on the edge between old (1850) and new (1950) wears the older's main_street (got %s, beside %s)" % [edge, str(d.beside(_piece("avenue", 50.0)))])
	d.fault_younger = true
	_check(d.look_name(_piece("avenue", 50.0)) == "street", "D2 with rule 2 turned round (the fault switch) it would wear street: the check can tell (got %s)" % d.look_name(_piece("avenue", 50.0)))
	var tie := _made(["t", "o"], on, city)
	_check(tie.district_of(_piece("avenue", 50.0)) == "test:old" and tie.look_name(_piece("avenue", 50.0)) == "main_street",
		"D2 a tie in year (1850, 1850) goes to the id first in the alphabet, test:old before test:twin (got %s)" % tie.district_of(_piece("avenue", 50.0)))
	_check(tie.look_name(_piece("avenue", 0.0)) == "avenue", "D1 test:twin names a look that is not installed: its avenue is drawn as avenue (got %s)" % tie.look_name(_piece("avenue", 0.0)))
	var lone := _made(["n", "."], on, city)
	_check(lone.look_name(_piece("avenue", 50.0)) == "street", "D2 an avenue between a district and open country wears the district's look (got %s)" % lone.look_name(_piece("avenue", 50.0)))
	# D4: a way that names its own look, for all of itself, past a point or near one (item 282; Oxgate's Main Street, Windows 659)
	var got: Array = []
	for look in ["street", {"name": "street", "beyond": [0.0, 0.0, 50.0]}, {"name": "street", "within": [0.0, 0.0, 50.0]}, {"name": "nowhere", "within": [0.0, 0.0, 50.0]}]:
		for z in [0.0, 100.0]:
			var p := _piece("country", z)
			p["look"] = look
			got.append(str(lone.look_name(p)))
	_check(got == ["street", "street", "country", "street", "street", "country", "country", "country"], "D4 a country road that names the look street wears it everywhere, only past 50 m, or only within 50 m, and never one that is not installed (got %s)" % str(got))
	var bad := _made(["oxz"], {"o": "test:old", "z": "base:nowhere"}, city)
	_check(bad.count() == 1 and bad.faults.size() == 2, "D3 a letter not in the legend and a district not installed are said (%d faults: %s), the rest read (%d square)" % [bad.faults.size(), str(bad.faults), bad.count()])


# --- D6: every machine chooses the same ---

## The real map's ways with a made-up districts map over them: squares in blocks of two, four
## kinds (none, old, new, twin) in turn, so many pieces lie on an edge between two.
func _digest(city: Node) -> Dictionary:
	var keys: Array = city.ways.in_cell.keys()
	keys.sort()
	var lo := Vector2i(1 << 20, 1 << 20)
	var hi := Vector2i(-(1 << 20), -(1 << 20))
	for k: Vector2i in keys:
		lo = lo.min(k)
		hi = hi.max(k)
	var rows: Array = []
	for y in range(lo.y, hi.y + 1):
		var row := ""
		for x in range(lo.x, hi.x + 1):
			row += ".ont"[posmod(floori(x / 2.0) + floori(y / 2.0) * 3, 4)]
		rows.append(row)
	var defs: Dictionary = city.districts.defs.duplicate()
	defs.merge(TEST_DEFS.duplicate(true))
	var d := Districts.new()
	d.fault_younger = city.districts.fault_younger
	d.setup({"origin": [lo.x, lo.y], "legend": {"o": "test:old", "n": "test:new", "t": "test:twin"}, "rows": rows}, defs, city.cell_size,
		func(n: String) -> bool: return not city.ways.look_of(n).is_empty())
	var lines := PackedStringArray()
	var between := 0
	var dressed := 0
	for k: Vector2i in keys:
		var i := 0
		for p: Dictionary in city.ways.strips(k):
			var look: String = d.look_name(p)
			if d.beside(p).size() == 2:
				between += 1
			if look != str(p["kind"]):
				dressed += 1
			lines.append("%d,%d,%d,%s,%s" % [k.x, k.y, i, p["kind"], look])
			i += 1
	return {"digest": "\n".join(lines).md5_text(), "pieces": lines.size(), "between": between, "dressed": dressed}


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": districts, ", what)
