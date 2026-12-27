extends Node
## A life already under way: the player starts as somebody, with a home, a car, three people who know
## them and a week they said they would keep (mods/base/lives/, whose "about" says what each part is;
## checked by tools/life.gd). One node, "Life" under main, on every machine. The host decides: once a
## game minute it looks whether they are where they said they would be. The people who expected them
## keep what came of it apart from their other thoughts (the cast's "dates", core/notice.gd remembered)
## and say so as anybody noticed says anything (person_noticed, core/barks.gd).
##
## Such a world has a folder of its own, so the sandbox's world is never made into one. What is kept in
## the world file: "life" in the player's record {"id", "begun", "looked", "done": {date: day}, "missed"}, and
## "people" at the top (mods/base/scripts/people.gd to_data) with each player under their record's key,
## never their network number: numbers change each time somebody joins. A visitor has no key, and what
## they did is not kept. A world nobody lives a life in has neither part.
## Made faults (tools/life.gd): --life-break=nolog (what came of a date is written nowhere),
## --life-break=peer (people saved under the network number).

const People := preload("res://core/people.gd")
const Mood := preload("res://core/mood.gd")
const Home := preload("res://core/home.gd")
const Calendar := preload("res://core/calendar.gd")
const Controls := preload("res://core/controls.gd")
const Ui := preload("res://core/ui.gd")
const AWAY_FROM := 3_000_000_000       # numbers from here up stand for players not in the game (a network number is below 2^31)
const LOOK_BACK := 15                  # days: a longer sleep than this is not gone through day by day

var main: Node
var chosen := ""                       # the life a new world begins as ("" for the sandbox)
var def: Dictionary = {}               # that life's file, while one is lived
var numbers: Dictionary = {}           # host: a record's key -> that player's number now, or the one standing for them
var _bodies: Dictionary = {}           # host: who -> their body, while they wait for him
var _minute := -1
var _wait_in := 0.0
var _card: PanelContainer
var _rows: VBoxContainer
var _up := false                       # the card is up by itself (it is always beside the open map)
var _broken := ""


func setup(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--life="):
			chosen = arg.get_slice("=", 1)
		elif arg.begins_with("--life-break="):
			_broken = arg.get_slice("=", 1)
	main.world_save.joined.connect(_on_joined)
	main.world_save.saving.connect(_on_saving)
	Net.shared_changed.connect(func(key: String, value): if key == "life": _stand_home(value))
	if Net.shared.has("life"):
		_stand_home(Net.shared["life"])
	var layer := CanvasLayer.new()
	layer.layer = 3                    # over the map, which is on 2
	add_child(layer)
	_card = Ui.panel(12, 8, Color(Ui.BACK, 0.8))
	_rows = VBoxContainer.new()
	_card.add_child(_rows)
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.hide()
	layer.add_child(_card)
	_card.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_MINSIZE, Ui.MARGIN)
	_card.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_card.grow_vertical = Control.GROW_DIRECTION_BOTH
	Hooks.on("player_comes_back", _wakes_at_home)


## The lives there are for a map, by id: what the title offers (it is built before this node is made).
static func offered(map_id: String) -> Dictionary:
	var out := {}
	var all: Dictionary = Mods.data_by_id("lives")
	for id in all:
		if all[id].get("week") is Array and all[id].get("home") is Dictionary and str(all[id].get("map", "")) == map_id:
			out[id] = all[id]
	return out


static func folder_for(id: String) -> String:
	return "user://worlds/life_%s/" % id.replace(":", "_").validate_filename()


## Host: his part of the world file, {} when nobody here lives a life.
func mine() -> Dictionary:
	var rec: Dictionary = main.world_save.record(1)
	return rec["life"] if rec.get("life") is Dictionary else {}


func on() -> bool:
	return not def.is_empty()


## Host, as a game begins, after the world file is read: a new life begun or a kept one taken up.
func begin() -> void:
	def = {}
	numbers = {}
	_bodies = {}
	_minute = -1
	if not multiplayer.is_server():
		return
	var rec: Dictionary = main.world_save.record(1)
	var id := str(mine().get("id", chosen))
	var found: Dictionary = Mods.data_by_id("lives").get(id, {})
	if rec.is_empty() or found.is_empty() or str(found.get("map", "")) != main.map_id:
		return
	def = found
	var fresh := mine().is_empty()
	if fresh:
		rec["life"] = {"id": id, "begun": Mood.game_hour(), "looked": Mood.game_hour(), "done": {}, "missed": 0}
		rec["berths"] = {str(def["car"]["berth"]): {"id": str(def["car"]["id"]), "color": str(def["car"].get("color", ""))}}
		rec.erase("arrival")           # (he lives here: no car is waiting for him at North Arrivals)
		Home._set_owned(rec, [str(def["home"]["id"])])
		main.world_save.changed()
	for peer in main.world_save.keys:
		if main.world_save.keys[peer] != "":
			numbers[main.world_save.keys[peer]] = int(peer)
	var people := _people()
	if people != null:
		people._census()
		if main.world_save.data.get("people") is Dictionary:
			people.from_data(main.world_save.data["people"], _number_of)
	Net.share("life", def["home"])     # (every machine stands it: _stand_home)
	main.homes._publish()
	main.home_berth._on_joined(1, str(main.world_save.keys.get(1, "")))
	_up = true
	_write_card()


