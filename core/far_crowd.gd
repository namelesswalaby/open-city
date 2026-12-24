extends Node3D
## The far crowd: people and cars seen in the distance, where there are no real ones.
##
## Real pedestrians and traffic (mods/base/scripts/ambient.gd) are whole things: bodies,
## drivers, limbs, a place on the network. They live within about 110 m (people) and
## 140 m (cars) of a player, because that is what a whole thing costs. With real buildings
## out to 800 m that left every street past the first corner empty. This fills them: a
## stand-in person is three boxes and a stand-in car nine, all of them drawn in two
## batches and moved by arithmetic. Nobody here can be hit, stopped or spoken to, and
## nothing here is sent over the network.
##
## Every machine works the same crowd out for itself: where somebody is depends only on
## the shared clock (the radio's, which guests keep within a few milliseconds of the
## host's), on which pavement or road they belong to, and on the rules. So a host and a
## guest looking down the same street see the same cars on it.
##
## - A person belongs to one block's ring of pavement and walks round it for ever.
## - A car belongs to one straight line of road and drives along it for ever, straight
##   through every junction. It does not stop for lights or for anything else. From where
##   it can be seen from, it does not need to.
## - Anybody nearer than WALK_FROM / CAR_FROM to any player is not drawn: that ground
##   belongs to the real ones. Nothing is handed over: a far car that drives up to you
##   vanishes at CAR_FROM, and a real one is put on the road by the other script.
##
## How many there are follows the rules "Pedestrians" and "Traffic" (so a street far off
## is about as busy as the one you stand in), times the rule "Distant crowd".

const WALK_FROM := 110.0         # people nearer than this to a player are the real ones' business
const WALK_TO := 360.0           # past this a person is two dots high; not worth drawing
const CAR_FROM := 150.0
const CAR_TO := 700.0            # ...or as far as real blocks are built, if that is less
const WALK_SLOT := 20.0          # a ring of pavement has a place for somebody every so many metres; the rule says how many are taken
const CAR_SLOT := 80.0           # the same along a line of road, each way (the real traffic's own spacing)
const WALK_STEP := 20.5          # a ring's shape is kept as points this far apart (its side is 82 m)
const NEAR_PAVEMENT := 1200.0    # metres of pavement the real people are spread over, in the middle of town
const NEAR_SEGMENTS := 22.0      # stretches of road the real traffic is spread over
const REFRESH := 0.5             # seconds between looking again at which blocks and roads are in range
const PLACE_EVERY := 0.1         # seconds between working out where everybody is (the picture carries them on in between)
# Item 64: a far car that drove up to a player vanished at CAR_FROM drawn whole, in plain view
# on a motorway. Now it fades out over this many metres outside CAR_FROM (a person outside
# WALK_FROM), so by the edge it is not drawn. --reach-old: no fade (tools/popin.gd must FAIL).
const CAR_FADE := 70.0
const WALK_FADE := 40.0
var near_fades := not OS.get_cmdline_user_args().has("--reach-old")
# Item 266 (walaby, 2026-12-08, in the helicopter: "I was just flying over the highway and cars
# disappeared as I got closer to them"). From the air the ring inside CAR_FROM is in plain view, and
# the real traffic (16 cars over every road within 140 m) leaves a motorway in it nearly empty. So a
# far car is kept inside the ring of a player who is SKY_LOW or more above its road, unless a real
# vehicle is near its place: then it fades out by dither, wholly within REAL_CLEAR (3D metres), from
# REAL_CLEAR + REAL_FADE. The shader draws those inside the ring only for a camera high above them
# (from SKY_FROM, whole from SKY_FROM + SKY_BAND), so a player on the ground sees nothing new. Every
# machine works it out the same way: the players and the real cars are the same on each.
# --farsky-old: as before (tools/far_sky.gd must FAIL).
const SKY_LOW := 10.0            # metres a player must be above a far car's road for it to be kept inside the ring
const SKY_FROM := 14.0           # the camera's metres above a car where the shader starts to draw it inside the ring...
const SKY_BAND := 14.0           # ...and draws it whole this much higher
const REAL_CLEAR := 7.0          # a far car this near a real one is not drawn (one car's length and a bit)...
const REAL_FADE := 18.0          # ...and drawn whole from this much further off
var sky_old := OS.get_cmdline_user_args().has("--farsky-old")
# Item 424 (walaby, 2026-12-10, hovering in the helicopter over the city centre: "im watching card merge
# into each other without colliding"). The far cars kept inside a high player's ring drove through the
# real traffic there (which has bodies, stops at the lights and queues) and through each other at the
# junctions. On the city's own roads the real traffic covers the ring, so there a high player's ring is
# what a low player's is: the far car is handed over to the real traffic as it crosses in, in sight, and
# is not kept. Only motorways (where the real traffic is thin: item 266) keep their far cars inside it;
# the avenues and country roads, which the city centre is mostly made of, do not. --farsky-break=overlap: kept on every road, as before (tools/far_sky.gd --farsky-at must FAIL).
var sky_roads := OS.get_cmdline_user_args().has("--farsky-break=overlap")
# Item 291 (walaby, 2026-12-08, on the PC: "when airborne some cars appear as a series of dots and cars
# are still disappearing while in view"). The dither above read as dots from the air, and fading is not
# what the older games did: a car is taken away only where nobody sees it, added only where nobody
# sees it, and a stand-in swaps for the real car at the same place in one step. So, unless --view-old:
# - cars are never dithered: drawn whole or not at all (people keep their fade);
# - the host hands a far car that is about to cross into a player's ring, in that player's sight, to
#   the real traffic (mods/base/scripts/ambient.gd): a real car is put at its place, heading, speed and
#   colour, carrying its id (far_id), and on every machine a far car whose id a real vehicle carries is
#   not drawn, from the placing that vehicle exists at ("twins");
# - on each machine, by its own camera (core/view_cone.gd): a far car not drawn on the last placing is
#   not drawn now while it is in sight nearer than APPEAR_FROM (it waits until it is out of sight), and
#   one drawn on the last placing that the ring would take away stays while it is in sight and farther
#   than KEEP_FROM from every player (the helicopter coming down, a hand-over the host could not make);
# - inside a high player's ring far cars are kept whole, not faded by a real car near them.
const ViewCone := preload("res://core/view_cone.gd")
const APPEAR_FROM := 500.0       # metres: a far car may appear in sight past this (the edge of the crowd)
const CLOSE_FADE := 40.0         # item 676: metres over which a car on a way fades out before a closed stretch, and in after one
var closed_old := OS.get_cmdline_user_args().has("--closed-old")
const KEEP_FROM := 90.0          # metres from every player: nearer, a far car in the ring goes even in sight
const MERGE := 7.0               # metres: a far car the ring takes with a real one this near goes into it, even in sight
const STREET_SPEED := 12.0       # metres a second: the fastest a far car goes on a street of the squares (the slowest, 4 less)
const HAND_LOOK := 0.8          # seconds ahead the host looks for far cars about to cross into a ring (its looks are 0.5 s apart)
var _going: Array = []           # each anchor's metres a second, for the hand-over's look ahead
var view_old := OS.get_cmdline_user_args().has("--view-old")
var hand_once := OS.get_cmdline_user_args().has("--hand-once")
var view: Array = []             # this machine's camera: [where, which way, vertical fov, aspect]; empty: nothing is in sight
var _twins: Dictionary = {}      # Vector2i far car id -> true, for each real vehicle that carries one
var _shown: Dictionary = {}      # far car ids drawn on the last placing
var _shown_ready := false
var _shown_eye := Vector3.ZERO
var hand_wanted := false         # the host asks for hand-overs on the next placing
var hand_all := false            # before 2026-12-24: the host's look for hand-overs went through every far car in range (tools/hand_near.gd compares the two)
var hand_tight := false          # made fault (--handnear-break=tight): the bound leaves out how far a car and a player come in HAND_LOOK
var _near_look := false          # this placing walks only the roads near a player's ring
var handovers: Array = []        # ...and gets [id string, place, heading, speed, colour, kept (item 342)] for each
var stats_view := {"twins": 0, "held_out": 0, "kept_in": 0}
var drops: Dictionary = {}       # far car id -> why a car drawn on the last placing was not drawn on this one (tools/popin.gd); item 676: every path that leaves one out says why, and a car drawn again loses its label
var _dropped_now: Dictionary = {} # (item 676) the ids labelled on this placing, so the last catch-all does not overwrite them
var _real: PackedVector3Array = PackedVector3Array()     # the real vehicles' places, gathered when a player is up high
var stats_sky := {"kept": 0, "faded": 0, "hidden": 0}    # the last placing: far cars kept inside a high player's ring, of them partly faded, and those a real car left out
var sky_lines: Array = []        # tools/far_sky.gd: with `into`, each far car's [id, fifteenths faded, place]
# How many far people follows the hour (core/hours.gd, hours/people.json's on_foot), as the near
# ones do. --hours-flat: not (tools/hours.gd --hours=people must FAIL).
const Hours := preload("res://core/hours.gd")
var hours_flat := OS.get_cmdline_user_args().has("--hours-flat")
# And by the weather (Iteration 287, Part 8, WS5): the record's on_foot and cars, worked out on every
# machine from the same seed, day and hour, so a guest's far crowd thins as the host's does.
const Weather := preload("res://core/weather.gd")

