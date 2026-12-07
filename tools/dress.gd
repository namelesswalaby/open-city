extends Node
## Check: a block's dress from its district (core/districts.gd, dress(); DEVLOG Windows 57,
## Part 4, rules 3, 4 and 5, Part 9 step 9; Iteration 252). Both copies run it:
##     host:  -- --host --map=base:region --dress --port=N
##     guest: -- --join=127.0.0.1 --map=base:region --dress --port=N [--dress-fault]
## python3 tools/dress.py runs the two and ends with DRESS: PASS or FAIL.
##   E1 the same base:houses block in two made-up districts (an old one and a new one) takes
##      two looks: its facades, its wall and roof colours, its houses' height (rule 4), its
##      wear (rule 5) and the kinds of street things round it, each from its district.
##   E2 what a block names for itself is kept: a building with its own "facade", one marked
##      "keep", a scene's piece; hedges and fences (no facade) are not dressed; a block that
##      says "dress": false and a square in no district are handed back as they are.
##      Rule 3's choice: shared facades win; none shared, the block's own.
##   E3 the real map: every square in a district holds its dressed block (and only those), a
##      scene's pieces are the scene's to the last one, and a dressed building wears a facade
##      its district offers.
##   E6 rule 6: on the real map's squares with a made-up districts map laid over them (real
##      district files, the same on both copies) the host shares a digest of every dressed
##      square (what the builder is handed: buildings, facades, street things, wear) and of the
##      city's own dressed squares; the guest, which worked its own out, must match.
##      --dress-fault on the guest makes the dress forget the square: E6 must FAIL.

const Districts := preload("res://core/districts.gd")
const Detail := preload("res://core/building_detail.gd")

const TEST_DEFS := {
	"test:old": {"year": 1850, "wear": 1.0, "facades": ["base:brick", "base:stone"], "floors": [1, 2],
		"colors": {"walls": ["#6b3a2e"], "roofs": ["#3b3b40"]}, "street_things": {"base:bench": 2}},
	"test:new": {"year": 1960, "wear": 0.0, "facades": ["base:panels"], "floors": [3, 6],
		"colors": {"walls": ["#a5a39c"], "roofs": ["#55575a"]}, "street_things": {"base:bus_shelter": 1, "base:no_such_thing": 1}},
}
## The real districts the made-up map of E6 uses in turn (each has two wall colours or more).
const REAL := ["base:industry", "base:downtown", "base:north_west", "base:east_side", "base:quarry_town"]

var main: Node
var failed := 0
var checks := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null or main.city == null or main.city.districts == null:
		await get_tree().physics_frame
	var city: Node = main.city
	var host: bool = multiplayer.is_server()
	if host:
		_two_looks(city)
		_real(city)
	var mine := _digest(city)
	if host:
		Net.share("dress", mine)
		var waited := 0.0
		var seen := [multiplayer.get_peers().size() > 0]
		multiplayer.peer_connected.connect(func(_id): seen[0] = true)
		while waited < 40.0 and not seen[0]:
			await get_tree().create_timer(0.25).timeout
			waited += 0.25
		_check(seen[0], "E6 a guest joined (waited %.1f s)" % waited)
		if seen[0]:
			await get_tree().create_timer(6.0).timeout
		print("DRESS host: %s (%d checks)" % ["PASS" if failed == 0 else "FAIL (%d)" % failed, checks])
	else:
		var t := 0.0
		while not Net.shared.has("dress") and t < 20.0:
			await get_tree().create_timer(0.1).timeout
			t += 0.1
		var theirs: Dictionary = Net.shared.get("dress", {})
		_check(not theirs.is_empty(), "E6 the host's digest reached the guest (%.1f s)" % t)
		if not theirs.is_empty():
			_check(theirs["digest"] == mine["digest"] and theirs["squares"] == mine["squares"],
				"E6 the guest dresses every square as the host does: %d squares (%d buildings dressed) on the host, %d (%d) on the guest; digests %s / %s" % [theirs["squares"], theirs["buildings"], mine["squares"], mine["buildings"], str(theirs["digest"]).left(10), str(mine["digest"]).left(10)])
			_check(theirs["city"] == mine["city"], "E6 the city's own dressed squares are the host's (%d squares; %s / %s)" % [mine["city_n"], str(theirs["city"]).left(10), str(mine["city"]).left(10)])
			_check(int(mine["squares"]) >= 100 and int(mine["buildings"]) >= 200,
				"E6 the made-up map dresses enough to tell (%d squares, %d buildings; 100 and 200 at least)" % [mine["squares"], mine["buildings"]])
		print("DRESS guest: %s (%d checks)" % ["PASS" if failed == 0 else "FAIL (%d)" % failed, checks])
		await get_tree().create_timer(2.0).timeout
	get_tree().quit(0 if failed == 0 else 1)