## His game begins at home, not where a stranger to the city arrives (mods/base/scripts/north_arrivals.gd).
func _wakes_at_home(info: Dictionary) -> void:
	if on() and int(info["id"]) == 1 and str(info["why"]) == "join":
		var wake: Variant = main.homes.wake_of(1)
		if wake is Vector3:
			info["at"] = wake


func _people() -> Node:
	return Hooks.get_node_or_null("base_people")


func _stand_home(entry: Variant) -> void:
	if entry is Dictionary and not main.homes.places.has(str(entry.get("id", ""))):
		var why: String = main.homes.place(entry)
		if why != "":
			push_warning("a life's home: " + why)


## The numbers of the people who know him (the first to have each place: a stranger who moved in does not).
func people_of() -> Array:
	return def.get("knows", []).map(func(k): return People.number(Vector2i(int(k["home"][0]), int(k["home"][1])), int(k["slot"])))


func expects(who: int) -> bool:
	return on() and people_of().has(who)


## What `who` keeps of player `peer`'s word: "kept_date", "no_show", "off_grid", or "". A read: prunes.
static func remembered(people: Node, who: int, peer: int) -> String:
	var dates: Variant = people.cast.get(who, {}).get("dates")
	if dates is Array:
		for th in Mood.prune(dates, Mood.game_hour()):
			if int(th.get("by", 0)) == peer:
				return str(th["id"])
	return ""


# --- the week ---

func _physics_process(delta: float) -> void:
	if not on() or not main.in_game or not multiplayer.is_server():
		return
	var minute := int(Mood.game_hour() * 60.0)
	if minute != _minute:
		look()
	_wait_in -= delta
	if _wait_in <= 0.0:
		_wait_in = 1.0
		_wait_for_him()


## The hours of `date` on `day`, as the game's own hour count; [] on a day it is not on.
func _hours(date: Dictionary, day: int) -> Array:
	if not (date["days"] as Array).has(Calendar.weekday(day)):
		return []
	return [day * 24.0 + float(date["hours"][0]), day * 24.0 + float(date["hours"][1])]


func _there(date: Dictionary) -> bool:
	var p: Node3D = main.local_player()
	return p != null and Vector2(p.global_position.x - float(date["at"][0]), p.global_position.z - float(date["at"][1])).length() <= float(date["within"])


## Once a game minute: every date whose hours have begun since the last look, kept or missed, once each.
func look() -> void:
	if not on():
		return
	if not (People.moods.get("thoughts", {}) as Dictionary).has("kept_date"):
		People._fold_moods({"thoughts": def["thoughts"]})       # (again after each reading of the map)
	var now := Mood.game_hour()
	var life := mine()
	_minute = int(now * 60.0)
	var today := int(floor(now / 24.0))
	for day in range(maxi(maxi(0, today - LOOK_BACK), int(floor(float(life["looked"]) / 24.0))), today + 1):
		for date: Dictionary in def["week"]:
			var h := _hours(date, day)
			if h.is_empty() or now < h[0] or h[1] <= float(life["begun"]) or int(life["done"].get(date["id"], -1)) >= day:
				continue
			if now < h[1] and _there(date):
				life["missed"] = 0
				_came_of(date, day, "kept_date")
			elif now >= h[1]:
				life["missed"] = int(life["missed"]) + 1
				_came_of(date, day, "off_grid" if int(life["missed"]) >= int(def["misses"]) else "no_show")
	life["looked"] = now
	if _card.visible:
		_write_card()


## What came of a date, into the three who expected him; whoever is by him says so at once.
func _came_of(date: Dictionary, day: int, what: String) -> void:
	mine()["done"][date["id"]] = day
	main.world_save.changed()
	Hooks.emit("life_date", {"date": date["id"], "day": day, "what": what, "id": 1})
	var people := _people()
	if people == null or _broken == "nolog":
		return
	var row: Dictionary = def["thoughts"][what]
	for who in people_of():
		if not people.alive(who):
			continue
		var r: Dictionary = people.record_of(who)
		var others: Array = r.get("dates", []).filter(func(th): return int(th.get("by", 0)) != 1)
		r["dates"] = others + [{"id": what, "value": float(row["value"]), "until_hour": Mood.game_hour() + float(row["keep_hours"]), "by": 1}]
		var body: Variant = people.out.get(who)
		if is_instance_valid(body) and not body.dead and body.global_position.distance_to(main.local_player().global_position) < 14.0:
			var met: Dictionary = body.get_meta("noticed", {})
			met[1] = true
			body.set_meta("noticed", met)
			Hooks.emit("person_noticed", {"entity": body, "event": "noticed_again", "do": what, "by": 1})