const SHADER := """
shader_type spatial;
global uniform float oc_night;
uniform float since = 0.0;       // seconds since everybody was last put in place
uniform float near_from = 0.0;   // nearer the camera than this, not drawn at all (the real ones' ground: CAR_FROM, WALK_FROM)...
uniform float near_band = 0.0;   // ...and drawn whole only this much further out: in between, faded in by dither (item 64)
uniform float sky_from = 0.0;    // item 266: a camera this far above a car draws it inside near_from too...
uniform float sky_band = 0.0;    // ...wholly from this much higher (0: never)
varying vec3 paint;
varying float lamp;
varying float near_a;
void vertex() {
	vec3 origin = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	near_a = near_band > 0.0 ? clamp((distance(origin.xz, CAMERA_POSITION_WORLD.xz) - near_from) / near_band, 0.0, 1.0) : 1.0;
	if (sky_band > 0.0) {
		near_a = mix(near_a, 1.0, clamp((CAMERA_POSITION_WORLD.y - origin.y - sky_from) / sky_band, 0.0, 1.0));
	}
	// Item 266: how far a car is faded out by a real one near it, in fifteenths, rides in its red
	// (red + 2 * fifteenths: a colour's own red is never 2 or more).
	float gone = floor(INSTANCE_CUSTOM.r * 0.5);
	near_a *= 1.0 - gone / 15.0;
	// A corner's own colour (alpha 1), or the one this person or car was given (alpha 0).
	paint = mix(vec3(INSTANCE_CUSTOM.r - 2.0 * gone, INSTANCE_CUSTOM.g, INSTANCE_CUSTOM.b), COLOR.rgb, COLOR.a);
	lamp = UV.x;
	// Each is put in place a few times a second; in between it is carried forward here, at
	// its own speed (the fourth number it was given), the way it faces.
	VERTEX.z += INSTANCE_CUSTOM.a * since;
	VERTEX.y += UV.y * abs(sin(TIME * 7.0 + INSTANCE_CUSTOM.a * 40.0)) * 0.05;      // a walker's step
}
void fragment() {
	if (near_a < 1.0 && near_a <= fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))))) {
		discard;      // (a fade without the see-through pass: a share of the pixels, more as it nears the edge)
	}
	ALBEDO = paint;
	ROUGHNESS = 1.0;
	EMISSION = paint * lamp * (0.15 + 2.5 * oc_night);      // head and tail lamps
}
"""

var main: Node
var city: Node3D
var stats := {"people": 0, "cars": 0, "rings": 0, "roads": 0, "usec": 0, "frames": 0}

var _people: MultiMesh
var _cars: MultiMesh
var _walkers: Array = []         # everybody on a ring of pavement in range: [key, slot, points, where they start, metres a second (signed), how far in from the line, how tall, shirt]
var _lanes: Array = []           # each side of each stretch of road in range: [line and way, low end along the line, points, the lane's offset, way, speed, where car 0 starts]
var _way_lanes: Array = []       # each lane of each way, for each run of its stretches in range: [line, from (metres along the run), how far, which way, the lane's offset, 1 or -1, speed, where car 0 starts]
var _rings := 0
var _roads := 0
var _mats: Array = []            # the people's material and the cars'
var _placed := [0.0, 0.0]        # how long ago each was put in place
var _turn := 0
var _shapes: Dictionary = {}     # ring or road key -> its points, kept once worked out
var _timer := 0.0
var _on := true
var _walk_fill := 0.0
var _car_fill := 0.0
var _way_fill := 0.0
# Item 246 (walaby, 2026-12-07: "id love to see more drivers"): the far cars follow the hour as the
# near ones do (hours/traffic.json's cars, so 02:00 is quiet on every road at every distance), and a
# way's lanes are fuller than a street's by traffic/reach.json's far_way_fill (the motorways and
# main roads carry the traffic). road_old: as before, the same at every hour and on every road
# (tools/road_life.gd --roadlife-old).
var road_old := false
## --farcrowd-fault=off: switched off, it still works every frame as before P101 (tools/longdrive.gd's
## F1 must FAIL with it).
var fault_off_works := "--farcrowd-fault=off" in OS.get_cmdline_user_args()


func setup(m: Node) -> void:
	main = m
	city = main.city
	var shader := Shader.new()
	shader.code = SHADER
	for i in 2:
		var mat := ShaderMaterial.new()
		mat.shader = shader
		_mats.append(mat)
	if near_fades:
		_mats[0].set_shader_parameter("near_from", WALK_FROM)
		_mats[0].set_shader_parameter("near_band", WALK_FADE)
	if near_fades and view_old:
		_mats[1].set_shader_parameter("near_from", CAR_FROM)
		_mats[1].set_shader_parameter("near_band", CAR_FADE)
	if not sky_old and view_old:
		_mats[1].set_shader_parameter("sky_from", SKY_FROM)
		_mats[1].set_shader_parameter("sky_band", SKY_BAND)
	_people = _batch("People", _person_mesh(), _mats[0])
	_cars = _batch("Cars", _car_mesh(), _mats[1])


