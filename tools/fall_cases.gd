extends Node
## Check: the ways a person goes down, in the real game (item 687b-2; tools/shove_fall.gd holds the plain fall and
## the get-up, this one what they fall on, against, with and beside). One case to a pad, 60 m over the ground:
##   shove      the player runs into them at 7 m/s (core/npc.gd _bump_down, the speed it gives)
##   nudge_car  a sedan at 4 m/s, slow_car  at 5, fast_car one at 20 m/s (from rules/run_down.json's "limbs_from" it takes a leg)
##   stairs     thrown down ten steps of 0.18 m from the top; tread  the same, down thirty;
##   under      lying under a low shelf; bench  the same, the shelf a loose bench; edge  the same, with a drop beside it
##   wall       thrown at a wall 0.7 m behind them; corner  into a corner
##   leg        a shin shot off while standing; leg_mid  the same 0.25 s into the shove
##   gun, umbrella   something in the hand
##   crowd      ten people 0.8 m apart, all shoved in one step
##   seat_shot, seat_car   sitting on a bench: shot, and hit by a car at 8 m/s
##   seat_two              two sitting side by side, hit by a car at 5 m/s: both hurt, neither left marked as struck
##   seat_geom   (--fall-only=seat_geom, and in --fall-all) a sedan at 8 m/s going by a sitter 1.35, 1.25, 1.21, 1.19, 1.15 and 1.05 m off: it strikes them from 1.20 m in only;
##               and by its rounded corner, and up at 1.70 m (level with its cabin) and 3.00 m (over it). `--npc-break=oldseat` is the box test as it was: it must turn the corner and the 1.70 m cases red
##   shelf       (--fall-only=shelf) lying under a shelf for 12 s: lying the whole time, never up inside it; stood clear at 6 s (`--fall-break=early`) it must turn red
##   several     --fall-only=a,b runs every case named, the own-pad ones (clear, shelf, seat_geom) and the rest
##     godot --headless --fixed-fps 60 --path . tools/fall_cases.tscn -- --solo
##         --fall-rule=on         the active ragdoll on (rule base:active_ragdoll) for all of it; off as shipped
##         --fall-only=a,b        those cases only
##         --fall-all             everything in one start: rule off, rule on, then every made fault below (about two minutes)
## What is held to, for each person:
##   D  down: their long axis 60 degrees over (against a wall, on stairs or on one another 45) within DOWN_S of going loose
##   S  solid: no loose limb ends on the far side of a floor, step or wall from the trunk for more than THROUGH_S
##   J  joined: no limb more than GAP_M off its joint for more than THROUGH_S
##   V  nothing flings them: never faster than what hit them and the drop give, plus FLING
##   U  up: on their feet within UP_S, at standing height over what is under them, nothing solid in the space they
##      stand up into, and still there 0.6 s later; one with a leg off stays down instead
##   C  a car hurts them by its speed; L a leg shot off is off, and nobody steps on it; H what they held (an umbrella is put
##      away while they lie, and up again after); K they were sitting when it happened
## A guest: the same shoves on two copies, what the guest's own copy draws against the host's:
##     host:  godot --headless --path . tools/fall_cases.tscn -- --host --map=base:region --port=N --fall-guest
##     guest: godot --headless --path . tools/fall_cases.tscn -- --join=127.0.0.1 --map=base:region --port=N --fall-guest
##   G1 the guest's body never more than GUEST_M from where the host's was at some moment of the last GUEST_LAG s
##   G2 the guest has them staggering or loose, then loose, then on their feet again, each within GUEST_LAG of the host
##   G3 the guest shows somebody loose-limbed and bolt upright no more than STOOD_S longer than they were on the host (a
##      stagger the guest is not told of; on the host the tipping itself takes 0.4 s of it, 0.8 s after some staggers)
##   G4 the guest's body never leans more than GUEST_DEG outside what the host's went through in the last GUEST_LAG s (it was
##      held at 30 degrees while the host's lay flat; the host stands up in one step, the guest turns there over a few)
## Ends with FALL_CASES: PASS or FAIL (exit 0 or 1).
## Made faults, and what each must turn red (--fall-all runs them all; all but the first line's are the game's own):
##   --fall-break=joint,sink,fling,drop   J shove (a forearm let go of), S leg (its limbs fall through the floor), V wall
##                                        (thrown three times as hard), H gun and umbrella (the hand emptied; it kept up)
##   --npc-break=prop      D wall, corner          --npc-break=room     U under
##   --npc-break=loose     U bench                 --npc-break=edge     U edge (stood up over the drop)
##   --npc-break=lift      U shove, crowd, all who get up                --npc-break=seat     C seat_car (thrown 22 m, unhurt)
##   --rule=base:run_down=0    C slow_car, fast_car (and U: it gets up)  --rule=base:gore=0   L leg
##   --stagger-break=leg --fall-rule=on   L leg_mid                       --npc-break=untold --fall-rule=on, a guest   G2, G3
##   --npc-break=locked, a guest   G4

const Weather := preload("res://core/weather.gd")
const Seats := preload("res://core/seats.gd")
const Kinds := preload("res://core/kinds.gd")
const Figure := preload("res://core/figure.gd")
const Npc := preload("res://core/npc.gd")
const Stagger := preload("res://core/stagger.gd")
const RULE := "base:active_ragdoll"
## --fall-all's made faults: what is broken, the cases run with it, and the verdicts that must turn red.
const FAULTS := [
	{"fall": "joint,sink,fling,drop", "only": "shove,leg,wall,gun", "red": ["J shove", "S leg", "V wall", "H gun"]},
	{"fall": "drop", "only": "umbrella", "red": ["H umbrella"]},
	{"npc": "prop", "only": "wall,corner", "red": ["D wall", "D corner"]},
	{"npc": "room", "only": "under", "red": ["U under"]},
	{"npc": "loose", "only": "bench", "red": ["U bench"]},
	{"npc": "edge", "only": "edge", "red": ["U edge"]},
	{"npc": "lift", "only": "shove", "red": ["U shove"]},
	{"npc": "seat", "only": "seat_car", "red": ["C seat_car"]},
	{"rule": "base:run_down", "only": "slow_car,fast_car", "red": ["C slow_car", "C fast_car"]},
	{"rule": "base:gore", "only": "leg", "red": ["L leg"]},
	{"stagger": true, "only": "leg_mid", "red": ["L leg_mid"]},
	{"fall": "reverse", "only": "stairs", "red": ["D stairs"]},
	{"fall": "brief", "only": "wall", "red": ["D wall"]},
	{"fall": "shin", "only": "shove,bench", "red": ["S shove", "S bench"]},
]
const DOWN_S := 2.0
const THROUGH_S := 0.2
const GAP_M := 0.15
const FLING := 4.0
const UP_S := 12.0
const GUEST_M := 0.35
const GUEST_LAG := 0.4
const STOOD_S := 0.15
const GUEST_DEG := 12.0
const STALL_S := 0.3
const PAD := 16.0
const HELD_S := 0.3                # over the lean they were held to (a wall, a corner or stairs) for this long, in all

var main: Node
var me: Node3D
var base := Vector3.ZERO
var rows := []                 # one a person: see _watch
var cars := []                 # {car, to, v, hit}
var on := false
var clock := 0.0
var failed := 0
var said := 0
var only: PackedStringArray = []
var rule_on := false
var broke := ""
var boxes: Array[Node] = []
var things := []                # loose things put over people, gone with the case
var reds := []                  # the verdicts gone red in this round
var weather_was := []
var breaking := false          # a made fault is in: a red one is what is wanted
var solids: Array[RID] = []


