extends RefCounted
## A shop front's sign, from who runs the shop (item 284; walaby, 2026-12-08: "the businesses
## inside of the city where Em Corp. and then the stuff outside is more mom and Pop."; and,
## correcting: Megacorp owns a lot of the buildings but runs only some of the shops).
##
## Who: a building's "operator" and "landlord" (Mac item 283 writes them; the form is in
## mods/base/shopfronts/families.json, "_about"). A shop run by a brand with a "house_style"
## (brands/*.json: Megacorp's navy and gold) wears that style, the same on every street: a lit
## box fascia with the mark at its left end, gold lettering, the door in the middle pane, no
## awning. A family's shop wears its district's style (shopfronts/*.json "styles"): a painted
## fascia with a cornice and consoles, or a carved board in a frame (Oxgate's), its name over the
## door, often a bell over the door and sometimes a faded old sign kept on the wall above. A
## tenant in a building a brand owns keeps its own sign, with the brand's small plaque by the
## door; an empty unit has whitened glass and the landlord's "to let" board. Until a shop has an
## operator in data, one is drawn for it ("stand_in"), the same every time for the same shop.
##
## Everything is drawn into the buildings' one mesh (core/building_detail.gd), letters too, as
## strokes, so a block's shops are still one thing to draw and the kept city can keep them.
##
##     Shopfront.who(b)        {kind: "chain" | "family" | "empty", name, trade, brand, landlord, ...}
##     Shopfront.plan(b)       who(b) plus how its front is drawn (glass, frame, door, awning)
##     Shopfront.fascia(m, p, face, along, out, width, front_w, door_x, wall)   draws the sign

const Brands := preload("res://core/brands.gd")

const GLOW_SIGN := 1.0           # as core/building_detail.gd: lit in its own colour at night
const GLOW_SHOP := 2.0

static var _data: Dictionary = {}
static var fault := ""           # a check's made fault ("--shopfronts-break=..."), see tools/shopfronts.gd


static func data() -> Dictionary:
	if _data.is_empty():
		var out := {"styles": {}, "ghosts": [], "stand_in": {}}
		var files: Dictionary = Mods.data("shopfronts")
		for key in files:
			var f = files[key]
			if not (f is Dictionary):
				continue
			for k in f:
				if (k == "styles" or k == "stand_in") and f[k] is Dictionary:
					(out[k] as Dictionary).merge(f[k], true)
				elif k != "_about":
					out[k] = f[k]
		_data = out
	return _data


## The brand with a house style that runs or owns things, by a company's id; {} if none.
static func _brand_of(company_id: String) -> Dictionary:
	if company_id == "":
		return {}
	var c := Brands.company(company_id)
	if c.is_empty():
		return {}
	var brand := Brands.brand(str(c.get("brand", "")))
	return brand if brand.get("house_style", null) is Dictionary else {}


static func _pick(list, h: int, fallback = ""):
	if not (list is Array) or (list as Array).is_empty():
		return fallback
	return list[absi(h) % list.size()]


