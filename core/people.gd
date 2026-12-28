extends RefCounted
## People who are somebody: a person worked out from a number.
##
## Everybody on foot already has a number ("pick" in their spawn data, core/npc.gd): their
## looks, build, nerve and temper all come from it, the same on every machine. This gives
## the number a meaning. A number from FIRST upwards is a RESIDENT: it says which block
## they live in, which of that block's places is theirs, and which person has had that
## place (the first, or a stranger who moved in after them). From it, and from the data
## files in a mod's people/ folder, come their name, the people they live with, what they
## do with their day and where. Nothing is stored and nobody is worked out until asked
## for, so the whole city has a census without anything being simulated.
##
##     const People := preload("res://core/people.gd")
##     People.learn_map(city.cells)                  once a game, before anything else
##     var who := People.number(Vector2i(3, -2), 4)  the fifth person of that block
##     People.describe(who)    {who, resident, first, last, name, job, hours, home, work,
##                              household, home_kind, work_kind, evening, evening_at,
##                              evening_hours, drinks}
##     People.place(who, 13.5)                       the block they are in at half past one
##     People.draw(kind, 20.0, table)                how much a block of that kind draws walkers
##     People.manner(who, 23.5)                      "drunk", or "" (step T6: a manner, for now)
##     People.everyone()                             every resident's number (the census)
##     People.settled_of(who)                        the district's "settlers" "people" a resident lives by, or {}
##
## Any other number is still a person with a name (a driver put out of a car, an officer),
## but with no address: describe() gives a name, and the job its caller passes in.
##
## The data (mods/base/people/; each file's "about" says more):
##     names.json   "women", "men", "either" (a first name fits the body drawn; a mod's "first" is taken as either), "last"
##     homes.json   "homes": how many people live in a block of each kind; "household"
##     jobs.json    "jobs": name, the kinds of block it is done at, its share, its hours
##     evenings.json "evenings": pastimes, as jobs are: name, the kinds of block (the first
##                  that has one near home wins), share, hours, drinks; one with no "at" is
##                  an evening at home. Work wins where the hours meet.
##     manners.json "manners": name -> how somebody walks and stands for a while (the drunk,
##                  step T6), and "who": whose pastime it follows ("drinks"), in which hours,
##                  and what share of them (by their number: the same half every night). In
##                  a manner's hours, its people are on the streets by their evening's place.
## And from a district's file (mods/*/districts/), "settlers": {"people": {...}} (item 279): the
## people of a town who settled it, read the same way for any district. Its "homes" add to
## homes.json's; its residents take its "first" and "last" names, its "jobs" (each with the
## "outfit" worn to work, core/clothes.gd) in place of jobs.json's, and its "nerve" and "temper"
## (a job's own first), which describe() gives as "nerve" and "temper" for their spawn data.
## And from mods/*/hours/people.json (core/hours.gd), "draw": block kind -> a curve, "else"
## for a kind not named: which streets walkers are put on at an hour (Iteration 266, T4).
## The script mod mods/base/scripts/people.gd is what uses this in a game: who is put on
## which street, who is remembered, and what a player is told about them.

const Figure := preload("res://core/figure.gd")
const Hours := preload("res://core/hours.gd")

const FIRST := 1_000_000_000      # numbers from here up are residents
const MOST_IN_A_BLOCK := 99       # a block's places are numbered 0 to 98

