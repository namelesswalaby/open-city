extends Node
## Check: the people's clothes by place, hour, job and weather (pool P60; DEVLOG Windows 122).
##     -- --host --clothes --port=N [--clothes-break=place]
## Reads mods/base/people/clothes.json (its "about" says the form) and holds it to:
##   C1 the file: every outfit's roles are the person figure's, every colour reads, every
##      spread's mix names outfits with shares above 0, hours on the clock, places and districts
##      that are installed, jobs that jobs.json has, pieces the figure's variants have.
##   C2 the spreads do what they say, over 400 people: the quarry town at work wears mostly
##      quarry clothes, a shopping street by day mostly shoppers', the same street at night
##      mostly a night out's, offices office clothes; in rain about the rain share wear a coat;
##      a quarryman on his way to work in the city wears quarry clothes.
##   C3 the same person is dressed the same twice, and a crowd is not all one colour.
##   C4 the game (item 166): the people script's spawn_data dresses walkers on a shopping street,
##      60% or more in night clothes at 22:30, none at 13:00, 60% or more in coats in rain; a
##      walker spawned with the data wears its shirt and pieces, and keeps them when rain starts.
## --clothes-break=place makes pick() ignore the place: C2 must FAIL.
## --clothes-break=spawn makes spawn_data dress nobody: C4 must FAIL.
## With a window it also takes pictures of a crowd dressed by pick() in four places (the
## quarry town by day, a shopping street by day, the same at night, the same in rain) into
## .test/clothes/. Ends with CLOTHES: PASS or FAIL.
##
## pick() is the game's own (core/clothes.gd, item 166): mods/base/scripts/people.gd's spawn_data
## calls it for every walker; main.gd's "people dress by place, hour and weather" check holds the
## streets to it.

const Figure := preload("res://core/figure.gd")
const Clothes := preload("res://core/clothes.gd")
const Weather := preload("res://core/weather.gd")
const ROLES := Clothes.ROLES
const SHOTS := ".test/clothes"
const CROWD := 14

var main: Node
var failed := 0
var checks := 0


## The rules themselves are the game's (core/clothes.gd, item 166): these are its names here.
static func data() -> Dictionary:
	return Clothes.data()


static func outfit_for(d: Dictionary, who: int, district: String, place: String, hour: float, job: Dictionary = {}) -> String:
	return Clothes.outfit_for(d, who, district, place, hour, job)


static func pick(who: int, district: String, place: String, hour: float, rain: float = 0.0, job: Dictionary = {}) -> Dictionary:
	return Clothes.pick(who, district, place, hour, rain, job)


# --- the check ---

func run(m: Node) -> void:
	main = m
	Clothes.ignore_place = OS.get_cmdline_user_args().has("--clothes-break=place")
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	var d := data()
	_file(d)
	_spreads(d)
	_same(d)
	await _in_game(d)
	if DisplayServer.get_name() != "headless":
		await _pictures()
	print("CLOTHES: %s (%d checks)" % ["PASS" if failed == 0 else "FAIL (%d)" % failed, checks])
	get_tree().quit(0 if failed == 0 else 1)


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("CLOTHES %s %s" % ["ok  " if ok else "FAIL", what])