## Who runs the shop in `b`, and who owns its building.
static func who(b: Dictionary) -> Dictionary:
	var district := str(b.get("district", ""))
	var pos: Array = b.get("pos", [0, 0, 0])
	var key := "%s|%s|%s|%d|%d" % [district, b.get("square", ""), b.get("id", ""), roundi(float(pos[0])), roundi(float(pos[2]))]   # (not its height: standing on the land changes that)
	var st: Dictionary = data().get("stand_in", {})
	var town: bool = (st.get("towns", []) as Array).has(district)
	var op = b.get("operator", null)
	var landlord = b.get("landlord", null)
	var drawn := false
	if op == null:
		# The stand-in, until the map says (Mac item 283).
		drawn = true
		var roll := func(what: String) -> float: return float(absi(hash(key + "|" + what)) % 10000) / 10000.0
		var owns := float(st.get("towns_owns" if town else "owns", 0.7))
		var runs := float(st.get("towns_runs" if town else "runs", 0.3))
		var empty := float(st.get("towns_empty" if town else "empty", 0.06))
		var mega_owns: bool = roll.call("owns") < owns
		landlord = "megacorp_properties" if mega_owns else "private"
		var r: float = roll.call("runs")
		if r < empty:
			op = ""
		elif mega_owns and r < empty + runs / maxf(owns, 0.01):
			op = {"company": "megacorp", "name": str(_pick(st.get("chain", []), hash(key + "|chain"), "Megacorp"))}
		else:
			op = {}
	var out := {"kind": "family", "name": "", "trade": "", "family": "", "brand": {}, "landlord": {}, "district": district, "town": town, "stand_in": drawn, "key": key}
	out["landlord"] = _brand_of(str(landlord)) if landlord is String else {}
	if op is String and op == "":
		out["kind"] = "empty"
		return out
	if op is String:
		op = {"company": op}
	var company := str((op as Dictionary).get("company", ""))
	var brand := _brand_of(company)
	if not brand.is_empty():
		out["kind"] = "chain"
		out["brand"] = brand
		out["name"] = str(op.get("name", Brands.company(company).get("name", brand.get("name", ""))))
		return out
	# A family's: its name from the data, else drawn from the district's settlers.
	var surnames: Array = []
	var dd: Dictionary = Mods.data_by_id("districts").get(district, {}) if district != "" else {}
	var people = (dd.get("settlers", {}) as Dictionary).get("people", {}) if dd.get("settlers", {}) is Dictionary else {}
	if people is Dictionary and people.has("last") and people["last"] is Array:
		surnames = people["last"]
	if surnames.is_empty():
		surnames = st.get("families", ["Smith"])
	var family := str(op.get("family", _pick(surnames, hash(key + "|family"), "Smith")))
	var trade := str(op.get("trade", _pick(st.get("trades", []), hash(key + "|trade"), "")))
	var name := str(op.get("name", str(_pick(st.get("forms", ["{f}"]), hash(key + "|form"), "{f}")).replace("{f}", family).replace("{t}", trade)))
	out["family"] = family
	out["trade"] = trade
	out["name"] = name
	return out


## who(b) and how the front around the sign is drawn.
static func plan(b: Dictionary) -> Dictionary:
	var p := who(b)
	var h := hash(str(p["key"]) + "|" + str(p["name"]))
	var style: Dictionary = {}
	if p["kind"] == "chain" and fault != "nohouse":
		style = p["brand"]["house_style"]
		p["band"] = Color.from_string(str(style.get("band", "#163f6e")), Color.NAVY_BLUE)
		p["letters"] = Color.from_string(str(style.get("letters", "#f2b632")), Color.GOLD)
		p["trim"] = Color.from_string(str(style.get("trim", "#f2b632")), Color.GOLD)
		p["frame"] = Color.from_string(str(style.get("frame", "#1d2a3a")), Color.BLACK)
		p["door"] = str(style.get("door", "middle"))
		p["awning"] = bool(style.get("awning", false))
		p["lit"] = true
		p["sign"] = "box"
	else:
		var styles: Dictionary = data().get("styles", {})
		var d := str(p["district"])
		style = styles.get(d, styles.get("towns" if p["town"] else "city", {}))
		p["band"] = Color.from_string(str(b.get("sign_color", _pick(style.get("boards", []), h, "#3c3c3c"))), Color.DIM_GRAY)
		p["letters"] = Color.from_string(str(_pick(style.get("letters", []), h >> 3, "#efe3c2")), Color.WHITE)
		p["sign"] = str(style.get("sign", "painted"))
		p["lit"] = false
		var rnd := func(what: String) -> float: return float(absi(hash(str(p["key"]) + "|" + what)) % 1000) / 1000.0
		p["bell"] = rnd.call("bell") < float(style.get("bell", 0.5))
		p["ghost"] = str(_pick(data().get("ghosts", []), h >> 5, "")) if rnd.call("ghost") < float(style.get("ghost", 0.3)) else ""
	p["glass"] = Color.from_string("#1c2733", Color.BLACK)
	p["glass_glow"] = GLOW_SHOP
	if p["kind"] == "empty":
		var to_let: Dictionary = (p["landlord"].get("house_style", {}) as Dictionary).get("to_let", {}) if not p["landlord"].is_empty() else {}
		p["glass"] = Color.from_string(str(to_let.get("glass", "#cfc9b8")), Color.WHITE)
		p["glass_glow"] = 0.0
		p["band"] = Color.from_string("#6e6c66", Color.GRAY)
		p["sign"] = "bare"
		p["bell"] = false
		p["ghost"] = ""
	return p