func _batch(called: String, mesh: Mesh, mat: Material) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.instance_count = 1024
	mm.visible_instance_count = 0
	var mmi := MultiMeshInstance3D.new()
	mmi.name = called
	mmi.multimesh = mm
	mmi.material_override = mat
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mmi.custom_aabb = AABB(Vector3(-1e5, -1e3, -1e5), Vector3(2e5, 2e3, 2e5))      # they are all over the map: never left out for being "off screen"
	add_child(mmi)
	return mm


func _process(delta: float) -> void:
	if main == null or city == null or not main.get("in_game") or DisplayServer.get_name() == "headless":
		return
	var cam := get_viewport().get_camera_3d()
	if cam == null or not main.radio.clock_known():
		return
	var size := get_viewport().get_visible_rect().size
	view = [cam.global_position, -cam.global_basis.z, cam.fov, size.x / maxf(1.0, size.y)]
	step(cam.global_position, delta)


## A frame of the far crowd seen from `eye` (_process; tools/far_off.gd calls it headless, P101).
func step(eye: Vector3, delta: float) -> void:
	var began := Time.get_ticks_usec()
	_timer -= delta
	if _timer <= 0.0:
		_timer = REFRESH
		_look_round(eye)
	# P101 (the game on a slow machine): switched off, the far crowd is not drawn at all and does
	# nothing a frame; before, it still set its two materials and drew two empty batches each frame.
	var drawn := _on or fault_off_works
	for mmi in get_children():
		if mmi is MultiMeshInstance3D and mmi.visible != drawn:
			mmi.visible = drawn
	if not drawn:
		_people.visible_instance_count = 0
		_cars.visible_instance_count = 0
		stats["people"] = 0
		stats["cars"] = 0
		stats["usec"] += Time.get_ticks_usec() - began
		stats["frames"] += 1
		return
	# People on one frame, cars on another, each every PLACE_EVERY.
	_placed[0] += delta
	_placed[1] += delta
	if _placed[_turn] >= PLACE_EVERY:
		if _turn == 0:
			stats["people"] = _place_people(eye, main.radio.now(), _anchors(), true)
			_people.visible_instance_count = stats["people"]
		else:
			stats["cars"] = _place_cars(eye, main.radio.now(), _anchors(), true)
			_cars.visible_instance_count = stats["cars"]
		_placed[_turn] = 0.0
		_turn = 1 - _turn
	_mats[0].set_shader_parameter("since", _placed[0])
	_mats[1].set_shader_parameter("since", _placed[1])
	stats["usec"] += Time.get_ticks_usec() - began
	stats["frames"] += 1


func _anchors() -> Array:
	var out: Array = []
	for p in main.players.get_children():
		out.append(p.global_position)
	return out


## Which rings of pavement and stretches of road are near enough to somewhere to matter,
## and how full the rules say they are.
func _look_round(eye: Vector3, rules: Array = []) -> void:
	_on = bool(Rules.get_value("base:far_crowd", true)) if rules.is_empty() else bool(rules[2])
	if not _on and not fault_off_works:      # (P101: switched off, nothing of the hour, the weather or the files is looked up)
		_walk_fill = 0.0
		_car_fill = 0.0
		_way_fill = 0.0
		_walkers.clear()
		_lanes.clear()
		_way_lanes.clear()
		_rings = 0
		_roads = 0
		return
	var share := 1.0 if _on else 0.0
	var want_people := float(Rules.get_value("base:pedestrians", 0)) if rules.is_empty() else float(rules[0])
	# By the hour, as the real ones (Iteration 266, T2, R5): the rule's number is 13:00's. Every
	# machine has the host's hour and the same files, so a guest's far crowd is the host's (R3).
	if not hours_flat:
		want_people = minf(roundf(want_people * Hours.share("people", "on_foot", float(Rules.get_value("base:time_of_day", 13.0)))), want_people)
	var want_cars := float(Rules.get_value("base:traffic", 0)) if rules.is_empty() else float(rules[1])
	if not hours_flat and not road_old:      # (never below reach.json's far_night_floor: far off, a few lamps on the roads all night)
		var floor := float(Mods.data_by_id("traffic").get("base:reach", {}).get("far_night_floor", 0.0))
		want_cars = want_cars * maxf(floor, Hours.share("traffic", "cars", float(Rules.get_value("base:time_of_day", 13.0))))
	var sky := Weather.now()
	want_people = minf(roundf(want_people * float(sky.get("on_foot", 1.0))), want_people)
	want_cars = minf(roundf(want_cars * float(sky.get("cars", 1.0))), want_cars)
	_walk_fill = clampf(want_people * WALK_SLOT / NEAR_PAVEMENT, 0.0, 1.0) * share
	_car_fill = clampf(want_cars / NEAR_SEGMENTS * 0.5 * CAR_SLOT / city.cell_size, 0.0, 1.0) * share
	var way_more := 1.0 if road_old else float(Mods.data_by_id("traffic").get("base:reach", {}).get("far_way_fill", 1.0))
	_way_fill = clampf(want_cars * way_more / NEAR_SEGMENTS * 0.5 * CAR_SLOT / city.cell_size, 0.0, 1.0) * share
	_walkers.clear()
	_lanes.clear()
	_way_lanes.clear()
	_rings = 0
	_roads = 0
	if not _on:
		return
	var size: float = city.cell_size
	var reach := int(ceil((WALK_TO + size) / size))
	var mid: Vector2i = city.cell_of(eye)
	if _walk_fill > 0.0:
		for dy in range(-reach, reach + 1):
			for dx in range(-reach, reach + 1):
				var k := mid + Vector2i(dx, dy)
				if not city.cells.has(k) or not city.cells[k]["block"].get("pavement_ring", true):
					continue
				var o: Vector3 = city.origin(k)
				if Vector2(o.x - eye.x, o.z - eye.z).length() > WALK_TO + size * 0.75:
					continue
				_rings += 1
				var key := k.x * 4099 + k.y
				var pts := _ring_shape(k)
				for slot in int(pts.size() * WALK_STEP / WALK_SLOT):
					if _h(key, slot, 1) >= _walk_fill:
						continue
					var way := 1.0 if _h(key, slot, 2) < 0.5 else -1.0
					_walkers.append([key, slot, pts, slot * WALK_SLOT + _h(key, slot, 3) * WALK_SLOT, way * (1.25 + 0.6 * _h(key, slot, 4)),
							(_h(key, slot, 5) - 0.5) * 1.6, 0.92 + 0.16 * _h(key, slot, 6), _shirt(_h(key, slot, 7), _h(key, slot, 8), _h(key, slot, 9))])
	if _car_fill > 0.0 or _way_fill > 0.0:
		var far := minf(CAR_TO, float(city.shell_within))
		var way_near: Dictionary = {}    # way -> its stretches in range, by their place in its run
		for seg in city.road_segments_near([eye], far + size * 0.5):
			if city.is_way(seg[0], seg[1]):
				var id: int = city.ways.edges[city._road_key(seg[0], seg[1])]
				var w: int = city.ways.seg_way[id]
				if not way_near.has(w):
					way_near[w] = []
				way_near[w].append(city.ways.seg_at[id])
				continue             # (a way's cars run its whole length, not one stretch: below)
			var a: Vector2i = seg[0]
			var b: Vector2i = seg[1]
			if b < a:
				a = seg[1]
				b = seg[0]
			var upright := a.x == b.x                       # the road runs along z
			var line := (a.x * 2 + 1) if upright else (a.y * 2)
			var low := float(a.y if upright else a.x) * size
			var shape := _road_shape(a, b)
			var along: Vector3 = ((shape[shape.size() - 1] - shape[0]) * Vector3(1, 0, 1)).normalized()
			_roads += 1
			var lane: float = city.LANE
			for way: int in [1, -1]:
				_lanes.append([line * 2 + (1 if way > 0 else 0), low, shape, along.cross(Vector3.UP) * (lane * way), way, STREET_SPEED - 4.0 + 4.0 * _h(line, way, 11), _h(line, way, 12) * CAR_SLOT])
		# A way: each of its lanes is a line of cars along the whole run, round and round,
		# drawn where its stretches are in range. (They follow its bends and its decks.)
		for w: int in way_near:
			var def: Dictionary = city.ways.list[w]
			if not def.get("traffic", true):
				continue                     # (item 837, run 2: a way the map shuts to traffic has no far cars, so the others need no per-car ask)
			var shape: Array = _way_shape(w)
			var whole: float = shape[1][shape[1].size() - 1]
			var spans: Array = []            # the stretches in range, as [from, to] metres along the run, next ones joined
			way_near[w].sort()
			for n: int in way_near[w]:
				var s0: float = shape[1][n]
				var s1: float = shape[1][n + 1]
				if not spans.is_empty() and absf(spans[-1][1] - s0) < 0.01:
					spans[-1][1] = s1
				else:
					spans.append([s0, s1])
			_roads += way_near[w].size()
			var each: int = city.ways.lanes_each_way(def)
			for way: int in ([1] if def["one_way"] else [1, -1]):
				for n in each:
					var mine := -1 - (w * 64 + n * 2 + (1 if way > 0 else 0))      # (below zero: never the same as a street's line)
					var offset: float = city.ways.lane_offset(def, n)
					for span: Array in spans:
						_way_lanes.append([mine, span[0], span[1] - span[0], w, offset * way, way, float(def["speed"]) * (0.8 + 0.25 * _h(mine, w, 11)), _h(mine, w, 12) * whole])
	stats["rings"] = _rings
	stats["roads"] = _roads


