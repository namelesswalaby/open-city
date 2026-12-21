extends Node
## Check: item 687b-1, the stagger (core/stagger.gd, core/active_body.gd, rule base:active_ragdoll).
##     godot --headless --path . res://tools/stagger.tscn -- --solo [--stagger-break=rule|cap]
## Headless is enough: it judges what happens and how many, not how it looks (no human rig there, so
## no feet and short legs: the balance is judged by tools/active_ragdoll.gd with a window).
##   R1 the rule off (its default): ten people knocked down by a shove go loose at once as before
##      (core/limp.gd within a few frames), none is held for a stagger, and no Stagger node is made.
##   R2 the rule on: twelve people 4 to 26 m off, knocked down in one step: eight stagger, the eight
##      nearest the camera; a thirteenth, nearer than all, knocked down next sends the farthest loose
##      (in core/limp.gd at once); never more than eight at once.
##   R3 the life of a stagger: 2 s on, every powered body is gone; each person still staggering at the
##      end of R2 (and the one shot) is loose in core/limp.gd, their own body unfrozen with its
##      collision layer and mask back; a shot that floors someone (combat.damage, "floors") staggers
##      them too.
## Made faults: --stagger-break=rule (the rule ignored) must FAIL R1; --stagger-break=cap (no cap)
## must FAIL R2. Ends with STAGGER: PASS or FAIL (exit 0 or 1).

const RULE := "base:active_ragdoll"

var main: Node
var me: Node3D
var failed := false
var said := []


func _ready() -> void:
	call_deferred("run")


func say(name: String, ok: bool, what: String) -> void:
	said.append(name)
	print("STAGGER %s %s: %s" % [name, "ok" if ok else "FAILED", what])
	if not ok:
		failed = true


func frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame
	await get_tree().process_frame


func wait_s(s: float) -> void:
	await get_tree().create_timer(s).timeout


func eye() -> Vector3:
	var cam := get_viewport().get_camera_3d()
	return cam.global_position if cam != null else me.global_position


func run() -> void:
	main = get_parent()
	get_tree().create_timer(150.0).timeout.connect(func():
		print("STAGGER: FAIL (timed out after %s)" % str(said))
		get_tree().quit(1))
	while not main.in_game or main.local_player() == null or main.city == null:
		await get_tree().physics_frame
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	await wait_s(1.0)
	for n in get_tree().get_nodes_in_group("npcs"):
		n.queue_free()
	me = main.local_player()
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v != me.get("vehicle"):
			v.queue_free()
	await wait_s(0.5)
	await _rule_off()
	await _cap()
	await _life()
	for name in ["R1", "R2", "R3"]:
		if not said.has(name):
			say(name, false, "never judged")
	print("STAGGER: %s" % ("FAIL" if failed else "PASS"))
	get_tree().quit(1 if failed else 0)


## A person standing `d` m out from the player, on the far side from the camera, `side` m to one side.
func _person(d: float, side: float, pick: int) -> Node:
	var away: Vector3 = me.global_position - eye()
	away.y = 0.0
	away = away.normalized() if away.length() > 0.1 else -me.global_basis.z
	var across := away.cross(Vector3.UP)
	var at: Vector3 = me.global_position + away * d + across * side
	var origin := Vector3(at.x, main.city.stand_on(at) + 0.86, at.z)
	return main.spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), origin), "path": [origin], "pick": pick,
		"nerve": 0.9, "temper": 0.1, "fighter": false, "armed": false, "transient": true})


func _gone(people: Array) -> void:
	for p in people:
		if is_instance_valid(p):
			p.queue_free()
	await wait_s(0.5)


# --- R1: the rule off ------------------------------------------------------------------------------

func _rule_off() -> void:
	Rules.set_value(RULE, false)
	var people := []
	for k in 10:
		people.append(_person(4.0 + 2.0 * k, 3.0, 100 + k))
	await wait_s(0.8)
	for p in people:
		p._bump_down(me)
	await frames(4)
	var loose := 0
	var held := 0
	for p in people:
		loose += int(p._limp != null and p._limp.active)
		held += int(p.staggering)
	var node: Node = main.get_node_or_null("Stagger")
	say("R1", node == null and loose == people.size() and held == 0,
		"rule off: %d of %d loose in core/limp.gd at once, %d held for a stagger, Stagger node %s" % [loose, people.size(), held, "made" if node else "not made"])
	await _gone(people)


# --- R2: at most eight, the nearest ------------------------------------------------------------------

var _r2: Array = []
var _staggered: Array = []      # those staggering after R2 (the evicted one and those sent loose at once are up again by R3's look)

