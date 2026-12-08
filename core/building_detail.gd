extends RefCounted
## The small things that make a box read as a building: a roof, a door, a band round the
## foot, things on the roof. It also holds the one mesh that all the buildings of a block
## are gathered into (see sink() and finish()): walls, footings, roofs and detail alike,
## with one material. Each corner carries its colour, and on a wall with painted-on
## windows where it is among them, so a block's buildings are one thing to draw however
## many there are and however much each one wears.
##
## Nothing needs to be asked for: a building big enough to be one (4 m across, 3 m high)
## gets detail that suits its size, always the same for the same building. A block file
## can say otherwise, per building:
##     "detail": false              plain box (containers, crane legs, hedges do this by size)
##     "roof": "pitched" | "flat" | "none"     default: pitched up to 11 m tall, flat above;
##                                             a building you can walk into is flat
##     "roof_color": "#6b3a2e"
##     "front": "door" | "shop" | "none"       default "door"; "shop" is a glass front and a sign band
##     "door": "south"              which wall the door or shop front is on
##                                  (default: the wall nearest the edge of the block, i.e. the street)
##     "sign_color": "#b5452f"      the sign band of a shop front
##     "clutter": false             nothing on a flat roof
##     "facade": "base:brick"       how its walls and windows are drawn: a file in a mod's facades/
##                                  folder (see mods/base/facades/README.md). "none" for the plain
##                                  default. A block can offer its buildings a choice instead:
##                                  "facades": ["base:brick", "base:boards"] beside "buildings".
##                                  Without either, a building takes one that suits its height.
## Buildings you can walk into keep their real door and window gaps; they get the roof only.

const Look := preload("res://core/look.gd")
const Shopfront := preload("res://core/shopfront.gd")