static var first_names: Array = []   # every first name there is (the three lists below and any mod's "first"): who is asked "any names?"
static var women_names: Array = []   # names.json "women": drawn for a design human_rig.reads marks "woman" (item 694)
static var men_names: Array = []
static var either_names: Array = []  # "either", and a mod's single "first" list
static var body_count := 0           # figures/person.json human_rig.count and .reads, to know which design a person is drawn with
static var body_reads: Dictionary = {}
static var name_fit_ignored := false # tests only (tools/name_fit.gd --namefit-break=flat): any name for any body, the state before item 694
static var rosters: Dictionary = {}
static var last_names: Array = []
static var homes: Dictionary = {}          # block id -> how many live in one
static var household: Array = [1, 4]
static var jobs: Array = []
static var evenings: Array = []
static var manners: Dictionary = {}        # name -> the manner's data (manners.json)
static var reactions: Dictionary = {}      # event -> how people answer it: reactions.json "reactions" (core/reactions.gd; a later mod's event replaces base's)
static var poses: Dictionary = {}          # poses any person may take: poses.json "poses" (core/figure.gd shared_poses)
static var bumps: Dictionary = {}          # walking into people: bumps.json "bumps" (core/npc.gd; a later mod's keys replace base's)
static var moods: Dictionary = {}          # mood and bad days: moods.json "moods" (core/mood.gd; see its "about" for how a mod's file folds in)
static var robots: Dictionary = {}         # robots, a kind of person: robots.json "robots" (core/robot.gd; a later mod's keys replace base's, "malfunctions" one by one)
static var traits_conf: Dictionary = {}    # a person's traits: traits.json "traits" (traits(); a later mod's nerve, temper and count replace base's, its pairs are added)
static var traits_break := ""              # tests only (tools/traits.gd): "pairs" draws each side alone (both of a pair can come), "local" draws by this machine's dice
static var body: Dictionary = {}           # health by body part, pain and being downed: body.json "body" (core/body_health.gd; a later mod's keys replace base's)
static var manners_ignored := false       # tests only (tools/hours.gd --hours=drunk --hours-nomanner): nobody in a manner, the break
static var near_ignored := false           # tests only (tools/town_day.gd --townday-break=far): "only_near" ignored, the break
static var placeless_ignored := false     # tests only (tools/megacorp.gd --megacorp-break=placeless): a job with no block on the map is given anyway, the break
static var homes_ignored: Array = []       # tests only (tools/town_day.gd --townday-break=homeless): these kinds have nobody living in them
static var _evening_total := 0
static var reach := 6
static var _job_total := 0
static var _kind_of: Dictionary = {}       # cell -> block id
static var _by_kind: Dictionary = {}       # block id -> its cells, in order
static var _home_cells: Array = []         # cells somebody lives in, in order
static var _households: Dictionary = {}    # cell -> for each place, which household it is in
static var _known: Dictionary = {}         # who -> what describe() worked out
static var _placed_jobs: Array = []        # the jobs with a block of their kinds on this map (item 272)
static var settled: Dictionary = {}        # district id -> its "settlers" "people" (item 279)
static var _settled_jobs: Dictionary = {}  # district id -> its people's jobs with a block on this map
static var _district_of: Dictionary = {}   # cell -> the settled district it is in (only those)
static var settlers_ignored := false       # tests only (tools/oxgate_folk.gd --oxgatefolk-break=plain): no district's people are read, the break