func _file(d: Dictionary) -> void:
	var outfits: Dictionary = d.get("outfits", {})
	_check(outfits.size() >= 5, "C1 the file has outfits (%d)" % outfits.size())
	var bad: Array = []
	var variants: Dictionary = Mods.data("figures").get("base:person", {}).get("variants", {})
	for o in outfits:
		for role in outfits[o]:
			if role == "pieces":
				for g in outfits[o]["pieces"]:
					var p: Array = outfits[o]["pieces"][g]
					if not variants.has(g) or not (variants[g] as Array).has(p[0]) or float(p[1]) <= 0.0 or float(p[1]) > 1.0:
						bad.append("%s piece %s" % [o, g])
				continue
			if not ROLES.has(role):
				bad.append("%s role %s" % [o, role])
				continue
			for c in outfits[o][role]:
				if not Color.html_is_valid(str(c)):
					bad.append("%s %s %s" % [o, role, c])
	_check(bad.is_empty(), "C1 every outfit's roles are the figure's, its colours read and its pieces are the figure's: %s" % (str(bad) if bad else "all"))
	bad = []
	var districts: Dictionary = Mods.data_by_id("districts")
	var blocks: Dictionary = Mods.data("blocks")
	var spreads: Array = d.get("spreads", [])
	var has_rest := false
	for s in spreads:
		var mix: Dictionary = s.get("mix", {})
		if mix.is_empty():
			bad.append("%s: no mix" % s.get("name", "?"))
		for o in mix:
			if not outfits.has(o) or float(mix[o]) <= 0.0:
				bad.append("%s: %s" % [s.get("name", "?"), o])
		for h in s.get("hours", []):
			if float(h) < 0.0 or float(h) > 24.0:
				bad.append("%s: hour %s" % [s.get("name", "?"), h])
		for dist in s.get("districts", []):
			if not districts.has(dist):
				bad.append("%s: district %s" % [s.get("name", "?"), dist])
		for place in s.get("places", []):
			var short := str(place).get_slice(":", 1)
			if not blocks.has(place) and not ResourceLoader.exists("res://mods/base/blocks/%s.tscn" % short):
				bad.append("%s: place %s" % [s.get("name", "?"), place])
		if not s.has("districts") and not s.has("places") and not s.has("hours"):
			has_rest = true
	_check(bad.is_empty() and has_rest, "C1 every spread names outfits, hours, districts and places that are there, and one is the rest of the time: %s" % (str(bad) if bad else "all, %d spreads" % spreads.size()))
	var job_names: Array = _jobs().map(func(j): return str(j.get("name", "")))
	bad = []
	for j in d.get("by_job", {}):
		if not job_names.has(j) or not outfits.has(d["by_job"][j]):
			bad.append(j)
	_check(bad.is_empty() and not job_names.is_empty(), "C1 every job named is in jobs.json and wears an outfit there is: %s" % (str(bad) if bad else "%d jobs" % d.get("by_job", {}).size()))
	_check(outfits.has(str(d.get("rain", {}).get("outfit", ""))), "C1 the rain's outfit is one of the outfits")


## The jobs of mods/*/people/ (read here: core/people.gd learns them only with the census).
func _jobs() -> Array:
	var out: Array = []
	for file in Mods.data("people").values():
		if file is Dictionary and file.get("jobs") is Array:
			for j in file["jobs"]:
				if j is Dictionary:
					out.append(j)
	return out


## The share of n people in a place and hour wearing an outfit.
func _share(d: Dictionary, outfit: String, district: String, place: String, hour: float) -> float:
	var n := 0
	for who in range(1000, 1400):
		if outfit_for(d, who, district, place, hour) == outfit:
			n += 1
	return n / 400.0