const ROOFS := ["#6b3a2e", "#4a4f57", "#5a4636", "#7a4a35", "#3f4a45", "#55514c"]
const DOORS := ["#2f4a3a", "#5a2a25", "#27384f", "#3b2e22", "#1f2124", "#6a5a2a"]
const SIGNS := ["#b5452f", "#2f6f8f", "#c9a23a", "#3d7a4a", "#7a3f7a", "#c96a2a", "#d0c8b0"]
# One material for every building. COLOR is the colour of the corner. UV2.y says what the
# face is: 0 a plain face; n + 1 a wall with rows of windows in facade n of the table
# below (0 is the plain default), where UV counts windows across and floors up (so its
# whole part says which window, its fraction where in it) and UV2.x is a number of the
# wall's own, which decides which windows are lit at night; -(n + 1) a wall in facade n's
# pattern with no windows. The table (fa, fb, fc, fd) is filled from the facade files.
const SHADER := """
shader_type spatial;
global uniform float oc_night;
global uniform float oc_dark_share;    // the share of the lit windows that are dark at this hour (core/night_look.gd)
global uniform float oc_lines;
uniform vec4 fa[48];      // window: width (of a bay), height and sill (of a floor), glazing bars
uniform vec4 fb[48];      // pattern: which, its length and height in metres, how dark its joints
uniform vec4 fc[48];      // band at each floor line, ground-floor tint, windows on the ground floor, share lit at night
uniform vec4 fd[48];      // glass colour, and whether the window has a ledge
uniform vec4 lights[8];   // the lamps behind lit windows: colour, and the share of windows up to and including this one (the sky look's "window_lights")
uniform float blinds = 0.35;      // the share of lit windows with a blind part way down
uniform vec3 shop_light = vec3(1.0, 0.88, 0.66);    // a shop's lit glass at night
uniform float shop_glow = 0.75;
uniform float sign_glow = 0.9;    // a shop's sign band, lit in its own colour at night
varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	//@snap
}

float hash(vec2 p, float seed) {
	return fract(sin(dot(p, vec2(127.1, 311.7)) + seed * 17.0) * 43758.5453);
}

// How much of the pattern's darkness falls on this spot of a wall, 0 to 1.
// Far off, where one dot of the picture covers most of a brick, it settles to the average.
float pattern(vec4 pt, vec2 cell, bool in_cells, float dot_size) {
	int kind = int(pt.x + 0.5);
	if (kind == 0) {
		return 0.0;
	}
	vec2 p = vec2(wpos.x + wpos.z, wpos.y) / pt.yz;
	float dark = 0.0;
	float mean = 0.0;
	float fine = 0.0;
	if (kind == 1) {                  // brick: courses, every other one shifted half a brick
		fine = max(fwidth(p.x) * 0.5, fwidth(p.y));
		p.x += 0.5 * mod(floor(p.y), 2.0);
		vec2 f = fract(p);
		dark = (f.x < 0.07 || f.y < 0.16) ? 1.0 : 0.45 * hash(floor(p), 3.0);
		mean = 0.39;
	} else if (kind == 2) {           // boards laid level, each lapping the one below
		fine = fwidth(p.y);
		float f = fract(p.y);
		dark = f > 0.86 ? 1.0 : 0.25 * f;
		mean = 0.23;
	} else if (kind == 3) {           // ribs: upright stripes, half light and half dark (sheet metal, planks)
		fine = fwidth(p.x);               // (a thin seam would be narrower than a dot of the picture, and break up)
		dark = fract(p.x) < 0.5 ? 1.0 : 0.0;
		mean = 0.5;
	} else {                          // panels: a grid, following the bays and floors where there are any
		if (in_cells) {
			p = cell;
		}
		fine = max(fwidth(p.x), fwidth(p.y)) * 0.25;
		vec2 f = fract(p);
		dark = (f.x < 0.03 || f.y < 0.035) ? 1.0 : 0.0;
		mean = 0.064;
	}
	return mix(mean, dark, clamp((0.62 - fine * dot_size) / 0.3, 0.0, 1.0));
}

void fragment() {
	vec3 wall = COLOR.rgb;
	float rough = 0.9;
	vec3 glow = vec3(0.0);
	float kind = UV2.y;
	int s = int(abs(kind) - 0.5);
	vec2 f = fract(UV);
	vec2 id = floor(UV);
	if (abs(kind) > 0.5) {
		float dot_size = oc_lines > 0.0 ? max(1.0, floor(VIEWPORT_SIZE.y / oc_lines + 0.5)) : 1.0;
		if (kind > 0.5 && id.y < 0.5) {
			wall *= fc[s].y;                               // the ground floor's own shade
		}
		wall *= 1.0 - fb[s].w * pattern(fb[s], UV, kind > 0.5, dot_size);
	}
	vec3 col = wall;
	if (kind > 0.5) {
		rough = 1.0;
		vec4 w = fa[s];
		vec4 o = fc[s];
		vec4 g = fd[s];
		// Rounded: the number is the same at a wall's four corners, but what reaches a dot is
		// worked out from them and can be off in its last digits, and the hash below turns
		// that into speckle on the glass (seen 2026-12-04: a screen door on some windows).
		float seed = floor(UV2.x * 256.0 + 0.5) / 256.0;
		float x0 = 0.5 - w.x * 0.5;
		float x1 = 0.5 + w.x * 0.5;
		float y0 = w.z;
		float y1 = w.z + w.y;
		bool glazed = id.y > 0.5 || o.z > 0.5;
		if (f.y < o.x) {
			col = min(wall * 1.22 + 0.03, vec3(1.0));          // a band at the floor line
		} else if (glazed && f.x > x0 && f.x < x1 && f.y > y0 && f.y < y1) {
			float r = hash(id, seed);
			col = mix(g.rgb * 0.62, g.rgb * 1.32, r);
			rough = 0.25;
			// Glazing bars. `in` is where in the window, 0 to 1; widths are in bays and floors.
			vec2 in_w = vec2((f.x - x0) / w.x, (f.y - y0) / w.y);
			if (r > 1.0 - o.w * (1.0 - oc_dark_share)) {
				// Each lit room has a lamp of its own (P96): picked from the palette by the window's own number.
				float pick = hash(id + 7.0, seed);
				vec3 lamp = lights[7].rgb;
				for (int i = 0; i < 8; i++) {
					if (pick <= lights[i].a) {
						lamp = lights[i].rgb;
						break;
					}
				}
				glow = lamp * oc_night * (0.55 + 0.9 * hash(id + 3.0, seed));
				glow *= mix(1.1, 0.8, in_w.y);                  // the floor of the room lit more than its ceiling, seen from outside
				float blind = hash(id + 11.0, seed);
				if (blind < blinds && in_w.y > 1.0 - (0.25 + 0.6 * blind / max(blinds, 0.001))) {
					glow *= 0.18;                                // a blind drawn part way down: only a glow through it
				}
			}
			int bars = int(w.w + 0.5);
			bool bar = false;
			if (bars == 1) {
				bar = abs(f.x - 0.5) < 0.014 || abs(in_w.y - 0.565) * w.y < 0.016;
			} else if (bars == 2) {
				bar = abs(f.x - 0.5) < 0.014;
			} else if (bars == 3) {
				bar = abs(in_w.y - 0.5) * w.y < 0.016;
			} else if (bars == 4) {
				bar = min(in_w.x, 1.0 - in_w.x) * w.x < 0.022 || min(in_w.y, 1.0 - in_w.y) * w.y < 0.022;
			} else if (bars == 5) {
				vec2 t = fract(in_w * vec2(3.0, 3.0));
				bar = min(t.x, 1.0 - t.x) * w.x / 3.0 < 0.012 || min(t.y, 1.0 - t.y) * w.y / 3.0 < 0.014;
			}
			if (bar) {
				col = wall * 0.45 + 0.3;
				rough = 0.9;
				glow *= 0.15;
			}
		} else if (glazed && g.w > 0.5 && f.x > x0 - 0.04 && f.x < x1 + 0.04 && f.y > y0 - 0.06 && f.y <= y0) {
			col = min(wall * 1.3 + 0.04, vec3(1.0));      // the ledge under the window
		} else if (glazed && f.x > x0 && f.x < x1 && f.y >= y1 && f.y < y1 + 0.035) {
			col = wall * 0.72;                             // the shadow under the lintel
		}
	}
	if (abs(kind) < 0.5 && UV2.x > 0.5) {
		// A plain face marked to light up at night (GLOW_SIGN, GLOW_SHOP): a shop's glass, or its sign band in its own colour.
		// The glass is lit unevenly along its length, a metre at a time: shelves and racks between the lamps and the street.
		float racks = 0.7 + 0.45 * hash(vec2(floor((wpos.x + wpos.z) * 0.9), floor(wpos.y * 0.5)), 5.0);
		glow = (UV2.x < 1.5 ? wall * sign_glow : shop_light * shop_glow * racks) * oc_night;
	}
	ALBEDO = col;
	ROUGHNESS = rough;
	EMISSION = glow;
}
"""

# What UV2.x on a plain face (UV2.y 0) says: it lights up at night (P96).
const GLOW_SIGN := 1.0           # in its own colour (a shop's sign band)
const GLOW_SHOP := 2.0           # as a lit shop window (shop_light)
const LIGHTS := [["#ffeab8", 1.0]]      # the lamps behind lit windows, when the sky look names none
static var _night: Dictionary = {}       # the sky look's keys for the lit windows (set_night)

const PATTERNS := ["plain", "brick", "boards", "ribs", "panels"]
const BARS := ["none", "cross", "upright", "level", "frame", "grid"]
const MAX_FACADES := 48           # the size of the table in the shader

static var _material: ShaderMaterial
static var _places: Dictionary = {}          # facade id -> its place in the table (1 up; 0 is the plain default)
static var _facades: Array = [{}]            # the facade files, by place