# --- drawing ---

## One flat face of `colour`, its corners at a, b, c, d, facing `out` (the winding is made to suit).
static func _face(m: Dictionary, a: Vector3, b: Vector3, c: Vector3, d: Vector3, colour: Color, out: Vector3, glow: float = 0.0) -> void:
	if (c - a).cross(b - a).dot(out) < 0.0:
		var t := b
		b = d
		d = t
	var first: int = m["v"].size()
	var n := out.normalized()
	var lin := colour.srgb_to_linear()
	var at: Vector3 = m.get("at", Vector3.ZERO)
	for p in [a, b, c, d]:
		m["v"].append(p + at)
		m["n"].append(n)
		m["c"].append(lin)
		if m.has("uv"):
			m["uv"].append(Vector2.ZERO)
			m["uv2"].append(Vector2(glow, 0.0))
	m["i"].append_array([first, first + 1, first + 2, first, first + 2, first + 3])


## A box on the wall: centre `at`, `w` along, `h` up, `dep` out; its five faces that show.
static func slab(m: Dictionary, at: Vector3, along: Vector3, out: Vector3, w: float, h: float, dep: float, colour: Color, glow: float = 0.0) -> void:
	var a := along * (w * 0.5)
	var u := Vector3.UP * (h * 0.5)
	var o := out * (dep * 0.5)
	var f := at + o
	_face(m, f - a - u, f - a + u, f + a + u, f + a - u, colour, out, glow)
	_face(m, at - o + u - a, at - o + u + a, at + o + u + a, at + o + u - a, colour.lightened(0.08), Vector3.UP, glow)
	_face(m, at - o - u - a, at - o - u + a, at + o - u + a, at + o - u - a, colour.darkened(0.2), Vector3.DOWN, glow)
	_face(m, at - o - u - a, at - o + u - a, at + o + u - a, at + o - u - a, colour, -along, glow)
	_face(m, at - o - u + a, at - o + u + a, at + o + u + a, at + o - u + a, colour, along, glow)