func _spreads(d: Dictionary) -> void:
	var q := _share(d, "quarry", "base:quarry_town", "base:stanehollow_shops", 10.0)
	_check(q >= 0.45, "C2 the quarry town at 10:00 wears quarry clothes: %.0f%% (45%% or more)" % (q * 100.0))
	var s := _share(d, "shopping", "", "base:shops", 13.0)
	_check(s >= 0.45, "C2 a shopping street at 13:00 wears shoppers' clothes: %.0f%% (45%% or more)" % (s * 100.0))
	var n := _share(d, "night_out", "", "base:shops", 22.5)
	var n_day := _share(d, "night_out", "", "base:shops", 13.0)
	_check(n >= 0.45 and n_day < 0.1, "C2 the same street at 22:30 wears a night out's: %.0f%% (45%% or more; %.0f%% by day, under 10%%)" % [n * 100.0, n_day * 100.0])
	var o := _share(d, "office", "", "base:offices", 11.0)
	_check(o >= 0.45, "C2 the offices at 11:00 wear office clothes: %.0f%% (45%% or more)" % (o * 100.0))
	var coats := 0
	var dry_coats := 0
	var rain_shirts: Array = d["outfits"][d["rain"]["outfit"]]["shirt"]
	for who in range(1000, 1400):
		var wet := pick(who, "", "base:shops", 13.0, 0.8)
		var dry := pick(who, "", "base:shops", 13.0, 0.0)
		if rain_shirts.has(wet.get("shirt", "")):
			coats += 1
		if rain_shirts.has(dry.get("shirt", "")):       # (no other outfit's shirts are the rain's colours)
			dry_coats += 1
	var want := float(d["rain"]["share"])
	_check(absf(coats / 400.0 - want) < 0.1 and dry_coats == 0, "C2 in rain (0.8) %.0f%% put a coat on (the share is %.0f%%, within 10 points); in the dry nobody: %d" % [coats / 4.0, want * 100.0, dry_coats])
	var quarryman: Dictionary = {}
	for j in _jobs():
		if str(j.get("name", "")) == "Quarryman":
			quarryman = j
	var start := float(quarryman.get("hours", [7, 16])[0])
	var on_way := outfit_for(d, 1234, "", "base:shops", start - 0.5, quarryman)
	var off := outfit_for(d, 1234, "", "base:shops", 22.5, quarryman)
	_check(on_way == "quarry" and off != "quarry", "C2 a quarryman in the city half an hour before work wears %s (quarry), at 22:30 %s (not quarry)" % [on_way, off])


func _same(_d: Dictionary) -> void:
	var a := pick(4242, "base:quarry_town", "base:stanehollow_shops", 10.0, 0.8)
	var b := pick(4242, "base:quarry_town", "base:stanehollow_shops", 10.0, 0.8)
	_check(a == b and not a.is_empty(), "C3 the same person is dressed the same twice: %s" % str(a))
	var shirts: Dictionary = {}
	for who in range(2000, 2040):
		shirts[pick(who, "", "base:shops", 13.0).get("shirt", "")] = true
	_check(shirts.size() >= 8, "C3 forty shoppers wear %d different shirts (8 or more)" % shirts.size())


# --- C4: the game dresses its walkers (item 166) ---