## The facade files (Mods.data("facades")). Call once the mods are loaded, before any block is built.
static func set_facades(table: Dictionary) -> void:
	_places.clear()
	_facades = [{}]
	var ids: Array = table.keys()
	ids.sort()
	for id in ids:
		if _facades.size() >= MAX_FACADES:
			push_warning("Too many facades: %s and any after it are left out (the table holds %d)." % [id, MAX_FACADES - 1])
			break
		_places[id] = _facades.size()
		_facades.append(table[id])
	if _material != null:
		_fill(_material)


## Which facade a building wears, as a place in the table (0: the plain default).
## The building's own "facade" wins; then one of the block's "facades", then one of those
## that offer themselves for a building this tall ("suits"). Always the same one for the
## same building, on every machine.
static func facade_place(b: Dictionary, size: Vector3, offered: Array = []) -> int:
	if b.has("facade"):
		return int(_places.get(str(b["facade"]), 0))
	if not wanted(b, size):
		return 0
	var from: Array = []
	for id in offered:
		if _places.has(str(id)):
			from.append(str(id))
	if from.is_empty():
		for id in _places:
			var suits = _facades[_places[id]].get("suits")
			if suits is Dictionary:
				var tall: Array = suits.get("height", [0, 1000])
				if size.y >= float(tall[0]) and size.y <= float(tall[1]):
					from.append(id)
	if from.is_empty():
		return 0
	return _places[from[hash(str(b.get("id", "")) + str(b.get("pos", ""))) % from.size()]]


## The id of the facade at a place in the table ("" for the plain default). For tests and tools.
static func facade_id(place: int) -> String:
	var id = _places.find_key(place)
	return str(id) if id != null else ""


static func _fill(mat: ShaderMaterial) -> void:
	var windows := PackedVector4Array()
	var patterns := PackedVector4Array()
	var others := PackedVector4Array()
	var glasses := PackedVector4Array()
	for i in MAX_FACADES:
		var d: Dictionary = _facades[i] if i < _facades.size() else {}
		var w: Dictionary = d.get("window", {})
		windows.append(Vector4(clampf(float(w.get("width", 0.52)), 0.05, 1.0), clampf(float(w.get("height", 0.46)), 0.05, 0.95),
			clampf(float(w.get("sill", 0.34)), 0.0, 0.9), float(maxi(0, BARS.find(str(w.get("bars", "cross")))))))
		var cell: Array = d.get("pattern_size", [0.7, 0.26])
		patterns.append(Vector4(float(maxi(0, PATTERNS.find(str(d.get("pattern", "plain"))))), maxf(0.02, float(cell[0])), maxf(0.02, float(cell[1])),
			clampf(float(d.get("pattern_strength", 0.25)), 0.0, 0.9)))
		others.append(Vector4(clampf(float(d.get("band", 0.0)), 0.0, 0.5), float(d.get("base", 1.0)), 1.0 if d.get("ground_windows", true) else 0.0,
			clampf(float(d.get("lit", 0.45)), 0.0, 1.0)))
		var glass := Color.from_string(str(d.get("glass", "")), Color.BLACK).srgb_to_linear() if d.has("glass") else Color(0.16, 0.21, 0.28)
		glasses.append(Vector4(glass.r, glass.g, glass.b, 1.0 if w.get("ledge", true) else 0.0))
	mat.set_shader_parameter("fa", windows)
	mat.set_shader_parameter("fb", patterns)
	mat.set_shader_parameter("fc", others)
	mat.set_shader_parameter("fd", glasses)
	mat.set_shader_parameter("lights", lights_table(_night.get("window_lights", LIGHTS)))
	mat.set_shader_parameter("blinds", clampf(float(_night.get("window_blinds", 0.35)), 0.0, 1.0))
	var shop := Color.from_string(str(_night.get("shop_light", "#fff2d6")), Color.WHITE).srgb_to_linear()
	mat.set_shader_parameter("shop_light", Vector3(shop.r, shop.g, shop.b))
	mat.set_shader_parameter("shop_glow", maxf(0.0, float(_night.get("shop_glow", 0.75))))
	mat.set_shader_parameter("sign_glow", maxf(0.0, float(_night.get("sign_glow", 0.9))))


## The lit windows' keys from the sky look (mods/base/looks/sky.json): "window_lights" (pairs of
## colour and weight), "window_blinds", "shop_light", "shop_glow", "sign_glow". core/night_look.gd calls it.
static func set_night(look: Dictionary) -> void:
	_night = look
	if _material != null:
		_fill(_material)
	for m: ShaderMaterial in _far:
		far_fill(m)


static var _far: Array = []              # the far view's and middle level's box materials (item 241)


## Item 241: the share of a building's windows lit at night, as its near walls light them (its
## facade's "lit"), for its far box; 0 for a building drawn with no windows.
static func lit_share(b: Dictionary, size: Vector3, offered: Array = []) -> float:
	if not b.get("windows", true):
		return 0.0
	var place := facade_place(b, size, offered)
	var d: Dictionary = _facades[place] if place < _facades.size() else {}
	return clampf(float(d.get("lit", 0.45)), 0.0, 1.0)


## Item 241: a far box material (core/far_view.gd, NIGHT_*) lights its windows from the same lamps
## as the near walls, and follows the sky look as they do.
static func far_lit(m: ShaderMaterial) -> void:
	if not _far.has(m):
		_far.append(m)
	far_fill(m)


static func far_fill(m: ShaderMaterial) -> void:
	var table := lights_table(_night.get("window_lights", LIGHTS))
	m.set_shader_parameter("lights", table)
	var mean := Vector3.ZERO
	var before := 0.0
	for i in table.size():
		var v: Vector4 = table[i]
		mean += Vector3(v.x, v.y, v.z) * (v.w - before)
		before = v.w
	m.set_shader_parameter("mean_lamp", mean)
	# Far off, a wall's glow is the lit share of its windows times this: the glass's share of a bay
	# and floor (0.52 x 0.46) times a lit window's mean brightness (0.86), as up close; "far_windows"
	# in the sky look scales it.
	m.set_shader_parameter("window_share", 0.52 * 0.46 * 0.86 * maxf(0.0, float(_night.get("far_windows", 1.0))))