## Read the data files and take in the map: `cells` is Vector2i -> {block_id, ...}
## (core/city.gd's `cells`). Everything worked out before is forgotten. `districts`: the city's
## core/districts.gd (its of_square), or null for the current scene's city's, if there is one.
static func learn_map(cells: Dictionary, districts: Object = null) -> void:
	first_names = []
	women_names = []
	men_names = []
	either_names = []
	body_count = 0
	body_reads = {}
	rosters.clear()
	last_names = []
	homes = {}
	household = [1, 4]
	jobs = []
	evenings = []
	manners = {}
	bumps = {}
	reactions = {}
	poses = {}
	Figure.shared_poses = poses
	moods = {}
	traits_conf = {"pairs": []}
	body = {}
	robots = {}
	reach = 6
	var by_name: Dictionary = {}
	var evening_by_name: Dictionary = {}
	for file in Mods.data("people").values():
		women_names.append_array(file.get("women", []))
		men_names.append_array(file.get("men", []))
		either_names.append_array(file.get("either", []))
		either_names.append_array(file.get("first", []))     # a mod's single list is taken as either
		for key in file.get("rosters", {}):
			rosters[key] = file.rosters[key]
		last_names.append_array(file.get("last", []))
		for kind in file.get("homes", {}):
			homes[str(kind)] = 0 if homes_ignored.has(str(kind)) else clampi(int(file["homes"][kind]), 0, MOST_IN_A_BLOCK)
		if file.get("household") is Array and file["household"].size() >= 2:
			household = [maxi(1, int(file["household"][0])), maxi(1, int(file["household"][1]))]
		reach = int(file.get("reach", reach))
		for job in file.get("jobs", []):
			if job is Dictionary and job.has("name"):
				if by_name.has(str(job["name"])):
					jobs[by_name[str(job["name"])]] = job
				else:
					by_name[str(job["name"])] = jobs.size()
					jobs.append(job)
		if file.get("bumps") is Dictionary:
			bumps.merge(file["bumps"], true)
		if file.get("reactions") is Dictionary:
			reactions.merge(file["reactions"], true)
		if file.get("poses") is Dictionary:
			poses.merge(file["poses"], true)
			Figure.shared_poses = poses
		if file.get("moods") is Dictionary:
			_fold_moods(file["moods"])
		if file.get("body") is Dictionary:
			body.merge(file["body"], true)
		if file.get("traits") is Dictionary:
			for tk in file["traits"]:
				if str(tk) == "pairs" and file["traits"][tk] is Array:
					(traits_conf["pairs"] as Array).append_array(file["traits"][tk])
				else:
					traits_conf[str(tk)] = file["traits"][tk]
		if file.get("robots") is Dictionary:
			var had: Dictionary = robots.get("malfunctions", {}).duplicate()
			robots.merge(file["robots"], true)
			if file["robots"].get("malfunctions") is Dictionary:
				had.merge(file["robots"]["malfunctions"], true)
				robots["malfunctions"] = had
		var m: Variant = file.get("manners", {})
		if m is Dictionary:
			for mname in m:
				if m[mname] is Dictionary:
					manners[str(mname)] = m[mname]      # (a later mod's manner of the same name replaces it)
		for pastime in file.get("evenings", []):
			if pastime is Dictionary and pastime.has("name"):
				if evening_by_name.has(str(pastime["name"])):
					evenings[evening_by_name[str(pastime["name"])]] = pastime
				else:
					evening_by_name[str(pastime["name"])] = evenings.size()
					evenings.append(pastime)
	# A district's own people (item 279): their homes join the rest; which squares are theirs
	# comes from the city's districts.
	settled = {}
	_settled_jobs = {}
	_district_of = {}
	if districts == null:
		var tree := Engine.get_main_loop() as SceneTree
		var city: Variant = tree.current_scene.get("city") if tree != null and tree.current_scene != null else null
		if city is Object and (city as Object).get("districts") != null:
			districts = city.districts
	if not settlers_ignored:
		var files: Dictionary = Mods.data_by_id("districts")
		var ids: Array = files.keys()
		ids.sort()
		for id in ids:
			var s: Variant = files[id].get("settlers", {})
			if s is Dictionary and s.get("people") is Dictionary:
				settled[str(id)] = s["people"]
				var h: Variant = s["people"].get("homes", {})
				if h is Dictionary:
					for kind in h:
						homes[str(kind)] = 0 if homes_ignored.has(str(kind)) else clampi(int(h[kind]), 0, MOST_IN_A_BLOCK)
	var rig: Variant = Mods.data("figures").get("base:person", {}).get("human_rig", {})
	if rig is Dictionary:
		body_count = int(rig.get("count", 0))
		body_reads = rig.get("reads", {})
	first_names = women_names + men_names + either_names
	if first_names.is_empty():
		first_names = ["Somebody"]
		either_names = ["Somebody"]
	if last_names.is_empty():
		last_names = ["Nobody"]
	_job_total = 0
	for job in jobs:
		_job_total += maxi(0, int(job.get("share", 1)))
	_evening_total = 0
	for pastime in evenings:
		_evening_total += maxi(0, int(pastime.get("share", 1)))
	_kind_of = {}
	_by_kind = {}
	_home_cells = []
	_households = {}
	_known = {}
	var keys: Array = cells.keys()
	keys.sort_custom(func(a: Vector2i, b: Vector2i): return a.x < b.x or (a.x == b.x and a.y < b.y))
	for k: Vector2i in keys:
		var kind := str(cells[k].get("block_id", ""))
		_kind_of[k] = kind
		if not _by_kind.has(kind):
			_by_kind[kind] = []
		_by_kind[kind].append(k)
		if int(homes.get(kind, 0)) > 0:
			_home_cells.append(k)
		if districts != null and not settled.is_empty():
			var id := str(districts.of_square(k))
			if settled.has(id):
				_district_of[k] = id
	# A job whose kinds of block are nowhere on the map waits, given to nobody (item 272): with
	# no map taken in yet (a name asked for early) every job stands.
	_placed_jobs = []
	for job in jobs:
		if placeless_ignored or _by_kind.is_empty() or on_map(job.get("at", [])):
			_placed_jobs.append(job)
	for id in settled:
		var mine: Array = []
		for job in settled[id].get("jobs", []):
			if job is Dictionary and job.has("name") and (placeless_ignored or _by_kind.is_empty() or on_map(job.get("at", []))):
				mine.append(job)
		_settled_jobs[id] = mine