## A way's run as [its places with the road's height, metres along the run to each].
func _way_shape(w: int) -> Array:
	var key := Vector3i(w, -1048576, 3)
	if _shapes.has(key):
		return _shapes[key]
	var pts := PackedVector3Array()
	var along := PackedFloat32Array()
	for k: Vector2i in city.ways.list[w]["keys"]:
		var p: Vector3 = city.corner_pos(k)
		along.append(0.0 if pts.is_empty() else along[along.size() - 1] + Vector2(p.x - pts[pts.size() - 1].x, p.z - pts[pts.size() - 1].z).length())
		pts.append(p)
	_shapes[key] = [pts, along]
	return _shapes[key]


## A block's ring of pavement as points on the ground, WALK_STEP apart, closed.
func _ring_shape(k: Vector2i) -> PackedVector3Array:
	var key := Vector3i(k.x, k.y, 0)
	if _shapes.has(key):
		return _shapes[key]
	var r: float = city.cell_size * 0.5 - city.ROAD_HALF - 2.0      # the line the real people walk (city.pavement_loops)
	var o: Vector3 = city.origin(k)
	var corners := [Vector3(-r, 0, -r), Vector3(r, 0, -r), Vector3(r, 0, r), Vector3(-r, 0, r)]
	var per_side := int(round(2.0 * r / WALK_STEP))
	var pts := PackedVector3Array()
	for side in 4:
		for i in per_side:
			var p: Vector3 = corners[side].lerp(corners[(side + 1) % 4], float(i) / per_side)
			pts.append(Vector3(o.x + p.x, city.height(o.x + p.x, o.z + p.z), o.z + p.z))
	_shapes[key] = pts
	return pts


## The middle of the road between two junctions as points on the ground, low end first.
func _road_shape(a: Vector2i, b: Vector2i) -> PackedVector3Array:
	var key := Vector3i(a.x, a.y, 1 if a.x == b.x else 2)
	if _shapes.has(key):
		return _shapes[key]
	var pa: Vector3 = city.corner_pos(a)
	var pb: Vector3 = city.corner_pos(b)
	var pts := PackedVector3Array()
	for i in 6:
		var p := pa.lerp(pb, i / 5.0)
		pts.append(Vector3(p.x, city.height(p.x, p.z), p.z))
	_shapes[key] = pts
	return pts


## Puts the people where they are at a time on the clock, as seen from somewhere, leaving
## out whoever is too near one of the anchors (the players). Returns how many. With `draw`
## off nothing is drawn and `into` gets a line of numbers for each: what the tests compare
## between two machines.
func _place_people(eye: Vector3, t: float, anchors: Array, draw: bool, into: Array = []) -> int:
	var people := 0
	var most := _people.instance_count
	var from2 := WALK_FROM * WALK_FROM
	var to2 := WALK_TO * WALK_TO
	for w: Array in _walkers:
		var pts: PackedVector3Array = w[2]
		var n := pts.size()
		var speed: float = w[4]
		var s := fposmod(w[3] + speed * t, n * WALK_STEP) / WALK_STEP
		var i := int(s)
		var p0 := pts[i % n]
		var p1 := pts[(i + 1) % n]
		var p := p0.lerp(p1, s - i)
		if _flat2(p, eye) > to2 or _too_near(p, anchors, from2):
			continue
		if people >= most:
			break
		if draw:
			var dir := (p1 - p0).normalized() * signf(speed)
			var shirt: Color = w[7]
			shirt.a = absf(speed)
			_people.set_instance_transform(people, Transform3D(Basis.looking_at(-dir, Vector3.UP).scaled(Vector3(1, w[6], 1)), p + dir.cross(Vector3.UP) * w[5]))
			_people.set_instance_custom_data(people, shirt)
		elif into.size() < 4000:
			into.append("p %d %d %.1f %.1f" % [w[0], w[1], p.x, p.z])
		people += 1
	return people


