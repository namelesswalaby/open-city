extends Node
## Development tool: Oxgate's gorge at Main, in the game (tools/make_oxgate_river.py cuts it;
## docs/towns/oxgate_slice.md, section 3). Both halves.
##     -- --host --gorge --map=base:region --port=24671
##     -- --join=127.0.0.1 --gorge --map=base:region --port=24671   (the guest does what the host tells it;
##                                                        without the map it has the sea there and G6 fails)
##     ... --gorge-alone        the host's checks only: G6 is not run, and the last line says so
##     ... --gorge-no-stair     a made fault: the stair's model taken away before G8, which must FAIL
##     ... --gorge-no-bridge    a made fault: the bridge's model taken away before G8, its landing with it (must FAIL)
##     ... --gorge-no-gate      a made fault: the gate at the lift's opening taken away before G10 (must FAIL)
##     ... --gorge-no-lamps     a made fault: the lamps' light taken off before G13 (must FAIL)
##     ... --gorge-west-bare    a made fault: those railings solid and not drawn, as Windows 741 had them (must FAIL)
##     ... --gorge-no-west      a made fault: the west end's solid railings taken away before G11 (must FAIL)
##     ... --gorge-no-run       a made fault: the runner at the two railings stands still; G10 and G11 must FAIL
##     ... --far-break          core's own made fault, no far copies: G8 must FAIL (the stair's is gone)
##     ... --gorge-only=road    G9 alone (a quick look at the park's road)
##     ... --gorge-only=south   G12 and G14 to G17 alone (the gorge south of the park on line B, with Bottom Road's bridge)
##     ... --gorge-only=shelf   G15 alone
##     ... --gorge-no-swim      a made fault: the swimmer at the shelf never swims; G15 must FAIL
##     ... --gorge-only=park    G18 to G21 alone (the riverside park's dock, hire boats and landing, and the raft)
##     ... --gorge-only=under   G22 alone
##     ... --gorge-no-beams     a made fault: the bridge's cross beams drawn and not solid, as they were before Iteration 1155: G22 must FAIL
##     ... --gorge-only=ramp    G24 to G26 alone (the park's boat ramp: cars down it and out again, a boat up to it)
##     ... --gorge-short-foot   a made fault: the ground past the boat ramp's foot as it was before 2026-12-24, a step and a drop: G25 must FAIL
##     ... --gorge-only=footway G27 alone (Main Street's bridge walked along both footways, 10 m on past the west end, and back)
##     ... --gorge-wall-back    a made fault: the field's wall across the north footway's west end, as until 2026-12-24: G27 must FAIL
##     ... --gorge-high-raft    a made fault: the raft lifted 1.2 m, its deck out of a swimmer's reach: G21 must FAIL
##     ... --gorge-no-dock      a made fault: the park's dock and the raft taken away before G18 and G21 (must FAIL)
##     ... --gorge-bar          a made fault: 6 m of ground across the mouth at z 10155, which G12 and G16 must FAIL
##     ... --gorge-split        a made fault: a stretch of Bottom Road's deck left out of G12's count, which must FAIL
##     ... --gorge-boom         a made fault: a boom across the water at z 9000 before G16, which must FAIL
##     ... --gorge-sink         a made fault: one corner of the flats' squares and Water Street set at the bed; G17 must FAIL
##     ... --gorge-no-bus       G9 without the bus round the loop
##     ... --gorge-road-wall    a made fault: a wall stood across the road down before G9, which must FAIL
##     ... --earth-break=flat   the earthworks left out (core/earthworks.gd break_flat): it must FAIL
## A cut is not proved by its numbers: a player has to be able to live with it. So, at Main:
##   G1 the land in the game is the cut: the park at its level, the bed under 2 m of water or more from
##      shore to shore, Water Street's walk and the west bank's top where they were (the town stays up)
##   G2 a person walks off the west bank's top down to the river and is swimming when they get there,
##      never falling through the ground on the way
##   G3 a person stood on the bridge's south walk (a kerb over its road) runs at the rail, vaults it, falls to the
##      river, lives (the fall rule on), and swims
##   G4 swimming at the park's shore they come out onto it on their feet, dry, with no key but forward
##   G5 from the park they walk up the bank to Water Street: out of the gorge without a road or a stair
##   G6 a guest: its own copy has the same ground at the same places and the water at 0; put in the river
##      it swims, and the host sees it swim
##   G7 the bridge's south walk carries a person from Water Street's end to the west bank, level, without a gap
##   G8 the bluff stair carries a person from its landing by Water Street down to the park and up again
##   G9 a car of the traffic's, put on Water Street going south, turns onto the park's road, drives down it, under the
##      bridge, up the bank again and out onto Water Street, on the road all the way; a northbound one turns across
##      into it and reaches the park (the road is one lane, one way). A bus is sent round too, as a note, not a gate
##   G10 the opening kept for the lift in the bridge's south railing is gated: a person running at it stays on the walk
##   G11 on the shortest view, at the bridge's west end before the model is built, the railing's line still stops a person
##   G12 south of the park (Windows 724; on line B since 727): the bed under the water along the river's middle to the shore and out into the lake
##       by the land, Water Street's ground and the older flats' squares dry and up where they were, and Bottom Road the
##       one other way over the gorge, on a deck from bank to bank, 7.5 m or more over the water
##   G13 the bridge's lamps are lit at night, all of them (until its bridge was built G13 was Bottom Road's two closed ends)
##   G14 the water's width on line B at ten places: 140 to 190 m, no two neighbours the same (no ruled strip)
##   G15 a swimmer off the shelf, the gentle inside of the big bend, comes out onto it with forward alone, goes over 40 m of
##       flat ground beside the water and on up the slope to Water Street
##   G16 a motorboat from north of Main Street's bridge out onto the lake and back, never aground
##   G17 the flats' squares and Water Street beside the river are dry and at the heights they had before line B was dug
##   G18 the riverside park's dock: out onto its float from the park, forward alone
##   G19 its two hire boats afloat; one stepped into from the float and taken out into the river, up to the landing
##   G20 a swimmer up the landing's steps, forward alone, into the park
##   G21 a swimmer out to the bathers' raft off the shelf, and up onto it with Space (it has no steps: its deck is 0.45 m over the water)
##   G22 under Main Street's deck: a body meets each of the bridge's 28 cross beams in each of the three bays between its girders
##       (it went through all of them before Iteration 1155), and the four girders from the side
##   G23 a swimmer out where the park's bank is steepest: its north shore at z 7753, beside the dock at z 7857, and in the dock's own berth
##     ... --gorge-walled       a made fault: a wall along the bank at each place; G23 must FAIL
## Cars over the bridge are tools/bridges.gd's: `--bridges --bridges-only=row_5_1 --map=base:region`.
## Ends with GORGE: PASS or FAIL, and exits nonzero on FAIL.

const Movement := preload("res://core/movement.gd")
const MAIN := 7950.0
const SHORE := -8230.0
const FOOT := -8150.0
const TOP := -8063.0
const WEST_TOP := -8443.0
const PARK := 1.0
const BANKS := [-8425.0, -8075.0]     # the banks' tops on that line: its deck reaches past both
const DECK_UNDER := 1.2               # its slab and its piers' caps, 0.6 m each
const BOTTOM_Z := 9550.0             # Bottom Road's line (row_6_1), on its bridge where the gorge crosses it (tools/make_oxgate_river.py)
const REACH_END := 10050.0           # the gorge's last lowered row of corners, at the shore (the open water is piece 5)
## The river's middle south of the park, every 100 m or so, on line B (tools/make_oxgate_river.py, edges_b).
const MIDDLE := [Vector2(-8300, 8230), Vector2(-8297, 8340), Vector2(-8312, 8440), Vector2(-8347, 8534), Vector2(-8400, 8641), Vector2(-8457, 8748), Vector2(-8480, 8847), Vector2(-8485, 8948), Vector2(-8458, 9046), Vector2(-8421, 9140), Vector2(-8363, 9245), Vector2(-8300, 9347), Vector2(-8242, 9454), Vector2(-8218, 9553), Vector2(-8216, 9653), Vector2(-8222, 9753), Vector2(-8225, 9853), Vector2(-8227, 9953), Vector2(-8233, 10053), Vector2(-8240, 10153), Vector2(-8245, 10260)]
const WIDTH_AT := [8450.0, 8600.0, 8750.0, 8900.0, 9050.0, 9200.0, 9350.0, 9650.0, 9800.0, 9950.0]
const SHELF_Z := 8900.0              # the middle of the shelf
## The land at the middle of each of the flats' squares beside the river, from the map as it was before line B (b0002c6a0): x -8000 and -7900, z 8800 to 9900.
const FLATS_WERE := {-8000: [29.18, 29.07, 28.95, 28.82, 28.65, 28.47, 28.27, 28.05, 27.83, 27.58, 27.30, 27.00], -7900: [29.43, 29.32, 29.18, 29.05, 28.90, 28.70, 28.50, 28.30, 28.08, 27.83, 27.55, 27.25]}
const DOCK := Vector2(-8240.3, 7868.0)      # the middle of the park's dock, and of the landing's wall (tools/make_oxgate_park.py)
const LANDING := Vector2(-8234.9, 7826.0)
# x to be past, metres back to start from, z: the park's north shore where it is steepest (29 degrees); beside the dock; in the dock's own berth, where who falls off its walkway is
const STEEP_OUT := [Vector3(-8233.0, 16.0, 7753.0), Vector3(-8235.0, 16.0, 7857.0), Vector3(-8233.5, 6.5, 7864.0)]
const RAFT := Vector2(-8431.0, 8930.0)      # the bathers' raft off the shelf
const BOAT := "base:motorboat"
const BRIDGE_X := -8253.5            # the bridge's model stands here (art/oxgate_gorge_bridge.py): its cross beams and girders, from its middle
const BEAMS := 28
const BEAM_FIRST := -184.5           # W_END + 6 ... E_END - 6 in 29 bays
const BEAM_BAY := 369.0 / 29.0
const BEAM_Y := Vector2(27.21, 28.31)
const GIRDERS := [-8.60, -2.90, 2.90, 8.60]
const PROBES := [Vector2(-8190.0, 7930.0), Vector2(-8300.0, 7970.0), Vector2(-8100.0, 7990.0), Vector2(-8380.0, 7910.0), Vector2(-8236.0, 7950.0), Vector2(-8056.0, 7900.0)]

var main: Node
var me: Node3D
var city: Node
var failed := 0
var said := 0
var s: Dictionary = {}
var guest_seen: Dictionary = {}
var _hold := Vector3.INF         # where the player is held, in the air, while a car is followed
var only := ""
const ROAD := "oxgate_park_road"
const RAN_M := 1.0             # a runner at a railing has run this far towards it at the least...
const RAN_SPEED := 2.5         # ...and this fast, m/s, or the railing has not been tried


## --gorge-bar: 6 m of ground right across the gorge's mouth, 0.5 m out of the water, added to the map before the city is built (core/main.gd _ready).
static func made_map(m: Dictionary) -> Dictionary:
	var out := m.duplicate(true)
	if OS.get_cmdline_user_args().has("--gorge-short-foot"):      # (a made fault: the ground past the boat ramp's foot as it was, a step and then a drop)
		for e: Dictionary in out["earthworks"]:
			if e["name"] == "oxgate_park_ground":
				e["levels"] = e["levels"].filter(func(l): return float(l["y"]) != -0.85)
				for l: Dictionary in e["levels"]:
					if float(l["y"]) == -1.25:
						for p: Array in l["line"]:
							if float(p[0]) < -8249.0:
								p[0] = -8246.4
	if not OS.get_cmdline_user_args().has("--gorge-bar"):
		return out
	out["earthworks"].append({"name": "gorge_break_bar", "face": 1.0, "levels": [{"how": "fill", "y": 0.5,
		"line": [[-8380.0, 10152.0], [-8080.0, 10152.0], [-8080.0, 10158.0], [-8380.0, 10158.0]]}]})
	return out