## A block's own number: every block of a map of up to 200 by 200 has a different one.
## A mods' "moods" folded into what is there: a key holding an object ("thoughts", "start", ...)
## has its keys replaced one by one; "breaks" are added to, tier by tier; anything else replaces.
static func _fold_moods(m: Dictionary) -> void:
	for key in m:
		if key == "breaks" and m[key] is Dictionary:
			var have: Dictionary = moods.get("breaks", {})
			for tier in m[key]:
				if m[key][tier] is Array:
					have[tier] = (have.get(tier, []) as Array) + (m[key][tier] as Array)
			moods["breaks"] = have
		elif m[key] is Dictionary and moods.get(key) is Dictionary:
			(moods[key] as Dictionary).merge(m[key], true)
		else:
			moods[key] = m[key].duplicate(true) if (m[key] is Dictionary or m[key] is Array) else m[key]


static func cell_number(cell: Vector2i) -> int:
	return (cell.x + 100) * 1000 + (cell.y + 100)


## The number of the person who has place `slot` in the block at `cell`. `gen` 0 is the
## first to have it; whoever moves in after them is 1, and so on.
static func number(cell: Vector2i, slot: int, gen: int = 0) -> int:
	return FIRST + (gen * 1_000_000 + cell_number(cell)) * 100 + slot


## The other way: {cell, slot, gen} for a resident's number, {} for anybody else's.
static func parts(who: int) -> Dictionary:
	if who < FIRST:
		return {}
	var rest := who - FIRST
	var slot := rest % 100
	@warning_ignore("integer_division")
	rest = rest / 100
	var block := rest % 1_000_000
	@warning_ignore("integer_division")
	return {"cell": Vector2i(block / 1000 - 100, block % 1000 - 100), "slot": slot, "gen": rest / 1_000_000}


## A place's own number, whoever has it: for keeping count of who has had it.
static func place_key(cell: Vector2i, slot: int) -> int:
	return cell_number(cell) * 100 + slot


## How many people live in the block at `cell`.
static func residents_of(cell: Vector2i) -> int:
	return int(homes.get(str(_kind_of.get(cell, "")), 0))


## Every block somebody lives in.
static func home_cells() -> Array:
	return _home_cells


## The whole census: every resident's number. `gens` (place_key -> gen) says which places
## a stranger has moved into; a place not in it has its first person.
static func everyone(gens: Dictionary = {}) -> Array:
	var out: Array = []
	for cell: Vector2i in _home_cells:
		for slot in residents_of(cell):
			out.append(number(cell, slot, int(gens.get(place_key(cell, slot), 0))))
	return out


## Which household each of a block's places belongs to: the block is filled address by
## address, each with between household[0] and household[1] people in it.
static func _households_of(cell: Vector2i) -> Array:
	if not _households.has(cell):
		var out: Array = []
		var want := residents_of(cell)
		var address := 0
		var span := maxi(1, int(household[1]) - int(household[0]) + 1)
		while out.size() < want:
			var size := int(household[0]) + Figure.number_for(cell_number(cell) * 131 + address, "household") % span
			for i in size:
				if out.size() < want:
					out.append(address)
			address += 1
		_households[cell] = out
	return _households[cell]


## What the body drawn for `who` reads as: "woman", "man" or "either" (the street design human_rig.install
## picks from the same number, 1 + number_for(who, "street body") % count; human_rig.reads marks each).
static func body_of(who: int) -> String:
	if body_count <= 0:
		return "either"
	return str(body_reads.get("%02d" % (1 + Figure.number_for(who, "street body") % body_count), "either"))


## `who`'s first name: from the list that fits the body they are drawn with, `own` being a district's own
## list if it has one (a name another list marks for the other sex is left out of it).
static func first_of(who: int, own: Array = []) -> String:
	var reads := "either" if name_fit_ignored else body_of(who)
	var pool: Array = []
	if own.is_empty():
		pool = either_names.duplicate()
		if reads != "man":
			pool.append_array(women_names)
		if reads != "woman":
			pool.append_array(men_names)
	else:
		var other: Array = men_names if reads == "woman" else women_names if reads == "man" else []
		for n in own:
			if not other.has(n):
				pool.append(n)
	if pool.is_empty():
		pool = first_names
	return str(pool[Figure.number_for(who, "first name") % pool.size()])