## The same for the cars.
func _place_cars(eye: Vector3, t: float, anchors: Array, draw: bool, into: Array = []) -> int:
	var cars := 0
	var most := _cars.instance_count
	var from2 := CAR_FROM * CAR_FROM
	var to := minf(CAR_TO, float(city.shell_within))
	var to2 := to * to
	var size: float = city.cell_size
	var sky := _gather_real(anchors)
	stats_sky = {"kept": 0, "faded": 0, "hidden": 0}
	stats_view = {"twins": 0, "held_out": 0, "kept_in": 0}
	if drops.size() > 4096:
		drops.clear()
	_dropped_now.clear()
	if not draw:
		sky_lines.clear()
	_gather_twins()
	if _shown_ready and _flat2(eye, _shown_eye) > 300.0 * 300.0:
		_shown_ready = false               # (moved far at once: nothing to keep or hold back)
	_shown_eye = eye
	var shown_now: Dictionary = {}
	var hand := hand_wanted
	hand_wanted = false
	if hand:
		handovers.clear()
	for l: Array in _lanes:
		var mine: int = l[0]
		var low: float = l[1]
		var way: int = l[4]
		var speed: float = l[5]
		var base: float = l[6] + way * speed * t           # where car number 0 of this line is, along the line
		var number := int(ceil((low - base) / CAR_SLOT))
		while base + number * CAR_SLOT < low + size:
			var along := base + number * CAR_SLOT - low
			number += 1
			if _h(mine, number - 1, 13) >= _car_fill:
				_drop(Vector2i(mine, number - 1), "fill %.2f" % _car_fill)
				continue
			var pts: PackedVector3Array = l[2]
			var u := along / size * (pts.size() - 1)
			var i := mini(int(u), pts.size() - 2)
			var offset: Vector3 = l[3]
			var p := pts[i].lerp(pts[i + 1], u - i) + offset
			if _flat2(p, eye) > to2:
				_drop(Vector2i(mine, number - 1), "past %.0f" % to)
				continue
			var gone := _sky_gone(p, anchors, from2, sky and sky_roads)      # (item 424: not kept inside a high ring on the city's roads)
			var dir := (pts[i + 1] - pts[i]).normalized() * float(way)
			if not view_old:
				var key := Vector2i(mine, number - 1)
				var ringed := gone >= 15
				gone = _view_gone(key, p, eye, anchors, gone)
				if gone >= 15:
					continue
				shown_now[key] = true
				drops.erase(key)
				if cars >= most and _shown.has(key):
					drops[key] = "over %d" % most      # (item 676: past the batch's room it still counts as shown, though not drawn)
					_dropped_now[key] = true
				if hand:
					_hand_check(key, p, dir, speed, anchors, from2, ringed, not sky_roads)
			if gone >= 15:
				continue
			if cars >= most:
				continue                   # (item 676: as on the ways below)
			if draw:
				var long := 0.9 + 0.3 * _h(mine, number - 1, 14)
				var high := 0.95 + 0.4 * _h(mine, number - 1, 15) * _h(mine, number - 1, 15)
				var paint := _paint(_h(mine, number - 1, 16), _h(mine, number - 1, 17), _h(mine, number - 1, 18))
				paint.a = speed / long                          # carried forward along its own length, which is stretched
				paint.r += 2.0 * gone                           # (faded by a real car near it: the shader's `gone`)
				# A vehicle's front is +Z, so look "backwards" along the road (as the real traffic does).
				_cars.set_instance_transform(cars, Transform3D(Basis.looking_at(-dir, Vector3.UP).scaled(Vector3(1, high, long)), p))
				_cars.set_instance_custom_data(cars, paint)
			elif _near_look:
				pass                       # (nobody reads the list of a hand-over look)
			elif into.size() < 4000:
				into.append("c %d %d %.1f %.1f" % [mine, number - 1, p.x, p.z])
				sky_lines.append(["%d %d" % [mine, number - 1], gone, p])
			else:
				_drop(Vector2i(mine, number - 1), "census full")
			cars += 1
	# On ways: a lane of a way has round(length / CAR_SLOT) places for a car, evenly spaced,
	# going round its run; car n is always car n, so nobody jumps as the clock goes on.
	for l: Array in _way_lanes:
		var mine: int = l[0]
		var low: float = l[1]
		var span: float = l[2]
		var shape: Array = _way_shape(l[3])
		var pts: PackedVector3Array = shape[0]
		var along: PackedFloat32Array = shape[1]
		var whole: float = along[along.size() - 1]
		var places := maxi(1, roundi(whole / CAR_SLOT))
		var spacing := whole / places
		var way: int = l[5]
		var speed: float = l[6]
		var base := fposmod(l[7] + way * speed * t, whole)
		var number := ceili((low - base) / spacing)
		var sky_keeps: bool = sky and (sky_roads or str(city.ways.list[l[3]].get("kind", "")) == "motorway")      # (item 424: only a motorway keeps its far cars inside a high ring)
		while base + number * spacing < low + span:
			var at := base + number * spacing
			var who := posmod(number, places)
			number += 1
			if _h(mine, who, 13) >= _way_fill:
				_drop(Vector2i(mine, who), "way fill %.2f" % _way_fill)
				continue
			var i := clampi(along.bsearch(at, false) - 1, 0, pts.size() - 2)
			var shut := 0
			if not city.traffic_closures.is_empty():
				shut = shut_fade(l[3], along, i, at, way)
				if shut >= 15:
					var keys: Array = city.ways.list[l[3]]["keys"]
					var first := i if way > 0 else i + 1
					_drop(Vector2i(mine, who), "closed %s>%s, %.0f m into it going %+d, of %d closed" % [keys[first], keys[first + way], (at - along[i]) if way > 0 else (along[i + 1] - at), way, city.traffic_closures.size()])
					continue
			var u := clampf((at - along[i]) / maxf(along[i + 1] - along[i], 0.001), 0.0, 1.0)
			var run_dir := ((pts[i + 1] - pts[i]) * Vector3(1, 0, 1)).normalized()
			var p := pts[i].lerp(pts[i + 1], u) + run_dir.cross(Vector3.UP) * float(l[4])
			if _flat2(p, eye) > to2:
				_drop(Vector2i(mine, who), "past %.0f" % to)
				continue
			var gone := _sky_gone(p, anchors, from2, sky_keeps)
			var dir := run_dir * float(way)
			if not view_old:
				var key := Vector2i(mine, who)
				var ringed := gone >= 15
				gone = _view_gone(key, p, eye, anchors, gone)
				if gone >= 15:
					continue
				shown_now[key] = true
				drops.erase(key)
				if cars >= most and _shown.has(key):
					drops[key] = "over %d" % most
					_dropped_now[key] = true
				if hand:
					_hand_check(key, p, dir, speed, anchors, from2, ringed, not sky_keeps)
			gone = maxi(gone, shut)        # (item 676: faded out before a closed stretch, and in again after one)
			if gone >= 15:
				continue
			if cars >= most:
				continue                   # (item 676: not `break`: the lane's later cars are still walked, and labelled `over`, not `not reached`)
			if draw:
				var long := 0.9 + 0.3 * _h(mine, who, 14)
				var high := 0.95 + 0.4 * _h(mine, who, 15) * _h(mine, who, 15)
				var paint := _paint(_h(mine, who, 16), _h(mine, who, 17), _h(mine, who, 18))
				paint.a = speed / long
				paint.r += 2.0 * gone
				_cars.set_instance_transform(cars, Transform3D(Basis.looking_at(-dir, Vector3.UP).scaled(Vector3(1, high, long)), p))
				_cars.set_instance_custom_data(cars, paint)
			elif _near_look:
				pass                       # (nobody reads the list of a hand-over look)
			elif into.size() < 4000:
				into.append("c %d %d %.1f %.1f" % [mine, who, p.x, p.z])
				sky_lines.append(["%d %d" % [mine, who], gone, p])
			else:
				_drop(Vector2i(mine, who), "census full")
			cars += 1
	if not view_old:
		for key: Vector2i in _shown:
			if not _near_look and not shown_now.has(key) and not _dropped_now.has(key):
				drops[key] = "not reached"         # (item 676: its lane was not walked this placing: the lanes round the eye changed)
		_shown = shown_now
		_shown_ready = true
	return cars


