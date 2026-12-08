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
##
## Any other number is still a person with a name (a driver put out of a car, an officer),
## but with no address: describe() gives a name, and the job its caller passes in.
##
## The data (mods/base/people/; each file's "about" says more):
##     names.json   "first", "last": lists of names
##     homes.json   "homes": how many people live in a block of each kind; "household"
##     jobs.json    "jobs": name, the kinds of block it is done at, its share, its hours
##     evenings.json "evenings": pastimes, as jobs are: name, the kinds of block (the first
##                  that has one near home wins), share, hours, drinks; one with no "at" is
##                  an evening at home. Work wins where the hours meet.
##     manners.json "manners": name -> how somebody walks and stands for a while (the drunk,
##                  step T6), and "who": whose pastime it follows ("drinks"), in which hours,
##                  and what share of them (by their number: the same half every night). In
##                  a manner's hours, its people are on the streets by their evening's place.
## And from mods/*/hours/people.json (core/hours.gd), "draw": block kind -> a curve, "else"
## for a kind not named: which streets walkers are put on at an hour (Iteration 266, T4).
## The script mod mods/base/scripts/people.gd is what uses this in a game: who is put on
## which street, who is remembered, and what a player is told about them.

const Figure := preload("res://core/figure.gd")
const Hours := preload("res://core/hours.gd")

const FIRST := 1_000_000_000      # numbers from here up are residents
const MOST_IN_A_BLOCK := 99       # a block's places are numbered 0 to 98

static var first_names: Array = []
static var last_names: Array = []
static var homes: Dictionary = {}          # block id -> how many live in one
static var household: Array = [1, 4]
static var jobs: Array = []
static var evenings: Array = []
static var manners: Dictionary = {}        # name -> the manner's data (manners.json)
static var bumps: Dictionary = {}          # walking into people: bumps.json "bumps" (core/npc.gd; a later mod's keys replace base's)
static var manners_ignored := false        # tests only (tools/hours.gd --hours=drunk --hours-nomanner): nobody in a manner, the break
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


## Read the data files and take in the map: `cells` is Vector2i -> {block_id, ...}
## (core/city.gd's `cells`). Everything worked out before is forgotten.
static func learn_map(cells: Dictionary) -> void:
	first_names = []
	last_names = []
	homes = {}
	household = [1, 4]
	jobs = []
	evenings = []
	manners = {}
	bumps = {}
	reach = 6
	var by_name: Dictionary = {}
	var evening_by_name: Dictionary = {}
	for file in Mods.data("people").values():
		first_names.append_array(file.get("first", []))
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
	if first_names.is_empty():
		first_names = ["Somebody"]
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
	# A job whose kinds of block are nowhere on the map waits, given to nobody (item 272): with
	# no map taken in yet (a name asked for early) every job stands.
	_placed_jobs = []
	for job in jobs:
		if placeless_ignored or _by_kind.is_empty() or on_map(job.get("at", [])):
			_placed_jobs.append(job)


## A block's own number: every block of a map of up to 200 by 200 has a different one.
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


## Everything about one person. `job` is used for somebody with no address (an officer's
## file says what they are); a resident's comes from the jobs.
static func describe(who: int, job: String = "") -> Dictionary:
	if _known.has(who):
		return _known[who]
	if first_names.is_empty():
		learn_map({})                    # (asked before any map was taken in: a name, but nobody has an address yet)
	var out := {"who": who, "resident": false, "job": job, "hours": [0, 0], "household": -1, "home_kind": "", "work_kind": "",
		"evening": "", "evening_at": null, "evening_hours": [0, 0], "drinks": false}
	out["first"] = str(first_names[Figure.number_for(who, "first name") % first_names.size()])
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
	out["last"] = str(last_names[Figure.number_for(cell_number(cell) * 977 + int(out["household"]), "last name") % last_names.size()])
	out["name"] = "%s %s" % [out["first"], out["last"]]
	if _job_total > 0:
		var open_jobs := _open_to(_placed_jobs, cell)
		var roll := Figure.number_for(who, "job") % maxi(1, _share_of(open_jobs))
		for j in open_jobs:
			roll -= maxi(0, int(j.get("share", 1)))
			if roll < 0:
				out["job"] = str(j["name"])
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
	_known[who] = out
	return out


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
	if in_hours(d["hours"], hour):
		return d["work"]
	if d["evening_at"] != null and in_hours(d["evening_hours"], hour):
		return d["evening_at"]
	if d["evening_at"] != null and manner(who, hour) != "":
		return d["evening_at"]           # (the drunk, still about the streets by the pub: step T6)
	return d["home"]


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


## One number for the whole census: two machines that work out the same people, with the
## same names, jobs and places, get the same one.
static func fingerprint() -> int:
	var parts_list: PackedStringArray = []
	for who in everyone():
		var d := describe(who)
		parts_list.append("%d %s %s %s %s %s %s" % [who, d["name"], d["job"], d["home"], d["work"], d["evening"], d["evening_at"]])
	return hash("\n".join(parts_list))