# The letters, as strokes on a grid 4 wide and 6 high: [x1, y1, x2, y2] each.
const _O := [[0, 0, 0, 6], [0, 6, 4, 6], [4, 6, 4, 0], [4, 0, 0, 0]]
const _P := [[0, 0, 0, 6], [0, 6, 4, 6], [4, 6, 4, 3], [4, 3, 0, 3]]
const _S := [[4, 6, 0, 6], [0, 6, 0, 3], [0, 3, 4, 3], [4, 3, 4, 0], [4, 0, 0, 0]]
const GLYPHS := {
	"A": [[0, 0, 2, 6], [2, 6, 4, 0], [1, 3, 3, 3]],
	"B": [[0, 0, 0, 6], [0, 6, 3, 6], [3, 6, 4, 5], [4, 5, 3, 3], [0, 3, 3, 3], [3, 3, 4, 1.5], [4, 1.5, 3, 0], [3, 0, 0, 0]],
	"C": [[4, 6, 0, 6], [0, 6, 0, 0], [0, 0, 4, 0]],
	"D": [[0, 0, 0, 6], [0, 6, 2.5, 6], [2.5, 6, 4, 4], [4, 4, 4, 2], [4, 2, 2.5, 0], [2.5, 0, 0, 0]],
	"E": [[0, 0, 0, 6], [0, 6, 4, 6], [0, 3, 3, 3], [0, 0, 4, 0]],
	"F": [[0, 0, 0, 6], [0, 6, 4, 6], [0, 3, 3, 3]],
	"G": [[4, 6, 0, 6], [0, 6, 0, 0], [0, 0, 4, 0], [4, 0, 4, 3], [4, 3, 2, 3]],
	"H": [[0, 0, 0, 6], [4, 0, 4, 6], [0, 3, 4, 3]],
	"I": [[2, 0, 2, 6], [1, 6, 3, 6], [1, 0, 3, 0]],
	"J": [[4, 6, 4, 0], [4, 0, 0, 0], [0, 0, 0, 2]],
	"K": [[0, 0, 0, 6], [0, 3, 4, 6], [0, 3, 4, 0]],
	"L": [[0, 6, 0, 0], [0, 0, 4, 0]],
	"M": [[0, 0, 0, 6], [0, 6, 2, 3], [2, 3, 4, 6], [4, 6, 4, 0]],
	"N": [[0, 0, 0, 6], [0, 6, 4, 0], [4, 0, 4, 6]],
	"O": _O,
	"P": _P,
	"Q": _O + [[2.5, 1.5, 4.3, -0.3]],
	"R": _P + [[1.5, 3, 4, 0]],
	"S": _S,
	"T": [[0, 6, 4, 6], [2, 6, 2, 0]],
	"U": [[0, 6, 0, 0], [0, 0, 4, 0], [4, 0, 4, 6]],
	"V": [[0, 6, 2, 0], [2, 0, 4, 6]],
	"W": [[0, 6, 1, 0], [1, 0, 2, 4], [2, 4, 3, 0], [3, 0, 4, 6]],
	"X": [[0, 0, 4, 6], [0, 6, 4, 0]],
	"Y": [[0, 6, 2, 3], [4, 6, 2, 3], [2, 3, 2, 0]],
	"Z": [[0, 6, 4, 6], [4, 6, 0, 0], [0, 0, 4, 0]],
	"0": _O + [[0, 0, 4, 6]],
	"1": [[2, 0, 2, 6], [2, 6, 1, 5], [1, 0, 3, 0]],
	"2": [[0, 6, 4, 6], [4, 6, 4, 3], [4, 3, 0, 3], [0, 3, 0, 0], [0, 0, 4, 0]],
	"3": [[0, 6, 4, 6], [4, 6, 4, 0], [4, 0, 0, 0], [1, 3, 4, 3]],
	"4": [[0, 6, 0, 3], [0, 3, 4, 3], [3, 6, 3, 0]],
	"5": _S,
	"6": [[4, 6, 0, 6], [0, 6, 0, 0], [0, 0, 4, 0], [4, 0, 4, 3], [4, 3, 0, 3]],
	"7": [[0, 6, 4, 6], [4, 6, 1.5, 0]],
	"8": _O + [[0, 3, 4, 3]],
	"9": [[4, 0, 4, 6], [4, 6, 0, 6], [0, 6, 0, 3], [0, 3, 4, 3]],
	"&": [[4, 0, 0, 5], [0, 5, 1, 6], [1, 6, 2, 5], [2, 5, 0, 2], [0, 2, 0, 0], [0, 0, 2, 0], [2, 0, 4, 2]],
	"'": [[2, 6, 2, 4.5]],
	".": [[2, 0, 2, 0.7]],
	"-": [[1, 3, 3, 3]],
	" ": [],
}
const ADVANCE := 5.6             # grid units from one letter to the next


## The text as it can be drawn: capitals, and only the letters there are strokes for.
static func clean(text: String) -> String:
	var out := ""
	for ch in text.to_upper():
		if GLYPHS.has(ch):
			out += ch
	return out.strip_edges()


## How wide `text` is at letter height `h`.
static func text_width(text: String, h: float) -> float:
	var n := clean(text).length()
	return 0.0 if n == 0 else (n * ADVANCE - (ADVANCE - 4.0)) * h / 6.0