func run(m: Node) -> void:
	main = m
	name = "GorgeTool"
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	city = main.city
	s = Movement.conf()["swim"]
	var args := OS.get_cmdline_user_args()
	if not multiplayer.is_server():
		# (a guest stays until the host has gone: G6 is the host's last check, and a guest that left after 600 s was gone before it)
		var stayed := 0.0
		while stayed < 2400.0 and main.in_game and not multiplayer.is_server():
			await _wait(1.0)
			stayed += 1.0
		_end()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	var water: float = city.water_at(-8300.0, MAIN)
	if args.has("--gorge-sink"):         # (the made fault: a corner of the flats and one of Water Street's squares at the bed)
		for k in [Vector2i(-79, 91), Vector2i(-80, 91)]:
			city.corner_h[k] = -4.0
	for a in args:
		if a.begins_with("--gorge-only="):
			only = a.get_slice("=", 1)
	if only == "road":
		await _road()
		_end()
		return
	if only == "shelf":
		await _shelf(water)
		_end()
		return
	if only == "park":
		await _park(water)
		_end()
		return
	if only == "under":
		await _under()
		_end()
		return
	if only == "ramp":
		await _ramp()
		_end()
		return
	if only == "footway":
		await _footways()
		_end()
		return
	if only == "south":
		await _south(water)
		await _line_b(water)
		_end()
		return

	# G1: the land.
	await _put(Vector3(-8190.0, 3.0, MAIN - 30.0), Vector3(-1, 0, 0))
	await _wait(1.0)
	var park: Array = []
	for x in range(-8226, -8152, 6):
		for z in [7900.0, 7930.0, 7975.0, 8000.0]:
			park.append(city.height(float(x), z))
	var bed: Array = []
	for x in range(-8340, -8250, 6):
		for z in [7900.0, 7950.0, 8000.0]:
			bed.append(city.height(float(x), z))
	var walk: float = city.height(TOP + 4.0, MAIN - 40.0)
	var west: float = city.height(WEST_TOP - 6.0, MAIN + 40.0)
	_say(absf(float(park.min()) - PARK) < 0.06 and absf(float(park.max()) - PARK) < 0.06 and float(bed.max()) <= water - 2.0 and walk > 28.0 and west > 27.5,
		"G1 the land: the park %.2f to %.2f m (%.1f set), the bed %.1f m under the water or deeper from shore to shore, Water Street's walk at %.1f m and the west bank's top at %.1f" % [
			park.min(), park.max(), PARK, water - float(bed.max()), walk, west])

	# G2: walk off the west bank's top, east, into the river.
	var start := Vector3(WEST_TOP - 5.0, 0.0, MAIN + 40.0)
	start.y = city.height(start.x, start.z) + 0.1
	await _put(start, Vector3(1, 0, 0))
	await _wait(0.5)
	Input.action_press("move_fwd")
	var under := 0.0                 # the most the feet were ever under the land
	var t := 0.0
	while t < 60.0 and me.stance != "swim":
		await get_tree().physics_frame
		t += 1.0 / 60.0
		under = maxf(under, city.height(me.global_position.x, me.global_position.z) - me.global_position.y)
	Input.action_release("move_fwd")
	_say(me.stance == "swim" and under < 0.6 and me.global_position.x > start.x + 20.0,
		"G2 off the west bank's top, walking east: '%s' after %.1f s, %.0f m on, at %.1f m; the feet never more than %.2f m under the land" % [
			me.stance, t, me.global_position.x - start.x, me.global_position.y, under])

	# G3: off the bridge as a player gets off it: stood on the south walk, they run at the rail, jump (a vault), and fall.
	Rules.set_value("base:fall_harm", true)
	var deck: float = await _deck_top(-8300.0)
	var health0: float = main.combat.health_of(multiplayer.get_unique_id())
	await _put(Vector3(-8300.0, deck + 0.6, MAIN + 9.0), Vector3(0, 0, 1))
	await _wait(1.5)
	var walk_y: float = me.global_position.y
	var stood: bool = me.is_on_floor() and absf(me.global_position.z - (MAIN + 9.0)) < 0.5
	Input.action_press("move_fwd")
	var over := false
	var fastest := 0.0
	var tick := 0
	t = 0.0
	while t < 30.0 and not (over and me.stance == "swim" and absf(me.velocity.y) < 0.5):
		if not over and tick % 30 == 0:
			Input.action_press("jump")
		elif tick % 30 == 4:
			Input.action_release("jump")
		await get_tree().physics_frame
		t += 1.0 / 60.0
		tick += 1
		fastest = maxf(fastest, -me.velocity.y)
		if not over and me.global_position.y < walk_y - 3.0:
			over = true
			Input.action_release("move_fwd")
			Input.action_release("jump")
	Input.action_release("move_fwd")
	Input.action_release("jump")
	var health1: float = main.combat.health_of(multiplayer.get_unique_id())
	_say(deck - water > 25.0 and stood and walk_y - deck > 0.05 and walk_y - deck < 0.3 and over and me.stance == "swim" and health1 > 0.0 and not main.combat.is_downed(multiplayer.get_unique_id()),
		"G3 off the bridge: stood on its south walk at %.2f m (the road %.2f, %.1f m over the river); over the rail %s, falls at up to %.1f m/s, then '%s' after %.1f s; health %.0f to %.0f" % [
			walk_y, deck, deck - water, "by a vault" if over else "NOT", fastest, me.stance, t, health0, health1])
	Rules.set_value("base:fall_harm", false)

	# G4: out at the park's shore, forward only.
	await _put(Vector3(SHORE - 25.0, water - float(s["float"]), MAIN - 30.0), Vector3(1, 0, 0))
	await _wait(1.0)
	var in_stance: String = me.stance
	Input.action_press("move_fwd")
	t = 0.0
	while t < 40.0 and not (me.global_position.x > SHORE + 6.0 and me.is_on_floor()):
		await get_tree().physics_frame
		t += 1.0 / 60.0
	Input.action_release("move_fwd")
	await _wait(0.5)
	_say(in_stance == "swim" and me.global_position.x > SHORE + 6.0 and me.stance != "swim" and absf(me.global_position.y - PARK) < 0.3 and me.water_depth() <= 0.0,
		"G4 swimming at the park's shore with forward held: in the water '%s'; after %.1f s '%s' at x %.1f (the shore %.0f), %.2f m up, %.2f m of water on them" % [
			in_stance, t, me.stance, me.global_position.x, SHORE, me.global_position.y, maxf(me.water_depth(), 0.0)])

	# G5: up the bank to Water Street, between the stair and the road's south leg. (Each leg of the park's road lies
	# across the bank with a wall on its uphill side: a walker straight up from the park stops at it and goes by the
	# road. Windows 673 moved this climb from z 7920 to 7995 for the north leg; Windows 676 to 7980 for the south one,
	# whose first wall stands at 7995. The bank is open to a walker from z 7925 to 7990, less the stair: the same
	# bank, as steep.)
	await _put(Vector3(SHORE + 8.0, PARK + 0.6, MAIN + 30.0), Vector3(1, 0, 0))
	await _wait(1.0)
	var from_y: float = me.global_position.y
	Input.action_press("move_fwd")
	Input.action_press("sprint")
	t = 0.0
	while t < 90.0 and me.global_position.x < TOP + 3.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	Input.action_release("sprint")
	Input.action_release("move_fwd")
	_say(me.global_position.x >= TOP + 3.0 and me.global_position.y > 27.5 and from_y < PARK + 0.5,
		"G5 from the park up the bank to Water Street, running, between the stair and the road's south leg: at x %.1f, %.1f m up, after %.1f s (%.0f m, a climb of %.1f m)" % [
			me.global_position.x, me.global_position.y, t, TOP + 3.0 - SHORE - 8.0, me.global_position.y - from_y])

	# G7: the bridge's south walk, end to end on foot: from Water Street's end to the west bank without leaving it.
	await _put(Vector3(TOP + 6.0, walk_y + 0.6, MAIN + 9.0), Vector3(-1, 0, 0))
	await _wait(1.5)
	var w0: float = me.global_position.y
	var lo := w0
	var hi := w0
	Input.action_press("move_fwd")
	Input.action_press("sprint")
	t = 0.0
	while t < 150.0 and me.global_position.x > WEST_TOP + 4.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if me.global_position.x > TOP - 8.0:        # (the ramp up from the crossing at Water Street, 1 in 14: Windows 673)
			lo = me.global_position.y
			hi = lo
		lo = minf(lo, me.global_position.y)
		hi = maxf(hi, me.global_position.y)
	Input.action_release("sprint")
	Input.action_release("move_fwd")
	_say(me.global_position.x <= WEST_TOP + 4.0 and w0 > walk_y - 0.33 and w0 < walk_y + 0.1 and absf(lo - walk_y) < 0.1 and hi - lo < 0.15 and absf(me.global_position.z - (MAIN + 9.0)) < 1.5,
		"G7 along the bridge's south walk, running west: from x %.0f to %.1f in %.1f s, the feet from %.2f to %.2f m (the walk at the middle %.2f), %.1f m off its line at the end" % [
			TOP + 6.0, me.global_position.x, t, lo, hi, walk_y, absf(me.global_position.z - (MAIN + 9.0))])

	# G10: the opening in the south railing kept for the lift (x -8178.25 to -8175.75, over a 28 m drop) is shut by a
	# gate until the lift stands there: a person running at it from the walk stays on the bridge (Codex, Crucible 879).
	var no_gate := 0
	if OS.get_cmdline_user_args().has("--gorge-no-gate"):       # (a made fault: the gate taken away; G10 must FAIL)
		for n in get_tree().root.find_children("LiftGate", "Node3D", true, false):
			n.queue_free()
			no_gate += 1
		await _wait(0.5)
	await _put(Vector3(-8177.0, walk_y + 0.6, MAIN + 8.5), Vector3(0, 0, 1))
	await _built(20.0)
	await _wait(1.0)
	var gate: Array = await _run_south(walk_y, 4.0)
	var bridge_far: float = _far_from("oxgate_gorge_bridge.glb")
	var gate_ran: bool = gate[2] >= RAN_M and gate[3] >= RAN_SPEED
	_say(gate_ran and gate[0] < MAIN + 10.9 and gate[1] > walk_y - 0.2 and bridge_far >= 400.0, "G10 the bridge's model (its far copy from %s) and the lift's opening in its railing: a person running at it from the walk %s (%.2f m run, %.1f m/s at their fastest; no further than z %.2f, the railing's line %.2f; their feet at %.2f m at the lowest, the walk %.2f)%s" % [
		("%.0f m" % bridge_far) if bridge_far >= 0.0 else "NOWHERE, it has none", "NEVER RAN at it" if not gate_ran else "is stopped" if gate[0] < MAIN + 10.9 and gate[1] > walk_y - 0.2 else "goes THROUGH", gate[2], gate[3], gate[0], MAIN + 10.82, gate[1], walk_y, "; --gorge-no-gate: %d taken away" % no_gate if OS.get_cmdline_user_args().has("--gorge-no-gate") else ""])

	# G13: the bridge's lamps at night: its block lights the model's surface "lamp" (core/blocks/night_glass.gd), every piece of
	# it, and the surface as drawn, over the game's own look, wears the light that comes up with the night.
	var night: Node = null
	for n in get_tree().root.find_children("NightLit", "Node3D", true, false):
		if n.get_parent().scene_file_path.ends_with("oxgate_gorge_bridge.glb"):
			night = n
	if night != null and OS.get_cmdline_user_args().has("--gorge-no-lamps"):       # (a made fault: the light taken off again; G13 must FAIL)
		night.undo()
	var worn := 0                       # the drawn surfaces that wear it
	var power := 0.0
	if night != null:
		for mi: MeshInstance3D in night.get_parent().find_children("*", "MeshInstance3D", true, false):
			for k in (mi.mesh.get_surface_count() if mi.mesh != null else 0):
				var mat: Material = mi.get_active_material(k)
				if mat is ShaderMaterial and mat.shader != null and mat.shader.code == night.SHADER:
					worn += 1
					power = float(mat.get_shader_parameter("power"))
	_say(night != null and night.panes >= 12 and night.lit == night.panes and worn == 1 and power > 0.0,
		"G13 the bridge's lamps at night: %s, %d of %d pieces lit, on %d drawn surface, at %.1f of a lamp's light at full night" % [
			"their light is there" if night != null else "NOTHING lights them", night.lit if night != null else 0, night.panes if night != null else 0, worn, power])

	# G11: the bridge's west end on the shortest view the game allows. The model, whose railing keeps people and cars on
	# the deck, is built with a square 194 m from that end: a player coming from the west has the deck under them 34 m
	# before it. The west end's block holds the railings as solid shapes for that stretch.
	var view_was: float = float(Rules.get_value("base:view_distance", 800.0))
	Rules.set_value("base:view_distance", 160)
	var model_cell: Vector2i = city.cell_of(Vector3(-8200.0, 0.0, MAIN + 50.0))
	await _put(Vector3(-8800.0, city.height(-8800.0, MAIN) + 2.0, MAIN), Vector3(1, 0, 0))
	t = 0.0
	while city.is_loaded(model_cell) and t < 30.0:
		city.refresh()
		await _wait(0.5)
		t += 0.5
	var no_west := 0
	await _put(Vector3(-8438.0, walk_y + 0.6, MAIN + 8.5), Vector3(0, 0, 1))
	await _built(20.0)
	if OS.get_cmdline_user_args().has("--gorge-no-west"):       # (a made fault: the west end's solid railings taken away; G11 must FAIL)
		for n in get_tree().root.find_children("BridgeWestRails", "Node3D", true, false):
			n.queue_free()
			no_west += 1
		await _wait(0.5)
	await _wait(1.0)
	var model_there: bool = city.is_loaded(model_cell)
	var west_seen := 0                  # the pieces of that end drawn: wall, cope and rail each side, and the posts
	for n in get_tree().root.find_children("BridgeWestRails", "Node3D", true, false):
		if OS.get_cmdline_user_args().has("--gorge-west-bare"):       # (a made fault: solid and not drawn, as it was until Codex's review of Windows 741; G11 must FAIL)
			for g in n.find_children("*", "GeometryInstance3D", true, false):
				g.visible = false
		for g: GeometryInstance3D in n.find_children("*", "GeometryInstance3D", true, false):
			west_seen += 1 if g.is_visible_in_tree() else 0
	var west_run: Array = await _run_south(walk_y, 4.0)
	Rules.set_value("base:view_distance", view_was)
	await _put(Vector3(-8070.0, walk_y + 0.6, MAIN + 9.0), Vector3(1, 0, 0))      # (back by the stair, and the models built again, before G8)
	await _built(30.0)
	var west_ran: bool = west_run[2] >= RAN_M and west_run[3] >= RAN_SPEED
	_say(west_ran and west_seen == 7 and not model_there and west_run[0] < MAIN + 10.9 and west_run[1] > walk_y - 0.2, "G11 the bridge's west end with the view at 160 m: %d of its railings' 7 pieces drawn; the model's square %s; a person running at the south railing's line at x -8438 %s (%.2f m run, %.1f m/s at their fastest; no further than z %.2f, their feet at %.2f m at the lowest)%s" % [ west_seen,
		"is not built there, as it should not be" if not model_there else "IS built (the test did not get its short view)", "NEVER RAN at it" if not west_ran else "is stopped by the west end's own railings" if west_run[0] < MAIN + 10.9 and west_run[1] > walk_y - 0.2 else "goes OVER the edge",
		west_run[2], west_run[3], west_run[0], west_run[1], "; --gorge-no-west: %d taken away" % no_west if OS.get_cmdline_user_args().has("--gorge-no-west") else ""])

	# G8: the bluff stair, from the bridge's own walk: east along the south walk to the railing's end, south over the
	# stone landing (the bridge's model, Windows 674: no going round by Water Street), then west down the stair to the
	# park, and back up to the walk the same way. Forward and a turn at each corner, nothing else.
	var no_bridge := 0
	if OS.get_cmdline_user_args().has("--gorge-no-bridge"):     # (a made fault: the bridge's model taken away, and its stone landing with it; G8 must FAIL)
		for n in get_tree().root.find_children("*", "Node3D", true, false):
			if n.has_meta("deck_rail") and not n.is_queued_for_deletion():
				n.queue_free()
				no_bridge += 1
		await _wait(0.5)
		print("GORGE: --gorge-no-bridge took %d model(s) away" % no_bridge)
	await _put(Vector3(-8070.0, walk_y + 0.6, MAIN + 9.0), Vector3(1, 0, 0))
	await _wait(1.5)
	var on_walk: bool = me.is_on_floor() and absf(me.global_position.y - walk_y) < 0.1
	Input.action_press("move_fwd")
	t = 0.0
	while t < 20.0 and me.global_position.x < -8062.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	me.rotation.y = atan2(0.0, -1.0)                # south, over the landing
	t = 0.0
	var land_lo := me.global_position.y
	while t < 20.0 and me.global_position.z < MAIN + 16.5:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		land_lo = minf(land_lo, me.global_position.y)
	Input.action_release("move_fwd")
	var by_landing: bool = on_walk and me.global_position.z >= MAIN + 16.5 and walk_y - land_lo < 0.1 and absf(me.global_position.x + 8062.0) < 1.0
	me.rotation.y = atan2(1.0, 0.0)                 # west, down the stair
	await _wait(0.5)
	var far_from: float = _far_from("oxgate_gorge_stair.glb")     # (--far-break, core's own made fault, leaves the far copies out and G8 must FAIL)
	var gone := 0
	if OS.get_cmdline_user_args().has("--gorge-no-stair"):      # (a made fault: the stair's model taken away, the bank left; G8 must FAIL)
		for n in get_tree().root.find_children("*", "Node3D", true, false):
			if str(n.scene_file_path).ends_with("oxgate_gorge_stair.glb"):
				n.queue_free()
				gone += 1
		await _wait(0.5)
	var head_y: float = me.global_position.y
	var above := 0.0
	Input.action_press("move_fwd")
	Input.action_press("sprint")
	t = 0.0
	while t < 60.0 and me.global_position.x > FOOT + 2.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if me.is_on_floor():
			above = maxf(above, me.global_position.y - city.height(me.global_position.x, me.global_position.z))
	var down_t := t
	var foot_at: Vector3 = me.global_position
	Input.action_release("move_fwd")
	await _wait(0.5)
	me.rotation.y = atan2(-1.0, 0.0)
	Input.action_press("move_fwd")
	t = 0.0
	while t < 90.0 and me.global_position.x < -8061.6:      # (0.4 m past the stair's open end: nearer, a person turning north catches the end of its north cheek)
		await get_tree().physics_frame
		t += 1.0 / 60.0
	Input.action_release("sprint")
	var up_t := t
	me.rotation.y = atan2(0.0, 1.0)                 # north, over the landing to the bridge's walk
	t = 0.0
	while t < 20.0 and me.global_position.z > MAIN + 9.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	Input.action_release("move_fwd")
	await _wait(0.5)
	_say(by_landing and absf(head_y - walk_y) < 0.1 and foot_at.x <= FOOT + 2.0 and absf(foot_at.y - PARK) < 0.4 and absf(foot_at.z - (MAIN + 16.5)) < 1.5 and me.global_position.z <= MAIN + 9.0 and absf(me.global_position.y - walk_y) < 0.1 and above > 1.0 and far_from >= 100.0,
		"G8 the stair (its far copy from %s): from the bridge's south walk over the landing %s (their feet never more than %.2f m under the walk), from its head at %.2f m down to the park in %.1f s (at x %.1f, %.2f m up, %.1f m off its line; on the way their feet up to %.2f m over the bank, on its steps), up again in %.1f s and back on the walk at z %.1f, %.2f m%s" % [
			("%.0f m" % far_from) if far_from >= 0.0 else "NOWHERE, it has none", "to the stair's head" if by_landing else "NOT to the stair's head (at %.1f, %.1f)" % [me.global_position.x, me.global_position.z], walk_y - land_lo, head_y, down_t, foot_at.x, foot_at.y, absf(foot_at.z - (MAIN + 16.5)), above, up_t, me.global_position.z, me.global_position.y, "; --gorge-no-stair: %d models taken away" % gone if gone > 0 or OS.get_cmdline_user_args().has("--gorge-no-stair") else ""])

	await _road()
	await _south(water)
	await _line_b(water)
	await _park(water)
	await _under()
	await _guest_part(water)
	_end()


