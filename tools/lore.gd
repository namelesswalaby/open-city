extends Node
## Check: the map's lore read, and the district's name card (core/lore.gd, mods/base/lore/city.json).
##     -- --host --lore --map=base:region --port=24611              (the host's half)
##     -- --join=127.0.0.1 --lore --map=base:region --port=24611    (beside it: the guest's half)
##     -- --host --lore --map=base:region --lore-alone              (the host's checks only)
##     -- --host --lore --map=base:region --lore-break --lore-alone (no settle and no wait before a
##                                                                    district's card shows again: must FAIL)
## Checks: the lore for the map is read; every installed district (and every one the map's
## "districts" uses) has a lore entry and every entry a district, and a lore with one missing
## and one extra is found out; arriving in a district shows its card once; riding back and forth
## over a border shows no card; crossing into the next district and staying shows one card, and
## not a second; going out of the districts and back soon after shows none; the whole map names
## the districts at their middles; a guest is sent the host's names (the host renames one and
## sends again, and the guest's card says the host's name). The tool lays a few squares of
## districts round the player for the run, taking A's and B's own squares off the map first
## (Iteration 613 drew the map's districts), so the middle it checks is known. Ends with LORE: PASS or FAIL.

const Lore := preload("res://core/lore.gd")
const A := "base:downtown"
const B := "base:industry"
const HOST_NAME := "the Circle, as the host says"

var main: Node
var lore: Node
var failed := 0
var guest_report: Array = []      # [cards, its name for A, from host, names digest, from host at its join]
var _go := false
var _k := Vector2i.ZERO          # the square the districts were laid round


func run(m: Node) -> void:
	main = m
	name = "LoreTool"             # (the same path on both copies, for the guest's report)
	lore = main.lore
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	await _wait(1.0)
	if not multiplayer.is_server():
		await _guest_half()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	if "--lore-break" in OS.get_cmdline_user_args():
		lore.timing["settle"] = 0.0
		lore.timing["again_after"] = 0.0
		print("LORE --lore-break: no settle, no wait before a card shows again")
	_read()
	_finds_faults()
	await _crossing()
	_labels()
	await _guest()
	_end()


func _district_ids() -> Array:
	var ids: Array = Mods.data_by_id("districts").keys()
	var part = main.city.map.get("districts", {})
	if part is Dictionary:
		for id in (part.get("legend", {}) as Dictionary).values():
			if not ids.has(str(id)):
				ids.append(str(id))
	return ids


func _read() -> void:
	_say(lore.file_id != "" and lore.names.size() > 0, "the lore for %s is read: %s, %d names (%s)" % [main.map_id, lore.file_id, lore.names.size(), ", ".join(lore.names.values().map(func(e): return e["name"]))])
	var ids := _district_ids()
	var faults: Array = lore.check(ids)
	_say(faults.is_empty() and ids.size() == lore.names.size(), "every one of the %d districts has a lore entry and every entry a district%s" % [ids.size(), "" if faults.is_empty() else ": " + "; ".join(faults)])


func _finds_faults() -> void:
	var files: Dictionary = Mods.data("lore").duplicate(true)
	var d: Dictionary = files[lore.file_id]
	var ds: Array = d["districts"]
	var dropped := str(ds[0]["id"])
	ds.remove_at(0)
	ds.append({"id": "nowhere", "name": "Nowhere"})
	var other := Lore.new()
	other.read(files, str(main.map_id))
	var faults: Array = other.check(_district_ids())
	other.free()
	_say(faults.size() == 2, "a lore missing %s and naming 'nowhere' is found out (%s)" % [dropped, "; ".join(faults)])


## Lay districts round the player: A on its square and west of the border, B east of it.
func _lay(only_a: bool) -> Vector2i:
	var d = main.city.districts
	var p: Node3D = main.local_player()
	var k := Vector2i(roundi(p.global_position.x / d.cell_size), roundi(p.global_position.z / d.cell_size))
	# The map draws its own districts since Iteration 613: A's and B's squares elsewhere are taken
	# out first, so the squares laid here are theirs alone and their middle is known.
	for sq: Vector2i in d._of.keys():
		if str(d._of[sq]) in [A, B]:
			d._of.erase(sq)
	for i in range(-3, 4):
		for j in range(-3, 4):
			d._of[k + Vector2i(i, j)] = A if (only_a or i <= 0) else B
	lore._labels = null
	lore.here = ""
	lore._maybe = ""
	lore.cards.clear()
	lore._last_shown.clear()
	_k = k
	return k


func _put(x: float, z: float) -> void:
	var p: CharacterBody3D = main.local_player()
	p.global_position = Vector3(x, p.global_position.y, z)
	p.velocity = Vector3.ZERO