## Item 676 (the mend; walaby's report via Dave, Crucible row 878: cars vanish on an open motorway):
## how far a car `at` metres along way `w`'s run (in its stretch `i`, going `way`) is faded by a
## closed stretch, in fifteenths. 15: inside one (not drawn). Before one, in the way it goes, it fades
## out over CLOSE_FADE metres; after one it fades back in over the same. 0: none near. A closure is
## one way only (city.traffic_closed(a, b)), so the other lane of the same road is not touched.
## --closed-old: as before, 15 inside and 0 everywhere else (tools/far_closed.gd must FAIL).
func shut_fade(w: int, along: PackedFloat32Array, i: int, at: float, way: int) -> int:
	var keys: Array = city.ways.list[w]["keys"]
	if _closed_on(keys, i, way):
		return 15
	if closed_old:
		return 0
	var last := along.size() - 2
	var near := INF
	# Ahead, the way it drives:
	var d := (along[i + 1] - at) if way > 0 else (at - along[i])
	var s := i + way
	while s >= 0 and s <= last and d < CLOSE_FADE:
		if _closed_on(keys, s, way):
			near = d
			break
		d += along[s + 1] - along[s]
		s += way
	# Behind, where it came from:
	d = (at - along[i]) if way > 0 else (along[i + 1] - at)
	s = i - way
	while s >= 0 and s <= last and d < minf(CLOSE_FADE, near):
		if _closed_on(keys, s, way):
			near = d
			break
		d += along[s + 1] - along[s]
		s -= way
	if near >= CLOSE_FADE:
		return 0
	return 15 - clampi(int(floor(near / CLOSE_FADE * 15.0)), 0, 15)


## Item 676: whether stretch `s` of a way (keys[s] to keys[s + 1]) is closed to a car going `way`.
func _closed_on(keys: Array, s: int, way: int) -> bool:
	return city.traffic_closed(keys[s], keys[s + 1]) if way > 0 else city.traffic_closed(keys[s + 1], keys[s])


## Item 676: why a far car drawn on the last placing is not drawn on this one (only for those).
func _drop(key: Vector2i, why: String) -> void:
	if _shown.has(key):
		drops[key] = why
		_dropped_now[key] = true


## Item 291: every real vehicle that carries a far car's id (it was handed over from it).
func _gather_twins() -> void:
	_twins.clear()
	if view_old:
		return
	for v: Node in get_tree().get_nodes_in_group("vehicles"):
		var id = v.get("far_id")
		if id is String and id != "" and not v.is_queued_for_deletion():
			var parts: PackedStringArray = (id as String).split(" ")
			if parts.size() == 2:
				_twins[Vector2i(int(parts[0]), int(parts[1]))] = true


## Item 291: whether a far car is drawn (0) or not (15), by its twin and this machine's sight; `gone`
## is what the rings say.
func _view_gone(key: Vector2i, p: Vector3, eye: Vector3, anchors: Array, gone: int) -> int:
	if _twins.has(key):
		stats_view["twins"] += 1
		_drop(key, "twin")
		return 15
	if not _shown_ready or view.is_empty():
		if gone >= 15:
			_drop(key, "no view" if _shown_ready else "not ready")
		return gone
	if gone >= 15:
		if _shown.has(key) and not _too_near(p, anchors, KEEP_FROM * KEEP_FROM) and _seen(p) and not _beside_real(p):
			stats_view["kept_in"] += 1
			return 0
		if _shown.has(key):
			_drop(key, "near %.0f" % sqrt(_flat2(p, anchors[0])) if _too_near(p, anchors, KEEP_FROM * KEEP_FROM) else ("unseen" if not _seen(p) else "beside real %s" % _beside_who(p)))
		return 15
	if not _shown.has(key) and _flat2(p, eye) < APPEAR_FROM * APPEAR_FROM and _seen(p):
		stats_view["held_out"] += 1
		return 15
	if not sky_roads and _near_real(p):
		stats_view["merged"] = int(stats_view.get("merged", 0)) + 1
		_drop(key, "merged (up high)")
		return 15           # (item 424: past the ring a real car kept in sight drove through the far ones on its road)
	return gone


## Item 424: a real vehicle within MERGE of `p`, from the places gathered when a player is up high
## (_gather_real: empty on the ground, so nothing changes there). A far car there goes into it.
func _near_real(p: Vector3) -> bool:
	for r: Vector3 in _real:
		if r.distance_squared_to(p) < MERGE * MERGE:
			return true
	return false


## Item 291: a real vehicle within MERGE of `p`: a far car in the ring there is let go into it (the
## host had no room to hand it over because that car stands in its place), in one step.
func _beside_real(p: Vector3) -> bool:
	for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
		if v.global_position.distance_squared_to(p) < MERGE * MERGE:
			return true
	return false


## Item 676: the real vehicle _beside_real found, for the drop's label: its name, metres off flat, and height.
func _beside_who(p: Vector3) -> String:
	for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
		if v.global_position.distance_squared_to(p) < MERGE * MERGE:
			return "(%s %.1f m, %.1f up%s)" % [v.name, sqrt(_flat2(v.global_position, p)), v.global_position.y - p.y, ", far %s" % v.get("far_id") if str(v.get("far_id")) != "" else ""]
	return "(?)"


func _seen(p: Vector3) -> bool:
	return ViewCone.sees(view[0], view[1], float(view[2]), float(view[3]), p + Vector3.UP * 0.8, ViewCone.CAR_MARGIN)


func _paint_of(key: Vector2i) -> Color:
	return _paint(_h(key.x, key.y, 16), _h(key.x, key.y, 17), _h(key.x, key.y, 18))


## Item 291, on the host: a far car outside every ring that will be inside one within HAND_LOOK. Item 342
## (Vera, 2026-12-09: a far car went whole in sight at the ring's inner edge): one the host could not
## hand over as it crossed (no room, the traffic full, hidden from the host's ray just then) was kept
## inside the ring while seen, and dropped in plain view at KEEP_FROM; now one kept (`kept`) is asked
## for again on every look until it is handed over, let go into a real car beside it, or out of sight.
## --hand-once: asked for only as it crosses, as before (tools/popin.gd must FAIL).
func _hand_check(key: Vector2i, p: Vector3, dir: Vector3, speed: float, anchors: Array, within2: float, kept := false, any_height := false) -> void:
	if hand_all:
		_paint_of(key)              # (as before 2026-12-24: worked out for every car asked about, not only for the few handed over)
	if kept and not hand_once:
		handovers.append(["%d %d" % [key.x, key.y], p, dir, speed, _paint_of(key), true])      # (item 342: inside a ring and kept in sight: asked for again)
		return
	if _too_near(p, anchors, within2):
		return
	var next := p + dir * speed * HAND_LOOK
	for i in anchors.size():
		var a: Vector3 = anchors[i]
		var a_next: Vector3 = a + (_going[i] if i < _going.size() else Vector3.ZERO) * HAND_LOOK
		if _flat2(next, a_next) < within2 and (any_height or a.y - p.y < SKY_LOW):      # (item 424: on the city's roads, a high player's too)
			handovers.append(["%d %d" % [key.x, key.y], p, dir, speed, _paint_of(key)])
			return