# G12: the gorge south of the park, to the shore, and Bottom Road over it.
func _south(water: float) -> void:
	await _put(Vector3(-8470.0, city.height(-8470.0, BOTTOM_Z) + 0.2, BOTTOM_Z + 20.0), Vector3(1, 0, 0))
	await _wait(1.0)
	var deep := INF                     # the least depth in the channel, within 30 m of the river's middle, z 8240 to 10010
	for z in range(8240, 10011, 2):          # (every 2 m: a bar 6 m wide lay between places 10 m apart, Codex on Windows 763)
		for d in range(-30, 31, 10):
			deep = minf(deep, water - city.height(_middle(float(z)).x + d, float(z)))
	var mouth := INF                    # and on out into the lake (until Iteration 992 the end was closed, and this asked for the slope)
	for z in range(10010, int(REACH_END) + 201, 2):
		for d in range(-30, 31, 10):
			mouth = minf(mouth, water - city.height(_middle(float(z)).x + d, float(z)))
	var street := INF                   # Water Street's ground, its middle and 4 m to its west, from the park's end to Bottom Road
	for z in range(8400, int(BOTTOM_Z), 20):
		street = minf(street, minf(city.height(-8050.0, float(z)), city.height(-8054.0, float(z))) - water)
	var flats_lo := INF
	var flats_hi := -INF
	for j in range(88, 100):
		for x in [-8000.0, -7900.0]:
			var y: float = city.height(x, j * 100.0)
			flats_lo = minf(flats_lo, y)
			flats_hi = maxf(flats_hi, y)
	var args := OS.get_cmdline_user_args()
	var deck_said := "no deck with road at both its ends"
	var one_road := false               # Bottom Road goes over the gorge in one piece, on a deck from bank to bank
	var low := INF                      # its deck's least height over the water, less the deck's own depth
	var over: Array = []                # ways with a place over the gorge (over ground 5 m or more under the land's own top), south of the park
	for way: Dictionary in city.ways.list:
		var keys: Array = way["keys"]
		if way["name"] == "row_6_1":
			# (one chain of deck with no break in it, from the west bank to the east one, on the line of the road; the land at both its ends
			#  at its own height, and a stretch of plain road leading on from each)
			var first := -1
			var last := -1
			var whole := true
			for n in keys.size() - 1:
				if city.ways.is_deck(keys[n], keys[n + 1]) and not (args.has("--gorge-split") and n == first + 4 and first >= 0):
					if first < 0:
						first = n
					elif last != n:
						whole = false
					last = n + 1
					var a: Vector3 = city.corner_pos(keys[n])
					var b: Vector3 = city.corner_pos(keys[n + 1])
					whole = whole and absf(a.z - BOTTOM_Z) < 0.5 and absf(b.z - BOTTOM_Z) < 0.5
					for t in [0.0, 0.25, 0.5, 0.75, 1.0]:
						var on := a.lerp(b, t)
						if city.height(on.x, on.z) < water:
							low = minf(low, on.y - water - DECK_UNDER)
			if first > 0 and last > 0 and last + 1 < keys.size():
				var west: Vector3 = city.corner_pos(keys[first])
				var east: Vector3 = city.corner_pos(keys[last])
				deck_said = "x %.0f to %.0f in %d stretches, its ends %.2f and %.2f m off the land" % [west.x, east.x, last - first, absf(west.y - city.height(west.x, west.z)), absf(east.y - city.height(east.x, east.z))]
				one_road = whole and west.x < BANKS[0] and east.x > BANKS[1] and absf(west.y - city.height(west.x, west.z)) < 0.15 and absf(east.y - city.height(east.x, east.z)) < 0.15
		if way["name"] in [ROAD, "row_5_1", "row_6_1"]:
			continue
		for k in keys:
			var f: Vector2 = city.corner_flat(k)
			if f.x > -8700.0 and f.x < TOP + 1.0 and f.y > 8350.0 and f.y < REACH_END + 100.0 and city.height(f.x, f.y) < 20.0:
				over.append("%s at %s" % [way["name"], f.round()])
				break
	_say(deep >= 3.9 and mouth >= 3.0 and street > 24.0 and flats_lo > 20.0 and over.is_empty() and one_road and low >= 7.5,
		"G12 south of the park: the channel %.1f m deep at the least within 30 m of its middle from z 8240 to %.0f; on out into the lake, to z %.0f, %.1f m deep at the least; Water Street's ground %.1f m over it at the least; the flats' squares %.1f to %.1f m; Bottom Road %s (%s), its caps %.1f m clear of the water at the least; other ways over the gorge: %s" % [
			deep, 10010.0, REACH_END + 200.0, mouth, street, flats_lo, flats_hi, "goes over in one piece" if one_road else "does NOT go over in one piece", deck_said, low, ", ".join(over) if not over.is_empty() else "none"])