func _made(city: Node, rows: Array) -> RefCounted:
	var d := Districts.new()
	var defs: Dictionary = city.districts.defs.duplicate()
	defs.merge(TEST_DEFS.duplicate(true))
	d.setup({"origin": [0, 0], "legend": {"o": "test:old", "n": "test:new"}, "rows": rows}, defs, 100.0, func(_n: String) -> bool: return true)
	var street: Dictionary = Mods.data("street")
	d.has_thing = func(id: String) -> bool: return street.has(id)
	d.mix_default = city.districts.mix_default
	return d


func _raw_height(list: Array, id: String) -> float:
	for x: Dictionary in list:
		if str(x.get("id", "")) == id:
			return float(x["size"][1])
	return -1.0


func _by_id(block: Dictionary) -> Dictionary:
	var out := {}
	for b: Dictionary in block.get("buildings", []):
		out[str(b.get("id", ""))] = b
	return out


# --- E1, E2: one block in two districts, and what it keeps ---

func _two_looks(city: Node) -> void:
	var raw: Dictionary = Mods.data("blocks").get("base:houses", {})
	_check(not raw.is_empty(), "E1 base:houses is installed")
	if raw.is_empty():
		return
	var houses: Dictionary = raw.duplicate(true)
	# What the block names for itself: a house with its own facade, one marked keep, a piece.
	var b: Array = houses["buildings"]
	b.append({"id": "named", "pos": [0, 0, 0], "size": [12, 8.5, 10], "color": "#123456", "facade": "base:render"})
	b.append({"id": "kept", "pos": [20, 0, 0], "size": [12, 8.5, 10], "color": "#654321", "keep": true})
	b.append({"id": "piece", "pos": [-20, 0, 0], "size": [12, 8.5, 10], "color": "#abcdef", "piece": true})
	var d := _made(city, ["on"])
	var old: Dictionary = d.dress(houses, Vector2i(0, 0))
	var new: Dictionary = d.dress(houses, Vector2i(1, 0))
	_check(old.get("facades") == ["base:brick", "base:stone"] and new.get("facades") == ["base:panels"],
		"E1 rule 3: the same block offers its houses the old district's facades %s and the new one's %s" % [str(old.get("facades")), str(new.get("facades"))])
	var o := _by_id(old)
	var n := _by_id(new)
	var w_old := "#" + Color("#6b3a2e").darkened(0.15).to_html(false)
	var w_new := "#" + Color("#a5a39c").to_html(false)
	var houses_old := 0
	var right := 0
	for id: String in o:
		if id.begins_with("house_"):
			houses_old += 1
			var a: Dictionary = o[id]
			var c: Dictionary = n[id]
			if a["color"] == w_old and c["color"] == w_new and a.get("roof_color") == "#3b3b40" and c.get("roof_color") == "#55575a" \
					and is_equal_approx(float(a["size"][1]), clampf(_raw_height(b, id), float(a.get("floor_height", 3.2)), 2 * float(a.get("floor_height", 3.2)))) \
					and is_equal_approx(float(c["size"][1]), clampf(_raw_height(b, id), 3 * float(c.get("floor_height", 3.2)), 6 * float(c.get("floor_height", 3.2)))):
				right += 1
	_check(houses_old >= 3 and right == houses_old,
		"E1 rules 3 to 5: each of the %d houses has two looks, old %s walls (darkened 15%% by wear 1), a %s roof, between 1 and 2 floors of its own / new %s walls, a %s roof, between 3 and 6: %d of them right (house_0: %s / %s)" % [
			houses_old, w_old, "#3b3b40", w_new, "#55575a", right, str(o.get("house_0", {}).get("color")) + " " + str(o.get("house_0", {}).get("size")), str(n.get("house_0", {}).get("color")) + " " + str(n.get("house_0", {}).get("size"))])
	_check(float(old.get("wear", -1)) == 1.0 and float(new.get("wear", -1)) == 0.0 and old.get("district") == "test:old" and new.get("district") == "test:new",
		"E1 rule 5: the block keeps its district and wear (%s %s / %s %s)" % [old.get("district"), old.get("wear"), new.get("district"), new.get("wear")])
	var mo: Dictionary = old.get("street_mix", {})
	var mn: Dictionary = new.get("street_mix", {})
	_check(mo.get("kinds") == {"base:bench": 2.0} and mn.get("kinds") == {"base:bus_shelter": 1.0} and mo.get("fill") == raw["street_mix"].get("fill"),
		"E1 the way's furniture: the kinds round the pavement are the district's (old %s, new %s; a thing not installed left out), the block's fill kept (%s)" % [str(mo.get("kinds")), str(mn.get("kinds")), str(mo.get("fill"))])
	# E2: what is kept.
	var same := true
	for id in ["named", "kept", "piece"]:
		for look in [o, n]:
			var got: Dictionary = look[id]
			var was: Dictionary = (b.filter(func(x): return x["id"] == id))[0]
			if got != was:
				same = false
	_check(same, "E2 a house that names its facade, one marked keep and a scene's piece are as the block made them in both districts (named %s %s; piece %s)" % [o["named"]["color"], o["named"]["size"], n["piece"]["color"]])
	var hedge_kept := true
	for id: String in o:
		if id.begins_with("hedge_") or id.begins_with("front_"):
			var was: Dictionary = (b.filter(func(x): return x["id"] == id))[0]
			hedge_kept = hedge_kept and o[id] == was and n[id] == was
	_check(hedge_kept and int(old.get("dressed", 0)) == houses_old + int(o.keys().filter(func(x): return not x.begins_with("house_") and o[x].get("color") == w_old).size()),
		"E2 hedges and garden walls (no facade) are not dressed; %d buildings dressed in the old district" % int(old.get("dressed", 0)))
	var landmark: Dictionary = houses.duplicate(true)
	landmark["dress"] = false
	_check(is_same(d.dress(landmark, Vector2i(0, 0)), landmark) and is_same(d.dress(houses, Vector2i(5, 5)), houses),
		"E2 a block that says \"dress\": false, and a square in no district, are handed back untouched")
	var offers: Dictionary = houses.duplicate(true)
	offers["facades"] = ["base:stone", "base:render"]
	offers["colors"] = {"walls": ["#111111"]}
	var o2: Dictionary = d.dress(offers, Vector2i(0, 0))
	var n2: Dictionary = d.dress(offers, Vector2i(1, 0))
	_check(o2["facades"] == ["base:stone"] and n2["facades"] == ["base:stone", "base:render"] and _by_id(n2)["house_0"]["color"] == "#111111",
		"E2 rule 3's choice: a block offering stone and render takes the shared stone in the old district (%s) and keeps its own in the new, which shares none (%s); its own wall colour the same way (%s)" % [str(o2["facades"]), str(n2["facades"]), _by_id(n2)["house_0"]["color"]])