func _ready() -> void:
	process_priority = 1000
	process_physics_priority = 1000       # after every body has done its step
	call_deferred("run")


func _say(ok: bool, what: String) -> void:
	said += 1
	print("FALL_CASES %s: %s" % ["ok" if ok else ("red" if breaking else "FAIL"), what])
	if not ok:
		reds.append(what)
		if not breaking:
			failed += 1


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


var part := ""                   # rounds of their own: "crowd" (the stagger's places all theirs), "umbrella" (rain gets people up off a bench)

func _wants(name: String) -> bool:
	return (only.is_empty() or only.has(name)) and part == (name if name in ["crowd", "umbrella"] else "")


func run() -> void:
	main = get_parent()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--fall-only="):
			only = a.get_slice("=", 1).split(",")
		elif a.begins_with("--fall-rule="):
			rule_on = a.get_slice("=", 1) == "on"
		elif a.begins_with("--fall-break="):
			broke = a.get_slice("=", 1)
	var all := "--fall-all" in OS.get_cmdline_user_args()
	get_tree().create_timer(700.0 if all else 280.0).timeout.connect(func():
		print("FALL_CASES: FAIL (timed out)")
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	print("FALL_CASES in the game after %.0f s" % (Time.get_ticks_msec() / 1000.0))
	Net.ui_open = false
	me = main.local_player()
	if "--fall-guest" in OS.get_cmdline_user_args():
		await _pair()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	Rules.set_value(RULE, rule_on)
	Mods.rules[RULE]["near_m"] = 1000.0            # (the pads are spread out; the camera stays with the player)
	base = me.global_position + Vector3(0, 60, 0)
	me.teleport(base + Vector3(-6, 1, -6))
	_pad(-1, Vector3(-6, 0, -6), Vector3(3, 1, 3))
	# The cases that are a pad of their own, whatever else is asked beside them: each named one is run, then the rest (Codex on 1057 and 61fe68bd8:
	# --fall-only=a,b used to run the first of them and say PASS).
	var own := ["clear", "shelf", "seat_geom", "trapped"]
	var ran_own := false
	if only.has("clear"):
		await _clear()
		ran_own = true
	if only.has("shelf"):
		await _shelf()
		ran_own = true
	if only.has("seat_geom"):
		await _geom()
		ran_own = true
	if only.has("trapped"):
		await _trapped()
		ran_own = true
	var others := 0
	for n in only:
		others += 0 if own.has(n) else 1
	if ran_own and others == 0:
		print("FALL_CASES: %s (%d verdicts)" % ["PASS" if failed == 0 and said > 0 else "FAIL (%d)" % failed, said])
		get_tree().quit(0 if failed == 0 and said > 0 else 1)
		return
	if all:
		for r in [false, true]:
			rule_on = r
			Rules.set_value(RULE, r)
			print("FALL_CASES == rule %s" % ("on" if r else "off"))
			var was := failed
			await _both()
			print("FALL_CASES == rule %s: %d failed" % ["on" if r else "off", failed - was])
		await _geom()
		await _trapped()
		only = ["shelf"]
		await _shelf()
		await _clear()
		only = []
		await _faults()
	else:
		await _both()
	print("FALL_CASES: %s (rule %s, %d verdicts)" % ["PASS" if failed == 0 and said > 0 else "FAIL (%d)" % failed, "off, then on" if all else ("on" if rule_on else "off"), said])
	get_tree().quit(0 if failed == 0 and said > 0 else 1)


## G: what a car at 8 m/s going by a sitter 1.15, 1.25 and 1.35 m off the car's middle does to them (core/npc.gd _seat_struck, called
## on its own: a sedan is 0.90 m to a side and a person 0.30 m, so they touch at 1.20 m and not before). The car is put down 1 m
## short of them, going by along x, and nothing else about the seat is in it.
func _geom() -> void:
	_pad(0, Vector3.ZERO, Vector3(40, 1, 12))
	for off in [1.35, 1.25, 1.21, 1.19, 1.15, 1.05]:
		var p := _spot(0)
		var n := _person(p, 460)
		await _wait(0.5)
		var car: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(n.global_position.x - 1.0, p.y + 0.4, n.global_position.z + off)), "transient": true})
		car.freeze = true
		car.linear_velocity = Vector3(8.0, 0, 0)
		var pos0 := car.global_position
		var hit: bool = n._seat_struck()
		print("FALL_CASES note: car at %.2f m off, person at %s, car at %s, speed %.1f: struck %s" % [off, n.global_position, pos0, car.linear_velocity.length(), hit])
		_say(hit == (off < 1.2), "G a sedan at 8 m/s going by %.2f m off the sitter (touching at 1.20 m): %s" % [off, "struck them" if hit else "missed them"])
		car.queue_free()
		n.queue_free()
		await _wait(0.3)
	# the car's own corners, cabin and height (Codex on ad4c12dd2): [across, up, along (the sitter's place in the car's space), reversing, struck]
	for c in [[1.05, 0.45, 2.40, true, true, "touching the sedan's rounded corner"], [1.18, 0.45, 2.38, true, false, "9.6 cm of air from that corner, the car backing away"],
			[0.95, 1.70, -0.2, false, true, "up on a high seat at 1.70 m, level with the cabin and the bonnet"], [0.95, 3.00, -0.2, false, false, "up on a seat at 3.00 m, over everything"]]:
		var p2 := _spot(0)
		var n2 := _person(p2, 461)
		await _wait(0.5)
		var way := -1.0 if c[3] else 1.0
		var car2: RigidBody3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), n2.global_position + Vector3(-c[2], -c[1], c[0])), "transient": true})
		car2.freeze = true
		car2.linear_velocity = Vector3(8.0 * way, 0, 0)
		var hit2: bool = n2._seat_struck()
		_say(hit2 == c[4], "G a sedan at 8 m/s with the sitter %s: %s" % [c[5], "struck them" if hit2 else "missed them"])
		car2.queue_free()
		n2.queue_free()
		await _wait(0.3)


## T2: ten people lying under one long shelf for 60 s, none with room to stand: how often they look for a place (core/npc.gd _standing_spot, 52 shape
## queries each look). Looking twice a second each was 1,200 looks (Codex on 61fe68bd8); they back off to once a second after 3 s and once in two after
## 17 s (`--npc-break=hammer` is twice a second always: it must turn red). The shelf taken away, all ten are up within 4 s.
func _trapped() -> void:
	_pad(14, Vector3.ZERO, Vector3(30, 1, 6))
	var crowd: Array = []
	for i in 10:
		var at := _spot(14) + Vector3(2.0 * i - 9.0, 0, 0)
		var n: RigidBody3D = _person(at, 480 + i)
		crowd.append(n)
	await _wait(0.5)
	for i in 10:
		_lay(crowd[i], _spot(14) + Vector3(2.0 * i - 9.0, 0.32, 0))
	_box(_spot(14) + Vector3(0, 1.0, 0), Vector3(24, 0.2, 3))
	var shelf: Node = boxes[boxes.size() - 1]
	var from: int = Npc.spot_searches
	await _wait(60.0)
	var looks: int = Npc.spot_searches - from
	var down := 0
	for n in crowd:
		down += 1 if n.global_basis.y.y < 0.8 else 0
	_say(looks <= 500 and down == 10, "T 10 people trapped under a shelf for 60 s: %d looks for a place to stand (500 at most; twice a second each would be 1200), all 10 still lying: %d" % [looks, down])
	solids.pop_back()
	boxes.pop_back()
	shelf.queue_free()
	await _wait(4.0)
	var up := 0
	for n in crowd:
		up += 1 if n.global_basis.y.y > 0.9 and n.knocked <= 0.0 else 0
	_say(up == 10, "T and the shelf taken away: %d of the 10 are up after 4 s" % up)
	for n in crowd:
		n.queue_free()