## The people script's spawn_data, as ambient.gd calls it for a walker put on a shopping street,
## at 13:00, 22:30 and in rain: the colours it gives are counted by the outfit their shirt is from
## (no two outfits share a shirt colour; C1 holds the file, this the game). Then a walker spawned
## from that data wears its colours and its pieces, and keeps them when the rain starts.
## --clothes-break=spawn makes spawn_data dress nobody: C4 must FAIL.
func _in_game(d: Dictionary) -> void:
	Clothes.left_out = OS.get_cmdline_user_args().has("--clothes-break=spawn")
	var folk: Node = Hooks.get_node_or_null("base_people")
	var city: Node = main.city
	var shops := Vector2i(999999, 999999)
	var me: Vector3 = main.local_player().global_position
	for k: Vector2i in city.cells:
		if str(city.cells[k].get("block_id", "")) == "base:shops" and city.districts.at(Vector3(k.x, 0, k.y) * city.cell_size) != "base:quarry_town" \
				and (shops.x == 999999 or Vector2(k).distance_to(Vector2(me.x, me.z) / city.cell_size) < Vector2(shops).distance_to(Vector2(me.x, me.z) / city.cell_size)):
			shops = k
	var at: Vector3 = Vector3(shops.x, 0, shops.y) * float(city.cell_size) + Vector3(3, 1, 3)
	_check(folk != null and shops.x != 999999 and city.cell_of(at) == shops, "C4 the people script is there and the city has a shopping street (%s)" % str(shops))
	if folk == null or shops.x == 999999:
		return
	var night_shirts: Array = d["outfits"]["night_out"]["shirt"]
	var coat_shirts: Array = d["outfits"][d["rain"]["outfit"]]["shirt"]
	var was_hour = Rules.get_value("base:time_of_day", 13.0)
	var was_rule = Rules.get_value(Weather.RULE, 0.0)
	var was_hold = Rules.get_value(Weather.HOLD, 0)
	var shares := {}
	for take in [["night", 22.5, false], ["day", 13.0, false], ["rain", 13.0, true]]:
		Rules.set_value("base:time_of_day", float(take[1]))
		Rules.set_value(Weather.RULE, 1.0 if take[2] else 0.0)
		Rules.set_value(Weather.HOLD, Weather.hold_number("rain") if take[2] else 0)
		var night := 0
		var coats := 0
		var n := 0
		for who in range(3000, 3400):
			var data: Dictionary = folk.spawn_data(who, at)
			var shirt := str((data.get("colors", {}) as Dictionary).get("shirt", ""))
			n += 1
			night += 1 if night_shirts.has(shirt) else 0
			coats += 1 if coat_shirts.has(shirt) else 0
		shares[take[0]] = [night / float(n), coats / float(n)]
	var rain_now := float(Weather.now().get("rain", 0.0))
	_check(shares["night"][0] >= 0.6, "C4 a shopping street at 22:30, dressed by spawn_data: %.0f%% in night clothes (60%% or more)" % (shares["night"][0] * 100.0))
	_check(shares["day"][0] == 0.0 and shares["day"][1] == 0.0, "C4 the same street at 13:00: %.0f%% in night clothes, %.0f%% in coats (none)" % [shares["day"][0] * 100.0, shares["day"][1] * 100.0])
	_check(shares["rain"][1] >= 0.6, "C4 the same street at 13:00 in rain (%.2f): %.0f%% in coats (60%% or more)" % [rain_now, shares["rain"][1] * 100.0])
	# A walker spawned from it wears it: a quarryman at the quarry town at work, with the hat piece if his number gives it.
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value(Weather.RULE, 0.0)
	Rules.set_value(Weather.HOLD, 0)
	var spot: Vector3 = main.ground(me + Vector3(2, 1, 2)) + Vector3.UP * 0.95
	var data: Dictionary = {"id": "base:pedestrian", "xform": Transform3D(Basis(), spot), "path": [spot, spot + Vector3(4, 0, 0)], "transient": true, "armed": false}
	var worn: Dictionary = {}
	var who := 0
	for w in range(5000, 5400):       # (someone given the outfit's hat: the hat's share is the outfit's "pieces")
		worn = Clothes.dress(w, "base:quarry_town", "base:stanehollow_shops", 10.0)
		if not (worn["pieces"] as Dictionary).is_empty():
			who = w
			break
	data.merge({"pick": who, "colors": worn.get("colors", {}), "pieces": worn.get("pieces", {})})
	var body: Node = main.spawn_entity(data)
	await get_tree().physics_frame
	var fig = body.get("figure") if body != null else null
	var want_shirt := Color.from_string(str((worn.get("colors", {}) as Dictionary).get("shirt", "#000001")), Color.BLACK)
	var shirt_of := func() -> Color:
		return fig.roles["shirt"].get_shader_parameter("albedo") if fig != null and fig.roles.has("shirt") else Color(0, 0, 0, 0)
	var first: Color = shirt_of.call()
	var want_pieces: Dictionary = worn.get("pieces", {})
	var kept := true
	for g in want_pieces:
		kept = kept and fig != null and str(fig.look.get(g, "")) == str(want_pieces[g])
	_check(fig != null and first.is_equal_approx(want_shirt) and kept and not want_pieces.is_empty(), "C4 a walker spawned with that data wears its shirt (%s, wanted %s) and its pieces (%s, wanted %s)" % [first.to_html(false), want_shirt.to_html(false), str(fig.look) if fig != null else "-", str(want_pieces)])
	Rules.set_value(Weather.RULE, 1.0)
	Rules.set_value(Weather.HOLD, Weather.hold_number("rain"))
	for i in 30:
		await get_tree().physics_frame
	var after: Color = shirt_of.call()
	_check(fig != null and after.is_equal_approx(first), "C4 the rain starts: the walker already out keeps the shirt it went out in (%s; the coat is for those put out in the rain, the umbrella for the moment)" % after.to_html(false))
	if body != null:
		body.queue_free()
	# The streets themselves: every walker ambient.gd has put out (residents and strangers) came with clothes.
	var walkers: Array = []
	var dressed := 0
	for i in 40:
		walkers = get_tree().get_nodes_in_group("npcs").filter(func(n): return n.has_meta("data") and (n.get_meta("data") as Dictionary).get("transient", false) and (n.get_meta("data") as Dictionary).get("path", []).size() >= 2)
		if walkers.size() >= 8:
			break
		await get_tree().create_timer(0.5).timeout
	for n in walkers:
		dressed += 1 if not (n.get_meta("data").get("colors", {}) as Dictionary).is_empty() else 0
	_check(walkers.size() >= 8 and dressed == walkers.size(), "C4 the walkers on the streets now: %d of %d came with clothes (all, of 8 or more)" % [dressed, walkers.size()])
	Rules.set_value("base:time_of_day", was_hour)
	Rules.set_value(Weather.RULE, was_rule)
	Rules.set_value(Weather.HOLD, was_hold)
	Clothes.left_out = false


