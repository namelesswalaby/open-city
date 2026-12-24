extends RefCounted
## Districts: which part of the city a square belongs to, and the look its ways wear there
## (DEVLOG, Windows 57, Part 4; read by the Mac from Iteration 185).
##
## The map says which district each square is in, shaped like its "grid", one letter a square:
##     "districts": { "origin": [-12, -8],
##                    "legend": { "a": "base:downtown", "b": "base:industry" },
##                    "rows": [ "..aab..", ".aabb.." ] }
## `.` (or a space, or a letter the legend lacks) is no district: open country, drawn as today.
## A single square may be its own district (a village core, a cleared corner).
##
## A district is a file, mods/<mod>/districts/<name>.json (its id "<mod>:<name>"; a file that
## sets "id" replaces that district whole, as with spawnable things). The whole form is in
## Windows 57, Part 4 (b); this reads "year" and "ways" so far:
##     { "year": 1880, "ways": { "street": "street_setts", "main_street": "main_street_setts" }, ... }
##
## The rules (Part 4 (c)):
##   1. A way's piece of kind k in district d is drawn with the look d.ways[k], or k itself
##      when d has no entry, or when the look it names is not installed (a warning, once).
##      motorway, ramp and country never take a district's look.
##   2. A piece between two districts wears the older one's look: the lower "year", and on a
##      tie the id first in the alphabet. "Between" is measured, not guessed: the squares
##      just past each edge of the piece, at its middle (REACH beyond its lanes).
##   6. Every machine chooses the same: everything here comes from the map, the district
##      files and the piece's own numbers. Nothing is sent to a guest.
##   7. A town is a district, with a file like any other: nothing here tells them apart.
## Rules 3, 4 and 5 (a block's facades, colours, floors and wear) are dress() below (Part 9's
## step 9, Iteration 252): core/city.gd hands each square's block to it once the districts are
## read, before anything is built, so the far view, the kept city's stamps and every machine
## see the same dressed block.

const BuildingDetail := preload("res://core/building_detail.gd")

const NEVER := ["motorway", "ramp", "country"]   # rule 1: kinds that keep their own look everywhere
const REACH := 2.0          # metres past a piece's lanes where its two sides are looked at (rule 2)

var cell_size := 100.0
var defs: Dictionary = {}        # id -> the district's file
var _of: Dictionary = {}         # Vector2i -> district id (squares with none are not listed)
var _has_look: Callable          # (look name) -> bool: is that look installed
var _warned: Dictionary = {}
var fault_younger := false       # --districtlook-fault: rule 2 backwards, so the check can be seen to fail
var faults: Array = []           # what the map or the files got wrong, for the city to warn about
var fault_dress := false         # --dress-fault: the dress forgets the square, so every square of a block and district looks alike and a guest's choice can be seen to differ
var mix_default: Dictionary = {}  # the map's "street_mix", the fill a block with none of its own takes
var has_thing: Callable          # (street thing id) -> bool: is it installed (the city passes Mods.data("street")'s); unset: every one is


## map_part: the map's "districts" (or {}); files: Mods.data_by_id("districts");
## has_look: is a ways look of this name installed (the city passes core/ways.gd's).
func setup(map_part, files: Dictionary, size: float, has_look: Callable) -> void:
	cell_size = size
	defs = files
	_has_look = has_look
	_of.clear()
	faults.clear()
	if not (map_part is Dictionary):
		return
	var legend: Dictionary = map_part.get("legend", {})
	var o: Array = map_part.get("origin", [0, 0])
	var rows: Array = map_part.get("rows", [])
	for j in rows.size():
		var row := str(rows[j])
		for i in row.length():
			var ch := row[i]
			if ch == "." or ch == " ":
				continue
			if not legend.has(ch):
				_fault("the districts' rows use '%s', which is not in their legend" % ch)
				continue
			var id := str(legend[ch])
			if not defs.has(id):
				_fault("district '%s' is not installed" % id)
				continue
			_of[Vector2i(int(o[0]) + i, int(o[1]) + j)] = id


func _fault(text: String) -> void:
	if not faults.has(text):
		faults.append(text)


## How many squares lie in a district.
func count() -> int:
	return _of.size()


## The district a square is in, or "" for none.
func of_square(k: Vector2i) -> String:
	return str(_of.get(k, ""))


## What a square's street and buildings read of its district (core/baked.gd stamps a kept square with it):
## its name, and of its file the year and the looks (rules 1 and 2) and whose names its shops bear
## (core/shopfront.gd). Its block's dress is in the block, which is stamped by itself.
func part_of(k: Vector2i) -> Array:
	var id := of_square(k)
	if id == "":
		return []
	var def: Dictionary = defs.get(id, {})
	var settlers = def.get("settlers")
	var people = (settlers as Dictionary).get("people") if settlers is Dictionary else null
	return [id, def.get("year", 0), def.get("ways", {}), (people as Dictionary).get("last") if people is Dictionary else null]