## E: somebody lying under a shelf 3 m square and 0.9 m up, with no way out sideways (the shelf is wider than the 0.75 m they try):
## for 12 s they are never stood up inside it (more than the 12 tries of 0.5 s that used to end in getting up regardless), and
## the shelf taken away they get up clear of everything.
func _shelf() -> void:
	_pad(14)
	var n: RigidBody3D = _person(_spot(14), 470)
	await _wait(0.5)
	_lay(n, _spot(14) + Vector3(0, 0.32, 0))
	_box(_spot(14) + Vector3(0, 1.0, 0), Vector3(3, 0.2, 3))
	var shelf: Node = boxes[boxes.size() - 1]
	var inside_t := 0.0
	var worst := ""
	var t := 0.0
	var up_t := 0.0                        # (how long they stood up at all, anywhere, in the 12 s: they must not)
	while t < 12.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if broke.contains("early") and t > 6.0 and t < 6.03:      # made fault: they are stood clear of the shelf at 6 s
			n.global_position = _spot(14) + Vector3(4.0, 0.9, 0.0)
			n.global_basis = Basis.IDENTITY
			n.linear_velocity = Vector3.ZERO
			n.angular_velocity = Vector3.ZERO
		if n.global_basis.y.y > 0.8:
			up_t += 1.0 / 60.0
			var what: String = _inside(n)
			if what != "":
				inside_t += 1.0 / 60.0
				worst = what
	_say(inside_t < 0.1 and up_t < 0.1 and n.global_basis.y.y < 0.8, "E under a 3 m shelf for 12 s: stood up inside something for %.2f s%s, stood up at all for %.2f s; lying at the end %s" % [inside_t, (" (%s)" % worst) if worst != "" else "", up_t, n.global_basis.y.y < 0.8])
	var up_early: bool = n.global_basis.y.y > 0.9 and n.knocked <= 0.0       # (standing already when the shelf goes: it was not there to stop them)
	solids.pop_back()                      # (the shelf's own, the last put in)
	boxes.pop_back()
	shelf.queue_free()
	t = 0.0
	var up := -1.0
	while t < UP_S and up < 0.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if n.global_basis.y.y > 0.9 and n.knocked <= 0.0:
			up = t
	await _wait(0.7)
	_say(not up_early and up >= 0.0 and _inside(n) == "" and absf(_over(n)) < 0.15, "E and the shelf taken away (not up before it: %s): up after %.1f s, nothing solid in the space they stand in: \"%s\", %+.2f m over the ground" % [not up_early, up, _inside(n), _over(n)])
	n.queue_free()


## W: somebody lying with a thin wall 0.5 m off, and a loose bench between them and it: the way to a spot across the wall is not
## clear, with the bench there or not (core/npc.gd _clear_way casts to the spot and used to stop at the first thing hit that was
## not a static body: the bench hid the wall).
func _clear() -> void:
	_pad(13)
	var p := _spot(13)
	var n: RigidBody3D = _person(p, 471)
	await _wait(0.5)
	_lay(n, p + Vector3(0, 0.32, 0))
	n.knocked = 100.0
	_box(p + Vector3(0.5, 1.0, 0.0), Vector3(0.1, 2.0, 6.0))
	var wall: Node = boxes[boxes.size() - 1]
	var across := p + Vector3(0.75, 0.9, 0.0)
	await _wait(0.5)
	_say(not n._clear_way(across), "W a thin wall 0.5 m off: the way across it is not clear")
	var bench: RigidBody3D = main.spawn_entity({"id": "base:bench", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), p + Vector3(0.3, 0.45, 0.0)), "transient": true})
	bench.freeze = true
	await _wait(0.5)
	_say(not n._clear_way(across), "W and with a loose bench between them and the wall: still not clear")
	bench.queue_free()
	wall.queue_free()
	solids.pop_back()
	boxes.pop_back()
	n.queue_free()


func _both() -> void:
	for p in ["", "crowd", "umbrella"]:
		part = p
		if p == "" or _wants(p):
			await _cases(p == "umbrella")


func _faults() -> void:
	for f in FAULTS:
		only = str(f["only"]).split(",")
		rule_on = f.has("stagger")
		Rules.set_value(RULE, rule_on)
		broke = f.get("fall", "")
		Npc._break = f.get("npc", "none")
		Stagger.break_leg = f.has("stagger")
		var was = Rules.get_value(f["rule"], 1.0) if f.has("rule") else null
		if was != null:
			Rules.set_value(f["rule"], 0)
		reds.clear()
		breaking = true
		await _both()
		breaking = false
		if was != null:
			Rules.set_value(f["rule"], was)
		for want in f["red"]:
			_say(reds.any(func(x): return str(x).begins_with(str(want) + ":")), "fault %s: %s turns red" % [f.get("fall", f.get("npc", f.get("rule", "leg"))), want])
	Npc._break = "none"
	Stagger.break_leg = false
	broke = ""


# --- the pads ------------------------------------------------------------------------------------

func _spot(i: int) -> Vector3:
	return base + Vector3((i % 4) * PAD, 0, (i / 4 + 1) * PAD)


func _box(at: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = size
	body.add_child(shape)
	if DisplayServer.get_name() != "headless":
		var seen := MeshInstance3D.new()
		seen.mesh = BoxMesh.new()
		seen.mesh.size = size
		body.add_child(seen)
	main.add_child(body)
	body.global_position = at
	solids.append(body.get_rid())
	boxes.append(body)


## A flat pad, its top at `off` from the case's spot.
func _pad(i: int, off := Vector3.ZERO, size := Vector3(PAD - 1.0, 1.0, PAD - 1.0)) -> void:
	_box((_spot(i) if i >= 0 else base) + off + Vector3.DOWN * size.y * 0.5, size)


func _person(at: Vector3, pick: int, more := {}) -> Node:
	var data := {"id": "base:pedestrian", "xform": Transform3D(Basis(), at + Vector3.UP * 0.9), "path": [at], "pick": pick,
		"nerve": 0.9, "temper": 0.1, "fighter": false, "armed": false, "transient": true}
	data.merge(more, true)
	return main.spawn_entity(data)


func _watch(name: String, n: Node, more := {}) -> Dictionary:
	var row := {"name": name, "npc": n, "hit": 0.0, "lean": 60.0, "stays": false, "loose": -1.0, "down": -1.0, "up": -1.0, "t": 0.0, "tip": 0.0,
		"through": 0.0, "through_most": 0.0, "through_what": "", "gap": 0.0, "gap_t": 0.0, "gap_long": 0.0, "gap_what": "", "fast": 0.0, "blocked": "", "lift": 0.0, "end": 0.0, "slid": 0.0,
		"held_down": "", "up_at": Vector3.ZERO, "low": INF, "from": Vector3.ZERO, "jump": 0.0, "last": Vector3.INF, "powered": 0.0, "over_s": 0.0}
	row.merge(more, true)
	rows.append(row)
	return row


## The player runs into them (core/npc.gd _bump_down at 7 m/s), and they are thrown `way`.
func _shove(n: RigidBody3D, way: Vector3) -> void:
	me.foot_v = way.normalized() * 7.0
	n._bump_down(me)
	n._bump_by = 0                     # (what they say to the player afterwards is tools/bumps.gd's)
	var speed := Vector2(n.linear_velocity.x, n.linear_velocity.z).length()
	n.linear_velocity = way.normalized() * speed + Vector3.UP * 0.5
	n.angular_velocity = (way.normalized() * speed).cross(Vector3.DOWN) * 0.8
	if broke.contains("fling") and _name_of(n) == "wall":
		n.linear_velocity *= 3.0


func _name_of(n: Node) -> String:
	for r in rows:
		if r["npc"] == n:
			return str(r["name"])
	return ""


## The made faults of this check's own, once they are loose.
func _spoil(r: Dictionary, n: Node) -> void:
	var w := str(r["name"])
	if broke.contains("joint") and w == "shove":
		(n._limp._joints["forearm_l"] as Joint3D).node_b = NodePath("")
	if broke.contains("sink") and w == "leg":
		for b: RigidBody3D in n._limp.bodies.values():
			b.collision_mask = 0
	if broke.contains("drop") and w == "gun":
		n.figure.hold(null)
	if broke.contains("shin") and (w == "shove" or w == "bench"):
		r["shin"] = n._limp.bodies.get("shin_l")
	if broke.contains("drop") and w == "umbrella":
		n.minds_rain = false


func _car(at: Vector3, to: Node3D, v: float) -> void:
	var car: Node3D = main.spawn_entity({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), at + Vector3.UP * 0.8), "transient": true})
	cars.append({"car": car, "to": to, "v": v, "go": false, "hit": -1.0})