# --- E3: the real map ---

func _real(city: Node) -> void:
	var inside := 0
	var dressed := 0
	var wrong: Array = []
	var pieces_lost := 0
	var facades_ok := 0
	var facades_bad: Array = []
	var originals: Dictionary = Mods.data("blocks")
	var read_once := {}
	var scenes := 0
	for k: Vector2i in city.cells:
		var cell: Dictionary = city.cells[k]
		var d: String = city.districts.of_square(k)
		var block: Dictionary = cell["block"]
		var wants: bool = d != "" and not (block.get("dress", true) is bool and not block.get("dress", true))
		if d != "":
			inside += 1
		if block.has("district"):
			dressed += 1
		if wants != (str(block.get("district", "")) == d and d != "") and wrong.size() < 4:
			wrong.append("%s %s" % [str(k), cell["block_id"]])
		if block.has("scene") and block.has("district"):
			var path := str(block["scene"])
			scenes += 1
			if not read_once.has(path):
				read_once[path] = BlockSceneRead.read(path).get("pieces", []).size()
			if int(read_once[path]) != block.get("pieces", []).size():
				pieces_lost += 1
		var offered: Array = (city.districts.defs.get(d, {}) as Dictionary).get("facades", [])
		if block.has("district") and not offered.is_empty():
			for b: Dictionary in block.get("buildings", []):
				if b.get("piece", false) or b.has("facade") or b.get("keep", false):
					continue
				var size := Vector3(b["size"][0], b["size"][1], b["size"][2])
				if not Detail.wanted(b, size):
					continue
				var worn := Detail.facade_id(Detail.facade_place(b, size, block.get("facades", [])))
				if (block.get("facades", []) as Array).has(worn):
					facades_ok += 1
				elif facades_bad.size() < 4:
					facades_bad.append("%s %s %s" % [str(k), b.get("id"), worn])
	_check(inside > 0 and wrong.is_empty() and pieces_lost == 0,
		"E3 the real map: %d squares in a district, %d hold a dressed block, each in its own district (not: %s); each of the %d scene squares among them keeps all its pieces (%d lost one)" % [inside, dressed, str(wrong), scenes, pieces_lost])
	_check(facades_bad.is_empty(), "E3 every dressed building on the real map wears a facade its block and district offer: %d do (not: %s)" % [facades_ok, str(facades_bad)])
	print("DRESS real map: %d squares in districts, %d dressed, %d dressed buildings wear a district's facade; base:houses %s" % [inside, dressed, facades_ok, "installed" if originals.has("base:houses") else "missing"])