## The district a place in the world is in, or "".
func at(pos: Vector3) -> String:
	return of_square(Vector2i(roundi(pos.x / cell_size), roundi(pos.z / cell_size)))


## Which of two districts is the older (rule 2): the lower year, a tie to the id first in the
## alphabet. "" loses to any district.
func older(a: String, b: String) -> String:
	if a == "" or a == b:
		return b
	if b == "":
		return a
	var ya := float((defs.get(a, {}) as Dictionary).get("year", 0))
	var yb := float((defs.get(b, {}) as Dictionary).get("year", 0))
	var first := a if (ya < yb or (ya == yb and a < b)) else b
	if fault_younger:
		return b if first == a else a
	return first


## The districts on a piece's two sides, at its middle (one entry when both sides agree,
## none in open country). A piece is a dictionary from core/ways.gd's strips().
func beside(piece: Dictionary) -> Array:
	var line: PackedVector3Array = piece["line"]
	var across: PackedVector3Array = piece["across"]
	var mid := (line[0] + line[1]) * 0.5
	var side := (across[0] + across[1]) * 0.5
	side.y = 0.0
	if side.length() < 0.001:
		return [at(mid)] if at(mid) != "" else []
	side = side.normalized() * (float(piece.get("width", 0.0)) * 0.5 + REACH)
	var out: Array = []
	for d in [at(mid - side), at(mid + side)]:
		if d != "" and not out.has(d):
			out.append(d)
	return out


## The district a piece is drawn as (rule 2 over its sides), or "".
func district_of(piece: Dictionary) -> String:
	var got := ""
	for d: String in beside(piece):
		got = older(got, d)
	return got


## The name of the look a piece is drawn with (rules 1 and 2): what its district gives its
## kind, else the kind itself.
func look_name(piece: Dictionary) -> String:
	var kind := str(piece["kind"])
	var own := own_look(piece)
	if own != "":
		return own
	if NEVER.has(kind) or _of.is_empty():
		return kind
	var d := district_of(piece)
	if d == "":
		return kind
	var given = ((defs.get(d, {}) as Dictionary).get("ways", {}) as Dictionary).get(kind)
	if given == null or str(given) == "" or str(given) == kind:
		return kind
	if _has_look.is_valid() and not bool(_has_look.call(str(given))):
		if not _warned.has(str(given)):
			_warned[str(given)] = true
			push_warning("Districts: '%s' gives %s the look '%s', which is not installed: drawn as %s." % [d, kind, given, kind])
		return kind
	return str(given)


## The look a way names for itself in the map (item 282), for this piece, or "": its "look" is a
## look's name, or {"name": ..., "beyond": [x, z, r]}: only the pieces whose middle lies more than
## r m from (x, z) (an avenue that leaves the old centre wears the suburbs' look past its edge). Or
## {"name": ..., "within": [x, z, r]}: only the pieces whose middle lies r m from it or less (a country
## road that is a town's main street for a block: Oxgate's Main).
## Or a list of those: the first that takes the piece is its look (Oxgate's Main is a main street
## along its blocks and again over its bridge, and a country road between them).
## A look that is not installed is not taken (the piece is drawn as its district gives it).
func own_look(piece: Dictionary) -> String:
	var own = piece.get("look", "")
	if own is Array:
		for one in own:
			var part := piece.duplicate()
			part["look"] = one
			var got := own_look(part)
			if got != "":
				return got
		return ""
	var name := ""
	if own is String:
		name = own
	elif own is Dictionary:
		name = str(own.get("name", ""))
		var inside: bool = own.has("within")
		var c = own.get("within") if inside else own.get("beyond")
		if c is Array and c.size() >= 3:
			var line = piece.get("line", [])
			if line.size() < 2:
				return ""
			var mid: Vector3 = (line[0] + line[line.size() - 1]) * 0.5
			if Vector2(mid.x - float(c[0]), mid.z - float(c[1])).length() <= float(c[2]) != inside:
				return ""
	if name == "" or _has_look.is_valid() and not bool(_has_look.call(name)):
		return ""
	return name