## Draws `text` centred at `at` (on the wall's face plane, `out` from it), letters `h` high,
## in strokes; returns how many strokes it drew.
static func letters(m: Dictionary, text: String, at: Vector3, along: Vector3, out: Vector3, h: float, colour: Color, glow: float = 0.0) -> int:
	text = clean(text)
	var unit := h / 6.0
	var t := maxf(unit * 0.9, 0.02)          # a stroke's width
	var x0 := -text_width(text, h) * 0.5
	var right := -along                      # a reader facing the wall has `along` on the left
	var drawn := 0
	for i in text.length():
		for s in GLYPHS[text[i]]:
			var p1: Vector3 = at + right * (x0 + (i * ADVANCE + float(s[0])) * unit) + Vector3.UP * ((float(s[1]) - 3.0) * unit)
			var p2: Vector3 = at + right * (x0 + (i * ADVANCE + float(s[2])) * unit) + Vector3.UP * ((float(s[3]) - 3.0) * unit)
			var dir := p2 - p1
			if dir.length() < 0.0001:
				continue
			dir = dir.normalized()
			var side := out.cross(dir).normalized() * (t * 0.5)
			var a := p1 - dir * (t * 0.5)
			var b := p2 + dir * (t * 0.5)
			_face(m, a - side, a + side, b + side, b - side, colour, out, glow)
			drawn += 1
	return drawn


## The brand's mark, a disc of radius r: the disc, a ring and the letter (its "colors").
static func mark(m: Dictionary, brand: Dictionary, at: Vector3, along: Vector3, out: Vector3, r: float, glow: float = 0.0) -> void:
	var cols: Dictionary = brand.get("colors", {})
	var disc := Color.from_string(str(cols.get("disc", "#163f6e")), Color.NAVY_BLUE)
	var ring := Color.from_string(str(cols.get("ring", "#f2b632")), Color.GOLD)
	var letter := Color.from_string(str(cols.get("letter", "#ffffff")), Color.WHITE)
	var sides := 16
	var pt := func(rad: float, i: int) -> Vector3:
		var a := TAU * i / sides
		return at + along * (cos(a) * rad) + Vector3.UP * (sin(a) * rad)
	for i in sides:
		_face(m, at, pt.call(r, i), pt.call(r, i + 1), at, disc, out, glow)
		var o := out * 0.005
		_face(m, pt.call(r * 0.8, i) + o, pt.call(r * 0.94, i) + o, pt.call(r * 0.94, i + 1) + o, pt.call(r * 0.8, i + 1) + o, ring, out, glow)
	letters(m, str(brand.get("name", "M")).left(1), at + out * 0.01, along, out, r * 0.9, letter, glow)