## The river's middle at z, south of the park.
func _middle(z: float) -> Vector2:
	for n in range(1, MIDDLE.size()):
		if z <= MIDDLE[n].y:
			return MIDDLE[n - 1].lerp(MIDDLE[n], clampf((z - MIDDLE[n - 1].y) / (MIDDLE[n].y - MIDDLE[n - 1].y), 0.0, 1.0))
	return MIDDLE[-1]


## The water's edge from the middle at z, straight across the river's own way there; side 1 the east, -1 the west.
func _edge(z: float, side: float, water: float) -> Vector2:
	var way := (_middle(z + 60.0) - _middle(z - 60.0)).normalized()
	var across := Vector2(way.y, -way.x) * side          # (way runs south, +z: its left hand is the east, +x)
	var q := _middle(z)
	for n in 800:
		if city.height(q.x, q.y) >= water:
			return q
		q += across * 0.25
	return q


# G14 to G17: line B (Windows 739).
func _line_b(water: float) -> void:
	var args := OS.get_cmdline_user_args()
	# G14: how wide the water is.
	var wide: Array = []
	var words: Array = []
	var apart := INF
	for z: float in WIDTH_AT:
		wide.append(_edge(z, 1.0, water).distance_to(_edge(z, -1.0, water)))
		words.append("%.1f" % wide[-1])
		if wide.size() > 1:
			apart = minf(apart, absf(wide[-1] - wide[-2]))
	_say(float(wide.min()) >= 140.0 and float(wide.max()) <= 190.0 and apart >= 0.5,
		"G14 the water's width at ten places, z %.0f to %.0f: %s m; neighbours at least %.1f m apart" % [WIDTH_AT[0], WIDTH_AT[-1], ", ".join(words), apart])

	await _shelf(water)
	await _boat(water)

	# G17: nothing built is wet or lowered.
	var wet: Array = []
	var lost: Array = []
	var lowest := INF
	var most := 0.0
	for x: int in FLATS_WERE:
		for n in 12:
			var z := 8800.0 + n * 100.0
			var was: float = FLATS_WERE[x][n]
			var now: float = city.height(float(x), z)
			most = maxf(most, absf(now - was))
			if now < was - 0.1:
				lost.append("(%d, %.0f) %.2f m, was %.2f" % [x, z, now, was])
			for d: Vector2 in [Vector2(-45, -45), Vector2(45, -45), Vector2(-45, 45), Vector2(45, 45), Vector2.ZERO]:
				var y: float = city.height(x + d.x, z + d.y) - float(city.water_at(x + d.x, z + d.y))
				lowest = minf(lowest, y)
				if y < 1.0:
					wet.append("(%.0f, %.0f)" % [x + d.x, z + d.y])
	var road_lo := INF              # Water Street, its middle and its west walk
	for z in range(8400, 9951, 10):
		road_lo = minf(road_lo, minf(city.height(-8050.0, float(z)), city.height(-8057.0, float(z))) - water)
	_say(wet.is_empty() and lost.is_empty() and road_lo > 24.0,
		"G17 the built squares beside the river: %d looked at, the lowest place %.1f m over the water, wet %s, lowered %s (at most %.2f m off the height it had); Water Street %.1f m over it at the least" % [
			24, lowest, ", ".join(wet.slice(0, 4)) if not wet.is_empty() else "none", ", ".join(lost.slice(0, 4)) if not lost.is_empty() else "none", most, road_lo])


# G15: a swimmer off the shelf, out onto it, and up to Water Street.
func _shelf(water: float) -> void:
	var args := OS.get_cmdline_user_args()
	var edge := _edge(SHELF_Z, 1.0, water)
	await _put(Vector3(edge.x - 35.0, water - float(s["float"]), SHELF_Z), Vector3(1, 0, 0))
	await _wait(1.0)
	var swam: bool = me.stance == "swim"
	if not args.has("--gorge-no-swim"):
		Input.action_press("move_fwd")
	var t := 0.0
	while t < 60.0 and not (me.is_on_floor() and me.stance != "swim" and me.water_depth() <= 0.0 and me.global_position.y > water + 0.8):
		await get_tree().physics_frame
		t += 1.0 / 60.0
	var dry_t := t
	var dry_at: Vector3 = me.global_position
	var flat := 0.0                 # how far they went on ground within 0.3 m of the shelf's level
	var steep := 0.0                # the most the ground climbs in 4 m, on the way up
	var last_x: float = me.global_position.x
	var mark_x := last_x
	var mark_t := 0.0
	var aside := 0                 # how often they stepped aside for something in the way
	Input.action_press("sprint")
	t = 0.0
	while t < 150.0 and me.global_position.x < TOP + 3.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var x: float = me.global_position.x
		if me.is_on_floor() and absf(me.global_position.y - PARK) < 0.3:
			flat += maxf(x - last_x, 0.0)
		last_x = x
		if t - mark_t >= 1.0:           # (a tree in the way: round it, as a player goes)
			if x - mark_x < 0.3 and aside < 6:
				aside += 1
				Input.action_press("move_left")
				await _wait(0.7)
				Input.action_release("move_left")
			mark_x = me.global_position.x
			mark_t = t
		steep = maxf(steep, (city.height(x + 4.0, SHELF_Z) - city.height(x, SHELF_Z)) / 4.0)
	var held := ""                  # what stands in their way, if they were stopped
	if me.global_position.x < TOP + 3.0:
		for n in me.get_slide_collision_count():
			var hit: Object = me.get_slide_collision(n).get_collider()
			if hit is Node and absf(me.get_slide_collision(n).get_normal().y) < 0.7:
				held = "; held by %s at %s" % [str((hit as Node).get_path()).right(110), me.get_slide_collision(n).get_position().snapped(Vector3.ONE * 0.1)]
	Input.action_release("sprint")
	Input.action_release("move_fwd")
	_say(swam and dry_t < 60.0 and flat >= 40.0 and me.global_position.x >= TOP + 3.0 and me.global_position.y > 25.0,
		"G15 a swimmer at the shelf, 35 m off its edge at z %.0f, forward held: %s, %s after %.1f s at x %.1f, %.2f m up; then %.0f m over flat ground at %.1f m, and up the slope (%.1f degrees at its steepest) to x %.1f, %.1f m up, %s in %.0f s, %d step(s) aside for a tree" % [
			SHELF_Z, "swims" if swam else "NOT swimming ('%s')" % me.stance, "on their feet and dry" if dry_t < 60.0 else "NOT out", dry_t, dry_at.x, dry_at.y, flat, PARK, rad_to_deg(atan(steep)), me.global_position.x, me.global_position.y,
			"beside Water Street" if me.global_position.x >= TOP + 3.0 else "NOT at Water Street" + held, t, aside])


## Takes every standing copy of a model out of the world, solid and all: how many there were.
func _take_away(glb: String) -> int:
	var n_gone := 0
	for n in get_tree().root.find_children("*", "Node3D", true, false):
		if str(n.scene_file_path).ends_with(glb) and not n.is_queued_for_deletion():
			n.queue_free()
			n_gone += 1
	return n_gone