## A block as its district dresses it (Part 4, rules 3, 4 and 5; Iteration 252): a copy, or the
## block itself when square k is in no district or the block says "dress": false (a landmark).
## Everything comes from the block, the district's file, the square and each building's own
## numbers, so every machine dresses a square alike and nothing is sent (rule 6).
##   rule 3, facades: the block's "facades" that the district also offers; none shared, the
##       block's own (a landmark keeps its face); a block that offers none, the district's.
##       Wall colours the same way, between the block's "colors": {"walls": [...]} and the
##       district's: a building takes one of them, chosen by its id, place and square. A
##       roof colour from the district's "roofs" when the building names none.
##   rule 4, floors: a building the block generates (not one you walk into) stands between the
##       district's least and most floors of 3.2 m (its facade's floor_height if it has one).
##   rule 5, wear: every dressed wall darker by up to 15% (wear 1); the block keeps "wear" for
##       what the PC draws of it later (boarded windows, broken paving, lamps missing).
##   the way's furniture: the district's "street_things" (those installed) are the kinds round
##       the block's pavement, in place of the block's "street_mix" kinds; "street_mix": false
##       (no furniture) stays.
## What a block names for itself wins: a building with its own "facade", or "keep": true,
## keeps everything; a scene's piece (a model in it, "piece": true) is the scene's own and is
## never touched; a scene that names its own "street_mix" keeps it. Only the boxes a scene's
## markers generate are dressed, as a data block's are.
func dress(block: Dictionary, k: Vector2i) -> Dictionary:
	var d := of_square(k)
	if d == "" or not defs.has(d) or (block.get("dress", true) is bool and not block.get("dress", true)):
		return block
	var def: Dictionary = defs[d]
	var out: Dictionary = block.duplicate(true)
	out["district"] = d
	out["facades"] = _offer(block.get("facades", []), def.get("facades", []), func(id) -> bool: return BuildingDetail._places.has(str(id)))
	var colours = def.get("colors", {})
	var own_colours = block.get("colors", {})
	var walls := _offer((own_colours as Dictionary).get("walls", []) if own_colours is Dictionary else [],
		(colours as Dictionary).get("walls", []) if colours is Dictionary else [], func(_c) -> bool: return true)
	var roofs: Array = (colours as Dictionary).get("roofs", []) if colours is Dictionary else []
	var wear := clampf(float(def.get("wear", 0.0)), 0.0, 1.0)
	out["wear"] = wear
	var floors: Array = def.get("floors", []) if def.get("floors", []) is Array else []
	var dressed := 0
	for b: Dictionary in out.get("buildings", []):
		if str(b.get("front", "")) == "shop":
			b["district"] = d                              # who runs a shop front is drawn by district (core/shopfront.gd, item 284)
			b["square"] = "%d,%d" % [k.x, k.y]
		if b.get("piece", false) or b.has("facade") or b.get("keep", false):
			continue
		var s: Array = b.get("size", [10, 4, 10])
		var size := Vector3(float(s[0]), float(s[1]), float(s[2]))
		if not BuildingDetail.wanted(b, size):
			continue
		var key := "%s|%s|%s|%s" % [d, b.get("id", ""), str(b.get("pos", "")), "" if fault_dress else str(k)]
		var wall := Color.from_string(str(walls[hash(key + "|wall") % walls.size()]) if not walls.is_empty() else str(b.get("color", "#9a8f7d")), Color.GRAY)
		b["color"] = "#" + wall.darkened(wear * 0.15).to_html(false)
		if not roofs.is_empty() and not b.has("roof_color"):
			b["roof_color"] = str(roofs[hash(key + "|roof") % roofs.size()])
		if floors.size() == 2 and not b.get("enterable", false):
			var place := BuildingDetail.facade_place(b, size, out["facades"])
			var storey := float(b.get("floor_height", (BuildingDetail._facades[place] as Dictionary).get("floor_height", 3.2) if place < BuildingDetail._facades.size() else 3.2))
			s = s.duplicate()
			s[1] = clampf(size.y, float(floors[0]) * storey, maxf(float(floors[0]), float(floors[1])) * storey)
			b["size"] = s
		dressed += 1
	out["dressed"] = dressed
	var things = def.get("street_things", {})
	var mix = block.get("street_mix", null)
	if things is Dictionary and not things.is_empty() and not (mix is bool) and not (block.has("scene") and mix != null):
		var kinds := {}
		for id in things:
			if not has_thing.is_valid() or bool(has_thing.call(str(id))):
				kinds[str(id)] = float(things[id])
		if not kinds.is_empty():
			var m: Dictionary = (mix as Dictionary).duplicate() if mix is Dictionary else mix_default.duplicate()
			m["kinds"] = kinds
			out["street_mix"] = m
	return out


## Rule 3's choice between what a block offers and what its district offers: those both offer;
## none shared, the block's own; the block offering none, the district's (those `ok` allows).
static func _offer(own, theirs, ok: Callable) -> Array:
	var mine: Array = own if own is Array else []
	var given: Array = []
	for x in (theirs if theirs is Array else []):
		if ok.call(x):
			given.append(x)
	if mine.is_empty():
		return given
	var both: Array = mine.filter(func(x): return given.has(x))
	return both if not both.is_empty() else mine.duplicate()
