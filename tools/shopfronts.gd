extends Node
## Check (item 284): a shop's sign follows who runs it (core/shopfront.gd).
##     -- --host --shopfronts --port=N
##     ... --shopfronts-break=nohouse   a chain's shop drawn as a family's: S1 and S2 must FAIL
##   S1  a shop Megacorp runs wears the house style: navy band, gold letters, the mark, no awning,
##       the door in the middle pane, and two of them on different streets are drawn alike;
##   S2  a family's shop wears none of the house's colours, has its name over the door, and two
##       families' fronts differ;
##   S3  a tenant in a Megacorp building keeps its own sign, with the brand's plaque by the door;
##   S4  an empty unit has no lit glass and the "to let" board;
##   S5  a shop changing hands changes its sign (family -> Megacorp -> another family);
##   S6  on the map, every shop front has someone running it, and the city's and the towns'
##       shares follow the stand-in rule (shopfronts/families.json) where there are shops.
## Ends SHOPFRONTS: PASS or SHOPFRONTS: FAIL (n).

const BuildingDetail := preload("res://core/building_detail.gd")
const Shopfront := preload("res://core/shopfront.gd")
const Brands := preload("res://core/brands.gd")

var failed := 0


func _say(ok: bool, what: String) -> void:
	print("SHOPFRONTS %s %s" % ["ok  " if ok else "FAIL", what])
	if not ok:
		failed += 1


## One shop front built alone: [its sink, what it said].
func _build(extra: Dictionary) -> Array:
	var b := {"id": "shop_t", "pos": [0, 0, -25.5], "size": [12, 6, 15], "color": "#b8a27a", "roof": "flat", "front": "shop", "door": "south"}
	b.merge(extra, true)
	var body := Node3D.new()
	var m := BuildingDetail.sink()
	m["body"] = body
	var s: Array = b["size"]
	BuildingDetail.add(b, body, Vector3(s[0], s[1], s[2]), m)
	var signs: Array = body.get_meta("shop_signs", [])
	body.free()
	return [m, signs[0] if not signs.is_empty() else {}]


func _has(m: Dictionary, hex: String) -> int:
	var want := Color.from_string(hex, Color.BLACK).srgb_to_linear()
	var n := 0
	for c: Color in m["c"]:
		if absf(c.r - want.r) + absf(c.g - want.g) + absf(c.b - want.b) < 0.01:
			n += 1
	return n


## How much of the faces in the sink are `hex` (square metres, front and back alike).
func _area(m: Dictionary, hex: String) -> float:
	var want := Color.from_string(hex, Color.BLACK).srgb_to_linear()
	var same := func(c: Color) -> bool: return absf(c.r - want.r) + absf(c.g - want.g) + absf(c.b - want.b) < 0.01
	var v: PackedVector3Array = m["v"]
	var c: PackedColorArray = m["c"]
	var idx: PackedInt32Array = m["i"]
	var total := 0.0
	for n in range(0, idx.size(), 3):
		if same.call(c[idx[n]]) and same.call(c[idx[n + 1]]) and same.call(c[idx[n + 2]]):
			total += (v[idx[n + 1]] - v[idx[n]]).cross(v[idx[n + 2]] - v[idx[n]]).length() * 0.5
	return total


