extends Node
## Development tool: Megacorp as data and the people who work for it (item 272). The blocks and
## their look are the PC's (tools/megacorp.gd, item 271); this is the brand's loader and the jobs.
##     -- --host --megacorpjobs --port=N                  the city map: no tower, no store (yet)
##     -- --host --megacorpjobs --map=base:region ...     the region: one of each (Windows 163)
##     ... --megacorpjobs-break=placeless   a job with no block on the map is given anyway
##                                          (People.placeless_ignored, the state before item 272):
##                                          on the city map M3 must FAIL
##     ... --megacorpjobs-break=nojobs      the company jobs are taken out of the census after it is
##                                          read (as if jobs.json had none): M3 on the region and M4 must FAIL
## What the checks hold to is worked out from the text of the data files (brands/megacorp.json,
## people/jobs.json, people/homes.json) and the map's cells, never asked of the code under test.
##   M1 brand    the brand as core/brands.gd reads it: its name, its mark an M in a circle, its colours as
##               the file has them, Mega Mart its first company (by id and by name), the store's block
##               kind Mega Mart's; a mod's file over it renames Mega Mart and adds a company and keeps
##               the mark and the colours it does not name (Brands.merge)
##   M2 jobs     jobs.json has jobs with each company at that company's blocks, each company's shares
##               together at least the biggest other job's; Mega Mart has a job running past 22:00
##   M3 the map  the census on the map as it is counts every home's people (homes.json and the cells
##               say how many), nobody anywhere works at a kind of block their job does not name, and
##               for each company: with no block of its on the map nobody holds its jobs; with one,
##               at least five do (a big employer), every one of them working there
##   M4 more     the same census with some offices made towers and some shops made stores (a copy of
##               the cells): Megacorp and Mega Mart are the city's two biggest employers, every one of
##               theirs works at their own kind of block, the office workers are at the tower at 10:00
##               and gone at 03:00, the late tills at the store at 21:00
## Ends with MEGACORPJOBS: PASS or MEGACORPJOBS: FAIL.

const People := preload("res://core/people.gd")
const Brands := preload("res://core/brands.gd")

var main: Node
var failed := 0
var said := 0
var nojobs := false


func _verdict(name: String, ok: bool, what: String) -> void:
	said += 1
	if not ok:
		failed += 1
	print("MEGACORPJOBS %s: %s. %s" % [name, "ok" if ok else "FAIL", what])


func _text(rel: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string(Mods.dir_of("base").path_join(rel)))


## The break: the company jobs taken out of the census as read.
func _strip() -> void:
	if nojobs:
		People._placed_jobs = People._placed_jobs.filter(func(j): return not (j as Dictionary).has("company"))
		People._known = {}