## Select an eligible nonresident at spawn. Keep the same number for
## clothes, cards, dialogue, repeat spawns and lookups that only have an ID.
static func roster_pick(pick: int, roster: String) -> int:
	if first_names.is_empty():
		learn_map({})
	var allowed: Array = rosters.get(roster, [])
	if allowed.is_empty():
		return pick
	var candidate := pick
	for i in 64:
		if candidate > 0 and candidate < FIRST and first_of(candidate) in allowed:
			return candidate
		candidate = 1 + Figure.number_for(pick, roster + str(i)) % (FIRST - 1)
	# A mod can supply a very short list. Use a known match if one exists.
	for who in range(1, 4097):
		if first_of(who) in allowed:
			return who
	return pick


## Everything about one person. `job` is used for somebody with no address (an officer's
## file says what they are); a resident's comes from the jobs.
static func describe(who: int, job: String = "") -> Dictionary:
	if _known.has(who):
		return _known[who]
	if first_names.is_empty():
		learn_map({})                    # (asked before any map was taken in: a name, but nobody has an address yet)
	var out := {"who": who, "resident": false, "job": job, "hours": [0, 0], "household": -1, "home_kind": "", "work_kind": "",
		"evening": "", "evening_at": null, "evening_hours": [0, 0], "drinks": false}
	out["first"] = first_of(who)
	var p := parts(who)
	if p.is_empty() or int(p["slot"]) >= residents_of(p["cell"]):
		out["last"] = str(last_names[Figure.number_for(who, "last name") % last_names.size()])
		out["name"] = "%s %s" % [out["first"], out["last"]]
		return out                       # (not kept: the job is the caller's)
	var cell: Vector2i = p["cell"]
	out["resident"] = true
	out["home"] = cell
	out["work"] = cell
	out["home_kind"] = str(_kind_of.get(cell, ""))
	out["work_kind"] = out["home_kind"]
	out["household"] = int(_households_of(cell)[int(p["slot"])])
	var lasts := last_names
	var job_list: Array = _placed_jobs
	var own: Dictionary = settled.get(_district_of.get(cell, ""), {})
	if not own.is_empty() and is_incomer(own, cell_number(cell) * 977 + int(out["household"])):
		# One household in its "incomers" share (item 571: about one in ten in a town) came from the
		# region's wider mix: the global names and the kind's looks, though they live and work here.
		out["incomer"] = true
		out["district"] = str(_district_of[cell])
		if not (_settled_jobs.get(out["district"], []) as Array).is_empty():
			job_list = _settled_jobs[out["district"]]
	elif not own.is_empty():
		# A settled district's people (item 279): its names, its jobs, its nerve and temper.
		out["district"] = str(_district_of[cell])
		var firsts: Variant = own.get("first", [])
		if firsts is Array and not firsts.is_empty():
			out["first"] = first_of(who, firsts)
		if own.get("last") is Array and not (own["last"] as Array).is_empty():
			lasts = own["last"]
		if not (_settled_jobs.get(out["district"], []) as Array).is_empty():
			job_list = _settled_jobs[out["district"]]
	out["last"] = str(lasts[Figure.number_for(cell_number(cell) * 977 + int(out["household"]), "last name") % lasts.size()])
	out["name"] = "%s %s" % [out["first"], out["last"]]
	if _share_of(job_list) > 0:
		var open_jobs := _open_to(job_list, cell)
		var roll := Figure.number_for(who, "job") % maxi(1, _share_of(open_jobs))
		for j in open_jobs:
			roll -= maxi(0, int(j.get("share", 1)))
			if roll < 0:
				out["job"] = str(j["name"])
				if not own.is_empty():
					out["outfit"] = str(j.get("outfit", ""))
					for quality in ["nerve", "temper"]:
						if j.has(quality):
							out[quality] = _drawn(j[quality], who, quality)
				if j.get("hours") is Array and j["hours"].size() >= 2:
					out["hours"] = [float(j["hours"][0]), float(j["hours"][1])]
				var at: Variant = _workplace(who, cell, j.get("at", []))
				if at != null:
					out["work"] = at
					out["work_kind"] = str(_kind_of.get(at, ""))
				break
	# The evening, from the same number: the same person goes to the same pub every night.
	if _evening_total > 0:
		var open_evenings := _open_to(evenings, cell)
		var roll := Figure.number_for(who, "evening") % maxi(1, _share_of(open_evenings))
		for e in open_evenings:
			roll -= maxi(0, int(e.get("share", 1)))
			if roll < 0:
				out["evening"] = str(e["name"])
				out["drinks"] = bool(e.get("drinks", false))
				if e.get("hours") is Array and e["hours"].size() >= 2:
					out["evening_hours"] = [float(e["hours"][0]), float(e["hours"][1])]
				out["evening_at"] = _first_near(who, cell, e.get("at", []))
				break
	if not own.is_empty():
		for quality in ["nerve", "temper"]:
			if not out.has(quality) and own.has(quality):
				out[quality] = _drawn(own[quality], who, quality)
	_known[who] = out
	return out


