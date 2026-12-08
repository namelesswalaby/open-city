extends RefCounted
## What a person on foot wears, by place, hour, job and weather (item 166; the PC's Windows 122).
## The data is mods/base/people/clothes.json (its "about" says the form). Static, the same answer
## on every machine for the same person: the host works it out once, when it puts a walker on the
## street (mods/base/scripts/people.gd spawn_data), and the spawn data carries it to every guest.
##
## dress(who, district, place, hour, rain, job) -> {"colors": {role: "#rrggbb"}, "pieces": {group: piece}}
##   colors: core/npc.gd wears them over the kind's own; pieces: core/figure.gd's "look" (a hat).
## pick(...) is dress()["colors"] (what tools/clothes.gd checks and photographs).
##
## A walker already out does not put a coat on when the rain starts: they dressed for the weather
## they went out in, and the umbrella (core/npc.gd, worked out every moment) is what the moment
## changes. Walkers come and go, so the street is in coats within a few minutes of the rain.

const Figure := preload("res://core/figure.gd")
const People := preload("res://core/people.gd")
const ROLES := ["shirt", "trousers", "shoes", "hat", "hair", "skin"]

static var ignore_place := false     # tests only (tools/clothes.gd --clothes-break=place): the place is not looked at
static var left_out := false         # tests only (--clothes-break=spawn): spawn_data dresses nobody (the in-game check must FAIL)


## The clothes file as the mods leave it (a later mod's keys replace the earlier's, whole).
static func data() -> Dictionary:
	var out: Dictionary = {}
	for file in Mods.data("people").values():
		if file is Dictionary and file.has("outfits"):
			for key in file:
				out[key] = file[key]
	return out


static func _in_hours(span, hour: float) -> bool:
	if not span is Array or span.size() < 2:
		return true
	var a := float(span[0])
	var b := float(span[1])
	return (hour >= a and hour < b) if a <= b else (hour >= a or hour < b)


## The spread for a place and hour: the first whose every condition holds.
static func spread_for(d: Dictionary, district: String, place: String, hour: float) -> Dictionary:
	for s in d.get("spreads", []):
		if not s is Dictionary:
			continue
		if s.has("districts") and (ignore_place or not (s["districts"] as Array).has(district)):
			continue
		if s.has("places") and (ignore_place or not (s["places"] as Array).has(place)):
			continue
		if s.has("hours") and not _in_hours(s["hours"], hour):
			continue
		return s
	return {}


## The outfit a person wears: their job's near its hours, else one from the spread by their number.
static func outfit_for(d: Dictionary, who: int, district: String, place: String, hour: float, job: Dictionary = {}) -> String:
	var by_job: Dictionary = d.get("by_job", {})
	if not job.is_empty() and by_job.has(str(job.get("name", ""))):
		var h: Array = job.get("hours", [0, 0])
		var from := fposmod(float(h[0]) - float(d.get("job_early", 1.0)), 24.0)
		var until := fposmod(float(h[1]) + float(d.get("job_late", 1.0)), 24.0)
		if _in_hours([from, until], hour):
			return str(by_job[str(job["name"])])
	var mix: Dictionary = spread_for(d, district, place, hour).get("mix", {})
	var total := 0.0
	for o in mix:
		total += maxf(0.0, float(mix[o]))
	if total <= 0.0:
		return ""
	var roll := float(Figure.number_for(who, "outfit") % 10000) / 10000.0 * total
	for o in mix:
		roll -= maxf(0.0, float(mix[o]))
		if roll < 0.0:
			return str(o)
	return str(mix.keys()[-1])


## Is this person in the rain's outfit at this rain? (By their number: the same people each wet day.)
static func in_coat(d: Dictionary, who: int, rain: float) -> bool:
	var r: Dictionary = d.get("rain", {})
	return not r.is_empty() and rain >= float(r.get("from", 0.3)) \
		and float(Figure.number_for(who, "coat") % 1000) / 1000.0 < float(r.get("share", 0.0))


## A district's own people dress by its "settlers" "people" (item 279; core/people.gd): its "outfits",
## the job's "outfit" near its hours as by_job is, its "mix" the rest of the time; the rain's coat on top.
static func dress(who: int, district: String, place: String, hour: float, rain: float = 0.0, job: Dictionary = {}) -> Dictionary:
	var d := data()
	var outfits: Dictionary = d.get("outfits", {})
	var out := {"colors": {}, "pieces": {}}
	var own: Dictionary = People.settled.get(district, {})
	if own.get("outfits") is Dictionary and not (own["outfits"] as Dictionary).is_empty():
		var by_job := {}
		for j in own.get("jobs", []):
			if j is Dictionary and j.has("outfit"):
				by_job[str(j.get("name", ""))] = str(j["outfit"])
		var theirs := {"by_job": by_job, "job_early": d.get("job_early", 1.0), "job_late": d.get("job_late", 1.0),
			"spreads": [{"mix": own.get("mix", {})}]}
		_wear(out, own["outfits"].get(outfit_for(theirs, who, district, place, hour, job), {}), who)
		if in_coat(d, who, rain) and not bool(own.get("own_coats", true)):
			_wear(out, outfits.get(str(d["rain"].get("outfit", "")), {}), who)
		return out
	_wear(out, outfits.get(outfit_for(d, who, district, place, hour, job), {}), who)
	if in_coat(d, who, rain):
		_wear(out, outfits.get(str(d["rain"].get("outfit", "")), {}), who)
	return out


## role -> "#rrggbb" for a person (the spawn data's "colors"); roles left out keep the kind's own.
static func pick(who: int, district: String, place: String, hour: float, rain: float = 0.0, job: Dictionary = {}) -> Dictionary:
	return dress(who, district, place, hour, rain, job)["colors"]


static func _wear(out: Dictionary, outfit: Dictionary, who: int) -> void:
	for role in outfit:
		if ROLES.has(role) and outfit[role] is Array and not (outfit[role] as Array).is_empty():
			var list: Array = outfit[role]
			out["colors"][role] = str(list[Figure.number_for(who, "wears " + str(role)) % list.size()])
	# "pieces": group -> [piece, share]: that share of the outfit's wearers (by number) get the piece.
	var pieces: Variant = outfit.get("pieces", {})
	if pieces is Dictionary:
		for group in pieces:
			var p: Variant = pieces[group]
			if p is Array and p.size() >= 2 and float(Figure.number_for(who, "piece " + str(group)) % 1000) / 1000.0 < float(p[1]):
				out["pieces"][str(group)] = str(p[0])