## The shared building material (for tests and tools).
static func material() -> ShaderMaterial:
	return _the_material()


## "window_lights" as the shader's table: each lamp's colour (linear) and the share of windows up
## to and including it, the last 1. Up to 8; a bad entry is left out.
static func lights_table(list) -> PackedVector4Array:
	var good: Array = []
	var total := 0.0
	for e in (list if list is Array else []):
		if e is Array and e.size() >= 2 and float(e[1]) > 0.0 and good.size() < 8:
			good.append([Color.from_string(str(e[0]), Color.WHITE).srgb_to_linear(), float(e[1])])
			total += float(e[1])
	if good.is_empty():
		good = [[Color.from_string(LIGHTS[0][0], Color.WHITE).srgb_to_linear(), 1.0]]
		total = 1.0
	var out := PackedVector4Array()
	var run := 0.0
	for g in good:
		run += g[1]
		out.append(Vector4(g[0].r, g[0].g, g[0].b, run / total))
	out[out.size() - 1].w = 1.0
	while out.size() < 8:
		out.append(out[out.size() - 1])
	return out


static func _the_material() -> ShaderMaterial:
	if _material == null:
		var shader := Shader.new()
		shader.code = Look.with_snap(SHADER)
		_material = ShaderMaterial.new()
		_material.shader = shader
		_fill(_material)
	return _material


## Does this building get any detail at all?
static func wanted(b: Dictionary, size: Vector3) -> bool:
	var detail = b.get("detail")
	if detail is bool:
		return detail
	return minf(size.x, size.z) >= 4.0 and size.y >= 3.0


## How much higher than its walls a building stands once its roof is on (for the far view).
static func roof_height(b: Dictionary, size: Vector3) -> float:
	if not wanted(b, size):
		return 0.0
	match _roof_kind(b, size):
		"pitched":
			return _rise(size)
		"flat":
			return 0.35
	return 0.0


## Somewhere to gather a block's buildings: fill it with add(), box() and window_box(),
## setting "at" (where the building stands), "body" (what its solid boxes go on) and
## "style" (its facade: see facade_place()) for each building, then finish() it.
static func sink() -> Dictionary:
	return {"v": PackedVector3Array(), "n": PackedVector3Array(), "c": PackedColorArray(), "uv": PackedVector2Array(), "uv2": PackedVector2Array(),
		"i": PackedInt32Array(), "at": Vector3.ZERO, "body": null, "style": 0, "walls": []}


## Makes the gathered buildings one mesh, "Buildings", under `parent`. Nothing if there are none.
static func finish(m: Dictionary, parent: Node3D) -> void:
	if m["v"].is_empty():
		return
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = m["v"]
	arrays[Mesh.ARRAY_NORMAL] = m["n"]
	arrays[Mesh.ARRAY_COLOR] = m["c"]
	arrays[Mesh.ARRAY_TEX_UV] = m["uv"]
	arrays[Mesh.ARRAY_TEX_UV2] = m["uv2"]
	arrays[Mesh.ARRAY_INDEX] = m["i"]
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mi := MeshInstance3D.new()
	mi.name = "Buildings"
	mi.mesh = mesh
	mi.material_override = _the_material()
	mi.set_meta("walls", m.get("walls", []))      # where the walls with windows are, for window_at()
	parent.add_child(mi)


## A plain box in one colour, into the gathered mesh (and solid, on the building's body, if asked).
## `outer`: half the building's width and depth, if this box is a piece of its outside wall.
## Those of its faces that lie on the outside then wear the building's wall pattern.
static func box(m: Dictionary, center: Vector3, size: Vector3, colour: Color, solid: bool, outer: Vector3 = Vector3.ZERO) -> void:
	_box(m, center, size, colour, solid, true, outer)


## A building's walls: one box, its four sides in the building's facade (wall pattern, and
## rows of windows unless `windows` is false), its top a darker shade of the wall. Solid.
## The building can set "floor_height" and "window_spacing"; otherwise its facade does.
static func window_box(m: Dictionary, b: Dictionary, size: Vector3, wall: Color, windows: bool = true) -> void:
	var style := int(m.get("style", 0))
	var facade: Dictionary = _facades[style] if style < _facades.size() else {}
	var floor_h := float(b.get("floor_height", facade.get("floor_height", 3.2)))
	var bay := float(b.get("window_spacing", facade.get("window_spacing", 2.8)))
	var own := float(hash(str(b.get("id", "")) + str(b.get("pos", ""))) % 1000)
	var which := float(style + 1) if windows else (-float(style + 1) if style > 0 else 0.0)
	var wall_number := 0.0
	var floors := maxf(1.0, floorf(size.y / floor_h))
	var h := size * 0.5
	var mid := Vector3(0, h.y, 0)
	for face in [[Vector3.RIGHT, Vector3.BACK], [Vector3.LEFT, Vector3.BACK], [Vector3.BACK, Vector3.RIGHT], [Vector3.FORWARD, Vector3.RIGHT]]:
		var n: Vector3 = face[0]
		var along: Vector3 = face[1]
		var along_z := n.x != 0.0
		var width := size.z if along_z else size.x
		var bays := maxf(1.0, floorf(width / bay))
		var corners: Array = []
		var counts: Array = []
		for c in [[-1.0, -1.0], [-1.0, 1.0], [1.0, 1.0], [1.0, -1.0]]:
			corners.append(mid + n * absf(n.dot(h)) + along * (width * 0.5 * c[0]) + Vector3.UP * (h.y * c[1]))
			counts.append(Vector2((c[0] * 0.5 + 0.5) * bays, (c[1] * 0.5 + 0.5) * floors))
		if (corners[2] - corners[0]).cross(corners[1] - corners[0]).dot(n) < 0.0:      # wound so it faces outwards
			corners.reverse()
			counts.reverse()
		# Which windows are lit must differ from wall to wall: each wall has a number of its own.
		wall_number += 1.0
		_quad(m, corners[0], corners[1], corners[2], corners[3], wall, counts, Vector2(own + wall_number * 7.31, which))
		if windows and m.has("walls"):
			var at: Vector3 = m.get("at", Vector3.ZERO)
			var low := mid + n * absf(n.dot(h)) - Vector3.UP * h.y + at
			m["walls"].append({"o": low - along * (width * 0.5), "u": along * width, "v": Vector3.UP * size.y, "n": n, "bays": bays, "floors": floors, "style": style})
	var lin := wall.srgb_to_linear()
	var roof := Color(lin.r * 0.55, lin.g * 0.55, lin.b * 0.55).linear_to_srgb() if windows else wall
	_quad(m, mid + Vector3(-h.x, h.y, -h.z), mid + Vector3(-h.x, h.y, h.z), mid + Vector3(h.x, h.y, h.z), mid + Vector3(h.x, h.y, -h.z), roof)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	cs.position = mid
	m["body"].add_child(cs)