## Whether `a` knows `b` (docs/people.md section 3, Job 3): "household" (the same home and household),
## "neighbour" (the same block, another household), "workmate" (the same workplace and a job), or "".
## A pure function of their numbers and the map: the same on every machine, nothing stored.
static func knows(a: int, b: int) -> String:
	if a <= 0 or b <= 0 or a == b:
		return ""
	var da := describe(a)
	var db := describe(b)
	if not bool(da.get("resident", false)) or not bool(db.get("resident", false)):
		return ""
	if da.get("home") == db.get("home"):
		return "household" if int(da.get("household", -1)) == int(db.get("household", -2)) else "neighbour"
	if da.get("work") == db.get("work") and str(da.get("job", "")) != "" and str(db.get("job", "")) != "":
		return "workmate"
	return ""


## Whether two of one force (an officer's file "force") know each other personally (item 656): "workmate"
## when both were drawn to the same watch of it (one of `watches`, by each one's own number, as a
## resident's home and workplace are drawn), or "". Not a resident's tie: officers have no address.
## A pure function of their numbers: the same on every machine, nothing stored.
static func force_knows(a: int, b: int, force: String, watches: int) -> String:
	if a <= 0 or b <= 0 or a == b or force == "" or watches <= 0:
		return ""
	return "workmate" if Figure.number_for(a, force + " watch") % watches == Figure.number_for(b, force + " watch") % watches else ""


## A number from 0 to 1 for a quality: `span` is one number or [least, most], drawn by the person's own number.
static func _drawn(span: Variant, who: int, quality: String) -> float:
	if span is Array and (span as Array).size() >= 2:
		return snappedf(lerpf(float(span[0]), float(span[1]), float(Figure.number_for(who, "settler " + quality) % 1000) / 999.0), 0.001)
	return clampf(float(span), 0.0, 1.0)


## Item 571 (walaby, 2026-12-16: "we're more likely to see racial diversity in the city than the
## countryside"). A settled district's people may give their own "looks" (role -> a list of colours,
## or colour -> weight) in place of the kind's, and an "incomers" share (0 to 1, by household for a
## resident): who is in it comes from the region's wider mix, names and looks. A district without
## "looks" keeps the kind's; without "incomers", nobody is.
static func is_incomer(own: Dictionary, n: int) -> bool:
	return Figure.number_for(absi(n), "incomer") % 1000 < int(clampf(float(own.get("incomers", 0.0)), 0.0, 1.0) * 1000.0)


## One of `list` (an Array, evenly; or a Dictionary of item -> weight) by the number `n`, or "".
static func weighted(list: Variant, n: int, what: String) -> String:
	if list is Array and not (list as Array).is_empty():
		return str(list[Figure.number_for(absi(n), what) % list.size()])
	if list is Dictionary and not (list as Dictionary).is_empty():
		var keys: Array = list.keys()
		keys.sort()
		var total := 0
		for k in keys:
			total += maxi(0, int(list[k]))
		var roll := Figure.number_for(absi(n), what) % maxi(1, total)
		for k in keys:
			roll -= maxi(0, int(list[k]))
			if roll < 0:
				return str(k)
	return ""


## role -> "#rrggbb" from a settled district's own "looks" for the number `n` ({} if it has none).
static func local_looks(own: Dictionary, n: int) -> Dictionary:
	var out := {}
	var looks: Variant = own.get("looks", {})
	if looks is Dictionary:
		for role in looks:
			var c := weighted(looks[role], n, "settled " + str(role))
			if c != "":
				out[str(role)] = c
	return out


