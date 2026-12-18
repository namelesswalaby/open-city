extends Node
## Development tool: what people say of the perimeter, by how far they live from it (item 624,
## mods/base/talk/perimeter.json; walaby, 2026-12-18: "the further you are from the perimeter the
## easier it is to pretend, so maybe the people in the outlying cities and settlements closer to
## the border would be more likely but still low").
##     -- --host --edgetalk --map=base:region          (break: add --edge-break=off; must FAIL)
## On the region map: the spawn downtown in the capital is more than 6 km from the map's edge,
## Oxgate's strip less than 4 km. For an ordinary person at each, 4000 conversations are drawn
## as talk.gd draws them (its lines, _weight, a pick by weight): in the capital a perimeter line
## comes up now and then (above 0, under 5 in 100) and only one that pretends; in Oxgate more often
## but still low (more than the capital, under 15 in 100) and only one from near the edge.
## Ends with EDGETALK: PASS or FAIL.

var main: Node
var failed := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await get_tree().create_timer(1.0).timeout
	var talk: Node = Hooks.get_node("base_talk")
	var s: Array = main.map.get("spawn", [0, 1, 0])
	var capital := Vector3(float(s[0]), 0.0, float(s[2]))
	var oxgate := Vector3(-6400.0, 0.0, 7800.0)        # Elm Street Center, Oxgate's strip
	var e_cap: float = talk.edge_distance(main, capital)
	var e_ox: float = talk.edge_distance(main, oxgate)
	_say(e_cap > 6000.0 and e_ox < 4000.0, "the spawn downtown is %.0f m from the map's edge, Oxgate's strip %.0f m" % [e_cap, e_ox])
	var cap := _draws(talk, e_cap)
	var ox := _draws(talk, e_ox)
	print("EDGETALK the capital: %s; Oxgate: %s (of 4000 each)" % [cap, ox])
	var cap_share := float(cap["far"] + cap["near"]) / 4000.0
	var ox_share := float(ox["far"] + ox["near"]) / 4000.0
	_say(cap_share > 0.0 and cap_share < 0.05 and cap["near"] == 0, "in the capital a perimeter line comes up in %.1f in 100 talks, and only one that pretends (%d from near the edge)" % [cap_share * 100.0, cap["near"]])
	_say(ox_share > cap_share and ox_share < 0.15 and ox["far"] == 0, "in Oxgate, near the edge, %.1f in 100, more than the capital and still low, and only lines from near the edge (%d pretending)" % [ox_share * 100.0, ox["far"]])
	print("EDGETALK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit()


## 4000 draws for an ordinary person at `edge` metres from the edge, at 1 p.m. in clear weather:
## how many came out a far line, a near line, or anything else.
func _draws(talk: Node, edge: float) -> Dictionary:
	var out := {"far": 0, "near": 0, "other": 0}
	for n in 4000:
		var picks: Array = []
		var total := 0
		for l in talk.lines:
			var w: int = talk._weight(l, "person", "plain", "", "", 13.0, "clear", {}, [], edge)
			if w > 0:
				picks.append([l, w])
				total += w
		if total == 0:
			continue
		var r := randi() % total
		var chosen: Dictionary = {}
		for p in picks:
			r -= int(p[1])
			if r < 0:
				chosen = p[0]
				break
		var id := str(chosen.get("id", ""))
		if id.begins_with("edge_far"):
			out["far"] += 1
		elif id.begins_with("edge_near"):
			out["near"] += 1
		else:
			out["other"] += 1
	return out


func _say(ok: bool, what: String) -> void:
	print("EDGETALK %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1