## Item 291: the host's far cars about to cross into a player's ring, worked out now (a headless host
## does not draw, so it looks round here first).
func hand_overs(anchors: Array, t: float, going: Array = []) -> Array:
	if view_old or anchors.is_empty():
		return []
	_going = going
	if DisplayServer.get_name() == "headless" or (_lanes.is_empty() and _way_lanes.is_empty()):
		_look_round(anchors[0])
	if not _on:
		return []
	hand_wanted = true
	var shown := _shown
	var ready := _shown_ready
	var lanes := _lanes
	var way_lanes := _way_lanes
	var began := Time.get_ticks_usec()
	if not hand_all:
		_lanes = _lanes_near(anchors)
		_way_lanes = _way_lanes_near(anchors)
		_near_look = true
	_place_cars(anchors[0], t, anchors, false, [])
	_near_look = false
	stats["hand_usec"] = int(stats.get("hand_usec", 0)) + Time.get_ticks_usec() - began
	stats["hand_looks"] = int(stats.get("hand_looks", 0)) + 1
	_lanes = lanes
	_way_lanes = way_lanes
	_shown = shown                      # (what this machine draws is not changed by the host's look)
	_shown_ready = ready
	return handovers.duplicate()


## The roads a car can be handed over from in this look: those that come nearer to a player than the ring and what a car and that player
## can cover in HAND_LOOK (_hand_check asks for no more, and one kept inside the ring is nearer still). Worked out afresh for each look
## from where the players are now, so a player who was moved, or has just joined, needs no special case. A road is kept or left out whole,
## and the cars on it are then walked as ever: who is handed over, where and in which order is the same as when all are walked.
func _hand_reach(i: int, speed: float) -> float:
	if hand_tight:
		return CAR_FROM
	var going: Vector3 = _going[i] if i < _going.size() else Vector3.ZERO
	return CAR_FROM + (speed + going.length()) * HAND_LOOK + 1.0


func _road_near(a: Vector3, b: Vector3, anchors: Array, speed: float, more: float) -> bool:
	for i in anchors.size():
		var at: Vector3 = anchors[i]
		var p := Vector2(at.x, at.z)
		var reach := _hand_reach(i, speed) + more
		if (a.x > p.x + reach and b.x > p.x + reach) or (a.x < p.x - reach and b.x < p.x - reach) or (a.z > p.y + reach and b.z > p.y + reach) or (a.z < p.y - reach and b.z < p.y - reach):
			continue             # (most roads: wholly to one side)
		if p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, Vector2(a.x, a.z), Vector2(b.x, b.z))) < reach * reach:
			return true
	return false


func _lanes_near(anchors: Array) -> Array:
	var out: Array = []
	for i in range(0, _lanes.size(), 2):      # (the two sides of a stretch stand next to each other: _look_round)
		var l: Array = _lanes[i]
		var pts: PackedVector3Array = l[2]
		if _road_near(pts[0], pts[pts.size() - 1], anchors, STREET_SPEED, (l[3] as Vector3).length()):
			out.append(l)
			out.append(_lanes[i + 1])
	return out


## A way's lanes run on for kilometres: of each only the stretches near a ring, next ones joined.
func _way_lanes_near(anchors: Array) -> Array:
	var out: Array = []
	var known := {}                  # [way, from] -> its near stretches, the same for each of its lanes
	for l: Array in _way_lanes:
		var key := Vector2(l[3], l[1])
		if not known.has(key):
			var def: Dictionary = city.ways.list[l[3]]
			var shape: Array = _way_shape(l[3])
			var pts: PackedVector3Array = shape[0]
			var along: PackedFloat32Array = shape[1]
			var near: Array = []
			for i in range(maxi(0, along.bsearch(l[1])), along.size() - 1):
				if along[i] >= l[1] + l[2] - 0.001:
					break
				if not _road_near(pts[i], pts[i + 1], anchors, float(def["speed"]) * 1.05, float(def["width"])):
					continue
				if not near.is_empty() and near[-1][1] == along[i]:
					near[-1][1] = along[i + 1]
				else:
					near.append([along[i], along[i + 1]])
			known[key] = near
		for part: Array in known[key]:
			var mine := l.duplicate()
			mine[1] = part[0]
			mine[2] = part[1] - part[0]
			out.append(mine)
	return out


## Item 266: whether any player is SKY_LOW or more over the ground (then the real vehicles' places
## are gathered, for _sky_gone); false with --farsky-old.
func _gather_real(anchors: Array) -> bool:
	_real.clear()
	if sky_old:
		return false
	var high := false
	for a: Vector3 in anchors:
		if a.y - main.ground(Vector3(a.x, 0.0, a.z)).y >= SKY_LOW:
			high = true
			break
	if not high:
		return false
	for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
		if not v.is_queued_for_deletion():
			_real.append(v.global_position)
	return true


## How far (in fifteenths, 15 = not at all) a far car at `p` is left out: wholly if it is inside the
## ring of a player who is not SKY_LOW over it; inside only the rings of players high over it, by the
## nearest real vehicle (item 266). Outside every ring, 0.
func _sky_gone(p: Vector3, anchors: Array, within2: float, sky: bool) -> int:
	var inside := false
	for a: Vector3 in anchors:
		var dx := p.x - a.x
		var dz := p.z - a.z
		if dx * dx + dz * dz < within2:
			if not sky or a.y - p.y < SKY_LOW:
				return 15
			inside = true
	if not inside:
		return 0
	if not view_old:
		stats_sky["kept"] += 1                # (item 291: whole, never faded by a real car near it)
		return 0
	var nearest := INF
	for r: Vector3 in _real:
		nearest = minf(nearest, r.distance_squared_to(p))
	var gone := 15 - clampi(int(floor((sqrt(nearest) - REAL_CLEAR) / REAL_FADE * 15.0)), 0, 15)
	if gone >= 15:
		stats_sky["hidden"] += 1
	else:
		stats_sky["kept"] += 1
		stats_sky["faded"] += 1 if gone > 0 else 0
	return gone


func _flat2(a: Vector3, b: Vector3) -> float:
	var dx := a.x - b.x
	var dz := a.z - b.z
	return dx * dx + dz * dz


func _too_near(p: Vector3, anchors: Array, within2: float) -> bool:
	for a: Vector3 in anchors:
		var dx := p.x - a.x
		var dz := p.z - a.z
		if dx * dx + dz * dz < within2:
			return true
	return false