func _cases(rain: bool) -> void:
	clock = 0.0
	var due := []                      # [seconds after the start, what]
	if _wants("shove"):
		_pad(0)
		var n := _person(_spot(0), 401)
		_watch("shove", n, {"hit": 4.0})
		due.append([0.0, _shove.bind(n, Vector3(0, 0, 1))])
	if _wants("slow_car"):
		_pad(1, Vector3(20, 0, -PAD * 2.0), Vector3(80, 1, 9))
		var at := _spot(1) + Vector3(20, 0, -PAD * 2.0)
		var n := _person(at, 402)
		_watch("slow_car", n, {"hit": 5.0, "car": true})
		_car(at + Vector3(-9, 0, 0), n, 5.0)
	if _wants("fast_car"):
		_pad(2, Vector3(60, 0, -PAD * 3.0), Vector3(200, 1, 14))
		var at := _spot(2) + Vector3(0, 0, -PAD * 3.0)
		var n := _person(at, 403)
		_watch("fast_car", n, {"hit": 20.0, "car": true, "stays": true})
		_car(at + Vector3(-20, 0, 0), n, 20.0)
	if _wants("nudge_car"):
		var at := base + Vector3(20, 0, -PAD * 5.5)
		_box(at + Vector3.DOWN * 0.5, Vector3(80, 1, 9))
		var n := _person(at, 404)
		_watch("nudge_car", n, {"hit": 4.0, "car": true})
		_car(at + Vector3(-8, 0, 0), n, 4.0)
	for w in ["stairs", "tread"]:
		if not _wants(w):
			continue
		# Ten steps down along +z from a landing; "tread" is thirty, so there is no flat to stop on.
		var i := 4 if w == "stairs" else 5
		var steps := 10 if w == "stairs" else 30
		var top := _spot(i) + Vector3(0, 0, -5)
		_box(top + Vector3(0, -0.5, -1.5), Vector3(12, 1, 3))
		for s in steps:
			_box(top + Vector3(0, -0.18 * (s + 1) - 0.5, 0.28 * s + 0.14), Vector3(12, 1, 0.28))
		_box(top + Vector3(0, -0.18 * steps - 0.5, 0.28 * steps + 3.0), Vector3(12, 1, 6.0))
		var n := _person(top + Vector3(0, 0, -0.3), 404 + i)
		_watch(w, n, {"hit": 4.0, "lean": 45.0, "drop": 0.18 * steps})
		due.append([0.0, _shove.bind(n, Vector3(0, 0, -1 if broke.contains("reverse") else 1))])
	for w in ["under", "bench", "edge"]:
		if not _wants(w):
			continue
		# Lying under a shelf 0.9 m up: they get up beside it, not through it. "bench": a loose thing is over them, held
		# still. "edge": the floor ends 0.4 m to the side they would try first.
		var i: int = {"under": 14, "bench": 15, "edge": 16}[w]
		if w == "edge":
			_pad(i, Vector3(0, 0, 3.6), Vector3(8, 1, 8))
		else:
			_pad(i)
		var n := _person(_spot(i), 398 + i)
		_watch(w, n, {"hit": 4.0})
		due.append([0.0, func():
			_lay(n, _spot(i) + Vector3(0, 0.32, 0))
			if w == "bench":
				var over: RigidBody3D = main.spawn_entity({"id": "base:bench", "xform": Transform3D(Basis(), _spot(i) + Vector3(0, 1.36, 0)), "transient": true})
				over.freeze = true
				things.append(over)
			else:
				_box(_spot(i) + Vector3(0, 1.0, 0), Vector3(3, 0.2, 0.5))])
	for w in ["wall", "corner"]:
		if not _wants(w):
			continue
		var i := 6 if w == "wall" else 7
		_pad(i)
		_box(_spot(i) + Vector3(0, 1.5, 0.85), Vector3(8, 3, 0.3))
		if w == "corner":
			_box(_spot(i) + Vector3(0.85, 1.5, 0), Vector3(0.3, 3, 8))
		var n := _person(_spot(i), 406 + i)
		_watch(w, n, {"hit": 4.0, "lean": 45.0})
		due.append([0.0, _shove.bind(n, Vector3(0, 0, 1) if w == "wall" else Vector3(1, 0, 1))])
	for w in ["leg", "leg_mid"]:
		if not _wants(w):
			continue
		var i := 8 if w == "leg" else 9
		_pad(i)
		var n := _person(_spot(i), 408 + i)
		_watch(w, n, {"hit": 4.0, "stays": true, "leg": true})
		if w == "leg_mid":
			due.append([0.0, _shove.bind(n, Vector3(0, 0, 1))])
		due.append([0.0 if w == "leg" else 0.25, _cut_leg.bind(n)])
	if _wants("gun"):
		_pad(10)
		var n := _person(_spot(10), 420)
		n.drawn = "base:pistol"
		_watch("gun", n, {"hit": 4.0, "holds": "Held"})
		due.append([0.0, _shove.bind(n, Vector3(0, 0, 1))])
	if rain:
		_pad(11)
		weather_was = [Rules.get_value(Weather.RULE, 0.0), Rules.get_value(Weather.HOLD, 0.0)]
		Rules.set_value(Weather.RULE, 1.0)
		Rules.set_value(Weather.HOLD, Weather.hold_number("rain"))
		var pick := 430                       # somebody who owns one: the first whose own number is low enough for any rain
		while Figure.number_for(pick, "umbrella") % 1000 > 20:
			pick += 1
		var n := _person(_spot(11), pick, {"path": [_spot(11), _spot(11) + Vector3(0, 0, 1)]})      # (only somebody walking a pavement carries one)
		_watch("umbrella", n, {"hit": 4.0, "holds": "Umbrella", "umbrella": true})
		due.append([0.0, _shove.bind(n, Vector3(0, 0, 1))])
	if _wants("crowd"):
		_pad(12, Vector3(20, 0, 0), Vector3(12, 1, 12))
		for c in 10:
			var n := _person(_spot(12) + Vector3(20 + (c % 5) * 0.8 - 1.6, 0, (c / 5) * 0.8), 440 + c)
			_watch("crowd%d" % c, n, {"hit": 4.0, "lean": 45.0})
			due.append([0.0, _shove.bind(n, Vector3(0, 0, 1).rotated(Vector3.UP, TAU * c / 10.0))])
	for w in ["seat_shot", "seat_car", "seat_two"]:
		if not _wants(w):
			continue
		var at := base + Vector3(20, 0, -PAD * {"seat_shot": 1.0, "seat_car": 4.0, "seat_two": 7.0}[w])
		if w == "seat_shot":
			# On the street itself (getting up off a seat looks for the city's ground), nothing over it.
			for i in 200:
				at = main.ground(base + Vector3(3 + (i % 20), -60, 5 + i / 20))
				if absf(at.y - main.city.stand_on(at)) < 0.05 and absf(main.ground(at + Vector3(0, 0, -1.2)).y - at.y) < 0.1 and absf(main.ground(at + Vector3(0, 0, 1.2)).y - at.y) < 0.1:
					break
		else:
			_box(at + Vector3.DOWN * 0.5, Vector3(60, 1, 9))
		# The bench along the pad for the car (its end to the bumper would be a wall): facing the car, the car at their knees.
		var bench: RigidBody3D = main.spawn_entity({"id": "base:bench", "xform": Transform3D(Basis(Vector3.UP, 0.0 if w == "seat_shot" else -PI * 0.5), at + Vector3.UP * 0.46), "transient": true})
		await _wait(0.3)
		var seat := "p:%s:0" % bench.name
		var xf = main.seats.place(seat)
		if xf == null:
			_say(false, "%s: the bench has no seat" % w)
			continue
		var x := xf as Transform3D
		var front: Vector3 = x.origin - x.basis.z * 0.6
		var n := _person(Vector3(front.x, at.y, front.z), 450)
		n.seat = seat
		if w != "seat_shot":
			n._dive_till = INF                 # (they never see it coming; seeing it, they get up and out of its way: tools/sit_people.gd P6)
		_watch(w, n, {"hit": {"seat_shot": 4.0, "seat_car": 8.0, "seat_two": 5.0}[w], "seat": bench, "car": w != "seat_shot", "bench0": bench.global_position})
		if w == "seat_shot":
			due.append([0.0, func(): main.combat.damage(n, 12.0, 0, {"at": n.global_position + Vector3(0, 0.3, 0), "dir": x.basis.z, "floors": true, "sever": false})])
		elif w == "seat_car":
			_car(at - Vector3(9, 0, 0), n, 8.0)
		else:
			# Two on the bench, 0.57 m apart, a sedan at 5 m/s (the slowest that hurts): both are hurt, and neither is left "struck" by it.
			var seat2 := "p:%s:1" % bench.name
			var x2 = main.seats.place(seat2)
			if x2 == null:
				_say(false, "%s: the bench has no second seat" % w)
				continue
			var front2: Vector3 = (x2 as Transform3D).origin - (x2 as Transform3D).basis.z * 0.6
			var n2 := _person(Vector3(front2.x, at.y, front2.z), 451)
			n2.seat = seat2
			n2._dive_till = INF
			_watch(w + "_b", n2, {"hit": 5.0, "seat": bench, "car": true, "bench0": bench.global_position})
			_car(at - Vector3(9, 0, 0), n, 5.0)
	if rows.is_empty():
		return
	await _wait(2.5)
	if rain:
		var from := Time.get_ticks_msec()          # (the people read the weather twice a real second, and this run is faster than the clock)
		while Time.get_ticks_msec() - from < 1500:
			await get_tree().physics_frame
	for r in rows:
		if r.has("seat"):
			r["sat"] = r["npc"].sitting
	for r in rows:
		if r.has("holds"):
			r["held_before"] = _has_umbrella(r["npc"]) if r.has("umbrella") else _held(r["npc"])
			if r.has("umbrella"):
				print("FALL_CASES note: rain %s, minds %s, in hand \"%s\"" % [r["npc"].weather().get("rain"), r["npc"].minds_rain, _held(r["npc"])])
	for c in cars:
		c["go"] = true
	on = true
	for r in rows:
		r["at0"] = r["npc"].global_position
	due.sort_custom(func(a, b): return a[0] < b[0])
	for d in due:
		while clock < float(d[0]):
			await get_tree().physics_frame
		(d[1] as Callable).call()
	while clock < UP_S + 3.0 and rows.any(func(r): return is_instance_valid(r["npc"]) and (r["up"] < 0.0 or r["t"] - r["up"] < 1.2)) or clock < 7.0:
		await get_tree().physics_frame
	on = false
	if part == "crowd":
		var stepping := rows.filter(func(r): return r["powered"] > 0.0).size()
		_say(stepping == (int(Mods.rules[RULE].get("most", 8)) if rule_on else 0), "crowd: %d of %d staggered on their own legs" % [stepping, rows.size()])
	print("FALL_CASES %.1f s of falling, done after %.0f s" % [clock, Time.get_ticks_msec() / 1000.0])
	_judge()
	for r in rows:
		if is_instance_valid(r["npc"]):
			r["npc"].queue_free()
		if r.has("seat") and is_instance_valid(r["seat"]):
			r["seat"].queue_free()
	for c in cars:
		if is_instance_valid(c["car"]):
			c["car"].queue_free()
	for b in boxes.slice(1):               # (the first is the player's own)
		b.queue_free()
	boxes.resize(1)
	for t in things:
		if is_instance_valid(t):
			t.queue_free()
	things.clear()
	solids.resize(1)
	rows.clear()
	cars.clear()
	if rain:
		Rules.set_value(Weather.RULE, weather_was[0])
		Rules.set_value(Weather.HOLD, weather_was[1])
	await _wait(0.3)