## A facade's window as the shader draws it: [width of a bay, height of a floor, sill, windows on the ground floor, glass colour].
static func _window_of(style: int) -> Array:
	var d: Dictionary = _facades[style] if style < _facades.size() else {}
	var w: Dictionary = d.get("window", {})
	var glass := Color.from_string(str(d.get("glass", "")), Color.BLACK) if d.has("glass") else Color(0.16, 0.21, 0.28).linear_to_srgb()
	return [clampf(float(w.get("width", 0.52)), 0.05, 1.0), clampf(float(w.get("height", 0.46)), 0.05, 0.95), clampf(float(w.get("sill", 0.34)), 0.0, 0.9),
		bool(d.get("ground_windows", true)), glass]


## The pane of window `ix` across and `iy` up on a wall (one of the "walls" a block's Buildings
## mesh carries), in the block's own space: {} if that floor has no windows, else its lower
## corner "o", its sides "u" and "v", the way it faces "n", its middle "mid" and its glass colour.
static func pane(wall: Dictionary, ix: int, iy: int) -> Dictionary:
	var w := _window_of(int(wall["style"]))
	if ix < 0 or iy < 0 or ix >= int(wall["bays"]) or iy >= int(wall["floors"]) or (iy == 0 and not w[3]):
		return {}
	var u: Vector3 = wall["u"] / float(wall["bays"])
	var v: Vector3 = wall["v"] / float(wall["floors"])
	var o: Vector3 = wall["o"] + u * (float(ix) + 0.5 - float(w[0]) * 0.5) + v * (float(iy) + float(w[2]))
	return {"o": o, "u": u * float(w[0]), "v": v * float(w[1]), "n": wall["n"], "mid": o + (u * float(w[0]) + v * float(w[1])) * 0.5, "glass": w[4], "ix": ix, "iy": iy}


## The pane of painted-on glass at `p` (in the block's own space), if `p` is on one: see pane(). {} if it is on wall, or on nothing.
static func window_at(walls: Array, p: Vector3) -> Dictionary:
	for wall: Dictionary in walls:
		var rel: Vector3 = p - wall["o"]
		if absf(rel.dot(wall["n"])) > 0.2:
			continue
		var s: float = rel.dot(wall["u"]) / wall["u"].length_squared()
		var t: float = rel.dot(wall["v"]) / wall["v"].length_squared()
		if s < 0.0 or s > 1.0 or t < 0.0 or t > 1.0:
			continue
		var got := pane(wall, mini(int(s * float(wall["bays"])), int(wall["bays"]) - 1), mini(int(t * float(wall["floors"])), int(wall["floors"]) - 1))
		if got.is_empty():
			continue
		var in_pane: Vector3 = p - got["o"]
		var a: float = in_pane.dot(got["u"]) / got["u"].length_squared()
		var b: float = in_pane.dot(got["v"]) / got["v"].length_squared()
		if a >= 0.0 and a <= 1.0 and b >= 0.0 and b <= 1.0:
			return got
	return {}


## Every pane whose middle is within `radius` of `p` (in the block's own space), nearest first, `most` at the most.
static func windows_near(walls: Array, p: Vector3, radius: float, most: int) -> Array:
	var found: Array = []
	for wall: Dictionary in walls:
		var rel: Vector3 = p - wall["o"]
		if absf(rel.dot(wall["n"])) > radius:
			continue
		var s: float = rel.dot(wall["u"]) / wall["u"].length()
		var t: float = rel.dot(wall["v"]) / wall["v"].length()
		var bay: float = wall["u"].length() / float(wall["bays"])
		var storey: float = wall["v"].length() / float(wall["floors"])
		if s < -radius or t < -radius or s > wall["u"].length() + radius or t > wall["v"].length() + radius:
			continue
		for ix in range(maxi(0, int(floorf((s - radius) / bay))), mini(int(wall["bays"]) - 1, int(floorf((s + radius) / bay))) + 1):
			for iy in range(maxi(0, int(floorf((t - radius) / storey))), mini(int(wall["floors"]) - 1, int(floorf((t + radius) / storey))) + 1):
				var got := pane(wall, ix, iy)
				if not got.is_empty() and got["mid"].distance_to(p) <= radius:
					found.append(got)
	found.sort_custom(func(a, b): return a["mid"].distance_squared_to(p) < b["mid"].distance_squared_to(p))
	return found.slice(0, most)


