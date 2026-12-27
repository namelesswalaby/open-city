extends Node
## Lore: the map's story as data (mods/<mod>/lore/<file>.json, its form in mods/base/lore/README.md),
## read by the game since Windows 57's Part 9 step 11 (DEVLOG). What it does with it:
##   - the district's name on the screen as the player crosses into it: a short card at the top,
##     once an entry, only after the player has stayed in the new district a moment (so riding
##     along a border is not a flicker), and not again for the same district soon after;
##   - the districts' names on the whole map (core/map_view.gd asks labels()).
##
## Which file: the last mod's lore whose "map" is the map being played (a mod's lore/city.json
## replaces the base map's whole, as the README says). A map with no lore has no names and no cards.
## A lore district or town id is the map's district id without its mod ("downtown" is
## "base:downtown" on a base map); an id with a ":" is taken as it is.
##
## The host's lore is the one that counts: when a guest joins, the host sends it the names
## (greet()), and the guest uses those in place of its own file's.
##
## The card's timings are data too, the lore file's optional "card":
##     "card": { "settle": 1.2, "show": 4.0, "again_after": 30.0 }
##   settle       seconds in a new district before its card shows
##   show         seconds the card stays up (it fades out over the last half second)
##   again_after  seconds before the same district's card may show again
## An entry with "card": false is named on the map but never shows a card (the strips past the ring).
##
##     lore.names            district id -> { "name", "era", "era_name", "story", "card" } (the host's, on a guest)
##     lore.name_of(id)      its name, or ""
##     lore.here             the district this machine's player is in, once settled
##     lore.cards            the names of the cards shown this run, in order (for tests)
##     lore.card_up()        is a card up now
##     lore.faults           what the file got wrong (an entry with no district, a district with none)

const Ui := preload("res://core/ui.gd")
const CARD := {"settle": 1.2, "show": 4.0, "again_after": 30.0}

var main: Node
var file_id := ""                # the lore file read ("base:city"), "" for none
var names: Dictionary = {}       # district id -> { name, era, story, card }
var timing: Dictionary = CARD.duplicate()
var from_host := false           # (a guest) the names are the host's
var faults: Array = []
var here := ""                   # settled district
var cards: Array = []            # names shown, in order
var _maybe := ""                 # where the player is now, before it has settled
var _maybe_for := 0.0
var _last_shown: Dictionary = {} # district id -> time (s) its card last showed
var _up_for := -1.0              # seconds the card has been up, -1 when down
var _layer: CanvasLayer
var priority_card: Control       # a local activity using the same space as the district
var _panel: PanelContainer
var _title: Label
var _sub: Label
var _labels = null              # labels(), worked out once (the districts do not move)


func setup(m: Node) -> void:
	main = m
	name = "Lore"
	read(Mods.data("lore"), str(m.map_id))
	_build_card()


## Read the lore for `map_id` from Mods.data("lore") (key "mod:file" -> contents).
func read(files: Dictionary, map_id: String) -> void:
	names.clear()
	_labels = null
	file_id = ""
	timing = CARD.duplicate()
	var lore: Dictionary = {}
	var adds: Array = []
	for key: String in files:                 # in mod order: a later mod's file wins
		var d: Dictionary = files[key]
		if str(d.get("map", "")) == map_id:
			if d.get("adds", false) == true:
				adds.append(d)
			else:
				lore = d
				file_id = key
	if lore.is_empty():
		return
	for d: Dictionary in adds:
		lore = added(lore, d)
	var prefix := map_id.get_slice(":", 0) if ":" in map_id else "base"
	var eras: Dictionary = {}
	for e in lore.get("eras", []):
		if e is Dictionary:
			eras[str(e.get("id", ""))] = str(e.get("name", ""))
	for part in ["districts", "towns"]:
		for e in lore.get(part, []):
			if not (e is Dictionary) or not e.has("id"):
				continue
			var id := str(e["id"])
			if not ":" in id:
				id = "%s:%s" % [prefix, id]
			names[id] = {"name": str(e.get("name", "")), "era": str(e.get("era", "")),
				"era_name": str(eras.get(str(e.get("era", "")), "")), "story": str(e.get("story", "")), "card": e.get("card", true) != false}
	var c = lore.get("card", {})
	if c is Dictionary:
		for k in CARD:
			timing[k] = float(c.get(k, CARD[k]))


## A mod's lore file that says "adds": true changes only what it names, and keeps the rest of the
## map's lore (a file without it replaces the lore whole). In a list (districts, towns, roads...)
## an entry with the same "id" (or "place", "way", "side": the key that list is known by) has its
## keys written over, one with a new one is added; a section that is a Dictionary ("city", "card")
## has its keys written over; anything else is replaced. So one line of lore is a small file:
##     { "map": "base:region", "adds": true, "districts": [{ "id": "college", "story": "..." }] }
static func added(lore: Dictionary, more: Dictionary) -> Dictionary:
	var out := lore.duplicate(true)
	for k: String in more:
		if k == "map" or k == "adds":
			continue
		var theirs = more[k]
		var ours = out.get(k)
		if theirs is Dictionary and ours is Dictionary:
			ours.merge(theirs, true)
		elif theirs is Array and ours is Array:
			for e in theirs:
				var at := -1
				if e is Dictionary:
					for by in ["id", "place", "way", "side"]:
						if e.has(by):
							for i in ours.size():
								if ours[i] is Dictionary and str(ours[i].get(by, "")) == str(e[by]):
									at = i
									break
							break
				if at >= 0:
					ours[at].merge(e, true)
				else:
					ours.append(e)
		else:
			out[k] = theirs
	return out