# --- the pictures ---

func _pictures() -> void:
	get_window().size = Vector2i(1280, 720)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://" + SHOTS))
	Rules.set_value("base:police", 0)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	var me: Node3D = main.local_player()
	var cam := Camera3D.new()
	cam.fov = 55.0
	add_child(cam)
	var places := [
		["quarry_town_day", Vector3(7150, 0, 5450), "base:quarry_town", "base:stanehollow_shops", 10.0, 0.0],
		["shops_day", Vector3(-350, 0, -750), "", "base:shops", 13.0, 0.0],
		["shops_night", Vector3(-350, 0, -750), "", "base:shops", 22.5, 0.0],
		["shops_rain", Vector3(-350, 0, -750), "", "base:shops", 13.0, 0.8],
	]
	for p in places:
		Rules.set_value("base:time_of_day", float(p[4]))
		Rules.set_value(Weather.RULE, 1.0 if float(p[5]) > 0.0 else 0.0)
		Rules.set_value(Weather.HOLD, Weather.hold_number("rain") if float(p[5]) > 0.0 else 0)
		var at: Vector3 = p[1]
		me.global_position = main.ground(at + Vector3(0, 1, 12)) + Vector3.UP
		main.city.refresh()
		var waited := 0.0
		while waited < 40.0 and not main.city.ground_ready(at):
			await get_tree().create_timer(0.5).timeout
			waited += 0.5
		await get_tree().create_timer(2.0).timeout
		me.global_position = main.ground(at + Vector3(0, 1, 12)) + Vector3.UP
		var crowd: Array = []
		for i in CROWD:
			var who := 5000 + i * 37
			var spot: Vector3 = main.ground(at + Vector3((i % 5) * 1.3 - 2.6, 1, (i / 5) * 1.6 - 1.6)) + Vector3.UP * 0.95
			var body: Node = main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), spot), "path": [spot], "transient": true, "armed": false, "pick": who,
				"colors": pick(who, str(p[2]), str(p[3]), float(p[4]), float(p[5]))})
			if body != null:
				crowd.append(body)
		me.visible = false
		var ground_at: Vector3 = main.ground(at + Vector3(0, 1, 0))
		cam.global_position = ground_at + Vector3(0, 2.2, 8.5)
		cam.look_at(ground_at + Vector3(0, 1.0, 0), Vector3.UP)
		cam.make_current()
		await get_tree().create_timer(3.0).timeout
		await _shot(str(p[0]))
		for b in crowd:
			if is_instance_valid(b):
				b.queue_free()
		me.visible = true
	cam.queue_free()


func _shot(name: String) -> void:
	for i in 6:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var path := "%s/%s.png" % [SHOTS, name]
	get_viewport().get_texture().get_image().save_png("res://" + path)
	print("CLOTHES picture %s" % path)
