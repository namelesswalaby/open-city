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
## Rules 3, 4 and 5 (a block's facades, floors and wear) are Part 9's step 9.

const NEVER := ["motorway", "ramp", "country"]   # rule 1: kinds that keep their own look everywhere
const REACH := 2.0          # metres past a piece's lanes where its two sides are looked at (rule 2)

var cell_size := 100.0
var defs: Dictionary = {}        # id -> the district's file
var _of: Dictionary = {}         # Vector2i -> district id (squares with none are not listed)
var _has_look: Callable          # (look name) -> bool: is that look installed
var _warned: Dictionary = {}
var fault_younger := false       # --districtlook-fault: rule 2 backwards, so the check can be seen to fail
var faults: Array = []           # what the map or the files got wrong, for the city to warn about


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