func run(main: Node) -> void:
	if OS.get_cmdline_user_args().has("--shopfronts-break=nohouse"):
		Shopfront.fault = "nohouse"
	var house: Dictionary = Brands.brand("megacorp").get("house_style", {})
	_say(not house.is_empty(), "S0 Megacorp has a house style in its brand file")
	var navy := str(house.get("band", "#163f6e"))
	var gold := str(house.get("letters", "#f2b632"))

	# S1: Megacorp's own shops.
	var c1 := _build({"id": "a1", "pos": [-30, 0, -25.5], "operator": {"company": "megacorp", "name": "Mega Mart Local"}, "landlord": "megacorp_properties"})
	var c2 := _build({"id": "a1", "pos": [-30, 0, -25.5], "district": "east_side", "square": "4,7", "operator": {"company": "megacorp", "name": "Mega Mart Local"}, "landlord": "megacorp_properties"})
	var s1: Dictionary = c1[1]
	_say(s1.get("kind") == "chain" and s1.get("brand") == "megacorp", "S1 a Megacorp-run shop is the chain's (%s, %s)" % [s1.get("kind"), s1.get("brand")])
	_say(_has(c1[0], navy) >= 12 and _has(c1[0], gold) >= 40, "S1 its fascia is navy (%d corners) with gold (%d)" % [_has(c1[0], navy), _has(c1[0], gold)])
	_say(s1.get("mark", false) and int(s1.get("strokes", 0)) >= 20, "S1 the mark and the name (%d strokes)" % int(s1.get("strokes", 0)))
	_say(not s1.get("awning", true) and int(s1.get("door", -1)) == int(s1.get("panes", 0)) / 2, "S1 no awning, the door in the middle pane (%s of %s)" % [s1.get("door"), s1.get("panes")])
	_say((c1[0]["v"] as PackedVector3Array) == (c2[0]["v"] as PackedVector3Array) and (c1[0]["c"] as PackedColorArray) == (c2[0]["c"] as PackedColorArray),
		"S1 two of them on different streets are drawn alike (%d and %d corners)" % [c1[0]["v"].size(), c2[0]["v"].size()])

	# S2: families' shops.
	var f1 := _build({"id": "b1", "district": "farm_town", "operator": {"family": "Tull", "name": "Tull's", "trade": "Saddler"}, "landlord": "private"})
	var f2 := _build({"id": "b2", "pos": [6, 0, -25.5], "district": "farm_town", "operator": {"family": "Crake", "name": "Crake & Sons", "trade": "Grocer"}, "landlord": "private"})
	var s2: Dictionary = f1[1]
	_say(s2.get("kind") == "family" and s2.get("name") == "Tull's", "S2 a family's shop is theirs (%s, %s)" % [s2.get("kind"), s2.get("name")])
	_say(_has(f1[0], navy) == 0 and not s2.get("mark", true) and not s2.get("plaque", true), "S2 none of the house's navy (%d corners), no mark, no plaque" % _has(f1[0], navy))
	_say(int(s2.get("strokes", 0)) >= 15, "S2 its name and trade over the door (%d strokes)" % int(s2.get("strokes", 0)))
	_say((f1[0]["c"] as PackedColorArray) != (f2[0]["c"] as PackedColorArray) or (f1[0]["v"] as PackedVector3Array) != (f2[0]["v"] as PackedVector3Array), "S2 two families' fronts differ")

	# S3: a tenant in a Megacorp building.
	var t := _build({"id": "c1", "district": "downtown", "operator": {"family": "Orme", "name": "Orme Bros", "trade": "Tailor"}, "landlord": "megacorp_properties"})
	var s3: Dictionary = t[1]
	_say(s3.get("kind") == "family" and s3.get("plaque", false) and not s3.get("mark", true), "S3 a tenant keeps its own sign (%s) with the plaque by the door (%s)" % [s3.get("kind"), s3.get("plaque")])
	_say(_area(t[0], navy) > 0.05 and _area(t[0], navy) < _area(c1[0], navy) * 0.1, "S3 the plaque is small: %.2f m2 of navy against the chain's %.2f" % [_area(t[0], navy), _area(c1[0], navy)])

	# S4: an empty unit.
	var e := _build({"id": "d1", "district": "downtown", "operator": "", "landlord": "megacorp_properties"})
	var s4: Dictionary = e[1]
	var lit := 0
	for g: Vector2 in e[0]["uv2"]:
		if g.x > 1.5:
			lit += 1
	_say(s4.get("kind") == "empty" and s4.get("to_let", false) and lit == 0, "S4 an empty unit: the to-let board (%s), no lit glass (%d corners)" % [s4.get("to_let"), lit])

	# S5: changing hands.
	var base := {"id": "e1", "district": "mill_town", "landlord": "private"}
	var h1 := _build(base.merged({"operator": {"family": "Hesketh", "name": "Hesketh's", "trade": "Baker"}}))
	var h2 := _build(base.merged({"operator": {"company": "megacorp", "name": "Merrock Hardware"}}))
	var h3 := _build(base.merged({"operator": {"family": "Pennick", "name": "Pennick & Daughter", "trade": "Florist"}}))
	_say(h1[1].get("name") == "Hesketh's" and h2[1].get("kind") == "chain" and h3[1].get("name") == "Pennick & Daughter"
		and (h1[0]["v"] as PackedVector3Array) != (h3[0]["v"] as PackedVector3Array) and _has(h2[0], navy) > 0 and _has(h1[0], navy) == 0,
		"S5 one shop, three operators, three signs: %s / %s / %s" % [h1[1].get("name"), h2[1].get("name"), h3[1].get("name")])

	# S6: the map's shops.
	while not main.in_game:
		await get_tree().physics_frame
	var city = main.city
	var tally := {}          # "city" / "towns" -> [shops, chain, megacorp landlord, empty]
	var nobody := 0
	for k: Vector2i in city.cells:
		var blk = city.cells[k].get("block", {})
		if not (blk is Dictionary):
			continue
		for b in blk.get("buildings", []):
			if not (b is Dictionary) or str(b.get("front", "")) != "shop" or b.get("enterable", false):
				continue
			var p := Shopfront.who(b)
			var where := "towns" if p["town"] else "city"
			var row: Array = tally.get(where, [0, 0, 0, 0])
			row[0] += 1
			row[1] += 1 if p["kind"] == "chain" else 0
			row[2] += 1 if str(p["landlord"].get("id", "")) == "megacorp" else 0
			row[3] += 1 if p["kind"] == "empty" else 0
			tally[where] = row
			if p["kind"] != "empty" and str(p["name"]) == "":
				nobody += 1
	print("SHOPFRONTS the map's shop fronts [shops, Megacorp's own, in Megacorp buildings, empty]: %s" % tally)
	_say(nobody == 0 and not tally.is_empty(), "S6 every shop front has a name over it (%d without)" % nobody)
	if tally.has("city") and int(tally["city"][0]) >= 30:
		var r: Array = tally["city"]
		_say(float(r[2]) / r[0] > 0.5 and float(r[1]) / r[0] > 0.12 and float(r[1]) / r[0] < 0.45,
			"S6 in the city most buildings are Megacorp's (%.0f%%) and some of the shops (%.0f%%)" % [100.0 * r[2] / r[0], 100.0 * r[1] / r[0]])
	if tally.has("towns") and int(tally["towns"][0]) >= 10:
		var r: Array = tally["towns"]
		_say(float(r[1]) / r[0] < 0.2, "S6 in the towns the families run most shops (Megacorp %.0f%%)" % [100.0 * r[1] / r[0]])
	if OS.get_cmdline_user_args().has("--shopfronts-look") and DisplayServer.get_name() != "headless":
		await _look(main)
	print("SHOPFRONTS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## Development (--shopfronts-look, with a window): pictures of the nearest shops blocks' north
## rows from across their street, into .test/shopfronts_<n>.png.
func _look(main: Node) -> void:
	var city = main.city
	var cs: float = city.cell_size
	var me: Node3D = main.local_player()
	var shops: Array = city.cells.keys().filter(func(k): return str(city.cells[k].get("block_id", "")) == "base:shops")
	shops.sort_custom(func(a, b): return (Vector2(a) * cs).distance_to(Vector2(me.global_position.x, me.global_position.z)) < (Vector2(b) * cs).distance_to(Vector2(me.global_position.x, me.global_position.z)))
	var cam := Camera3D.new()
	cam.fov = 60.0
	main.add_child(cam)
	var n := 0
	var seen := {}           # kind (and "tenant") -> pictured
	for k in shops.slice(0, 4):
		var cell: Dictionary = city.cells[k]
		me.global_position = Vector3(k.x * cs, city.height(k.x * cs, k.y * cs) + 1.5, k.y * cs)
		for i in 300:
			if cell.get("root") is Node3D and (cell["root"] as Node3D).is_inside_tree():
				break
			await get_tree().process_frame
		if not (cell.get("root") is Node3D):
			continue
		var root: Node3D = cell["root"]
		for b in cell["block"].get("buildings", []):
			if str(b.get("front", "")) != "shop" or b.get("enterable", false):
				continue
			var p := Shopfront.who(b)
			var what := str(p["kind"]) + (" tenant" if p["kind"] == "family" and not p["landlord"].is_empty() else "")
			if seen.has(what):
				continue
			seen[what] = true
			var s: Array = b["size"]
			var size := Vector3(s[0], s[1], s[2])
			var out: Vector3 = {"north": Vector3.FORWARD, "south": Vector3.BACK, "east": Vector3.RIGHT, "west": Vector3.LEFT}[BuildingDetail.street_wall(b, size)]
			var pos := Vector3(b["pos"][0], b["pos"][1], b["pos"][2])
			var face: Vector3 = pos + out * ((size.z if out.x == 0.0 else size.x) * 0.5)
			var along: Vector3 = out.cross(Vector3.UP)
			for i in 150:
				cam.global_position = root.global_transform * (face + out * 9.0 + along * 2.5 + Vector3.UP * 1.9)
				cam.make_current()
				cam.look_at(root.global_transform * (face + Vector3.UP * 2.6))
				await get_tree().process_frame
			n += 1
			get_viewport().get_texture().get_image().save_png("res://.test/shopfronts_%d.png" % n)
			print("SHOPFRONTS picture %d: square %s, %s: %s, %s" % [n, k, cell["block"].get("district", ""), what, p["name"]])