## The sign of a shop front, as plan() says: the fascia (the band, `width` along the wall at
## 2.95 m), what is on it, and what goes by the door at `door_x` along the wall.
static func fascia(m: Dictionary, p: Dictionary, face: Vector3, along: Vector3, out: Vector3, width: float, front_w: float, door_x: float, wall: Color, top: float) -> Dictionary:
	var said := {"strokes": 0, "mark": false, "plaque": false, "to_let": false, "bell": false, "ghost": ""}
	var band: Color = p["band"]
	var bw := width - 0.3
	var mid := face + Vector3.UP * 2.95
	var front := out * 0.151                 # the band's face
	match str(p["sign"]):
		"box":
			slab(m, mid, along, out, bw, 0.8, 0.3, band, GLOW_SIGN)
			slab(m, mid + Vector3.UP * 0.43, along, out, bw, 0.06, 0.34, p["trim"], GLOW_SIGN)
			slab(m, mid - Vector3.UP * 0.43, along, out, bw, 0.06, 0.34, p["trim"], GLOW_SIGN)
			var mx := bw * 0.5 - 0.5                 # the mark at the reader's left
			mark(m, p["brand"], mid + front + along * mx + out * 0.005, along, out, 0.32, GLOW_SIGN)
			said["mark"] = true
			var room := bw - 1.2
			var h := minf(0.42, room / maxf(0.1, text_width(p["name"], 1.0)))
			said["strokes"] = letters(m, p["name"], mid + front + out * 0.006 - along * 0.4, along, out, h, p["letters"], GLOW_SIGN)
		"painted", "carved":
			var carved: bool = p["sign"] == "carved"
			if carved:
				# A wooden board in a frame, standing a little proud of the wall.
				slab(m, mid, along, out, bw, 0.8, 0.12, wall.darkened(0.3))
				slab(m, mid + out * 0.02, along, out, bw - 0.16, 0.66, 0.14, band)
				front = out * 0.091
			else:
				# A painted fascia under a cornice, a console at each end.
				slab(m, mid, along, out, bw, 0.8, 0.3, band)
				slab(m, mid + Vector3.UP * 0.47, along, out, bw + 0.2, 0.14, 0.42, band.darkened(0.3))
				for e in [-1.0, 1.0]:
					slab(m, mid + along * (e * (bw * 0.5 + 0.05)) + Vector3.UP * -0.1, along, out, 0.22, 1.0, 0.38, band.darkened(0.2))
			var name := str(p["name"])
			var trade := str(p["trade"]) if clean(str(p["trade"])) != "" and not name.to_lower().contains(str(p["trade"]).to_lower()) else ""
			var room := bw - 0.6
			var h1 := minf(0.32 if trade != "" else 0.44, room / maxf(0.1, text_width(name, 1.0)))
			var col: Color = p["letters"]
			var up := 0.15 if trade != "" else 0.0
			said["strokes"] = letters(m, name, mid + front + out * 0.006 + Vector3.UP * up, along, out, h1, col)
			if trade != "":
				var h2 := minf(0.16, room / maxf(0.1, text_width(trade, 1.0)))
				said["strokes"] += letters(m, trade, mid + front + out * 0.006 + Vector3.UP * -0.15, along, out, h2, col.darkened(0.1))
		_:
			slab(m, mid, along, out, bw, 0.8, 0.3, band)
	# By the door.
	var landlord: Dictionary = p["landlord"]
	var house: Dictionary = landlord.get("house_style", {}) if not landlord.is_empty() else {}
	if p["kind"] == "family" and not house.is_empty():
		# A tenant in a building the brand owns: its small plaque on the pier at the front's end.
		var pl: Dictionary = house.get("plaque", {})
		var at := face + along * (front_w * 0.5 + 0.3) + Vector3.UP * 1.6
		slab(m, at, along, out, 0.42, 0.32, 0.03, Color.from_string(str(pl.get("edge", "#f2b632")), Color.GOLD))
		slab(m, at + out * 0.01, along, out, 0.36, 0.26, 0.03, Color.from_string(str(pl.get("board", "#163f6e")), Color.NAVY_BLUE))
		mark(m, landlord, at + out * 0.03, along, out, 0.09)
		said["plaque"] = true
	if p["kind"] == "empty":
		var tl: Dictionary = house.get("to_let", {})
		var board := Color.from_string(str(tl.get("board", "#f4f1e8")), Color.WHITE)
		var ink := Color.from_string(str(tl.get("letters", "#b0202a")), Color.RED)
		var at := face + along * (-front_w * 0.25) + Vector3.UP * 1.5 + out * 0.08
		slab(m, at, along, out, 1.5, 0.9, 0.04, board)
		said["strokes"] = letters(m, str(tl.get("text", "TO LET")), at + out * 0.025 + Vector3.UP * 0.12, along, out, 0.22, ink)
		if tl.has("by"):
			var by := str(tl["by"])
			var hb := minf(0.1, 1.3 / maxf(0.1, text_width(by, 1.0)))
			said["strokes"] += letters(m, by, at + out * 0.025 + Vector3.UP * -0.24, along, out, hb, Color.from_string(str(tl.get("by_letters", "#f2b632")), Color.GOLD))
		said["to_let"] = true
	if p.get("bell", false):
		# A bell on a bracket over the door.
		var at := face + along * door_x + Vector3.UP * 2.4
		slab(m, at + out * 0.12, along, out, 0.04, 0.04, 0.24, wall.darkened(0.5))
		slab(m, at + out * 0.22 + Vector3.UP * -0.08, along, out, 0.11, 0.12, 0.11, Color.from_string("#b8923a", Color.GOLD))
		said["bell"] = true
	if str(p.get("ghost", "")) != "" and top >= 5.2:
		# A faded old sign kept, painted on the wall above.
		var faded := wall.lerp(Color.from_string("#e8e0c8", Color.WHITE), 0.35)
		var g := str(p["ghost"])
		var hg := minf(0.5, (width - 1.0) / maxf(0.1, text_width(g, 1.0)))
		letters(m, g, face + out * 0.02 + Vector3.UP * minf(top - 0.8, 4.1), along, out, hg, faded)
		said["ghost"] = g
	return said