## Put down flat, their length along x, their middle at `at`.
func _lay(n: RigidBody3D, at: Vector3) -> void:
	n._upright(false)
	n.knocked = 2.5
	n.global_transform = Transform3D(Basis(Vector3.BACK, PI * 0.5), at)
	n.linear_velocity = Vector3.ZERO
	n.angular_velocity = Vector3.ZERO


func _cut_leg(n: Node3D) -> void:
	var shin: Node3D = n.figure.parts["shin_l"]
	main.combat.damage(n, 60.0, 0, {"at": shin.global_transform * Vector3(0, -0.15, 0), "floors": true})


## What is in their hand: its name, or "" for empty.
func _held(n: Node) -> String:
	if not is_instance_valid(n) or n.figure == null or not is_instance_valid(n.figure.held):
		return ""
	return str(n.figure.held.name)


## The umbrella is up (in the hand, or the stand-in on a stick).
func _has_umbrella(n: Node) -> String:
	return "Umbrella" if n.umbrella else ""


# --- every physics step --------------------------------------------------------------------------

func _physics_process(delta: float) -> void:
	if not on:
		return
	clock += delta
	for c in cars:
		var car: RigidBody3D = c["car"]
		if not c["go"] or not is_instance_valid(car):
			continue
		var to: RigidBody3D = c["to"]
		if c["hit"] < 0.0 and to.knocked > 0.0:
			c["hit"] = clock
		if c["hit"] < 0.0:
			car.linear_velocity = Vector3(float(c["v"]), car.linear_velocity.y, 0)
		elif clock - c["hit"] > 0.1:
			car.linear_velocity = Vector3(move_toward(car.linear_velocity.x, 0.0, 8.0 * delta), car.linear_velocity.y, 0)
	for r in rows:
		_step_row(r, delta)