## They wait where they expect him: his squares have no footway for the streets' own walkers (ambient.gd).
func _wait_for_him() -> void:
	var people := _people()
	var p: Node3D = main.local_player()
	if people == null or p == null:
		return
	var e: Dictionary = def["expect"]
	var now := Mood.game_hour()
	var on_now: Dictionary = {}
	for date: Dictionary in def["week"]:
		var h := _hours(date, int(floor(now / 24.0)))
		if not h.is_empty() and now >= h[0] - float(e["before"]) and now < h[1]:
			on_now = date
	for who in _bodies.keys():
		if not is_instance_valid(_bodies[who]) or _bodies[who].is_queued_for_deletion():
			_bodies.erase(who)
		elif on_now.is_empty() and _bodies[who].global_position.distance_to(p.global_position) > float(e["away"]):
			_bodies[who].queue_free()
			_bodies.erase(who)
	if on_now.is_empty():
		return
	var at: Vector3 = main.ground(Vector3(float(on_now["at"][0]), 0.0, float(on_now["at"][1])))
	if at.distance_to(p.global_position) > float(e["near"]) or not main.city.is_live(main.city.cell_of(at)):
		return
	var known := people_of()
	for i in known.size():
		if people.out.has(known[i]) or not people.alive(known[i]):
			continue
		var spot: Vector3 = main.ground(Vector3(at.x, 0.0, at.z) + Vector3(float(e["apart"]), 0, 0).rotated(Vector3.UP, TAU * i / known.size()))
		var data := {"id": "base:pedestrian", "xform": Transform3D(Basis(), spot + Vector3.UP * 0.95), "path": [spot]}
		data.merge(people.spawn_data(known[i], spot))
		var body: Node = main.spawn_entity(data)
		if body != null:
			_bodies[known[i]] = body
			people.went_out(known[i], body)


# --- who is who in the file ---

## The number a record's key has now; for somebody not in the game, one that stands for them.
func _number_of(key: Variant) -> Variant:
	if _broken == "peer":
		return int(key)
	if not numbers.has(str(key)):
		numbers[str(key)] = AWAY_FROM + numbers.size()
	return numbers[str(key)]


## The record's key a number has; null for a visitor.
func _key_of(number: Variant) -> Variant:
	return str(number) if _broken == "peer" else numbers.find_key(int(number))


func _on_joined(peer: int, key: String) -> void:
	if not on() or key == "":
		return
	var was: int = numbers.get(key, peer)
	numbers[key] = peer
	if was != peer and _broken != "peer" and _people() != null:
		_people().renumber(func(n): return peer if int(n) == was else n)


func _on_saving(d: Dictionary) -> void:
	if on() and _people() != null:
		d["people"] = _people().to_data(_key_of)


# --- the card ---

func _process(_delta: float) -> void:
	if _card != null:
		var show_it: bool = on() and main.in_game and (_up or main.map_view.is_open()) and not (main.howto != null and main.howto.visible_now())
		if show_it and not _card.visible:
			_write_card()
		_card.visible = show_it


## Esc or Start puts it away before it does anything else; it is beside the map (M) after that.
func _input(event: InputEvent) -> void:
	if _up and _card.visible and not main.map_view.is_open() and event.is_action_pressed("pause"):
		_up = false
		get_viewport().set_input_as_handled()


static func _clock(h: float) -> String:
	return "%02d:%02d" % [int(h), int(round(fmod(h, 1.0) * 60.0))]


func _write_card() -> void:
	for c in _rows.get_children():
		_rows.remove_child(c)
		c.queue_free()
	var now := Mood.game_hour()
	var today := int(floor(now / 24.0))
	var p: Node3D = main.local_player()
	_rows.add_child(Ui.label("%s's week" % str(def["name"]).get_slice(" ", 0), Ui.BIG, Ui.GOLD))
	_rows.add_child(Ui.label("%s, %s" % [Calendar.weekday(today), Calendar.today()], Ui.SMALL, Ui.DIM))
	for date: Dictionary in def["week"]:
		var way := ""
		if p != null:
			var to := Vector2(float(date["at"][0]) - p.global_position.x, float(date["at"][1]) - p.global_position.z)
			way = "you are there" if to.length() <= float(date["within"]) else "%s %s" % ["%d m" % int(snappedf(to.length(), 10.0)) if to.length() < 1000.0 else "%.1f km" % (to.length() / 1000.0),
				["east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east"][posmod(roundi(to.angle() / (PI / 4.0)), 8)]]
		var h := _hours(date, today)
		var is_on: bool = not h.is_empty() and now < h[1]
		var done: bool = int(mine().get("done", {}).get(date["id"], -1)) == today
		_rows.add_child(Ui.label(str(date["name"]), Ui.SIZE, Ui.GOLD if is_on and not done else Ui.TEXT))
		_rows.add_child(Ui.label("%s, %s to %s, %s%s" % [date["line"], _clock(float(date["hours"][0])), _clock(float(date["hours"][1])), way,
			"" if h.is_empty() else (", done today" if done else (", today" if is_on else ""))], Ui.SMALL, Ui.DIM))
	if _up:
		_rows.add_child(Ui.label(Controls.say_keys("<pause> puts this away. <map>: beside the map."), Ui.SMALL, Ui.DIM))