func _hold(x: float, z: float, seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		_put(x, z)
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _crossing() -> void:
	var cell: float = main.city.districts.cell_size
	var k := _lay(false)
	var border := (k.x + 0.5) * cell
	var z := k.y * cell
	var in_a := border - 4.0
	var in_b := border + 4.0
	var settle := float(lore.timing["settle"])
	var a_name: String = lore.name_of(A)
	var b_name: String = lore.name_of(B)
	await _hold(in_a, z, settle + 0.8)
	_say(lore.cards == [a_name] and lore.card_up() and lore.card_text().begins_with(a_name), "arriving in %s shows its card once (cards %s, up: '%s')" % [A, lore.cards, lore.card_text()])
	for i in 10:                               # back and forth over the border, 0.3 s a side
		await _hold(in_b if i % 2 == 0 else in_a, z, 0.3)
	_say(lore.cards == [a_name], "back and forth over the border ten times in 3 s shows no card (cards %s)" % [lore.cards])
	await _hold(in_b, z, settle + 0.8)
	var one: Array = lore.cards.duplicate()
	await _hold(in_b, z, 2.0)
	_say(one == [a_name, b_name] and lore.cards == one, "crossing into %s and staying shows one card, not two (cards %s, then %s)" % [B, one, lore.cards])
	var out_z := (k.y + 6) * cell                # no district there
	await _hold(in_b, out_z, settle + 0.5)
	await _hold(in_b, z, settle + 0.8)
	_say(lore.cards == one and lore.here == B, "out of the districts and back into %s soon after shows none (cards %s)" % [B, lore.cards])


func _labels() -> void:
	var cell: float = main.city.districts.cell_size
	var got: Dictionary = {}
	for l in lore.labels():
		got[l["name"]] = Vector2(l["x"], l["z"])
	var a_name: String = lore.name_of(A)
	_say(got.has(a_name) and got.has(lore.name_of(B)), "the whole map names the districts laid (%s)" % [got])
	if got.has(a_name):
		var middle: Vector2 = got[a_name]
		var k := Vector2(_k)
		var want := (k + Vector2(-1.5, 0)) * cell      # its squares: four columns west of the border, seven rows
		_say(middle.distance_to(want) < 1.0, "%s is named at the middle of its squares (%s, wanted %s)" % [a_name, middle, want])


func _guest() -> void:
	if "--lore-alone" in OS.get_cmdline_user_args():
		print("LORE the guest's half skipped (--lore-alone)")
		return
	var waited := 0.0
	var gid := 0
	while gid == 0 and waited < 40.0:
		for p in main.players.get_children():
			if int(str(p.name)) != multiplayer.get_unique_id():
				gid = int(str(p.name))
		await _wait(0.5)
		waited += 0.5
	if gid == 0:
		_say(false, "a guest joined (none after %.0f s)" % waited)
		return
	await _wait(1.0)
	lore.names[A]["name"] = HOST_NAME          # the host's word is the one that counts
	lore.greet(gid)
	go.rpc_id(gid)
	waited = 0.0
	while guest_report.is_empty() and waited < 30.0:
		await _wait(0.5)
		waited += 0.5
	if guest_report.is_empty():
		_say(false, "the guest reported (nothing after %.0f s)" % waited)
		return
	var digest := JSON.stringify(lore.names, "", true).md5_text().substr(0, 12)
	_say(guest_report[2] and guest_report[1] == HOST_NAME and guest_report[3] == digest, "a guest has the host's names (its name for %s '%s', from the host %s, names %s, the host's %s)" % [A, guest_report[1], guest_report[2], guest_report[3], digest])
	_say(guest_report[4], "the guest had the host's names from its join, before the tool sent any (%s)" % guest_report[4])
	_say(guest_report[0] == [HOST_NAME], "the guest's card says the host's name (its cards %s)" % [guest_report[0]])


@rpc("authority", "call_remote", "reliable")
func go() -> void:
	_go = true


func _guest_half() -> void:
	var at_join: bool = lore.from_host          # sent by main at the join (core/main.gd, _on_peer_connected), before the tool's own
	var waited := 0.0
	while not _go and waited < 60.0:
		await _wait(0.25)
		waited += 0.25
	_lay(true)
	var p: Node3D = main.local_player()
	await _hold(p.global_position.x, p.global_position.z, float(lore.timing["settle"]) + 1.0)
	var digest := JSON.stringify(lore.names, "", true).md5_text().substr(0, 12)
	print("LORE guest: cards %s, its name for %s '%s', from the host %s, names %s" % [lore.cards, A, lore.name_of(A), lore.from_host, digest])
	report.rpc_id(1, lore.cards, lore.name_of(A), lore.from_host, digest, at_join)
	await _wait(1.0)
	_end()


@rpc("any_peer", "call_remote", "reliable")
func report(cards: Array, a_name: String, from_host: bool, digest: String, at_join: bool) -> void:
	guest_report = [cards, a_name, from_host, digest, at_join]


func _say(ok: bool, what: String) -> void:
	print("LORE %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _end() -> void:
	print("LORE: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	await _wait(0.3)
	get_tree().quit(1 if failed else 0)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