# G18 to G20: the riverside park's things (tools/make_oxgate_park.py), the way a player meets them: out along the dock, off in a hire boat, back in
# the water to the landing's steps and up them.
func _park(water: float) -> void:
	var args := OS.get_cmdline_user_args()
	var lost := 0
	# G18: from the park's walk over the dock's head and down its gangway onto the float, forward alone
	await _put(Vector3(-8212.0, PARK + 0.3, DOCK.y), Vector3(-1, 0, 0))
	await _wait(2.0)
	if args.has("--gorge-no-dock"):              # (a made fault: the dock taken away)
		lost += _take_away("oxgate_river_dock.glb")
		await _wait(0.5)
	var low := INF
	Input.action_press("move_fwd")
	var t := 0.0
	while t < 40.0 and me.global_position.x > DOCK.x - 2.2:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		low = minf(low, me.global_position.y)
	Input.action_release("move_fwd")
	await _wait(0.5)
	var on: Vector3 = me.global_position
	_say(on.x <= DOCK.x - 2.0 and on.x > DOCK.x - 4.5 and me.stance != "swim" and me.is_on_floor() and on.y > water + 0.1 and low > water + 0.1,
		"G18 from the park out along the dock, forward alone: after %.1f s at x %.1f (the float at %.1f), '%s', %.2f m over the water, the lowest on the way %.2f%s" % [t, on.x, DOCK.x - 2.5, me.stance, on.y - water, low - water, "; --gorge-no-dock: %d taken away" % lost if args.has("--gorge-no-dock") else ""])
	# G19: the hire boats lie afloat at the float's outer side; the host gets into one from the dock and takes it out into the river
	var boats: Array = []
	for v: Node3D in get_tree().get_nodes_in_group("vehicles"):
		if Vector2(v.global_position.x, v.global_position.z).distance_to(DOCK) < 14.0 and v.get("boat") != null and not (v.boat as Dictionary).is_empty():
			boats.append(v)
	var up := 1.0
	var sunk := INF
	for v: Node3D in boats:
		up = minf(up, v.global_basis.y.dot(Vector3.UP))
		sunk = minf(sunk, v.global_position.y - water)
	var got := {"there": false, "secs": 0.0, "aground": 0, "least": INF, "at": Vector2.ZERO}
	var in_it := false
	if not boats.is_empty():
		var v: Node3D = boats[0]
		for back in [1.6, 2.0, 2.6]:           # (from the float beside it, as a person steps in)
			me.velocity = Vector3.ZERO
			me.global_position = Vector3(v.global_position.x + back, water + 0.6, v.global_position.z)
			await _wait(0.6)
			me._use()
			await _wait(0.8)
			if me.vehicle == v:
				in_it = true
				break
		if in_it:
			got = await _sail(v, [Vector2(-8290.0, v.global_position.z - 45.0), Vector2(-8290.0, 7800.0), Vector2(LANDING.x - 22.0, LANDING.y)], water)
			me.auto_drive = null
	_say(boats.size() == 2 and up > 0.9 and sunk > -0.6 and in_it and got["there"] and got["aground"] == 0,
		"G19 the hire boats at the dock: %d afloat (%.2f upright, %.2f m from the water's level at the lowest); the host %s, and out into the river and up to the landing: %s in %.0f s, aground in %d steps, %.1f m under its keel at the least" % [
			boats.size(), up, sunk, "stepped into one from the float" if in_it else "could NOT get into one", "there" if got["there"] else "NOT there, stopped at %s" % got["at"].round(), got["secs"], got["aground"], got["least"]])
	if in_it:
		me._use()
		await _wait(1.0)
	# G20: a swimmer off the landing's steps, forward alone, up them and into the park
	await _put(Vector3(LANDING.x - 14.0, water - float(s["float"]), LANDING.y + 1.5), Vector3(1, 0, 0))
	await _wait(1.0)
	var swam: bool = me.stance == "swim"
	Input.action_press("move_fwd")
	t = 0.0
	while t < 40.0 and me.global_position.x < LANDING.x + 4.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	Input.action_release("move_fwd")
	await _wait(0.5)
	var out: Vector3 = me.global_position
	_say(swam and out.x >= LANDING.x + 3.8 and me.stance != "swim" and absf(out.y - PARK) < 0.3 and absf(out.z - LANDING.y - 1.5) < 1.5,
		"G20 a swimmer up the landing's steps, forward alone: in the water '%s'; after %.1f s '%s' at x %.1f (the wall at %.1f), %.2f m up, %.1f m off their line" % ["swim" if swam else me.stance, t, me.stance, out.x, LANDING.x, out.y, absf(out.z - LANDING.y - 1.5)])
	# G21: out from the shelf to the bathers' raft, forward, and up onto its deck with Space, as at any bank
	await _put(Vector3(RAFT.x + 12.0, water - float(s["float"]), RAFT.y), Vector3(-1, 0, 0))
	await _wait(1.0)
	if args.has("--gorge-no-dock"):
		lost += _take_away("kit_water_swim_raft.glb")
		await _wait(0.5)
	if args.has("--gorge-high-raft"):
		for n in get_tree().root.find_children("*", "Node3D", true, false):
			if str(n.scene_file_path).ends_with("kit_water_swim_raft.glb"):
				n.position.y += 1.2
		await _wait(0.5)
	swam = me.stance == "swim"
	Input.action_press("move_fwd")
	t = 0.0
	while t < 30.0 and not (me.is_on_floor() and me.global_position.y > water + 0.3 and me.stance != "swim"):
		if me.stance == "swim" and int(t * 60.0) % 30 == 0 and Vector2(me.global_position.x, me.global_position.z).distance_to(RAFT) < 4.0:
			Input.action_press("jump")
		elif int(t * 60.0) % 30 == 4:
			Input.action_release("jump")
		await get_tree().physics_frame
		t += 1.0 / 60.0
	Input.action_release("jump")
	Input.action_release("move_fwd")
	await _wait(0.5)
	var up_on: Vector3 = me.global_position
	_say(swam and me.stance != "swim" and up_on.y > water + 0.3 and Vector2(up_on.x, up_on.z).distance_to(RAFT) < 5.0,
		"G21 a swimmer onto the bathers' raft, forward and Space: in the water '%s'; after %.1f s '%s', %.2f m over the water, %.1f m from its middle" % ["swim" if swam else "no", t, me.stance, up_on.y - water, Vector2(up_on.x, up_on.z).distance_to(RAFT)])
	await _steep_out(water)


# G23: a swimmer straight at the park's bank where its face is steepest: the north shore's worst place, and beside the dock's dug berth. Forward alone; one who
# has not walked out in 20 s presses Space as well, as at any bank, and the line says so.
func _steep_out(water: float) -> void:
	var s: Dictionary = Movement.conf()["swim"]
	var outs: Array = []
	var good := 0
	for place: Vector3 in STEEP_OUT:
		var at := Vector2(place.x, place.z)
		if OS.get_cmdline_user_args().has("--gorge-walled"):       # (the made fault: a wall 6 m high along the bank, too high to pull out over)
			var body := StaticBody3D.new()
			var shape := CollisionShape3D.new()
			var box := BoxShape3D.new()
			box.size = Vector3(1.0, 12.0, 40.0)
			shape.shape = box
			body.add_child(shape)
			add_child(body)
			body.global_position = Vector3(at.x - 4.0, water, at.y)
		await _put(Vector3(at.x - place.y, water - float(s["float"]), at.y), Vector3(1, 0, 0))
		await _wait(1.0)
		var swam: bool = me.stance == "swim"
		Input.action_press("move_fwd")
		var t := 0.0
		var jumps := 0
		while t < 40.0 and not (me.is_on_floor() and me.stance != "swim" and me.global_position.y > water + 0.8 and me.global_position.x > at.x):
			if t > 20.0 and int(t * 60.0) % 60 == 0:
				Input.action_press("jump")
				jumps += 1
			elif int(t * 60.0) % 60 == 6:
				Input.action_release("jump")
			await get_tree().physics_frame
			t += 1.0 / 60.0
		Input.action_release("jump")
		Input.action_release("move_fwd")
		await _wait(0.5)
		var here: Vector3 = me.global_position
		var ok: bool = swam and me.is_on_floor() and me.stance != "swim" and here.y > water + 0.8 and here.x > at.x
		good += int(ok)
		outs.append("(%.0f, %.0f): in the water '%s', %s after %.1f s at (%.1f, %.1f), %.2f m over the water, %s" % [at.x, at.y, "swim" if swam else me.stance,
			"out on their feet" if ok else "STILL IN ('%s')" % me.stance, t, here.x, here.z, here.y - water, "forward alone" if jumps == 0 else "forward and Space, %d presses" % jumps])
	_say(good == STEEP_OUT.size(), "G23 a swimmer out where the park's bank is steepest: %s" % "; ".join(outs))


# G22: under Main Street's deck. Nobody can stand there without climbing, so a body of a crouched person's size is sent along the bay at each beam, and
# across at each girder: what it meets is what a climber's hands and head would.
func _under() -> void:
	await _put(Vector3(-8190.0, 3.0, MAIN - 30.0), Vector3(-1, 0, 0))
	await _built(20.0)
	await _wait(1.0)
	var off := 0
	if OS.get_cmdline_user_args().has("--gorge-no-beams"):
		off = _no_beams()
		await _wait(0.5)
	var body := CapsuleShape3D.new()
	body.radius = 0.3
	body.height = 1.2
	var y := (BEAM_Y.x + BEAM_Y.y) * 0.5
	var met := 0
	var through: Array = []
	for i in range(1, BEAMS + 1):
		var x := BRIDGE_X + BEAM_FIRST + i * BEAM_BAY
		for g in GIRDERS.size() - 1:
			var z: float = MAIN + (GIRDERS[g] + GIRDERS[g + 1]) * 0.5
			var gone := _sweep(body, Vector3(x - 1.5, y, z), Vector3(3.0, 0.0, 0.0))
			if absf(gone - (1.5 - 0.12 - 0.3)) < 0.1:
				met += 1
			else:
				through.append("%d at x %.1f, z %.1f (%s)" % [i, x, z, "through" if gone >= 2.99 else "stopped after %.2f m" % gone])
	var sides := 0
	for g: float in GIRDERS:             # (half a bay along, clear of the beams; the middle of the bridge)
		var gone := _sweep(body, Vector3(BRIDGE_X + BEAM_FIRST + 14.5 * BEAM_BAY, y, MAIN + g - 1.5), Vector3(0.0, 0.0, 3.0))
		sides += int(absf(gone - (1.5 - 0.2 - 0.3)) < 0.1)
	_say(met == BEAMS * (GIRDERS.size() - 1) and sides == GIRDERS.size(), "G22 under Main Street's deck, a body 1.2 m tall at %.1f m up: it meets a cross beam at %d of %d places (%d beams, 3 bays) and %d of 4 girders%s%s" % [
		y, met, BEAMS * (GIRDERS.size() - 1), BEAMS, sides, "" if through.is_empty() else "; NOT at beam %s" % ", ".join(through.slice(0, 6)), "; --gorge-no-beams: %d faces taken away" % off if off > 0 or OS.get_cmdline_user_args().has("--gorge-no-beams") else ""])


## How far a body goes along `way` from `at` before the world stops it, in metres (all of it when nothing does; 0 when it starts inside something).
func _sweep(body: Shape3D, at: Vector3, way: Vector3) -> float:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = body
	q.transform = Transform3D(Basis.IDENTITY, at)
	q.motion = way
	q.collision_mask = me.collision_mask
	q.exclude = [me.get_rid()]
	var space := me.get_world_3d().direct_space_state
	if not space.intersect_shape(q, 1).is_empty():
		return 0.0
	return way.length() * space.cast_motion(q)[0]


## --gorge-no-beams: the faces of the bridge's solid that are its cross beams' taken out of it; how many.
func _no_beams() -> int:
	var n_out := 0
	for cs in get_tree().root.find_children("*", "CollisionShape3D", true, false):
		var shape := (cs as CollisionShape3D).shape as ConcavePolygonShape3D
		if shape == null or (cs as Node3D).global_position.distance_to(Vector3(BRIDGE_X, 0.0, MAIN)) > 1.0:
			continue
		var kept := PackedVector3Array()
		var faces := shape.get_faces()
		for f in range(0, faces.size(), 3):
			var beam := true
			for v in 3:
				var at: Vector3 = (cs as Node3D).global_transform * faces[f + v] - Vector3(BRIDGE_X, 0.0, MAIN)
				var nth := (at.x - BEAM_FIRST) / BEAM_BAY
				beam = beam and at.y > BEAM_Y.x - 0.02 and at.y < BEAM_Y.y + 0.02 and absf(nth - roundf(nth)) * BEAM_BAY < 0.13 and absf(at.z) < 8.7
			if beam:
				n_out += 1
			else:
				kept.append_array([faces[f], faces[f + 1], faces[f + 2]])
		if kept.size() != faces.size():
			var made := ConcavePolygonShape3D.new()
			made.set_faces(kept)
			(cs as CollisionShape3D).shape = made
	return n_out


