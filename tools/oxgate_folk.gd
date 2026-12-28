extends Node
## Development tool: Oxgate's census, its people as its district's settlers say (item 279).
##     -- --host --oxgatefolk --map=base:region --port=N      (needs no window; under a minute)
##     ... --oxgatefolk-break=plain   no district's "settlers" "people" is read (People.settlers_ignored,
##                                    the state before item 279): every verdict must FAIL
## What the people are held to is read here from the text of mods/base/districts/farm_town.json
## ("settlers", "people"), never asked of core/people.gd; which squares are Oxgate's is the map's.
## Verdicts:
##   X1 homes   the town's row blocks hold the number the file gives each, and the census counts them
##   X2 names   every resident of the town has a first name and a family name from the file's lists,
##              and the city's own people (Stanehollow's) are not all from them
##   X3 trades  every resident of the town has one of the file's jobs, done at a block of its kinds in
##              the town; at least six trades are held; graziers and drovers are up before light (their
##              hours begin before 06:00), and at 05:00 somebody is already at the paddocks
##   X4 nerve   every resident's nerve and temper are in the file's spans (a job's own first): nerve
##              about 0.75 and temper about 0.3 on average, the dealers' temper about 0.5; the spawn data
##              the people script gives each of them carries the same nerve and temper, and a body put
##              on the street with it has that nerve
##   X5 dress   at the sale yard at 09:00 a dealer wears the dealer's colours, a co-op hand the brown
##              overalls; at 20:00 the town wears the file's mix (every shirt is one of its outfits'),
##              most with hats; in the rain they keep their own coats; the city outside dresses as before
## Ends with OXGATEFOLK: PASS or OXGATEFOLK: FAIL.

const People := preload("res://core/people.gd")
const Clothes := preload("res://core/clothes.gd")
const DISTRICT := "base:farm_town"
const EXPECTED := 5

var main: Node
var failed := 0
var said := 0


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	if not ok:
		failed += 1
	print("OXGATEFOLK %s: %s. %s" % [name, "ok" if ok else "FAIL", what])


func _in(span: Variant, v: float) -> bool:
	if span is Array:
		return v >= float(span[0]) - 0.0005 and v <= float(span[1]) + 0.0005
	return absf(float(span) - v) < 0.0005