## What `who` looks like by birth, for their spawn data's "colors" (item 571): a resident by the
## district they live in, anybody else by `here`, the district they are put on the street in (a
## stranger there is mostly its own). {} keeps the kind's own looks: the region's wider mix.
static func looks_for(who: int, here: String = "") -> Dictionary:
	if who > 0:
		var d := describe(who)
		if bool(d.get("resident", false)):
			if bool(d.get("incomer", false)):
				return {}
			return local_looks(settled.get(str(d.get("district", "")), {}), who)
	var own: Dictionary = settled.get(here, {})
	if own.is_empty() or is_incomer(own, who):
		return {}
	return local_looks(own, who)


## The "settlers" "people" of the district `who` lives in, or {} (a stranger, or a district with none).
static func settled_of(who: int) -> Dictionary:
	return settled.get(str(describe(who).get("district", "")), {})


## The jobs (or pastimes) somebody living at `home` may be given: all of them but those marked
## "only_near" that have no block of their kinds within `reach` of home (the quarry's work and
## the chapel's evening are for the town's own people, not the city's: P35). The others keep
## their shares among themselves.
static func _open_to(list: Array, home: Vector2i) -> Array:
	var out: Array = []
	for item in list:
		if near_ignored or not bool(item.get("only_near", false)) or is_near(item.get("at", []), home):
			out.append(item)
	return out


static func _share_of(list: Array) -> int:
	var total := 0
	for item in list:
		total += maxi(0, int(item.get("share", 1)))
	return total


## Is there a block of one of `kinds` anywhere on the map?
static func on_map(kinds: Variant) -> bool:
	if kinds is Array:
		for kind in kinds:
			if not (_by_kind.get(str(kind), []) as Array).is_empty():
				return true
	return false


## Is there a block of one of `kinds` within `reach` blocks of `home`?
static func is_near(kinds: Array, home: Vector2i) -> bool:
	for kind in kinds:
		for c: Vector2i in _by_kind.get(str(kind), []):
			if maxi(absi(c.x - home.x), absi(c.y - home.y)) <= reach:
				return true
	return false


## One block of the kinds in `kinds` for this person: one of those within `reach` blocks
## of home, or the nearest anywhere if there is none so near. null if the map has none.
static func _workplace(who: int, home: Vector2i, kinds: Array) -> Variant:
	var near: Array = []
	var nearest: Variant = null
	var nearest_d := 1 << 30
	for kind in kinds:
		for c: Vector2i in _by_kind.get(str(kind), []):
			var d := maxi(absi(c.x - home.x), absi(c.y - home.y))
			if d <= reach:
				near.append(c)
			if d < nearest_d:
				nearest_d = d
				nearest = c
	if near.is_empty():
		return nearest
	return near[Figure.number_for(who, "workplace") % near.size()]


## One block for an evening: of the kinds in `kinds`, in order, the first kind that has a
## block within `reach` of home gives it (one of those, by the person's number); with none
## so near, the nearest of any of them anywhere. null if there are no kinds or no such block.
static func _first_near(who: int, home: Vector2i, kinds: Array) -> Variant:
	for kind in kinds:
		var near: Array = []
		for c: Vector2i in _by_kind.get(str(kind), []):
			if maxi(absi(c.x - home.x), absi(c.y - home.y)) <= reach:
				near.append(c)
		if not near.is_empty():
			return near[Figure.number_for(who, "evening place") % near.size()]
	return _workplace(who, home, kinds) if not kinds.is_empty() else null


## How much a block of `kind` draws walkers at `hour`: its curve in `table` (hours/people.json's
## "draw", passed in so a caller reads the file once), "else" for a kind not named, 1 with no
## table. Never below 0.
static func draw(kind: String, hour: float, table: Variant) -> float:
	if not (table is Dictionary):
		return 1.0
	var points: Variant = table.get(kind, table.get("else"))
	if not (points is Array) or points.is_empty():
		return 1.0
	return maxf(0.0, Hours.curve(points, hour))


## Is `hour` (0 to 24) inside hours [from, until]? A pair that runs past midnight is a
## night shift. The same hour twice is never.
static func in_hours(hours: Array, hour: float) -> bool:
	var a := float(hours[0])
	var b := float(hours[1])
	if a < b:
		return hour >= a and hour < b
	return a > b and (hour >= a or hour < b)


## The block a resident is in at `hour`: where they spend their day during their hours, at
## their evening's place during its hours (work wins where the two meet), home otherwise.
## (Vector2i; for somebody with no address, null.)
static func place(who: int, hour: float) -> Variant:
	var d := describe(who)
	if not d["resident"]:
		return null
	return d[place_kind(who, hour)]