func _step_row(r: Dictionary, delta: float) -> void:
	var n: RigidBody3D = r["npc"] if is_instance_valid(r["npc"]) else null
	if n == null:
		return
	r["t"] += delta
	if n.staggering:
		r["powered"] += delta
	var tip := rad_to_deg(n.global_basis.y.angle_to(Vector3.UP))
	tip = 180.0 - tip if tip > 90.0 else tip
	if r["last"] != Vector3.INF:
		r["jump"] = maxf(r["jump"], (n.global_position - r["last"]).length() - n.linear_velocity.length() * delta * 1.5)
	r["last"] = n.global_position
	if r.has("seat") and r.get("car", false) and n.stood_for == "run down":
		r["hit_f"] = int(r.get("hit_f", 0)) + 1
		if r["hit_f"] <= 12:
			r["first_v"] = maxf(float(r.get("first_v", 0.0)), n.linear_velocity.length())
			r["bench_moved"] = maxf(float(r.get("bench_moved", 0.0)), (r["seat"] as Node3D).global_position.distance_to(r["bench0"]))
		for c in cars:
			if c["to"] == n and is_instance_valid(c["car"]) and r["hit_f"] == 30:
				r["car_after"] = (c["car"] as RigidBody3D).linear_velocity.length()
	if r.has("shin") and is_instance_valid(r["shin"]):             # (the made fault: a shin held 0.10 m through the floor, its middle 0.05 m over it, or in the bench)
		var shin: RigidBody3D = r["shin"]
		shin.freeze = true
		shin.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
		shin.collision_mask = 0
		var cs: CollisionShape3D = shin.get_child(0) as CollisionShape3D
		var size: Vector3 = (cs.shape as BoxShape3D).size
		var half := maxf(size.x, maxf(size.y, size.z)) / 2.0
		var p := n.global_position
		if str(r["name"]) == "bench":
			p = _spot(15) + Vector3(0, 1.36, 0)             # (in the bench's middle)
		else:
			var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP, p + Vector3.DOWN * 4.0, 1)
			q.exclude = [n.get_rid()]
			var h := n.get_world_3d().direct_space_state.intersect_ray(q)
			p = Vector3(p.x + 0.5, (float(h["position"].y) if not h.is_empty() else p.y - 1.0) + half - 0.10, p.z)     # (its lower end 0.10 m through, its middle 0.05 m or more over)
		shin.global_transform = Transform3D(Basis(), p - cs.position)
	if r["loose"] < 0.0:
		if not n._limp.active:
			return
		r["loose"] = r["t"]
		r["from"] = n.global_position
		if broke != "":
			_spoil(r, n)
	if r["up"] < 0.0:
		var s: float = r["t"] - r["loose"]
		if broke.contains("brief") and str(r["name"]) == "wall":       # (the made fault: over 46 degrees for one frame, upright after)
			n.axis_lock_angular_x = false
			n.global_basis = Basis(Vector3.RIGHT, deg_to_rad(50.0)) if s < 0.03 else Basis.IDENTITY
			n.angular_velocity = Vector3.ZERO
			tip = 50.0 if s < 0.03 else 0.0
		if tip >= r["lean"]:
			r["over_s"] += delta
		r["tip"] = maxf(r["tip"], tip)
		if tip >= r["lean"] and r["down"] < 0.0:
			r["down"] = s
		if r["down"] >= 0.0:
			r["held_down"] = _has_umbrella(n) if r.has("umbrella") else _held(n)
		r["fast"] = maxf(r["fast"], n.linear_velocity.length())
		if not (n.axis_lock_angular_x and not n.dead):
			_limbs(r, n, delta)
		else:
			r["up"] = r["t"]
			r["up_at"] = n.global_position
			r["low"] = n.global_position.y
			r["lift"] = _over(n)
			r["blocked"] = _inside(n)
	elif r["t"] - r["up"] < 0.6:           # (at 0.65 s they walk off)
		r["end"] = _over(n)
		r["slid"] = Vector2(n.global_position.x - r["up_at"].x, n.global_position.z - r["up_at"].z).length()


## A limb's middle and both ends along its long side (the box a limb collides as: core/limp.gd), in the world.
func _limb_points(b: RigidBody3D) -> Array[Vector3]:
	var cs: CollisionShape3D = b.get_child(0) as CollisionShape3D
	var mid: Vector3 = (b.get_child(0) as Node3D).global_position
	var out: Array[Vector3] = [mid]
	if cs != null and cs.shape is BoxShape3D and not broke.contains("oldlimbs"):         # ("oldlimbs": the check as it was, middles only and solids only: to show the made fault `shin` slips through it)
		var size: Vector3 = (cs.shape as BoxShape3D).size
		var k := 0 if size.x >= size.y and size.x >= size.z else (1 if size.y >= size.z else 2)
		var axis: Vector3 = cs.global_basis.orthonormalized()[k] * (size[k] / 2.0)
		out.append(mid + axis)
		out.append(mid - axis)
	return out


## S and J: each loose limb against the trunk it hangs from.
func _limbs(r: Dictionary, n: RigidBody3D, delta: float) -> void:
	var space := n.get_world_3d().direct_space_state
	var through := ""
	var worst := 0.0
	var what := ""
	for key in n._limp.bodies:
		var b: RigidBody3D = n._limp.bodies[key]
		if not is_instance_valid(b) or b.is_queued_for_deletion():
			continue
		for end: Vector3 in _limb_points(b):
			var q := PhysicsRayQueryParameters3D.create(n.global_position, end, 1)
			q.exclude = [n.get_rid()]
			var hit := space.intersect_ray(q)
			if not hit.is_empty() and (hit["rid"] in solids or (hit["collider"] in things and not broke.contains("oldlimbs"))) and (hit["position"] as Vector3).distance_to(end) > 0.05:
				through = "%s, %.2f m past" % [key, (hit["position"] as Vector3).distance_to(end)]
		var j: Node3D = n._limp._joints.get(key)
		if j != null and is_instance_valid(j):
			var above = j.get_node_or_null(j.node_a)
			if above is PhysicsBody3D and n.figure.parts.has(key) and (above == n or n.figure.parts.has(str(above.name))):
				if not r.has("sock_" + key):
					var from: Transform3D = Transform3D.IDENTITY if above == n else _rest_in(n, str(above.name))
					r["sock_" + key] = from.orthonormalized().affine_inverse() * _rest_in(n, key).origin
				var gap: float = ((above as Node3D).global_transform * (r["sock_" + key] as Vector3)).distance_to(b.global_position)
				if gap > worst:
					worst = gap
					what = key
	r["through"] = r["through"] + delta if through != "" else 0.0
	if r["through"] > r["through_most"]:
		r["through_most"] = r["through"]
		r["through_what"] = through
	r["gap"] = maxf(r["gap"], worst)
	r["gap_t"] = r["gap_t"] + delta if worst > GAP_M else 0.0
	if r["gap_t"] > r["gap_long"]:
		r["gap_long"] = r["gap_t"]
		r["gap_what"] = what


## Where a part's joint is in the person's own space, standing.
func _rest_in(n: Node3D, key: String) -> Transform3D:
	var fig: Node3D = n.figure
	var t := Transform3D.IDENTITY
	var p: Node = fig.parts[key]
	while p != fig:
		t = (fig.rest_of(str(p.name)) if fig.parts.has(str(p.name)) else (p as Node3D).transform) * t
		p = p.get_parent()
	return fig.transform * t


## How far their feet are over what is under them.
func _over(n: RigidBody3D) -> float:
	var q := PhysicsRayQueryParameters3D.create(n.global_position + Vector3.UP * 0.2, n.global_position + Vector3.DOWN * 3.0, 1)
	q.exclude = [n.get_rid()]
	var hit := n.get_world_3d().direct_space_state.intersect_ray(q)
	return n.global_position.y - n._half - float(hit["position"].y) if not hit.is_empty() else INF