# G16: a motorboat from north of Main Street's bridge, under both bridges, out onto the lake and back.
func _boat(water: float) -> void:
	var from := Vector2(-8330.0, 7880.0)
	await _put(Vector3(from.x - 6.0, water - float(s["float"]), from.y), Vector3(0, 0, 1))
	var v: Node3D = main.spawn_entity({"id": BOAT, "xform": Transform3D(Basis.looking_at(Vector3(0, 0, -1), Vector3.UP), Vector3(from.x, water + 0.3, from.y)), "transient": true})
	await _wait(2.0)
	if v != null:
		for side in [-2.6, 2.6, -3.5, 3.5]:
			me.velocity = Vector3.ZERO
			me.global_position = v.to_global(Vector3(side, 0.5, 0.0))
			await _wait(0.5)
			me._use()
			await _wait(0.8)
			if me.vehicle == v:
				break
	if v == null or me.vehicle != v:
		_say(false, "G16 a motorboat beside the park: %s" % ("none could be put down" if v == null else "the host could not get in"))
		return
	if OS.get_cmdline_user_args().has("--gorge-boom"):         # (the made fault: a boom from bank to bank)
		var body := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(300.0, 6.0, 2.0)
		shape.shape = box
		body.add_child(shape)
		add_child(body)
		body.global_position = Vector3(_middle(9000.0).x, water, 9000.0)
	var south: Array = [Vector2(-8330.0, 8040.0)]
	for z in range(8140, 9941, 100):
		south.append(_middle(float(z)))
	south.append(_middle(10040.0))
	south.append(_middle(10140.0))
	south.append(_middle(10270.0) + Vector2(0.0, 10.0))      # (over 190 m out on the lake: a place counts as reached 25 m off)
	var north: Array = south.duplicate()
	north.reverse()
	north = north.slice(1)
	north.append(from)
	var out: Dictionary = await _sail(v, south, water)
	var back: Dictionary = await _sail(v, north, water) if out["there"] else {"there": false, "secs": 0.0, "aground": 0, "least": INF, "at": out["at"], "least_at": out["at"]}
	var up: float = v.global_basis.y.dot(Vector3.UP)
	me.auto_drive = null
	_say(out["there"] and back["there"] and out["aground"] + back["aground"] == 0 and up > 0.8 and minf(out["least"], back["least"]) > 1.0,
		"G16 a motorboat from north of Main Street's bridge (z %.0f), under both bridges, out onto the lake (z 10245): %s in %.0f s, aground in %d steps, %.1f m under its keel at the least, at %s; and back: %s in %.0f s, aground in %d steps, %.1f m at the least, at %s" % [
			from.y, "there" if out["there"] else "NOT there, stopped at %s" % out["at"].round(), out["secs"], out["aground"], out["least"], out["least_at"].round(),
			"there" if back["there"] else "NOT there, at %s" % back["at"].round(), back["secs"], back["aground"], back["least"], back["least_at"].round()])
	me._use()
	await _wait(1.0)
	v.queue_free()


const RAMP_LINE := 7928.5            # down the middle of the boat ramp's concrete, z 7926 to 7931 (tools/make_oxgate_park.py, art/kit_boat_ramp.py)
const RAMP_FOOT := -8243.0           # its foot, 0.8 m under the water