func _cap() -> void:
	Rules.set_value(RULE, true)
	var people := []
	for k in 12:
		people.append(_person(4.0 + 2.0 * k, -2.0 if k % 2 else 2.0, 200 + k))
	var nearest: Node = _person(2.0, 1.0, 300)
	await wait_s(0.8)
	var from := eye()
	# Only those who can stagger at all (core/npc.gd _stagger): not one who sat down or set off for a seat
	# in the meantime, nor one already down (a run that FAILED R2 had one fewer asking, 2026-12-21).
	var by_d := people.filter(func(p): return p.seat == "" and p.aboard == "" and not p._limp.active and not p.dead)
	if by_d.size() < people.size():
		print("STAGGER R2: %d of %d could stagger (the rest sat, set off for a seat or were already down)" % [by_d.size(), people.size()])
	by_d.sort_custom(func(a, b): return a.global_position.distance_to(from) < b.global_position.distance_to(from))
	var want := {}
	for p in by_d.slice(0, 8):
		want[p.get_instance_id()] = true
	for p in people:
		p._bump_down(me)
	await frames(3)
	var s: Node = main.get_node_or_null("Stagger")
	if s == null:
		say("R2", false, "rule on, twelve knocked down: no Stagger node was made")
		_r2 = people + [nearest]
		return
	var got := {}
	for id in s.active:
		got[id] = true
	var right := got.size() == 8 and got.keys().all(func(id): return want.has(id))
	if not right:
		for p in by_d:
			print("STAGGER R2 person at %.1f m: %s, tilt %.0f degrees, loose %s, speed %.1f m/s" % [p.global_position.distance_to(from),
				"staggering" if got.has(p.get_instance_id()) else "not staggering", rad_to_deg(p.global_basis.y.angle_to(Vector3.UP)),
				p._limp.active, p.linear_velocity.length()])
	var at_once: int = s.active.size()
	# The thirteenth, nearer than all of them: the farthest staggering goes loose.
	var farthest: Node = null
	for id in s.active:
		var p = s.active[id]["npc"]
		if farthest == null or p.global_position.distance_to(from) > farthest.global_position.distance_to(from):
			farthest = p
	nearest._bump_down(me)
	await frames(3)
	var took_near: bool = s.active.has(nearest.get_instance_id())
	for id in s.active:
		_staggered.append(s.active[id]["npc"])
	var evicted: bool = farthest != null and not s.active.has(farthest.get_instance_id()) and farthest._limp != null and farthest._limp.active
	say("R2", right and at_once == 8 and took_near and evicted and int(s.stats["most_at_once"]) <= 8,
		"rule on, twelve knocked down in one step: %d staggering (at most %d at once), the nearest eight %s; a thirteenth nearer than all %s, the farthest %s (evicted %d)" % [
			at_once, int(s.stats["most_at_once"]), "yes" if right else "NO", "taken" if took_near else "NOT taken",
			"loose in core/limp.gd" if evicted else "NOT sent loose", int(s.stats["evicted"])])
	_r2 = people + [nearest]


# --- R3: the life of a stagger, and a shot -------------------------------------------------------------

func _life() -> void:
	var s: Node = main.get_node_or_null("Stagger")
	var shot: Node = _person(5.0, -4.0, 400)
	await wait_s(0.8)
	var built_before: int = int(s.stats["built"]) if s else 0
	var chest: Vector3 = shot.global_position + Vector3.UP * 0.4
	get_parent().combat.damage(shot, 5.0, 0, {"weapon": "base:pistol", "at": chest, "dir": (shot.global_position - eye()).normalized(), "floors": true})
	await frames(3)
	s = main.get_node_or_null("Stagger")
	var shot_staggers: bool = s != null and s.active.has(shot.get_instance_id())
	await wait_s(2.0)
	var everyone: Array = _staggered + [shot]
	var loose := 0
	var wrong := []
	for p in everyone:
		if not is_instance_valid(p):
			continue
		if p._limp != null and p._limp.active:
			loose += 1
		if p.freeze or p.collision_mask == 0 or p.staggering:
			wrong.append("%s (frozen %s, mask %d, held %s)" % [p.name, p.freeze, p.collision_mask, p.staggering])
	var left := 0
	if s != null:
		left = s.active.size() + s.find_children("AR_*", "RigidBody3D", true, false).size()
	say("R3", s != null and left == 0 and wrong.is_empty() and loose == everyone.size() and shot_staggers and int(s.stats["built"]) > built_before,
		"2 s on: %d powered bodies left, %d of %d loose in core/limp.gd, wrong: %s; a shot that floors %s (built %d, handed over %d, sent loose at once %d)" % [
			left, loose, everyone.size(), str(wrong), "staggers" if shot_staggers else "does NOT stagger",
			int(s.stats["built"]) if s else 0, int(s.stats["handed"]) if s else 0, int(s.stats["passive"]) if s else 0])
	await _gone(_r2 + [shot])