## What is in the space they stand up into (their own shape, 4 cm slimmer, lifted 4 cm), or "".
func _inside(n: RigidBody3D) -> String:
	var cap := CapsuleShape3D.new()
	cap.radius = n._round - 0.04
	cap.height = n._half * 2.0 - 0.08
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = cap
	q.collision_mask = 1
	q.exclude = [n.get_rid()]
	q.transform = Transform3D(Basis(), n.global_position + Vector3.UP * 0.05)
	var what := []
	for h in n.get_world_3d().direct_space_state.intersect_shape(q, 8):
		if h["rid"] in solids:
			what.append("solid")
		elif not (h["collider"] is RigidBody3D and h["collider"].get("knocked") != null):
			what.append(str(h["collider"].name))
	return ",".join(what)


# --- the verdicts ---------------------------------------------------------------------------------

func _judge() -> void:
	var two := rows.filter(func(r): return str(r["name"]).begins_with("seat_two"))
	if not two.is_empty():
		_say(two.any(func(r): return is_instance_valid(r["npc"]) and r["npc"].stood_for == "run down"), "T seat_two: at least one of the two on the bench was run down off it by the car")
	for r in rows:
		var w := str(r["name"])
		var n = r["npc"]
		if not is_instance_valid(n):
			_say(false, "%s: gone" % w)
			continue
		if w.begins_with("seat_two") and n.stood_for != "run down":
			print("FALL_CASES note: %s got up and out of the way before the car reached them (stood for \"%s\"), so it is not judged as hit" % [w, n.stood_for])
			continue
		if r.has("seat"):
			print("FALL_CASES note: %s sat %s, stood for \"%s\", noticed %s, now %s" % [w, r["sat"], n.stood_for, n.noticed, n.global_position - r["at0"]])
		if r["loose"] < 0.0:
			_say(false, "D %s: never went loose (knocked %.1f, dead %s, sitting %s)" % [w, n.knocked, n.dead, n.sitting])
			continue
		var stag: String = (", after %.2f s staggering" % r["powered"]) if r["powered"] > 0.0 else ""
		if r["lean"] < 60.0:                 # (a wall, a corner or stairs: over the lean they were held to, and kept there)
			_say(r["over_s"] >= HELD_S, "D %s: over %.0f degrees for %.2f s in all (at least %.1f s)" % [w, r["lean"], r["over_s"], HELD_S])
		if r.has("drop") and r["up"] >= 0.0:
			var went: float = r["at0"].y - r["low"]
			_say(went >= 0.5 * float(r["drop"]), "D %s: went down %.2f m of the %.2f m of steps (at least half)" % [w, went, float(r["drop"])])
		_say(r["down"] >= 0.0 and r["down"] <= DOWN_S, "D %s: %s; at most %.0f degrees over%s" % [w, ("down %.2f s after going loose" % r["down"]) if r["down"] >= 0.0 else "never down", r["tip"], stag])
		_say(r["through_most"] <= THROUGH_S, "S %s: a limb the far side of something solid for %.2f s at most%s" % [w, r["through_most"], (" (%s)" % r["through_what"]) if r["through_what"] != "" else ""])
		_say(r["gap_long"] <= THROUGH_S, "J %s: limbs at most %.2f m off their joints, over %.2f m for %.2f s%s" % [w, r["gap"], GAP_M, r["gap_long"], (" (%s)" % r["gap_what"]) if r["gap_what"] != "" else ""])
		var could: float = sqrt(r["hit"] * r["hit"] + 19.6 * float(r.get("drop", 0.0))) + FLING      # (and what a flight of stairs adds)
		_say(r["fast"] <= could, "V %s: at most %.1f m/s, hit at %.1f (under %.1f)" % [w, r["fast"], r["hit"], could])
		if r["stays"]:
			_say(r["up"] < 0.0, "U %s: stays down (dead %s, lost %s)%s" % [w, n.dead, n.lost if n.lost != "" else "nothing", ", but got up after %.1f s" % (r["up"] - r["loose"]) if r["up"] >= 0.0 else ""])
		else:
			_say(r["up"] >= 0.0 and r["up"] - r["loose"] <= UP_S and absf(r["lift"]) < 0.1 and absf(r["end"]) < 0.1 and r["blocked"] == "" and r["slid"] < 0.3,
				"U %s: %s" % [w, ("up %.1f s after going loose, %+.2f m from standing height then and %+.2f m 0.6 s on, moved %.2f m; in the space they stood up into: %s" % [r["up"] - r["loose"], r["lift"], r["end"], r["slid"], r["blocked"] if r["blocked"] != "" else "nothing"]) if r["up"] >= 0.0 else "never got up (knocked %.1f, %.1f m/s, health %.0f, dead %s, downed %s)" % [n.knocked, n.linear_velocity.length(), n.health, n.dead, n.downed]])
		if r.get("leg", false):
			_say(str(n.lost).contains("shin_l") and n.legless, "L %s: the shin is off (lost: %s)" % [w, n.lost])
		if w == "leg_mid":
			_say(r["powered"] <= 0.35, "L leg_mid: %.2f s on powered legs, cut at 0.25 s" % r["powered"])
		if r.has("holds"):
			var after: String = _has_umbrella(n) if r.has("umbrella") else _held(n)
			_say(r["held_before"] == r["holds"] and after == r["holds"] and r["held_down"] == ("" if r.has("umbrella") else r["holds"]), "H %s: held \"%s\" before, \"%s\" lying, \"%s\" after" % [w, r["held_before"], r["held_down"], after])
		if r.has("seat"):
			_say(r["sat"] and r["jump"] < 0.8, "K %s: they were sitting when it happened; largest step in one frame beyond their speed %.2f m; stood for \"%s\"" % [w, r["jump"], n.stood_for])
		print("FALL_CASES row | %s | down %.2f s | over %.0f deg | off joint %.2f m | %.1f m/s | up %.1f s | powered %.2f s | blocked %s" % [w, r["down"], r["tip"], r["gap"], r["fast"], (r["up"] - r["loose"]) if r["up"] >= 0.0 else -1.0, r["powered"], r["blocked"]])
		if r.has("drop"):
			print("FALL_CASES note: %s went down %.1f m of %.1f" % [w, r["at0"].y - r["low"], r["drop"]])
		if w == "slow_car" or w == "seat_car" or w.begins_with("seat_two"):
			_say(n.health < 100.0 and not n.dead, "C %s: the car hurt them and they lived (health %.0f)" % [w, n.health])
		if w == "fast_car":
			_say(n.lost != "", "C fast_car: it took a limb (lost: %s)" % (n.lost if n.lost != "" else "nothing"))
		if w.begins_with("seat_two"):
			_say(n._struck_by == null and n.health < 100.0, "T %s: hit at 5 m/s with another sitter 0.57 m off: hurt (health %.0f, a 5 m/s hit is 12 points) and not left marked as struck by the car (%s)" % [w, n.health, str(n._struck_by)])
		if r.has("hit_f") and w == "seat_car":
			_say(float(r.get("car_after", -1.0)) >= 0.5 and float(r.get("bench_moved", 0.0)) > 0.3, "B seat_car: the bench they sat on goes with the car (moved %.2f m, at least 0.3) and the car goes on (%.1f m/s half a second later, at least 0.5 after the test's own braking from the hit)" % [r.get("bench_moved", 0.0), r.get("car_after", -1.0)])
		if r.has("hit_f"):
			print("FALL_CASES note: %s in the first 12 frames after the hit: fastest %.1f m/s (the car's 8.0 pushed them), the bench moved %.2f m; 0.5 s on the car goes at %.1f m/s" % [w, r.get("first_v", 0.0), r.get("bench_moved", 0.0), r.get("car_after", -1.0)])
		if r.get("car", false):
			print("FALL_CASES note: %s health %.0f, lost %s, %.1f m from where they stood, the hit read as %.1f m/s" % [w, n.health, n.lost if n.lost != "" else "nothing", n.global_position.distance_to(r["at0"]), n.last_run_down])