## G24 to G26: the park's boat ramp. A car taken down the concrete, stopped with its front wheels on it and backed out again, three times each; the same rolled past the foot; a
## motorboat brought up to it and its driver out and up on foot.
func _ramp() -> void:
	await _put(Vector3(-8216.0, PARK + 1.0, RAMP_LINE + 6.0), Vector3(-1, 0, 0))
	await _built(60.0)
	var stuck: Array = []
	var told: Array = []
	for kind: String in ["base:sedan", "base:pickup"]:
		for go in 3:
			var got: Dictionary = await _down(kind, RAMP_FOOT + 1.5)
			told.append("%s %s" % [kind.get_slice(":", 1), got["told"]])
			if not got["out"] or got["wheels"] < RAMP_FOOT:
				stuck.append(told[-1])
	_say(stuck.is_empty(), "G24 a car stopped on the boat ramp's concrete backs out again: %s" % "; ".join(told))
	var lost: Array = []
	var rolled: Array = []
	for past in [1.0, 2.0, 4.0]:
		for kind: String in ["base:sedan", "base:pickup"]:
			var got: Dictionary = await _down(kind, RAMP_FOOT - past)
			if past < 1.5:
				rolled.append("%s %s" % [kind.get_slice(":", 1), got["told"]])
				if not got["out"] or got["wheels"] > RAMP_FOOT:
					lost.append(rolled[-1])
			else:
				print("GORGE note: a %s rolled %.0f m past the ramp's foot: %s" % [kind.get_slice(":", 1), past, got["told"]])
	_say(lost.is_empty(), "G25 a car rolled 1 m past the ramp's foot backs out again: %s" % "; ".join(rolled))
	# G26: the boat.
	await _put(Vector3(-8296.0, 0.3 - float(s["float"]), RAMP_LINE), Vector3(1, 0, 0))
	var v: Node3D = main.spawn_entity({"id": BOAT, "xform": Transform3D(Basis.looking_at(Vector3(-1, 0, 0), Vector3.UP), Vector3(-8290.0, 0.3, RAMP_LINE)), "transient": true})
	await _wait(2.0)
	if not await _get_in(v):
		_say(false, "G26 a motorboat off the ramp: the host could not get in")
		return
	var t := 0.0
	var still := 0.0
	while t < 60.0 and still < 2.0:
		var gone: float = v.global_position.x - RAMP_FOOT
		var fast := 4.0 if gone < -12.0 else 1.5
		var speed: float = Vector2(v.linear_velocity.x, v.linear_velocity.z).length()
		me.auto_drive = Vector3(clampf((fast - speed) * 0.5, 0.0, 0.6), _aim(v, RAMP_LINE, 1.0), 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		still = still + 1.0 / 60.0 if gone > -8.0 and speed < 0.25 else 0.0
	me.auto_drive = null
	var lay: Vector3 = v.global_position
	me._use()
	await _wait(1.5)
	var ashore := await _up_from(Vector2(-8224.0, RAMP_LINE), 45.0)
	_say(me.vehicle == null and ashore >= 0.0, "G26 a motorboat brought up to the ramp from the river: it lay at (%.1f, %.1f), %.0f s after; its driver got out and %s" % [lay.x, lay.z, t,
		"was up the ramp on their feet after %.1f s" % ashore if ashore >= 0.0 else "was NOT up it after 45 s, at %s, '%s'" % [me.global_position.snapped(Vector3.ONE * 0.1), me.stance]])
	v.queue_free()


# G27: a walker along each footway of Main Street's bridge, from Water Street to 10 m past its west end and back, holding one way and never steered. One who gets
# nowhere for 5 s has been stopped. Then, judging nothing, the field walls left out for a pavement's sake, and those that stand on a road's verge in Oxgate.
const WALK_OFF := 9.15           # a footway's middle, off the road's
const WALK_FROM := -8056.0
const WALK_TO := -8460.0
const STRAY := 1.0

func _footways() -> void:
	var told: Array = []
	var good := 0
	for side: float in [-1.0, 1.0]:
		var z := MAIN + side * WALK_OFF
		for way: float in [-1.0, 1.0]:
			var from := WALK_FROM if way < 0.0 else WALK_TO
			var to := WALK_TO if way < 0.0 else WALK_FROM
			await _put(Vector3(from, 32.0, z), Vector3(way, 0, 0))
			await _built(20.0)
			await _wait(2.0)
			var set_down: bool = me.is_on_floor()
			Input.action_press("move_fwd")
			var t := 0.0
			var last: float = me.global_position.x
			var still := 0.0
			var stray := 0.0
			var low := INF
			while t < 400.0 and still < 5.0 and (to - me.global_position.x) * way > 0.0:
				await get_tree().physics_frame
				t += 1.0 / 60.0
				still += 1.0 / 60.0
				if absf(me.global_position.x - last) > 0.5:
					last = me.global_position.x
					still = 0.0
				stray = maxf(stray, absf(me.global_position.z - z))
				low = minf(low, me.global_position.y)
			Input.action_release("move_fwd")
			var there: bool = (to - me.global_position.x) * way <= 0.0
			var ok: bool = set_down and there and stray <= STRAY and low > 25.0
			good += int(ok)
			told.append("the %s one, %s: %s at x %.1f after %.0f s, never more than %.2f m off its middle, never under %.1f m" % ["north" if side < 0.0 else "south",
				"west" if way < 0.0 else "back east", "there" if there else "STOPPED", me.global_position.x, t, stray, low])
	_say(good == 4, "G27 a walker along Main Street's bridge's footways, Water Street to 10 m past the west end and back: %s" % "; ".join(told))
	await _walls_left_out()


func _walls_left_out() -> void:
	var kinds: Dictionary = Mods.data("street")
	var squares := {}
	for k: Vector2i in city.ways.in_cell:
		for d in [Vector2i.ZERO, Vector2i(1, 0), Vector2i(0, 1)]:      # (a square answers for its west and north lines: its neighbour's two are looked at with the neighbour)
			squares[k + d] = true
	var kept: bool = city.walls_off_pavements
	var out := {true: [], false: []}
	var verge: Array = []
	var still: Array = []            # on a pavement, and standing: the map's "off_pavements" does not name their squares
	var seen := 0
	for k: Vector2i in squares:
		if not city.is_open_country(k):
			continue
		seen += 1
		if seen % 40 == 0:
			await get_tree().physics_frame
		var oxgate: bool = k.x <= -70 and k.x >= -97 and k.y >= 70 and k.y <= 105
		for e: Dictionary in city.cell_at(k)["block"].get("scatter", []):
			if str(e.get("kind", "tree")) != "hedge":
				continue
			city.walls_off_pavements = false
			var before: Array = city._hedge_pieces(k, e, kinds)
			city.walls_off_pavements = true
			var after: Array = city._hedge_pieces(k, e, kinds)
			var stands := {}
			for p: Dictionary in after:
				stands[(p["xform"] as Transform3D).origin] = true
			for p: Dictionary in before:
				var x: Transform3D = p["xform"]
				var on_map: Vector3 = x.origin + city.origin(k)      # (a piece's place is from its square's middle)
				var half := Vector2(x.basis.x.x, x.basis.x.z).normalized() * float(e.get("every", 5.0)) * 0.5
				if not stands.has(x.origin):
					out[oxgate].append("%s (%.0f, %.0f)" % [p["id"], on_map.x, on_map.z])
				elif city._on_pavement(k, Vector2(x.origin.x, x.origin.z), half):
					still.append("%s (%.0f, %.0f)" % [p["id"], on_map.x, on_map.z])
				elif oxgate:
					var on := _on_verge(k, Vector2(on_map.x, on_map.z), half)
					if on != "":
						verge.append("%s (%.0f, %.0f) on %s" % [p["id"], on_map.x, on_map.z, on])
	city.walls_off_pavements = kept
	print("GORGE note: field walls and hedges in the %d open squares by a road: %d lengths left out of Oxgate for standing on a pavement: %s; %d elsewhere: %s; %d still stand on a pavement: %s; %d of Oxgate's stand on a road's verge: %s" % [
		seen, out[true].size(), ", ".join(out[true]), out[false].size(), ", ".join(out[false].slice(0, 30)), still.size(), ", ".join(still.slice(0, 30)), verge.size(), ", ".join(verge.slice(0, 30))])


# The road whose verge a length of wall stands on, if any.
func _on_verge(k: Vector2i, at: Vector2, half: Vector2) -> String:
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			for st: Dictionary in city.ways.strips(k + Vector2i(dx, dz)):
				var line: PackedVector3Array = st["line"]
				var near := Geometry2D.get_closest_points_between_segments(at - half, at + half, Vector2(line[0].x, line[0].z), Vector2(line[1].x, line[1].z))
				if near[0].distance_to(near[1]) < float(st["width"]) * 0.5 + float(city.ways.outside(city.districts.look_name(st))):
					return "%s at (%.0f, %.0f)" % [st["kind"], near[1].x, near[1].y]
	return ""


func _get_in(v: Node3D) -> bool:
	if v == null:
		return false
	for side in [-2.6, 2.6, -3.5, 3.5]:
		me.velocity = Vector3.ZERO
		me.global_position = v.to_global(Vector3(side, 0.5, 0.0))
		await _wait(0.5)
		me._use()
		await _wait(0.8)
		if me.vehicle == v:
			return true
	return false


## The steering that keeps a vehicle going `way` along x (1 east, -1 west) on the line z.
func _aim(v: Node3D, z: float, way: float) -> float:
	var want := Vector2(10.0 * way, z - v.global_position.z).normalized()
	var fwd := Vector2(v.global_basis.z.x, v.global_basis.z.z).normalized()
	var side := Vector2(v.global_basis.x.x, v.global_basis.x.z).normalized()
	return clampf(atan2(want.dot(side), want.dot(fwd)) * 2.0, -1.0, 1.0)


## The most westerly place of a car's wheels on the ground's plan: its front ones, going down the ramp.
func _front(v: Node3D) -> float:
	var x := INF
	for w in v.get_children():
		if w is VehicleWheel3D:
			x = minf(x, (w as Node3D).global_position.x)
	return x


## A car down the ramp from its lot at 3 m/s, braked where its front wheels are at x `to`, held 3 s, then backed out at full throttle for 25 s at most.
func _down(kind: String, to: float) -> Dictionary:
	await _put(Vector3(-8216.0, PARK + 1.0, RAMP_LINE + 6.0), Vector3(-1, 0, 0))
	var v: Node3D = main.spawn_entity({"id": kind, "xform": Transform3D(Basis.looking_at(Vector3(1, 0, 0), Vector3.UP), Vector3(-8219.0, PARK + 0.8, RAMP_LINE)), "transient": true})
	await _wait(1.5)
	if not await _get_in(v):
		if v != null:
			v.queue_free()
		return {"out": false, "wheels": to, "told": "nobody could get in"}
	var t := 0.0
	while _front(v) > to + 0.5 and t < 25.0:
		var speed: float = v.linear_velocity.length()
		me.auto_drive = Vector3(clampf((3.0 - speed) * 0.5, 0.0, 0.6), _aim(v, RAMP_LINE, -1.0), clampf((speed - 3.0) * 0.5, 0.0, 1.0))
		await get_tree().physics_frame
		t += 1.0 / 60.0
	me.auto_drive = Vector3(0.0, 0.0, 1.0)
	me.auto_hand = 1.0
	await _wait(3.0)
	var wheels := _front(v)
	var at: Vector3 = v.global_position
	var lean := rad_to_deg(asin(clampf(-v.global_basis.z.y, -1.0, 1.0)))
	me.auto_hand = 0.0
	var b := 0.0
	while v.global_position.x < -8226.0 and b < 25.0:
		me.auto_drive = Vector3(-1.0, 0.0, 0.0)
		await get_tree().physics_frame
		b += 1.0 / 60.0
	var out: bool = v.global_position.x >= -8226.0
	me.auto_drive = Vector3(0.0, 0.0, 1.0)
	await _wait(1.0)
	var told := "stopped with its front wheels at x %.1f (%.1f m %s the foot), %.2f m of water over its floor, nose down %.0f degrees, %s; %s" % [wheels, absf(wheels - RAMP_FOOT), "short of" if wheels > RAMP_FOOT else "past",
		-at.y, lean, "engine DROWNED" if v.get("flooded") else "engine running", "backed out in %.1f s" % b if out else "NOT backed out after 25 s, at x %.1f, %.2f m under" % [v.global_position.x, -v.global_position.y]]
	me.auto_drive = null
	me._use()
	await _wait(1.5)
	v.queue_free()
	await _wait(0.5)
	return {"out": out, "wheels": wheels, "told": told}


## On foot from where they are to `to`, forward, with Space every half second while they swim: the seconds it took, or -1.
func _up_from(to: Vector2, most: float) -> float:
	var t := 0.0
	var n := 0
	while t < most:
		var way := to - Vector2(me.global_position.x, me.global_position.z)
		if way.length() < 2.0 and me.stance != "swim":
			break
		me.rotation.y = atan2(-way.x, -way.y)
		Input.action_press("move_fwd")
		if me.stance == "swim" and n % 30 == 0:
			Input.action_press("jump")
		elif n % 30 == 4:
			Input.action_release("jump")
		await get_tree().physics_frame
		n += 1
		t += 1.0 / 60.0
	Input.action_release("move_fwd")
	Input.action_release("jump")
	return t if t < most else -1.0


## Steers the boat through the places in turn, as tools/oxgate_water.gd does.
func _sail(v: Node3D, places: Array, _water: float) -> Dictionary:
	var got := {"there": false, "secs": 0.0, "aground": 0, "least": INF, "least_at": Vector2.ZERO, "at": Vector2.ZERO}
	var hull: Array = v.boat["hull"]
	var next := 0
	var t := 0.0
	var mark := Vector2(v.global_position.x, v.global_position.z)
	var mark_t := 0.0
	while next < places.size() and t < 420.0:
		var pos := Vector2(v.global_position.x, v.global_position.z)
		if pos.distance_to(places[next]) < 25.0:
			next += 1
			continue
		var fwd := Vector2(v.global_basis.z.x, v.global_basis.z.z).normalized()
		var side := Vector2(v.global_basis.x.x, v.global_basis.x.z).normalized()
		var want: Vector2 = (places[next] - pos).normalized()
		var err := atan2(want.dot(side), want.dot(fwd))
		me.auto_drive = Vector3(1.0 if absf(err) < 0.7 else 0.45, clampf(err * 2.0, -1.0, 1.0), 0.0)
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if float(v.afloat_stats.get("aground", 0.0)) > 0.0:
			got["aground"] += 1
		for h: Vector3 in hull:
			var p: Vector3 = v.global_transform * h
			var under: float = p.y - city.height(p.x, p.z)
			if under < got["least"]:
				got["least"] = under
				got["least_at"] = pos
		if t - mark_t >= 20.0:                     # (20 s without 5 m made: it is stopped)
			if pos.distance_to(mark) < 5.0:
				break
			mark = pos
			mark_t = t
	got["there"] = next >= places.size()
	got["secs"] = t
	got["at"] = Vector2(v.global_position.x, v.global_position.z)
	return got


# G9: the north road down, by car, both ways.
func _road() -> void:
	var ambient: Node = Hooks.get_node("base_ambient")
	var road: Dictionary = {}
	var street: Dictionary = {}
	for way: Dictionary in city.ways.list:
		if way["name"] == ROAD:
			road = way
		elif way["name"] == "col_-5_1":
			street = way
	if road.is_empty() or street.is_empty():
		_say(false, "G9 the road down: no way called %s on the map" % ROAD)
		return
	var keys: Array = road["keys"]
	var at_top: int = street["keys"].find(keys[0])
	var at_out: int = street["keys"].find(keys[-1])
	if at_top < 1 or at_top + 1 >= street["keys"].size() or at_out < 1 or at_out + 1 >= street["keys"].size():
		_say(false, "G9 the park's road: its two ends are not both places of Water Street's")
		return
	var foot := 0                 # its first place on the park
	while foot < keys.size() - 1 and city.corner_pos(keys[foot]).y > PARK + 0.05:
		foot += 1
	var walled := 0
	if OS.get_cmdline_user_args().has("--gorge-road-wall"):      # (a made fault: the road shut by a wall half way down)
		var mid: Vector3 = (city.corner_pos(keys[6]) + city.corner_pos(keys[7])) * 0.5
		var body := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(40.0, 8.0, 1.0)
		shape.shape = box
		body.add_child(shape)
		add_child(body)
		body.global_position = mid + Vector3.UP * 2.0
		walled = 1
	# Round the loop: off Water Street's southbound side, down, under the bridge, up, and on south along Water Street.
	var round_it: Array = [street["keys"][at_top - 1]] + keys + [street["keys"][at_out + 1]]
	var down: Dictionary = await _drive(ambient, round_it, 300.0, "base:sedan")
	var north: Dictionary = await _drive(ambient, [street["keys"][at_top + 1]] + keys.slice(0, foot + 2), 120.0, "base:sedan")     # (a northbound car, turning left across the road into it, as far as the park)
	var bus: Dictionary = {"there": true, "secs": 0.0, "off": 0.0, "end": "not tried"}
	if not OS.get_cmdline_user_args().has("--gorge-no-bus"):
		bus = await _drive(ambient, round_it, 400.0, "base:bus")
	_hold = Vector3.INF
	var ok: bool = down["there"] and down["off"] < 5.0 and down["low"] > -1.0 and down["high"] < 2.5 and bool(road["one_way"]) and north["there"] and north["off"] < 8.0 and north["low"] > -1.0 and north["high"] < 2.5
	_say(ok, "G9 the park's road: a southbound car on Water Street %s in %.0f s (%.0f m driven, at most %.1f m off the road's middle, %.2f to %.2f m over the ground, %.1f m/s at its fastest; %s); a northbound one, turning across, %s in %.0f s (at most %.1f m off, %.2f to %.2f m over the ground; %s); the road is %s%s" % [
		"went down, through the park and up to Water Street again" if down["there"] else "did NOT get round", down["secs"], down["driven"], down["off"], down["low"], down["high"], down["top"], down["end"],
		"reached the park" if north["there"] else "did NOT reach the park", north["secs"], north["off"], north["low"], north["high"], north["end"],
		"one way" if bool(road["one_way"]) else "NOT one way", "; --gorge-road-wall: a wall across it" if walled > 0 else ""])
	if bus["end"] != "not tried":
		# The bus is a finding, not a gate on the road: one that cannot get round is what a sign at the top is for.
		print("GORGE note: a bus round the park's road %s in %.0f s (at most %.1f m off the road's middle; %s)" % ["got round" if bus["there"] else "did NOT get round", bus["secs"], bus["off"], bus["end"]])


## A traffic car put on the first stretch of `route` (junction keys) and given the next stretch at every junction, as
## tools/bridges.gd does; followed until it is on the last stretch and within 12 m of its end, or `limit` seconds.
func _drive(ambient: Node, route: Array, limit: float, what: String) -> Dictionary:
	Rules.set_value("base:traffic", 0)
	await _wait(1.0)
	var from: Vector2i = route[0]
	var into: Vector2i = route[1]
	var flat: Vector3 = (city.corner_pos(into) - city.corner_pos(from)) * Vector3(1, 0, 1)
	var start_t := clampf(1.0 - 30.0 / maxf(flat.length(), 1.0), 0.15, 0.6)
	var spot: Vector3 = Vector3(1, 0, 1) * city.corner_pos(from) + flat * start_t + ambient._right(flat.normalized()) * ambient._lane_off(city, from, into, 0)
	_hold = Vector3(spot.x + 20.0, city.height(spot.x, spot.z) + 25.0, spot.z)
	me.global_position = _hold
	city.refresh()
	var waited := 0.0
	while (not city.ground_ready(spot) or not city._to_build.is_empty()) and waited < 40.0:
		await _wait(0.25)
		waited += 0.25
	await _wait(0.5)
	var got := {"there": false, "secs": 0.0, "driven": 0.0, "off": 0.0, "low": INF, "high": -INF, "top": 0.0, "end": ""}
	var at := Vector3(spot.x, city.road_height(from, into, spot.x, spot.z) + 0.08, spot.z)
	var node: Node = main.spawn_entity({"id": what if Mods.defs.has(what) else ambient._ids("vehicle")[0], "xform": Transform3D(Basis.looking_at(-flat.normalized(), Vector3.UP), at), "color": "#c04030", "transient": true})
	if node == null:
		got["end"] = "no car could be put down at %s" % at.round()
		return got
	node.autopilot = true
	node.linear_velocity = flat.normalized() * ambient.CAR_STARTS_AT
	var car := {"node": node, "a": from, "b": into, "next": route[2], "from": at, "born": Time.get_ticks_msec(), "wait": 0.0, "still": 0.0, "idle": 0.0, "back": 0.0, "dodge": 0.0, "side": 1.0, "lane": 0}
	car.merge(ambient._new_driver(node))
	ambient.cars.insert(0, car)
	Rules.set_value("base:time_of_day", 13.0)      # (the traffic's number by the hour: at night it wants none, and takes this one off)
	Rules.set_value("base:traffic", 12)
	var goal: Vector3 = city.corner_pos(route[-1])
	var last: Vector3 = at
	var t := 0.0
	while t < limit:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if not is_instance_valid(car["node"]) or not ambient.cars.has(car):
			var why := "its body gone"
			if is_instance_valid(car["node"]):
				var c0: Node3D = car["node"]
				why = "at %s, wrecked %s, health %s, loaded %s" % [c0.global_position.round(), c0.get("wrecked"), c0.get("health"), city.is_loaded(city.cell_of(c0.global_position))]
			got["end"] = "the car was taken out of the traffic on its way from %s to %s (%s; the traffic's last: %s)" % [city.corner_flat(car.get("a")).round(), city.corner_flat(car.get("b")).round(), why, ambient.gone_log.slice(-2)]
			break
		var v: Node3D = car["node"]
		var n := route.find(car["b"])
		if n >= 1 and n + 1 < route.size() and car["a"] == route[n - 1]:
			car["next"] = route[n + 1]
		_hold = v.global_position + Vector3(20.0, 25.0, 0.0)
		if OS.get_cmdline_user_args().has("--gorge-road-say") and int(t * 60.0) % 180 == 0:
			print("  road car %.0f s: at %s, %.1f m/s, heading %s, from %s to %s, wait %.1f still %.1f back %.1f dodge %.1f" % [t, v.global_position.snapped(Vector3.ONE * 0.1), v.linear_velocity.length(), (-v.global_basis.z).snapped(Vector3.ONE * 0.01),
				city.corner_flat(car["a"]).round(), city.corner_flat(car["b"]).round(), float(car.get("wait", 0.0)), float(car.get("still", 0.0)), float(car.get("back", 0.0)), float(car.get("dodge", 0.0))])
		got["driven"] += (v.global_position - last).length()
		last = v.global_position
		got["top"] = maxf(got["top"], v.linear_velocity.length())
		var p := Vector2(v.global_position.x, v.global_position.z)
		var off := INF                      # how far from the nearest stretch of its route
		for i in route.size() - 1:
			var fa: Vector2 = city.corner_flat(route[i])
			var fb: Vector2 = city.corner_flat(route[i + 1])
			var u := clampf((p - fa).dot(fb - fa) / maxf((fb - fa).length_squared(), 0.001), 0.0, 1.0)
			off = minf(off, p.distance_to(fa.lerp(fb, u)))
		got["off"] = maxf(got["off"], off)
		var over: float = v.global_position.y - city.height(v.global_position.x, v.global_position.z)
		got["low"] = minf(got["low"], over)
		got["high"] = maxf(got["high"], over)
		if car["b"] == route[-1] and car["a"] == route[-2] and Vector2(goal.x, goal.z).distance_to(p) < 12.0:
			got["there"] = true
			break
	got["secs"] = t
	if got["end"] == "" and is_instance_valid(car["node"]):
		var c: Node3D = car["node"]
		got["end"] = "it ended at %s, on its way from %s to %s" % [c.global_position.round(), city.corner_flat(car["a"]).round(), city.corner_flat(car["b"]).round()]
	if is_instance_valid(car["node"]):
		ambient.cars.erase(car)
		car["node"].queue_free()
	Rules.set_value("base:traffic", 0)
	return got


func _physics_process(_delta: float) -> void:
	if _hold != Vector3.INF and me != null:
		me.global_position = _hold
		me.velocity = Vector3.ZERO


func _guest_part(water: float) -> void:
	if "--gorge-alone" in OS.get_cmdline_user_args():
		print("GORGE note: G6, the guest's half, NOT RUN (--gorge-alone): unknown, not a pass")
		return
	var waited := 0.0
	while multiplayer.get_peers().is_empty() and waited < 90.0:
		await _wait(0.5)
		waited += 0.5
	if multiplayer.get_peers().is_empty():
		_say(false, "G6 a guest joins (none after %.0f s)" % waited)
		return
	var guest: int = multiplayer.get_peers()[0]
	var at := Vector3(-8300.0, water - 0.4, MAIN + 25.0)
	await _put(Vector3(SHORE + 10.0, PARK + 0.1, MAIN + 25.0), Vector3(-1, 0, 0))     # the host on the park, watching the river
	guest_seen = {}
	var tries := 0
	while tries < 30:
		guest_do.rpc_id(guest, "stand", at)
		await _wait(2.5)
		if str(guest_seen.get("stance", "")) == "swim" and guest_seen.has("land"):
			break
		tries += 1
	var mine: Array = []
	for p: Vector2 in PROBES:
		mine.append(city.height(p.x, p.y))
	var theirs: Array = guest_seen.get("land", [])
	var worst := 99.0
	if theirs.size() == mine.size():
		worst = 0.0
		for i in mine.size():
			worst = maxf(worst, absf(float(mine[i]) - float(theirs[i])))
	var body: Node3D = main.players.get_node_or_null(str(guest))
	var host_sees: String = str(body.get("stance")) if body != null else "?"
	_say(worst < 0.02 and str(guest_seen.get("stance", "")) == "swim" and absf(float(guest_seen.get("water", -99.0)) - water) < 0.01 and host_sees == "swim" and body != null and absf(water - body.global_position.y - float(s["float"])) < 0.5,
		"G6 a guest in the river: its ground at %d places is the host's to %.3f m; its water at %.2f, '%s', feet %.2f m under; the host sees it '%s', %.2f m under (%d tries)" % [
			mine.size(), worst, float(guest_seen.get("water", -99.0)), guest_seen.get("stance", "?"), float(guest_seen.get("depth", -9.0)), host_sees, water - body.global_position.y if body != null else -9.0, tries])
	if worst >= 0.02:
		print("GORGE (the two grounds) host %s guest %s" % [mine, theirs])
	guest_do.rpc_id(guest, "end", at)
	await _wait(0.5)


## Guest: the host's word. "stand" in the river and report; "end".
@rpc("authority", "call_remote", "reliable")
func guest_do(what: String, at: Vector3) -> void:
	if what == "end":
		_end()
		return
	me.velocity = Vector3.ZERO
	me.global_position = at
	city.refresh()
	for i in 90:
		await get_tree().physics_frame
	var land: Array = []
	for p: Vector2 in PROBES:
		land.append(city.height(p.x, p.y))
	guest_state.rpc_id(1, {"stance": me.stance, "depth": me.water_depth(), "land": land,
		"water": float(city.water_at(me.global_position.x, me.global_position.z))})


@rpc("any_peer", "call_remote", "reliable")
func guest_state(seen: Dictionary) -> void:
	guest_seen = seen


## The top of whatever is solid on the bridge's middle line at x (its deck), from 60 m up.
func _deck_top(x: float) -> float:
	await _put(Vector3(x, 40.0, MAIN + 30.0), Vector3(1, 0, 0))
	await _wait(1.0)
	var q := PhysicsRayQueryParameters3D.create(Vector3(x, 60.0, MAIN + 1.75), Vector3(x, -10.0, MAIN + 1.75))
	q.exclude = [me.get_rid()]
	var hit := me.get_world_3d().direct_space_state.intersect_ray(q)
	return float(hit["position"].y) if not hit.is_empty() else -99.0


## Put the player at a point, facing a way, and hold them there until the ground around is built.
## Where the far copy of the model `glb` takes over from it, in metres (core/block_scene.gd attach_far hangs it under the
## model as "Far"); -1 if the model is not there or has none.
func _far_from(glb: String) -> float:
	var out := -1.0
	for n in get_tree().root.find_children("*", "Node3D", true, false):
		if str(n.scene_file_path).ends_with(glb) and n.has_node("Far"):
			var far_node: Node = n.get_node("Far")
			for mi in far_node.find_children("*", "MeshInstance3D", true, false) + ([far_node] if far_node is MeshInstance3D else []):
				out = (mi as MeshInstance3D).visibility_range_begin
	return out


## Waits until the loader has nothing left to build round the player, or `limit` seconds.
func _built(limit: float) -> void:
	var waited := 0.0
	while not city._to_build.is_empty() and waited < limit:
		await _wait(0.25)
		waited += 0.25


## The player runs south (+z) for `secs`: [the furthest south they got, the lowest their feet were].
func _run_south(_walk_y: float, secs: float) -> Array:
	me.rotation.y = atan2(0.0, -1.0)
	if not OS.get_cmdline_user_args().has("--gorge-no-run"):     # (a made fault: the runner stands still; G10 and G11 must FAIL)
		Input.action_press("move_fwd")
		Input.action_press("sprint")
	var far := -INF
	var low := INF
	var t := 0.0
	var from: float = me.global_position.z
	var last: float = from
	var top := 0.0                 # their fastest southward, m/s: a runner who never ran has tested no railing (Codex, Crucible 948)
	while t < secs:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		far = maxf(far, me.global_position.z)
		low = minf(low, me.global_position.y)
		top = maxf(top, (me.global_position.z - last) * 60.0)
		last = me.global_position.z
	Input.action_release("move_fwd")
	Input.action_release("sprint")
	return [far, low, far - from, top]


func _put(at: Vector3, facing: Vector3) -> void:
	for key in ["move_fwd", "sprint", "jump", "crouch"]:
		Input.action_release(key)
	me.rotation.y = atan2(-facing.x, -facing.z)
	me.global_position = at
	me.velocity = Vector3.ZERO
	city.refresh()
	var waited := 0.0
	while not city.ground_ready(at) and waited < 20.0:
		me.global_position = at
		me.velocity = Vector3.ZERO
		await get_tree().physics_frame
		waited += 1.0 / 60.0
	me.global_position = at
	me.velocity = Vector3.ZERO
	await get_tree().physics_frame


func _say(ok: bool, what: String) -> void:
	print("GORGE %s: %s" % ["ok" if ok else "FAIL", what])
	said += 1
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	var t := 0.0
	while t < seconds:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()


func _end() -> void:
	if multiplayer.is_server():
		var alone := "--gorge-alone" in OS.get_cmdline_user_args()
		var want := {"": 22 if alone else 23, "road": 1, "south": 5, "park": 5, "ramp": 3}.get(only, 1) as int
		var short := said < want
		print("GORGE: %s" % (("PASS" if not alone else "PASS, the host's half alone: %d verdicts, the guest's (G6) not run" % said) if failed == 0 and not short else "FAIL (%d failed, %d of %d verdicts)" % [failed, said, want]))
		await _wait(0.3)
		get_tree().quit(1 if failed > 0 or short else 0)
		return
	await _wait(0.3)
	get_tree().quit(0)