## The detail for one building. Into `into` (see sink()) if given, where the rest of the
## block's buildings are; otherwise a mesh of its own, "Detail", on the building's body.
static func add(b: Dictionary, body: Node3D, size: Vector3, into = null) -> void:
	if not wanted(b, size):
		return
	var pos: Array = b.get("pos", [0, 0, 0])
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("%s %d %d" % [b.get("id", ""), int(pos[0]), int(pos[2])])
	var wall := Color.from_string(str(b.get("color", "#9a8f7d")), Color.GRAY)
	var enter: bool = b.get("enterable", false)
	var m: Dictionary = into if into != null else {"v": PackedVector3Array(), "n": PackedVector3Array(), "c": PackedColorArray(), "i": PackedInt32Array(), "body": body}
	var had: int = m["v"].size()
	var top := size.y + (0.2 if enter else 0.0)        # a building you walk into already has a roof slab

	var roof := _roof_kind(b, size)
	var roof_col := Color.from_string(str(b.get("roof_color", ROOFS[rng.randi() % ROOFS.size()])), Color.DIM_GRAY)
	if roof == "pitched":
		_pitched(m, size, top, wall, roof_col, rng)
	elif roof == "flat":
		# A cap a little wider than the walls: a cornice from the street, a parapet from above.
		_box(m, Vector3(0, top + 0.175, 0), Vector3(size.x + 0.3, 0.35, size.z + 0.3), wall.darkened(0.28), true)
		if b.get("clutter", true):
			_clutter(m, size, top + 0.35, wall, rng)

	if not enter:
		_box(m, Vector3(0, 0.25, 0), Vector3(size.x + 0.12, 0.5, size.z + 0.12), wall.darkened(0.32), false)
		var front := str(b.get("front", "door"))
		if front != "none":
			_front(m, b, size, wall, front, rng)

	if m["v"].size() == had:
		return
	body.set_meta("detail", true)        # (tests ask whether a building got any)
	if into != null:
		return
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = m["v"]
	arrays[Mesh.ARRAY_NORMAL] = m["n"]
	arrays[Mesh.ARRAY_COLOR] = m["c"]
	arrays[Mesh.ARRAY_INDEX] = m["i"]
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mi := MeshInstance3D.new()
	mi.name = "Detail"
	mi.mesh = mesh
	mi.material_override = _the_material()
	body.add_child(mi)


static func _roof_kind(b: Dictionary, size: Vector3) -> String:
	if b.has("roof"):
		return str(b["roof"])
	return "flat" if b.get("enterable", false) or size.y > 11.0 else "pitched"


## How high the ridge of a pitched roof stands above the walls.
static func _rise(size: Vector3) -> float:
	return clampf(minf(size.x, size.z) * 0.21, 1.0, 3.2)


static func _pitched(m: Dictionary, size: Vector3, top: float, wall: Color, roof: Color, rng: RandomNumberGenerator) -> void:
	var along_x := size.x >= size.z                    # the ridge runs the long way
	var half_len := (size.x if along_x else size.z) * 0.5
	var half_span := (size.z if along_x else size.x) * 0.5
	var rise := _rise(size)
	var over := 0.35                                   # how far the roof overhangs the walls
	var drop := over * rise / half_span                # ...and so how far below the wall top its edge hangs
	# Corners named by (along the ridge, across it): eaves at the wall top, ridge above the middle.
	var pts: Array = []
	for end in [-1.0, 1.0]:
		for side in [-1.0, 0.0, 1.0]:
			var l: float = end * (half_len + over)
			var s: float = side * (half_span + over)
			var y: float = top + rise if side == 0.0 else top - drop
			pts.append(Vector3(l, y, s) if along_x else Vector3(s, y, l))
	# pts: 0 eave-, 1 ridge, 2 eave+ at one end; 3, 4, 5 at the other.
	# Each slope twice: the tiles on top, a dark underside for the overhang. (Laid out with
	# the ridge along z the corners run the other way round, so top and underside swap.)
	var upper := roof if along_x else roof.darkened(0.45)
	var lower := roof.darkened(0.45) if along_x else roof
	_quad(m, pts[0], pts[3], pts[4], pts[1], upper)
	_quad(m, pts[1], pts[4], pts[5], pts[2], upper)
	_quad(m, pts[1], pts[4], pts[3], pts[0], lower)
	_quad(m, pts[2], pts[5], pts[4], pts[1], lower)
	# The gable ends: the wall carried up to the ridge.
	for end in [-1.0, 1.0]:
		var l: float = end * half_len
		var a := Vector3(l, top, -half_span) if along_x else Vector3(-half_span, top, l)
		var b := Vector3(l, top, half_span) if along_x else Vector3(half_span, top, l)
		var c := Vector3(l, top + rise, 0) if along_x else Vector3(0, top + rise, l)
		_tri(m, a, b, c, wall.darkened(0.06), _patterned(m))
		_tri(m, b, a, c, wall.darkened(0.06), _patterned(m))
	var shape := ConvexPolygonShape3D.new()
	shape.points = PackedVector3Array(pts)
	var cs := CollisionShape3D.new()
	cs.shape = shape
	m["body"].add_child(cs)
	# A chimney on anything house-sized.
	if half_span <= 6.5 and size.y <= 10.0 and rng.randf() < 0.75:
		var l := half_len * rng.randf_range(0.25, 0.6) * (1.0 if rng.randf() < 0.5 else -1.0)
		var s := half_span * 0.35 * (1.0 if rng.randf() < 0.5 else -1.0)
		var h := rise + 0.9
		var at := Vector3(l, top + h * 0.5, s) if along_x else Vector3(s, top + h * 0.5, l)
		_box(m, at, Vector3(0.8, h, 0.8), Color.from_string("#6a4a3c", Color.BROWN), true)
		_box(m, at + Vector3(0, h * 0.5 + 0.1, 0), Vector3(0.95, 0.2, 0.95), Color.from_string("#3a3432", Color.BLACK), false)