## Which of their places `place` gives at `hour`: "work", "evening_at" or "home" (items 608, 610:
## somebody on the way to it, and arriving there). "" for somebody with no address.
static func place_kind(who: int, hour: float) -> String:
	var d := describe(who)
	if not d["resident"]:
		return ""
	if in_hours(d["hours"], hour):
		return "work"
	if d["evening_at"] != null and in_hours(d["evening_hours"], hour):
		return "evening_at"
	if d["evening_at"] != null and manner(who, hour) != "":
		return "evening_at"              # (the drunk, still about the streets by the pub: step T6)
	return "home"


## The manner somebody is in at `hour` (manners.json), or "": a resident whose pastime matches
## a manner's "who" ("drinks"), inside its hours, and in its share by their own number (the same
## people every night). The rule base:town_hours off: nobody. The names are taken in order.
static func manner(who: int, hour: float) -> String:
	if manners.is_empty() or manners_ignored or not Hours.keeps():
		return ""
	var d := describe(who)
	if not d["resident"]:
		return ""
	var names: Array = manners.keys()
	names.sort()
	for mname in names:
		var w: Variant = manners[mname].get("who", {})
		if not (w is Dictionary):
			continue
		if bool(w.get("drinks", false)) and not bool(d["drinks"]):
			continue
		var span: Variant = w.get("hours", [])
		if not (span is Array) or span.size() < 2 or not in_hours([fposmod(float(span[0]), 24.0), fposmod(float(span[1]), 24.0)], fposmod(hour, 24.0)):
			continue
		if Figure.number_for(who, "manner " + str(mname)) % 1000 < int(clampf(float(w.get("share", 1.0)), 0.0, 1.0) * 1000.0):
			return str(mname)
	return ""


## A person's traits (docs/people.md section 13, part A; mods/base/people/traits.json): words for
## the `trait` condition. The number pairs are read off `nerve` and `temper` (the body's own, which
## a manner moves; less than 0: describe()'s, if it has one, else that pair says nothing), so a word
## never contradicts its number; then 0 to 2 flavour traits drawn from `who`, each from a different
## pair and one side of it. A pure function: the same on every machine, nothing kept, nothing sent.
static func traits(who: int, nerve: float = -1.0, temper: float = -1.0) -> Array:
	if first_names.is_empty():
		learn_map({})
	var out: Array = []
	var d: Dictionary = describe(who) if (nerve < 0.0 or temper < 0.0) else {}
	for quality in ["nerve", "temper"]:
		var span: Variant = traits_conf.get(quality)
		var v: float = nerve if quality == "nerve" else temper
		if v < 0.0:
			v = float(d.get(quality, -1.0))
		if not span is Dictionary or v < 0.0:
			continue
		if v < float(span.get("below", 0.0)):
			out.append(str(span.get("low", "")))
		elif v >= float(span.get("from", 2.0)):
			out.append(str(span.get("high", "")))
	var pairs: Array = (traits_conf.get("pairs", []) as Array).filter(func(p): return p is Array and (p as Array).size() >= 2)
	var weights: Array = traits_conf.get("count", [1]) if traits_conf.get("count") is Array else [1]
	var total := 0
	for w in weights:
		total += maxi(0, int(w))
	var roll := _trait_number(who, "traits") % maxi(1, total)
	var n := 0
	for i in weights.size():
		roll -= maxi(0, int(weights[i]))
		if roll < 0:
			n = i
			break
	var left: Array = range(pairs.size())
	for k in mini(n, pairs.size()):
		var at := int(left.pop_at(_trait_number(who, "trait pair %d" % k) % left.size()))
		var side := _trait_number(who, ("trait side %d" % at) if traits_break != "pairs" else ("trait side %d %d" % [at, k])) % 2
		out.append(str(pairs[at][side]))
		if traits_break == "pairs":
			left.append(at)              # (the break: a pair can be drawn again, its other side with it)
	return out


static func _trait_number(who: int, what: String) -> int:
	return randi() if traits_break == "local" else Figure.number_for(who, what)


## One number for the whole census: two machines that work out the same people, with the
## same names, jobs and places, get the same one.
static func fingerprint() -> int:
	var parts_list: PackedStringArray = []
	for who in everyone():
		var d := describe(who)
		parts_list.append("%d %s %s %s %s %s %s" % [who, d["name"], d["job"], d["home"], d["work"], d["evening"], d["evening_at"]])
	return hash("\n".join(parts_list))