func run(m: Node) -> void:
	main = m
	var args := Array(OS.get_cmdline_user_args())
	nojobs = args.has("--megacorpjobs-break=nojobs")
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	Rules.set_value("base:police", 0)
	Rules.set_value("base:traffic", 0)
	Rules.set_value("base:pedestrians", 0)
	var brand_text: Dictionary = _text("brands/megacorp.json")
	var jobs_text: Array = (_text("people/jobs.json") as Dictionary).get("jobs", [])
	var kind_of_company := {}           # company id -> its first block kind, from the brand's text
	for c: Dictionary in brand_text.get("companies", []):
		var blocks := Array(c.get("blocks", []))         # a company with no block of its own (the property arm) has []
		kind_of_company[str(c["id"])] = str(blocks[0]) if not blocks.is_empty() else ""
	var company_of_job := {}            # job name -> company id, from jobs.json's text
	var at_of := {}
	for j: Dictionary in jobs_text:
		at_of[str(j["name"])] = Array(j.get("at", []))
		if j.has("company"):
			company_of_job[str(j["name"])] = str(j["company"])
	var TOWER := str(kind_of_company.get("megacorp", "?"))
	var STORE := str(kind_of_company.get("mega_mart", "?"))

	# M1: the brand.
	Brands.forget()
	var b := Brands.brand("megacorp")
	var mart := Brands.company("mega_mart")
	var comps: Array = b.get("companies", [])
	var first := str(comps[0].get("name", "")) if not comps.is_empty() else ""
	var colours_ok: bool = not brand_text.get("colors", {}).is_empty()
	for role in brand_text.get("colors", {}):
		colours_ok = colours_ok and str(b.get("colors", {}).get(role, "")) == str(brand_text["colors"][role]) and Color.html_is_valid(str(brand_text["colors"][role]))
	var role0: String = brand_text.get("colors", {"x": ""}).keys()[0]
	var modded := Brands.merge([["megacorp", brand_text], ["megacorp", {"colors": {"extra": "#000000"}, "companies": [{"id": "mega_mart", "name": "Giga Mart"}, {"id": "mega_motors", "name": "Mega Motors", "blocks": ["base:depot"]}]}]])
	var mm: Dictionary = modded.get("megacorp", {})
	var mc: Array = mm.get("companies", [])
	var mod_ok: bool = mc.size() == comps.size() + 1 and str(mc[0].get("name", "")) == "Giga Mart" and Array(mc[0].get("blocks", [])).has(STORE) \
		and str(mc[-1].get("name", "")) == "Mega Motors" and str(mm.get("mark", "")) == str(brand_text.get("mark", "")) \
		and str(mm.get("colors", {}).get(role0, "")) == str(brand_text["colors"].get(role0, "-")) and mm.get("colors", {}).has("extra")
	var mark := str(b.get("mark", ""))
	_verdict("M1 brand", str(b.get("name", "")) == str(brand_text.get("name", "-")) and mark.contains("M") and mark.contains("circle") and colours_ok \
		and first == "Mega Mart" and str(mart.get("brand", "")) == "megacorp" and Brands.company("Mega Mart").get("id", "") == "mega_mart" and Brands.of_kind(STORE).get("id", "") == "mega_mart",
		"name %s, mark %s, colours %s (%s), first company %s, Mega Mart's brand %s, %s's company %s" % [b.get("name", "?"), mark, b.get("colors", {}), "as the file" if colours_ok else "NOT as the file", first, mart.get("brand", "?"), STORE, Brands.of_kind(STORE).get("name", "none")])
	_verdict("M1b a mod over it", mod_ok, "a second file renames Mega Mart and adds Mega Motors and a colour: %s companies %s, mark %s, colours %s" % [mc.size(), mc.map(func(c): return c.get("name", "?")), mm.get("mark", "?"), mm.get("colors", {})])

	# M2: the jobs' data.
	var shares := {}
	var biggest_other := 0
	var late := false
	var misplaced: Array = []
	for j: Dictionary in jobs_text:
		if not j.has("company"):
			biggest_other = maxi(biggest_other, int(j.get("share", 1)))
			continue
		var c := str(j["company"])
		if not Array(j.get("at", [])).has(kind_of_company.get(c, "-")):
			misplaced.append(j["name"])
		shares[c] = int(shares.get(c, 0)) + int(j.get("share", 1))
		if c == "mega_mart" and j.get("hours") is Array:
			var h: Array = j["hours"]
			late = late or float(h[1]) > 22.0 or float(h[1]) < float(h[0])
	_verdict("M2 jobs", int(shares.get("megacorp", 0)) >= biggest_other and int(shares.get("mega_mart", 0)) >= biggest_other and late and misplaced.is_empty(),
		"the companies' shares %s, the biggest other job %d; Mega Mart open late: %s; jobs not at their company's blocks: %s" % [shares, biggest_other, late, misplaced])

	# M3: the map as it is.
	if args.has("--megacorpjobs-break=placeless"):
		People.placeless_ignored = true
	var people: Node = Hooks.get_node("base_people")
	people._ready_for = null
	people._census()
	_strip()
	var cells: Dictionary = main.city.cells
	var on_map := {}
	for k in cells:
		on_map[str(cells[k].get("block_id", ""))] = true
	var all: Array = People.everyone()
	var homes_text: Dictionary = ((_text("people/homes.json") as Dictionary).get("homes", {}) as Dictionary).duplicate()
	for file in DirAccess.get_files_at(Mods.dir_of("base").path_join("districts")):    # (a district's settlers' homes join homes.json's: item 279)
		if not file.ends_with(".json"):
			continue
		var d: Variant = _text("districts/" + file)
		if d is Dictionary and (d as Dictionary).get("settlers", {}).get("people", {}).get("homes") is Dictionary:
			homes_text.merge(d["settlers"]["people"]["homes"], true)
	var by_text := 0
	for k in cells:
		by_text += int(homes_text.get(str(cells[k].get("block_id", "")), 0))
	var holders := {}
	var there := {}
	var nowhere: Array = []
	for who in all:
		var d := People.describe(who)
		var job := str(d["job"])
		if company_of_job.has(job):
			var c: String = company_of_job[job]
			holders[c] = int(holders.get(c, 0)) + 1
			if str(d["work_kind"]) == kind_of_company.get(c, "-"):
				there[c] = int(there.get(c, 0)) + 1
		if job != "" and at_of.has(job) and not (at_of[job] as Array).has(str(d["work_kind"])):
			if nowhere.size() < 3:
				nowhere.append("%s, %s, works at %s" % [d["name"], job, d["work_kind"]])
			else:
				nowhere.append(null)
	var each_ok := true
	var said_each: Array = []
	for c in kind_of_company:
		var present := on_map.has(kind_of_company[c])
		var n := int(holders.get(c, 0))
		each_ok = each_ok and (n >= 5 and int(there.get(c, 0)) == n if present else n == 0)
		said_each.append("%s: %s on the map, %d hold its jobs, %d of them working there" % [c, "its block" if present else "no block", n, int(there.get(c, 0))])
	_verdict("M3 the map", each_ok and nowhere.is_empty() and all.size() == by_text and by_text > 0,
		"the census counts %d (homes.json and the map say %d); %d work at a kind their job does not name%s; %s" % [all.size(), by_text, nowhere.size(), (" (" + str(nowhere.filter(func(x): return x != null)) + ")") if not nowhere.is_empty() else "", "; ".join(said_each)])
	People.placeless_ignored = false

	# M4: more towers and stores (a copy of the cells): offices made towers, shops and retail made stores.
	var fake := {}
	var keys: Array = cells.keys()
	keys.sort_custom(func(a: Vector2i, c: Vector2i): return a.x < c.x or (a.x == c.x and a.y < c.y))
	var made := {TOWER: 0, STORE: 0}
	var seen := {"base:offices": 0, "base:retail": 0, "base:shops": 0}
	for k: Vector2i in keys:
		var cell: Dictionary = (cells[k] as Dictionary).duplicate()
		var kind := str(cell.get("block_id", ""))
		if seen.has(kind):
			seen[kind] += 1
			if kind == "base:offices" and seen[kind] % 6 == 0:
				cell["block_id"] = TOWER
			elif kind != "base:offices" and seen[kind] % 8 == 0:
				cell["block_id"] = STORE
		var now := str(cell.get("block_id", ""))
		if made.has(now):
			made[now] += 1
		fake[k] = cell
	People.learn_map(fake)
	_strip()
	var counts := {}
	var wrong := 0
	var missing_10 := 0
	var late_there := 0
	var office_at_3 := 0
	for who in People.everyone():
		var d := People.describe(who)
		var job := str(d["job"])
		var comp := str(company_of_job.get(job, ""))
		var key := comp if comp != "" else job
		counts[key] = int(counts.get(key, 0)) + 1
		if comp == "":
			continue
		if str(d["work_kind"]) != kind_of_company.get(comp, "-"):
			wrong += 1
		if job == "Megacorp office worker":
			if str(fake.get(People.place(who, 10.0), {}).get("block_id", "")) != TOWER:
				missing_10 += 1
			if str(fake.get(People.place(who, 3.0), {}).get("block_id", "")) == TOWER:
				office_at_3 += 1
		if job == "Mega Mart late tills" and str(fake.get(People.place(who, 21.0), {}).get("block_id", "")) == STORE:
			late_there += 1
	var ranked: Array = counts.keys()
	ranked.sort_custom(func(a, c): return int(counts[a]) > int(counts[c]))
	var top2: Array = ranked.slice(0, 2)
	_verdict("M4 more", made[TOWER] > 1 and made[STORE] > 1 and top2.has("megacorp") and top2.has("mega_mart") and wrong == 0 and missing_10 == 0 and late_there > 0 and office_at_3 == 0,
		"%d towers and %d stores in all; the biggest employers %s; %d of theirs work at another kind; %d office workers not at the tower at 10:00, %d there at 03:00; %d late tills at the store at 21:00" % [made[TOWER], made[STORE], ranked.slice(0, 4).map(func(x): return "%s %d" % [x, counts[x]]), wrong, missing_10, office_at_3, late_there])
	people._ready_for = null
	people._census()                     # (the real map's census again)

	print("MEGACORPJOBS: %s (%d of %d verdicts failed)" % ["PASS" if failed == 0 and said == 5 else "FAIL", failed, said])
	get_tree().quit(0)