func name_of(id: String) -> String:
	return str((names.get(id, {}) as Dictionary).get("name", ""))


## Check the names against the districts the game knows: every installed district (and every
## district the map uses) has a lore entry, and every entry a district. Returns the faults.
func check(district_ids: Array) -> Array:
	faults.clear()
	for id in district_ids:
		if not names.has(id):
			faults.append("district %s has no lore" % id)
	for id in names:
		if not district_ids.has(id):
			faults.append("lore names %s, which is no district" % id)
	return faults


# --- the host's names to a guest ---

## (host) send a guest the host's names.
func greet(peer: int) -> void:
	if multiplayer.is_server() and not names.is_empty():
		_take.rpc_id(peer, names, file_id)


@rpc("authority", "call_remote", "reliable")
func _take(host_names: Dictionary, host_file: String) -> void:
	names = host_names
	_labels = null
	file_id = host_file
	from_host = true
	here = ""                    # its card is shown again with the host's name
	_maybe = ""


# --- the card ---

func _build_card() -> void:
	_layer = CanvasLayer.new()
	_layer.name = "LoreCard"
	_layer.layer = 4             # over the HUD, under the options menu (5) and the how-to card (6)
	add_child(_layer)
	_panel = PanelContainer.new()
	_panel.add_theme_stylebox_override("panel", Ui.box(18, 10, Color(Ui.BACK, 0.88)))
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.theme = Ui.theme()
	var box := VBoxContainer.new()
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(box)
	_title = Ui.label("", Ui.BIG, Ui.GOLD)
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(_title)
	_sub = Ui.label("", Ui.SMALL, Ui.DIM)
	_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(_sub)
	var top := CenterContainer.new()
	top.set_anchors_preset(Control.PRESET_TOP_WIDE)
	top.offset_top = 70
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_child(_panel)
	_layer.add_child(top)
	_panel.hide()


func card_up() -> bool:
	return _panel != null and _panel.visible


## What the card says now, as plain words (for tests): "name · subtitle", or "" when down.
func card_text() -> String:
	return "%s · %s" % [_title.text, _sub.text] if card_up() else ""


func _show(id: String) -> void:
	var e: Dictionary = names[id]
	show_card(id, str(e["name"]), str(e.get("era_name", "")))


## The same card for any place with a name (the metro's stations, core/trains.gd): not shown
## again for the same `key` within `again_after`. True when it went up.
func show_card(key: String, title: String, sub: String) -> bool:
	if _panel == null:
		return false
	if Time.get_ticks_msec() / 1000.0 - float(_last_shown.get(key, -1.0e9)) < float(timing["again_after"]) and key.begins_with("station:"):
		return false
	_title.text = title
	_sub.text = sub
	_sub.visible = _sub.text != ""
	_panel.modulate.a = 1.0
	_panel.show()
	_up_for = 0.0
	cards.append(title)
	_last_shown[key] = Time.get_ticks_msec() / 1000.0
	return true


## Where this machine's player is: its vehicle when in one. null when there is none.
func _where() -> Variant:
	if main == null or not main.in_game:
		return null
	var p: Node3D = main.local_player()
	if p == null or not is_instance_valid(p):
		return null
	var v = p.get("vehicle")
	if v != null and is_instance_valid(v):
		return (v as Node3D).global_position
	return p.global_position


func _process(delta: float) -> void:
	if _layer != null:
		_layer.visible = not (is_instance_valid(priority_card) and priority_card.visible) \
			and not (main.map_view != null and main.map_view.is_open())
	if _up_for >= 0.0:
		_up_for += delta
		var left := float(timing["show"]) - _up_for
		_panel.modulate.a = clampf(left / 0.5, 0.0, 1.0)
		if left <= 0.0:
			_panel.hide()
			_up_for = -1.0
	var at = _where()
	if at == null or main.city == null or main.city.districts == null:
		return
	step(main.city.districts.at(at), delta)


## One tick of the rule, given the district the player stands in now ("" for none).
func step(now: String, delta: float) -> void:
	if now != _maybe:
		_maybe = now
		_maybe_for = 0.0
		return
	_maybe_for += delta
	if _maybe_for < float(timing["settle"]) or _maybe == here:
		return
	here = _maybe
	if here == "" or not names.has(here) or not names[here]["card"]:
		return
	var last := float(_last_shown.get(here, -1.0e9))
	if Time.get_ticks_msec() / 1000.0 - last < float(timing["again_after"]):
		return
	_show(here)


# --- the whole map ---

## Each named district on the map, at the middle of its squares: [{ "name", "x", "z" }].
func labels() -> Array:
	if _labels != null:
		return _labels
	var out: Array = []
	if main == null or main.city == null or main.city.districts == null:
		return out
	var d = main.city.districts
	var sums: Dictionary = {}
	for k: Vector2i in d._of:
		var id := str(d._of[k])
		var s: Array = sums.get(id, [0.0, 0.0, 0])
		s[0] += k.x
		s[1] += k.y
		s[2] += 1
		sums[id] = s
	for id: String in sums:
		var n := name_of(id)
		if n == "":
			continue
		var s: Array = sums[id]
		out.append({"name": n, "x": s[0] / s[2] * d.cell_size, "z": s[1] / s[2] * d.cell_size})
	_labels = out
	return out