## Things on a flat roof: air conditioners, a stair hut; on a tower, a plant room and a mast.
## The lids on roof huts and plant rooms are solid (item 192); with --helland-break=lid they are
## drawn only, as before, and tools/heli_land.gd's towers roof must FAIL.
static var LID_SOLID := not OS.get_cmdline_user_args().has("--helland-break=lid")


static func _clutter(m: Dictionary, size: Vector3, top: float, wall: Color, rng: RandomNumberGenerator) -> void:
	var span := minf(size.x, size.z)
	if span < 8.0:
		return
	var metal := Color.from_string("#8e9296", Color.GRAY)
	if size.y >= 30.0:
		var room := Vector3(size.x * rng.randf_range(0.45, 0.62), rng.randf_range(3.5, 5.5), size.z * rng.randf_range(0.45, 0.62))
		_box(m, Vector3(0, top + room.y * 0.5, 0), room, wall.darkened(0.18), true)
		# Its lid is solid too: a helicopter set down on the plant room stands on what is drawn,
		# not 0.3 m inside it (item 192: everything a helicopter can be landed on is a solid).
		_box(m, Vector3(0, top + room.y + 0.15, 0), Vector3(room.x + 0.3, 0.3, room.z + 0.3), wall.darkened(0.35), LID_SOLID)
		if rng.randf() < 0.7:
			var tall := rng.randf_range(6.0, 11.0)
			_box(m, Vector3(room.x * 0.3, top + room.y + tall * 0.5, room.z * -0.3), Vector3(0.28, tall, 0.28), Color.from_string("#3a3d42", Color.BLACK), false)
		return
	if rng.randf() < 0.55:
		var hut := Vector3(2.6, 2.5, 2.4)
		var at := Vector3(rng.randf_range(-0.3, 0.3) * size.x, top + hut.y * 0.5, rng.randf_range(-0.3, 0.3) * size.z)
		_box(m, at, hut, wall.darkened(0.2), true)
		_box(m, at + Vector3(0, hut.y * 0.5 + 0.08, 0), Vector3(hut.x + 0.2, 0.16, hut.z + 0.2), wall.darkened(0.4), LID_SOLID)      # (solid: item 192)
	for n in 1 + rng.randi() % 3:
		var unit := Vector3(rng.randf_range(1.2, 2.0), rng.randf_range(0.8, 1.2), rng.randf_range(1.0, 1.4))
		var at := Vector3(rng.randf_range(-0.36, 0.36) * size.x, top + unit.y * 0.5, rng.randf_range(-0.36, 0.36) * size.z)
		_box(m, at, unit, metal.darkened(rng.randf() * 0.2), true)


## The wall of a building nearest the edge of its block: where the street is.
static func street_wall(b: Dictionary, size: Vector3) -> String:
	if b.has("door"):
		return str(b["door"])
	var pos: Array = b.get("pos", [0, 0, 0])
	var gaps := {
		"south": 50.0 - (pos[2] + size.z * 0.5), "north": 50.0 + (pos[2] - size.z * 0.5),
		"east": 50.0 - (pos[0] + size.x * 0.5), "west": 50.0 + (pos[0] - size.x * 0.5),
	}
	var best := "south"
	for wall in gaps:
		if gaps[wall] < gaps[best] - 0.01:
			best = wall
	return best


## A door (or a shop front) on the street side of a solid building.
static func _front(m: Dictionary, b: Dictionary, size: Vector3, wall: Color, kind: String, rng: RandomNumberGenerator) -> void:
	var which := street_wall(b, size)
	var out := Vector3.BACK                             # which way the wall faces
	var width := size.x
	match which:
		"north":
			out = Vector3.FORWARD
		"east":
			out = Vector3.RIGHT
			width = size.z
		"west":
			out = Vector3.LEFT
			width = size.z
	var along := out.cross(Vector3.UP)                  # along the wall
	var face := out * ((size.z if out.x == 0.0 else size.x) * 0.5)
	var leaf := Color.from_string(DOORS[rng.randi() % DOORS.size()], Color.BLACK)
	var stone := Color.from_string("#8a8a86", Color.GRAY)
	if kind == "shop" and width >= 6.0:
		# Who runs it decides its sign (item 284, core/shopfront.gd): a chain's house style, a
		# family's own, or an empty unit's "to let".
		var p := Shopfront.plan(b)
		var chain: bool = p.has("door")
		var band: Color = p["band"]
		var front_w := width - 1.2
		_slab(m, face + Vector3.UP * 1.45, along, out, front_w, 2.1, 0.08, p["glass"], p["glass_glow"])
		# Posts between the panes, and the door in one of the gaps (a chain's in the middle one).
		var panes := maxi(2, int(front_w / 2.6))
		var post: Color = p["frame"] if chain else wall.darkened(0.35)
		for n in panes + 1:
			_slab(m, face + along * (-front_w * 0.5 + front_w * n / panes) + Vector3.UP * 1.45, along, out, 0.16, 2.2, 0.14, post)
		var gap := rng.randi() % panes
		if chain and str(p["door"]) == "middle":
			gap = panes / 2
		var door_x := -front_w * 0.5 + front_w * (gap + 0.5) / panes
		_slab(m, face + along * door_x + Vector3.UP * 1.12, along, out, 1.1, 2.1, 0.12, p["frame"] if chain else leaf)
		_slab(m, face + Vector3.UP * 0.2, along, out, front_w, 0.4, 0.2, post.darkened(0.1) if chain else wall.darkened(0.4))
		var said := Shopfront.fascia(m, p, face, along, out, width, front_w, door_x, wall, size.y)
		var roll := rng.randf()
		var awning: bool = p["awning"] if chain else (b.get("awning", roll < 0.6) and p["kind"] != "empty")   # the dice, unless the building's file says ("awning": true or false)
		if awning:
			_slab(m, face + out * 0.75 + Vector3.UP * 2.5, along, out, front_w, 0.12, 1.5, band.darkened(0.25))
		if m.get("body") is Node:
			said.merge({"kind": p["kind"], "name": p["name"], "trade": p["trade"], "brand": str(p["brand"].get("id", "")),
				"landlord": str(p["landlord"].get("id", "")), "stand_in": p["stand_in"], "awning": awning, "door": gap, "panes": panes})
			var signs: Array = (m["body"] as Node).get_meta("shop_signs", [])
			signs.append(said)
			(m["body"] as Node).set_meta("shop_signs", signs)     # (tests read who each front says runs it)
		return
	var offset := 0.0 if width < 7.0 else width * rng.randf_range(-0.28, 0.28)
	var at := face + along * offset
	if size.y >= 12.0 and width >= 10.0:
		# A big building: glass doors under a canopy.
		_slab(m, at + Vector3.UP * 1.5, along, out, 3.4, 3.0, 0.14, wall.darkened(0.4))
		_slab(m, at + Vector3.UP * 1.4, along, out, 2.8, 2.7, 0.2, Color.from_string("#1c2733", Color.BLACK))
		_slab(m, at + Vector3.UP * 1.4, along, out, 0.12, 2.7, 0.24, wall.darkened(0.4))
		_slab(m, at + out * 0.9 + Vector3.UP * 3.25, along, out, 4.6, 0.22, 2.0, wall.darkened(0.3))
		_slab(m, at + out * 0.5 + Vector3.UP * 0.09, along, out, 4.2, 0.18, 1.2, stone)
		return
	_slab(m, at + Vector3.UP * 1.2, along, out, 1.5, 2.4, 0.1, wall.lightened(0.3))
	_slab(m, at + Vector3.UP * 1.08, along, out, 1.08, 2.15, 0.16, leaf)
	_slab(m, at + out * 0.3 + Vector3.UP * 0.09, along, out, 1.8, 0.18, 0.7, stone)
	if rng.randf() < 0.4:                               # a little porch roof
		_slab(m, at + out * 0.45 + Vector3.UP * 2.6, along, out, 2.0, 0.12, 0.95, wall.darkened(0.35))