## A number from 0 to 1 that is always the same for the same three whole numbers, on
## every machine (so nothing here uses the engine's random numbers).
static func _h(a: int, b: int, c: int) -> float:
	var x := ((a & 0xFFFFF) * 73856093) ^ ((b & 0xFFFFF) * 19349663) ^ ((c & 0xFFFFF) * 83492791)
	x = ((x ^ (x >> 13)) & 0x7FFFFFFF) * 1274126177
	x = (x ^ (x >> 16)) & 0x7FFFFFFF
	x = ((x ^ (x >> 11)) & 0xFFFFFF) * 2654435
	return float((x >> 4) & 0xFFFFFF) / 16777216.0


func _shirt(hue: float, strength: float, light: float) -> Color:
	var c := Color.from_hsv(hue, 0.25 + 0.5 * strength, 0.35 + 0.5 * light).srgb_to_linear()
	return Color(c.r, c.g, c.b, 0.0)             # the fourth number is filled in with their speed


func _paint(hue: float, strength: float, light: float) -> Color:
	var c := Color.from_hsv(hue, 0.2 + 0.5 * strength, 0.4 + 0.5 * light).srgb_to_linear()      # the real traffic's own range of colours
	return Color(c.r, c.g, c.b, 0.0)


# --- the two models ---

static func _person_mesh() -> ArrayMesh:
	var m := _begin()
	var dark := Color("26282f")
	var skin := Color("c99a78")
	_box(m, Vector3(0, 0.43, 0), Vector3(0.34, 0.86, 0.24), dark, 0.0, 1.0)                    # legs
	_box(m, Vector3(0, 1.16, 0), Vector3(0.46, 0.6, 0.26), Color(1, 1, 1, 0), 0.0, 1.0)         # shirt: the colour each is given
	_box(m, Vector3(0, 1.6, 0), Vector3(0.22, 0.26, 0.22), skin, 0.0, 1.0)                      # head
	return _end(m)


static func _car_mesh() -> ArrayMesh:
	var m := _begin()
	var glass := Color("1b2026")
	var tyre := Color("17171a")
	_box(m, Vector3(0, 0.62, 0), Vector3(1.78, 0.62, 4.3), Color(1, 1, 1, 0))                   # body: the colour each is given
	_box(m, Vector3(0, 1.18, -0.25), Vector3(1.6, 0.52, 2.2), glass)                            # cabin
	for x in [-0.8, 0.8]:
		for z in [-1.35, 1.35]:
			_box(m, Vector3(x, 0.32, z), Vector3(0.24, 0.64, 0.64), tyre)
		_box(m, Vector3(x * 0.78, 0.68, 2.16), Vector3(0.32, 0.18, 0.06), Color("fff2cc"), 1.0)   # head lamps (the front is +Z)
		_box(m, Vector3(x * 0.78, 0.72, -2.16), Vector3(0.32, 0.16, 0.06), Color("d01818"), 0.6) # tail lamps
	return _end(m)


static func _begin() -> Dictionary:
	return {"v": PackedVector3Array(), "n": PackedVector3Array(), "c": PackedColorArray(), "uv": PackedVector2Array(), "i": PackedInt32Array()}


static func _end(m: Dictionary) -> ArrayMesh:
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = m["v"]
	arrays[Mesh.ARRAY_NORMAL] = m["n"]
	arrays[Mesh.ARRAY_COLOR] = m["c"]
	arrays[Mesh.ARRAY_TEX_UV] = m["uv"]
	arrays[Mesh.ARRAY_INDEX] = m["i"]
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


## A box. `colour` with alpha 0 means "whatever colour this one is given"; `lamp` is how
## brightly it shines at night; `step` 1 makes it bob as a walker does.
static func _box(m: Dictionary, at: Vector3, size: Vector3, colour: Color, lamp: float = 0.0, step: float = 0.0) -> void:
	var h := size * 0.5
	var lin := colour.srgb_to_linear()
	lin.a = colour.a
	for n: Vector3 in [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.DOWN, Vector3.BACK, Vector3.FORWARD]:
		var u := Vector3(n.y, n.z, n.x)
		var v := n.cross(u)
		var first: int = m["v"].size()
		for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			m["v"].append(at + (n + u * corner.x + v * corner.y) * h)
			m["n"].append(n)
			m["c"].append(lin)
			m["uv"].append(Vector2(lamp, step))
		m["i"].append_array([first, first + 2, first + 1, first, first + 3, first + 2])


# --- for the tests ---

## Who is about at a time on the clock, as seen from somewhere, with players at some
## places: counts, how far the nearest of each is from the nearest anchor, and a number
## that two machines agree on only if they worked out the same crowd. `rules`, if given,
## is [pedestrians, traffic, distant crowd on] to use in place of the rules as they stand.
## How much of a far car `metres` from the camera is drawn: the shader's near fade, worked out
## the same way (0 at CAR_FROM, 1 from CAR_FROM + CAR_FADE). For tools/popin.gd.
func car_drawn(metres: float) -> float:
	var band: float = float(_mats[1].get_shader_parameter("near_band")) if _mats.size() > 1 and _mats[1].get_shader_parameter("near_band") != null else 0.0
	return clampf((metres - CAR_FROM) / band, 0.0, 1.0) if band > 0.0 else 1.0


func census(eye: Vector3, t: float, anchors: Array, rules: Array = []) -> Dictionary:
	_look_round(eye, rules)
	var lines: Array = []
	var counts := Vector2i(_place_people(eye, t, anchors, false, lines), _place_cars(eye, t, anchors, false, lines))
	var nearest_person := INF
	var nearest_car := INF
	for l: String in lines:
		var parts := l.split(" ")
		var p := Vector3(float(parts[parts.size() - 2]), 0, float(parts[parts.size() - 1]))
		for a: Vector3 in anchors:
			var d := Vector2(p.x - a.x, p.z - a.z).length()
			if l.begins_with("p"):
				nearest_person = minf(nearest_person, d)
			else:
				nearest_car = minf(nearest_car, d)
	_timer = 0.0
	return {"people": counts.x, "cars": counts.y, "rings": _rings, "roads": _roads, "nearest_person": nearest_person, "nearest_car": nearest_car,
			"fingerprint": hash("\n".join(lines)), "lines": lines}


## Where the crowd has got to between two times: how far the same people and cars moved,
## at most (nobody jumps), and how many were the same ones.
func moved(eye: Vector3, t: float, later: float, rules: Array = []) -> Dictionary:
	var a: Dictionary = {}
	for l: String in census(eye, t, [], rules)["lines"]:
		var parts := l.split(" ")
		a[" ".join(parts.slice(0, parts.size() - 2))] = Vector2(float(parts[parts.size() - 2]), float(parts[parts.size() - 1]))
	var same := 0
	var least := INF
	var most := 0.0
	for l: String in census(eye, later, [], rules)["lines"]:
		var parts := l.split(" ")
		var who := " ".join(parts.slice(0, parts.size() - 2))
		if a.has(who):
			same += 1
			var d: float = a[who].distance_to(Vector2(float(parts[parts.size() - 2]), float(parts[parts.size() - 1])))
			least = minf(least, d)
			most = maxf(most, d)
	return {"same": same, "least": least, "most": most}