const BlockSceneRead := preload("res://core/block_scene.gd")


# --- E6: every machine dresses the same ---

func _digest(city: Node) -> Dictionary:
	var keys: Array = city.cells.keys()
	keys.sort()
	var lo := Vector2i(1 << 20, 1 << 20)
	for k: Vector2i in keys:
		lo = lo.min(k)
	var defs: Dictionary = city.districts.defs.duplicate()
	var legend := {}
	var letters := "abcde"
	for i in REAL.size():
		legend[letters[i]] = REAL[i]
	var hi := Vector2i(-(1 << 20), -(1 << 20))
	for k: Vector2i in keys:
		hi = hi.max(k)
	var rows: Array = []
	for y in range(lo.y, hi.y + 1):
		var row := ""
		for x in range(lo.x, hi.x + 1):
			row += (". " + letters)[posmod(floori(x / 3.0) + floori(y / 3.0) * 2, letters.length() + 1)]
		rows.append(row.replace(" ", "."))
	var d := Districts.new()
	d.fault_dress = city.districts.fault_dress
	d.setup({"origin": [lo.x, lo.y], "legend": legend, "rows": rows}, defs, city.cell_size, func(_n: String) -> bool: return true)
	var street: Dictionary = Mods.data("street")
	d.has_thing = func(id: String) -> bool: return street.has(id)
	d.mix_default = city.districts.mix_default
	var lines := PackedStringArray()
	var buildings := 0
	for k: Vector2i in keys:
		var block: Dictionary = city.cells[k]["block"]
		var worn: Dictionary = d.dress(block, k)
		if is_same(worn, block):
			continue
		buildings += int(worn.get("dressed", 0))
		lines.append("%d,%d,%s" % [k.x, k.y, _strip(worn)])
	var own := PackedStringArray()
	for k: Vector2i in keys:
		var block: Dictionary = city.cells[k]["block"]
		if block.has("district"):
			own.append("%d,%d,%s" % [k.x, k.y, _strip(block)])
	return {"digest": "\n".join(lines).md5_text(), "squares": lines.size(), "buildings": buildings,
		"city": "\n".join(own).md5_text(), "city_n": own.size()}


## What the builder is handed of a dressed square, as text.
func _strip(block: Dictionary) -> String:
	var parts: Array = [block.get("district"), block.get("wear"), block.get("facades"), block.get("street_mix")]
	for b: Dictionary in block.get("buildings", []):
		parts.append([b.get("id"), b.get("color"), b.get("roof_color"), b.get("size")])
	return JSON.stringify(parts)


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CHECK ", "ok" if ok else "FAIL", ": dress, ", what)