# --- a guest ------------------------------------------------------------------------------------------

const PEOPLE := 4                    # all given the same shove in one step
var _track := {}                     # name -> [[unix s, position, up.y, loose, staggering]]
var _guest_track := {}


@rpc("any_peer", "call_remote", "reliable")
func guest_track(t: Dictionary) -> void:
	if multiplayer.is_server():
		_guest_track = t


func _pair() -> void:
	if not multiplayer.is_server():
		await _guest()
		return
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value(RULE, rule_on)
	while main.players.get_child_count() < 2:
		await get_tree().physics_frame
	await _wait(8.0)                        # (the guest's own streets built)
	base = main.ground(me.global_position + Vector3(6, 0, 0))
	var them := []
	for i in PEOPLE:
		var at: Vector3 = main.ground(me.global_position + Vector3(4 + 2.5 * i, 0, 4))
		them.append(_person(at, 460 + i))
	await _wait(2.0)
	Net.share("fallcases", {"who": them.map(func(n): return str(n.name))})
	await _wait(0.5)
	for n in them:
		_track[str(n.name)] = []
	var t0 := Time.get_unix_time_from_system()
	var shoved := false
	while Time.get_unix_time_from_system() - t0 < 8.0:
		if not shoved and Time.get_unix_time_from_system() - t0 > 0.5:
			shoved = true
			for n in them:
				_shove(n, Vector3(0, 0, 1))
		for n in them:
			if is_instance_valid(n):
				_track[str(n.name)].append([Time.get_unix_time_from_system(), n.global_position, n.global_basis.y.y, n._limp.active, n.staggering])
		await get_tree().physics_frame
	Net.share("fallcases", {"done": true})
	var waited := 0.0
	while _guest_track.is_empty() and waited < 10.0:
		await _wait(0.1)
		waited += 0.1
	for key in _track:
		_judge_guest(key, _track[key], _guest_track.get(key, []))
	print("FALL_CASES: %s (guest, rule %s, %d verdicts)" % ["PASS" if failed == 0 and said > 0 else "FAIL (%d)" % failed, "on" if rule_on else "off", said])
	await _wait(0.5)
	get_tree().quit(0 if failed == 0 and said > 0 else 1)


## When a track first staggers or is loose, is first on its feet again after that, and is first loose (unix s, -1 for never).
func _marks(t: Array) -> Array:
	var going := -1.0
	var loose := -1.0
	for row in t:
		if going < 0.0 and (row[3] or row[4]):
			going = row[0]
		if loose < 0.0 and row[3] and not row[4]:
			loose = row[0]
		if loose >= 0.0 and not row[3] and not row[4] and row[2] > 0.95:
			return [going, row[0], loose]
	return [going, -1.0, loose]


## The longest a track is loose-limbed and within 26 degrees of upright, in seconds.
func _stood(t: Array) -> float:
	var stood := 0.0
	var most := 0.0
	for i in range(1, t.size()):
		stood = stood + t[i][0] - t[i - 1][0] if t[i][3] and t[i][2] > 0.9 else 0.0
		most = maxf(most, stood)
	return most


func _lean(up_y: float) -> float:
	return rad_to_deg(acos(clampf(up_y, -1.0, 1.0)))


func _judge_guest(who: String, mine: Array, theirs: Array) -> void:
	if theirs.is_empty():
		_say(false, "G %s: the guest sent nothing" % who)
		return
	var off := 0.0
	var off_at := 0.0
	var bent := 0.0
	var bent_at := 0.0
	var before := 0.0
	var gap := 0.0
	var i0 := 0
	for row in theirs:
		while i0 < mine.size() - 1 and mine[i0][0] < row[0] - GUEST_LAG:
			i0 += 1
		var best := INF
		var low := INF
		var high := -INF
		var i := i0
		while i < mine.size() and mine[i][0] <= row[0] + 0.02:
			best = minf(best, (mine[i][1] as Vector3).distance_to(row[1]))
			low = minf(low, _lean(mine[i][2]))
			high = maxf(high, _lean(mine[i][2]))
			i += 1
		if best != INF and best > off:
			off = best
			off_at = row[0] - mine[0][0]
		var out := maxf(low - _lean(row[2]), _lean(row[2]) - high)
		if best != INF and out > bent:
			bent = out
			bent_at = row[0] - mine[0][0]
		gap = maxf(gap, row[0] - before if before > 0.0 else 0.0)
		before = row[0]
	if gap > STALL_S:
		_say(false, "G %s: not judged, the guest's own program stood still for %.2f s (a busy machine: run it again)" % [who, gap])
		return
	var bad := failed
	var h := _marks(mine)
	var g := _marks(theirs)
	_say(off <= GUEST_M, "G1 %s: the guest's body at most %.2f m from where the host's had been in the last %.1f s (%.1f s in)" % [who, off, GUEST_LAG, off_at])
	var late := [0, 2, 1].map(func(k): return g[k] - h[k] if g[k] > 0.0 and h[k] > 0.0 else INF)
	_say(late.all(func(x): return absf(x) <= GUEST_LAG), "G2 %s: going %.2f s, loose %.2f s and up %.2f s after the host (on the host %.2f s from first to last, %.2f s of it staggering, at most %.0f degrees over; the guest's longest wait between readings %.2f s)" % [who, late[0], late[1], late[2], h[1] - h[0], h[2] - h[0], mine.map(func(r): return _lean(r[2])).max(), gap])
	var stood := [_stood(mine), _stood(theirs)]
	_say(stood[1] <= stood[0] + STOOD_S, "G3 %s: drawn loose-limbed and bolt upright for %.2f s, %.2f s on the host" % [who, stood[1], stood[0]])
	_say(bent <= GUEST_DEG, "G4 %s: the guest's body at most %.0f degrees outside what the host's went through in the last %.1f s (%.1f s in)" % [who, bent, GUEST_LAG, bent_at])
	if failed > bad:
		print("FALL_CASES trace %s host  %s" % [who, _trace(mine, mine[0][0])])
		print("FALL_CASES trace %s guest %s" % [who, _trace(theirs, mine[0][0])])


func _guest() -> void:
	while not (Net.shared.get("fallcases", {}) as Dictionary).has("who"):
		await get_tree().process_frame
	var who: Array = Net.shared["fallcases"]["who"]
	var t := {}
	for w in who:
		t[w] = []
	while not (Net.shared.get("fallcases", {}) as Dictionary).has("done"):
		for w in who:
			var n = main.entities.get_node_or_null(NodePath(str(w)))
			if n != null:
				t[w].append([Time.get_unix_time_from_system(), n.global_position, n.global_basis.y.y, n._limp.active, n.staggering])
		await get_tree().process_frame
	# (one row in three: enough, and small enough to send in one word)
	for w in t:
		var few := []
		for i in range(0, t[w].size(), 3):
			few.append(t[w][i])
		t[w] = few
	guest_track.rpc_id(1, t)
	await _wait(2.0)
	get_tree().quit()


## A track in one line, ten readings a second while anything goes on: seconds, degrees over, L loose, S staggering.
func _trace(t: Array, from: float) -> String:
	var out := []
	var last := -1.0
	for row in t:
		if row[0] - last >= 0.1 and (row[3] or row[4]):
			last = row[0]
			out.append("%.2f:%d%s%s" % [row[0] - from, _lean(row[2]), "L" if row[3] else "", "S" if row[4] else ""])
	return " ".join(out)