func run(m: Node) -> void:
	main = m
	var args := Array(OS.get_cmdline_user_args())
	if args.has("--oxgatefolk-break=plain"):
		People.settlers_ignored = true
	get_tree().create_timer(240.0).timeout.connect(func():
		print("OXGATEFOLK: FAIL (timed out)")
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	for rule in ["base:police", "base:traffic", "base:pedestrians"]:
		Rules.set_value(rule, 0)
	var people: Node = Hooks.get_node("base_people")
	people._ready_for = null           # (the census again, with a break's setting in)
	people._census()
	var file: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Mods.dir_of("base").path_join("districts/farm_town.json")))
	var own: Dictionary = file["settlers"]["people"]
	var districts: Object = main.city.districts
	var kind_of := func(c: Variant) -> String:
		return "" if c == null else str(main.city.cells.get(c, {}).get("block_id", ""))

	# X1 homes.
	var want := 0
	var got := 0
	for k: Vector2i in main.city.cells:
		if districts.of_square(k) == DISTRICT:
			var n := int(own["homes"].get(kind_of.call(k), 0))
			want += n
			got += People.residents_of(k)
	var town: Array = []
	var city: Array = []
	for who in People.everyone():
		if districts.of_square(People.describe(who)["home"]) == DISTRICT:
			town.append(who)
		else:
			city.append(who)
	_verdict("X1 homes", want >= 60 and got == want and town.size() == want,
		"the town's squares should hold %d by its file; the census has %d there (%d counted one by one)" % [want, got, town.size()])

	# X2 names.
	var bad_names := 0
	var families := {}
	for who in town:
		var d := People.describe(who)
		families[d["last"]] = true
		if not (own["first"] as Array).has(d["first"]) or not (own["last"] as Array).has(d["last"]):
			bad_names += 1
	var city_other := 0
	for who in city:
		if not (own["last"] as Array).has(People.describe(who)["last"]):
			city_other += 1
	var one: String = People.describe(town[0])["name"] if not town.is_empty() else "nobody"
	# (Item 571: the file's "incomers" share of households came from the region's wider mix, so
	# their names are the city's; looser than before, when every one was from the lists: up to that
	# share and a tenth more. tools/folk_mix.gd holds the share itself.)
	var outside_most := ceili(town.size() * (float(own.get("incomers", 0.0)) + 0.1))
	_verdict("X2 names", not town.is_empty() and bad_names <= outside_most and families.size() >= 5 and city_other > city.size() / 2,
		"%d of %d townsfolk named outside the file's lists (at most %d: its incomers), %d families (%s, for one); %d of %d of the city's people have a name the town's list lacks" % [bad_names, town.size(), outside_most, families.size(), one, city_other, city.size()])

	# X3 trades.
	var jobs := {}
	for j in own["jobs"]:
		jobs[str(j["name"])] = j
	var held := {}
	var bad_jobs := 0
	var early := true
	for who in town:
		var d := People.describe(who)
		var j: Dictionary = jobs.get(str(d["job"]), {})
		held[str(d["job"])] = int(held.get(str(d["job"]), 0)) + 1
		if j.is_empty() or not (j["at"] as Array).has(d["work_kind"]) or districts.of_square(d["work"]) != DISTRICT:
			bad_jobs += 1
		if ["Grazier", "Drover"].has(str(d["job"])) and float(d["hours"][0]) >= 6.0:
			early = false
	var at5 := 0
	for who in town:
		if kind_of.call(People.place(who, 5.0)) == "base:oxgate_paddock":
			at5 += 1
	_verdict("X3 trades", not town.is_empty() and bad_jobs == 0 and held.size() >= 6 and early and at5 > 0,
		"%d townsfolk with a job not the file's or not at its blocks in the town; trades held: %s; %d at the paddocks at 05:00" % [bad_jobs, str(held), at5])

	# X4 nerve and temper.
	var bad_traits := 0
	var nerve_sum := 0.0
	var temper_sum := 0.0
	var dealer_sum := 0.0
	var dealers := 0
	var carried := true
	for who in town:
		var d := People.describe(who)
		var j: Dictionary = jobs.get(str(d["job"]), {})
		if not d.has("nerve") or not d.has("temper") or not _in(j.get("nerve", own["nerve"]), float(d["nerve"])) \
				or not _in(j.get("temper", own["temper"]), float(d["temper"])):
			bad_traits += 1
			continue
		nerve_sum += float(d["nerve"])
		temper_sum += float(d["temper"])
		if str(d["job"]) == "Cattle dealer" or str(d["job"]) == "Auctioneer":
			dealer_sum += float(d["temper"])
			dealers += 1
		var sd: Dictionary = people.spawn_data(who)
		carried = carried and is_equal_approx(float(sd.get("nerve", -1.0)), float(d["nerve"])) and is_equal_approx(float(sd.get("temper", -1.0)), float(d["temper"]))
	var n := maxi(1, town.size() - bad_traits)
	var body_nerve := -1.0
	var want_nerve := -1.0
	if not town.is_empty():
		var who: int = town[0]
		var home: Vector2i = People.describe(who)["home"]
		var where := Vector3(float(home.x) * main.city.cell_size, 400.0, float(home.y) * main.city.cell_size)
		var data := {"id": "base:pedestrian", "xform": Transform3D(Basis(), where), "path": [where], "transient": true}
		data.merge(people.spawn_data(who))
		var body: Node = main.spawn_entity(data)
		await get_tree().physics_frame
		if body != null:
			body_nerve = float(body.get("nerve"))
			want_nerve = float(People.describe(who).get("nerve", -2.0))
			body.queue_free()
	var body_ok := body_nerve >= 0.0 and is_equal_approx(body_nerve, want_nerve)
	_verdict("X4 nerve", not town.is_empty() and bad_traits == 0 and absf(nerve_sum / n - 0.75) < 0.06 and absf(temper_sum / n - 0.3) < 0.08 \
			and dealers > 0 and absf(dealer_sum / maxi(1, dealers) - 0.5) < 0.08 and carried and body_ok,
		"%d out of the file's spans; nerve %.2f and temper %.2f on average, the %d dealers' temper %.2f; spawn data carries them: %s; a body put out has nerve %.3f (wanted %.3f)" % [
			bad_traits, nerve_sum / n, temper_sum / n, dealers, dealer_sum / maxi(1, dealers), carried, body_nerve, want_nerve])

	# X5 dress.
	var outfits: Dictionary = own["outfits"]
	var wears := func(colors: Dictionary, outfit: String) -> bool:
		return colors.has("shirt") and (outfits[outfit]["shirt"] as Array).has(colors["shirt"])
	var by_job := {"Cattle dealer": "dealer", "Silo hand": "coop", "Co-op storeman": "coop"}
	var job_ok := 0
	var job_n := 0
	var mix_ok := 0
	var hats := 0
	var dry := 0
	for who in town:
		var d := People.describe(who)
		var job := {"name": d["job"], "hours": d["hours"]}
		if by_job.has(str(d["job"])):
			job_n += 1
			if wears.call(Clothes.dress(who, DISTRICT, "base:oxgate_sale_yard", 9.0, 0.0, job)["colors"], by_job[str(d["job"])]):
				job_ok += 1
		var evening: Dictionary = Clothes.dress(who, DISTRICT, "base:oxgate_row_a", 20.0, 0.0, job)
		for o in own["mix"]:
			if wears.call(evening["colors"], str(o)):
				mix_ok += 1
				break
		if str(evening["pieces"].get("hair", "")) == "hat":
			hats += 1
		var wet: Dictionary = Clothes.dress(who, DISTRICT, "base:oxgate_row_a", 20.0, 1.0, job)
		if wet["colors"] == evening["colors"]:
			dry += 1
	var plain := 0
	var city_n := mini(200, city.size())
	var all_town_shirts := {}
	for o in outfits:
		for c in outfits[o]["shirt"]:
			all_town_shirts[c] = true
	for i in city_n:
		var c: Dictionary = Clothes.dress(city[i], "", "base:shops", 13.0, 0.0, {})["colors"]
		if not all_town_shirts.has(c.get("shirt", "")):
			plain += 1
	_verdict("X5 dress", job_n > 0 and job_ok == job_n and mix_ok == town.size() and hats > town.size() / 2 and dry == town.size() and plain > city_n * 0.8,
		"at the sale yard at 09:00 %d of %d dealers and co-op hands in their job's colours; at 20:00 %d of %d in the town's mix, %d in hats, %d keep their own coat in the rain; %d of %d of the city's people dressed in none of the town's shirts" % [
			job_ok, job_n, mix_ok, town.size(), hats, dry, plain, city_n])

	if said != EXPECTED:
		print("OXGATEFOLK FAIL: %d verdicts, %d expected" % [said, EXPECTED])
		failed += 1
	print("OXGATEFOLK: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)