# --- building the mesh ---

## A box stuck on a wall: `width` along the wall, `height` up, standing `depth` out from `at`.
static func _slab(m: Dictionary, at: Vector3, along: Vector3, out: Vector3, width: float, height: float, depth: float, colour: Color, glow: float = 0.0) -> void:
	var size := Vector3(absf(along.x) * width + absf(out.x) * depth, height, absf(along.z) * width + absf(out.z) * depth)
	_box(m, at, size, colour, false, false, Vector3.ZERO, glow)


## What a face with the building's wall pattern and no windows carries (see SHADER).
static func _patterned(m: Dictionary) -> Vector2:
	var style := int(m.get("style", 0))
	return Vector2(0.0, -float(style + 1)) if style > 0 and m.has("uv") else Vector2.ZERO


static func _box(m: Dictionary, center: Vector3, size: Vector3, colour: Color, solid: bool, flat: bool = false, outer: Vector3 = Vector3.ZERO, glow: float = 0.0) -> void:
	var h := size * 0.5
	for axis in 3:
		for way in [-1.0, 1.0]:
			var n := Vector3.ZERO
			n[axis] = way
			var u := Vector3.ZERO
			var v := Vector3.ZERO
			u[(axis + 1) % 3] = 1.0
			v[(axis + 2) % 3] = 1.0
			if way < 0.0:
				var swap := u
				u = v
				v = swap
			var mid := center + n * h[axis]
			var du := u * (u.abs().dot(h))
			var dv := v * (v.abs().dot(h))
			# Top faces catch the light, undersides sit in shade: a little of that is painted in.
			var shade := colour.lightened(0.08) if n.y > 0.5 and not flat else colour
			var on_outside: bool = axis != 1 and outer != Vector3.ZERO and absf(mid[axis] - way * outer[axis]) < 0.02
			_quad(m, mid - du - dv, mid - du + dv, mid + du + dv, mid + du - dv, shade, [], _patterned(m) if on_outside else Vector2(glow, 0.0))
	if solid:
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = size
		cs.shape = bs
		cs.position = center
		m["body"].add_child(cs)


## counts, kind: for a wall with painted-on windows (see SHADER); a plain face leaves them out.
static func _quad(m: Dictionary, a: Vector3, b: Vector3, c: Vector3, d: Vector3, colour: Color, counts: Array = [], kind: Vector2 = Vector2.ZERO) -> void:
	var first: int = m["v"].size()
	var n := (c - a).cross(b - a).normalized()
	var lin := colour.srgb_to_linear()
	var at: Vector3 = m.get("at", Vector3.ZERO)
	var corner := 0
	for p in [a, b, c, d]:
		m["v"].append(p + at)
		m["n"].append(n)
		m["c"].append(lin)
		if m.has("uv"):
			m["uv"].append(counts[corner] if not counts.is_empty() else Vector2.ZERO)
			m["uv2"].append(kind)
		corner += 1
	m["i"].append_array([first, first + 1, first + 2, first, first + 2, first + 3])


static func _tri(m: Dictionary, a: Vector3, b: Vector3, c: Vector3, colour: Color, kind: Vector2 = Vector2.ZERO) -> void:
	var first: int = m["v"].size()
	var n := (c - a).cross(b - a).normalized()
	var lin := colour.srgb_to_linear()
	var at: Vector3 = m.get("at", Vector3.ZERO)
	for p in [a, b, c]:
		m["v"].append(p + at)
		m["n"].append(n)
		m["c"].append(lin)
		if m.has("uv"):
			m["uv"].append(Vector2.ZERO)
			m["uv2"].append(kind)
	m["i"].append_array([first, first + 1, first + 2])
