extends RefCounted
## Aboard: a player standing in a moving thing is kept in that thing's own space (the metro's
## M8, homes' S5; DEVLOG Iteration 228, Part 7, L6).
##
## A thing can be walked in when it is in the group "walkable" and has the meta "inside", an
## AABB in its own space (where a body may stand in it: floor to roof, wall to wall). Its node
## name is the same on every machine (a train's car is named by its line and number).
##
## A player's shared state (core/player.gd, synchronised from their own machine):
##     player.aboard       the walkable thing's name, "" when not aboard
##     player.aboard_at    their feet in its space
##     player.aboard_yaw   their facing in its space (radians about its up)
## Their own machine sets it (stood on it or in it for "moment"), carries them with it each step
## ("carry" in movement/on_foot.json, "aboard"), and clears it when they step off, giving them
## the thing's speed to keep in the air. Every other machine draws them at the thing's place
## times aboard_at, every frame, so however late the network is they are never seen lagging
## behind it or through its wall. The host takes a claim only if its own last place for that
## player (where it last drew them: in the car they come from, when they pass from car to car)
## is within "claim_reach" of the thing's inside, and each place within "margin" of it; a refused
## claim or place is drawn at the world place the player sent, and counted (player.aboard_refused).
## Going from one walkable thing to the next, the player's own machine hands them on as soon as
## they are out of the one they leave (item 211; tools/still_guest.gd checks it with two copies).
##
##     const Aboard := preload("res://core/aboard.gd")
##     Aboard.find(tree, name)          the walkable thing of that name, or null
##     Aboard.reach(body, world_point)  metres from a point to the thing's inside (0 inside it)
## For tests: Aboard.break_world = true makes this machine send aboard_at in the world's space
## (the fault the design exists to prevent); Aboard.lag_world = true makes the others' world
## places late by half of Net.lag too (they are not otherwise), so a refused claim shows its error;
## Aboard.forge = name makes this machine claim to be in that thing wherever it is.
## The check: tools/aboard.gd (`-- --host --aboard` and a guest with `--aboard`).

const Movement := preload("res://core/movement.gd")

static var break_world := false
static var lag_world := false
static var forge := ""           # tests: this machine claims to be in the thing of this name, wherever it is
static var after_off := false    # tests: carry riders of a "posed_ahead" thing before their move, as before item 174 (tools/train_walk.gd --trainwalk-before: W3 must FAIL)
static var break_handover := false  # tests: wait the moment going from one walkable thing to the next, as before item 211 (tools/still_guest.gd --stillguest-break=claim)
static var break_leave := false  # tests: leave() does nothing, as before item 463 (tools/aboard_leave.gd --aboardleave-break: its checks must FAIL)
static var off := false         # tests: this machine never counts its player aboard (tools/houseboat.gd --houseboat-break=aboard: the guest is seen left behind)


static func conf() -> Dictionary:
	return Movement.conf()["aboard"]


static func find(tree: SceneTree, body_name: String) -> Node3D:
	if body_name == "":
		return null
	for b in tree.get_nodes_in_group("walkable"):
		if b.name == body_name and is_instance_valid(b):
			return b
	return null


static func inside_of(body: Node3D) -> AABB:
	return body.get_meta("inside", AABB())


## Metres from a point in the thing's own space to its inside (0 when in it).
static func reach_local(body: Node3D, p: Vector3) -> float:
	var box := inside_of(body)
	var q := p.clamp(box.position, box.end)
	return q.distance_to(p)


static func reach(body: Node3D, world_point: Vector3) -> float:
	return reach_local(body, body.global_transform.affine_inverse() * world_point)


static func yaw_of(b: Basis) -> float:
	var f := -b.z
	return atan2(-f.x, -f.z)


# --- the player's own machine ---

## Each physics step on foot, before the player's own move: carry them with the thing they are
## aboard ("delta"), or leave it to Godot's following of a moving floor ("godot").
static func carry(p: CharacterBody3D, delta: float) -> void:
	var st: Dictionary = p._aboard_state
	var body: Node3D = st.get("body")
	if body != null and not is_instance_valid(body):
		body = null
		st.erase("body")
	var c := conf()
	var by_delta: bool = str(c["carry"]) == "delta"
	p.platform_floor_layers = 0 if (body != null and by_delta) else 0xFFFFFFFF
	if body == null:
		return
	var now := body.global_transform
	var prev: Transform3D = st["prev"]
	st["prev"] = now
	var d := now * prev.affine_inverse()
	if by_delta and body.get_meta("posed_ahead", false) and not after_off:
		# Item 174: a thing posed by a script before the players move (a train's car) is put there
		# by the physics engine only in the step after: during this move its solids are still
		# where they were, so the rider moves among them first, and is carried after (carry_after).
		st["after"] = d
	elif by_delta:
		var was := p.global_position
		p.global_position = d * was
		p.rotation.y += yaw_of(d.basis)
		# The speed to keep on stepping off, over the last fifth of a second: a thing moved by the
		# clock (a train) moves unevenly from one physics step to the next, and one step's move
		# was found 30% short (L6's A6).
		var step_v := (p.global_position - was) / maxf(delta, 0.0001)
		st["v"] = step_v if not st.has("v_seen") else Vector3(st["v"]).lerp(step_v, clampf(delta / 0.2, 0.0, 1.0))
		st["v_seen"] = true
	else:
		st["v"] = p.get_platform_velocity() if p.is_on_floor() else st.get("v", Vector3.ZERO)


## Right after the player's own move: the carrying carry() left for after it (a thing marked
## "posed_ahead"), with the speed kept for stepping off measured as carry() measures it.
static func carry_after(p: CharacterBody3D, delta: float) -> void:
	var st: Dictionary = p._aboard_state
	if not st.has("after"):
		return
	var d: Transform3D = st["after"]
	st.erase("after")
	var was := p.global_position
	p.global_position = d * was
	p.rotation.y += yaw_of(d.basis)
	var step_v := (p.global_position - was) / maxf(delta, 0.0001)
	st["v"] = step_v if not st.has("v_seen") else Vector3(st["v"]).lerp(step_v, clampf(delta / 0.2, 0.0, 1.0))
	st["v_seen"] = true


## Put somewhere else by the host (a teleport, a respawn) or alive again: aboard nothing, at the
## speed of somebody standing (item 463: walaby's lag report of 0.614 had a player back at the spawn
## "aboard the ditch_line train, 144 km/h", as look() does not run while they wait for their ground).
## `aboard` is shared, so every other machine stops drawing them in the car too; a train reads
## `aboard` afresh each time and keeps no list of riders to forget.
static func leave(p: CharacterBody3D) -> void:
	if break_leave:
		return
	var st: Dictionary = p._aboard_state
	for key in ["body", "prev", "v", "v_seen", "after", "on", "off"]:
		st.erase(key)
	p.aboard = ""
	p.aboard_at = Vector3.ZERO
	p.aboard_yaw = 0.0
	p._ride_v = Vector3.ZERO
	p.platform_floor_layers = 0xFFFFFFFF


## After the player's own move: are they on or in a walkable thing? Sets the shared state.
static func look(p: CharacterBody3D, delta: float) -> void:
	var st: Dictionary = p._aboard_state
	if forge != "":                # (a test's lie: claim to be in it from wherever we are)
		p.aboard = forge
		p.aboard_at = Vector3(0, 0.05, 0)
		return
	if off:
		st.erase("body")
		p.aboard = ""
		return
	var c := conf()
	var under: Node3D = null
	for i in p.get_slide_collision_count():
		var k := p.get_slide_collision(i)
		var o = k.get_collider()
		if o is Node3D and o.is_in_group("walkable") and k.get_normal().y > 0.6:
			under = o
			break
	var body: Node3D = st.get("body")
	if body != null and not is_instance_valid(body):
		body = null
	if under == null:
		for b in p.get_tree().get_nodes_in_group("walkable"):
			if reach(b, p.global_position + Vector3.UP * 0.1) <= (float(c["leave"]) if b == body else 0.0):
				under = b
				break
	if under != null and under == body:
		st["off"] = 0.0
	elif under != null:
		st["on"] = float(st.get("on", 0.0)) + delta
		# From one walkable thing to the next (a train's gangway), handed on at once once out of the
		# one left: waiting the moment, a walker was 1.1 m outside it, past the host's margin, and
		# drawn at their late world place for those frames (item 211).
		var handed: bool = body != null and not break_handover and reach(body, p.global_position + Vector3.UP * 0.1) > 0.0
		if st["on"] >= float(c["moment"]) or handed:
			st["body"] = under
			st["prev"] = under.global_transform
			st["v"] = Vector3.ZERO
			st.erase("v_seen")
			st["on"] = 0.0
			body = under
	else:
		st["on"] = 0.0
		if body != null:          # stepped off: keep the thing's speed (not when put somewhere else: a respawn, a test)
			p._ride_v = st.get("v", Vector3.ZERO) if reach(body, p.global_position) < float(c["leave"]) + 1.0 else Vector3.ZERO
			st.erase("body")
			body = null
	if body == null:
		p.aboard = ""
		return
	var local := body.global_transform.affine_inverse() * p.global_position
	p.aboard = String(body.name)
	p.aboard_at = p.global_position if break_world else local
	p.aboard_yaw = p.rotation.y - yaw_of(body.global_basis)


# --- every other machine ---

## Each frame (and each physics step) for a player who is not this machine's own: draw them in
## the thing's space if they are aboard (and, on the host, if the claim holds).
## Active only while the player is aboard, and until what arrived before they stepped off has been
## shown (with Net.lag); otherwise the synchroniser's world place is left alone, as it always was.
static func drawing(p: CharacterBody3D) -> bool:
	return p.aboard != "" or p._aboard_state.has("late")


static func draw(p: CharacterBody3D) -> void:
	var st: Dictionary = p._aboard_state
	var now := Time.get_ticks_msec()
	if not st.has("late"):        # (the host's own last place for them, before the claim)
		st["last_world"] = p.position
		st["world"] = [p.position, p.rotation.y]
	var seen := [p.aboard, p.aboard_at, p.aboard_yaw, p.position, p.rotation.y]
	var q: Array = st.get("late", [])
	var last: Array = st.get("seen", [])
	# What the synchroniser set since last time is a new arrival. The position and facing are
	# overwritten here each frame, so they count as new only if they are not what was drawn.
	var drawn: Array = st.get("drawn", [Vector3.INF, INF])
	var moved: bool = not seen[3].is_equal_approx(drawn[0]) or not is_equal_approx(seen[4], drawn[1])
	if moved:
		st["world"] = [seen[3], seen[4]]
	if last.is_empty() or moved or str(seen[0]) != str(last[0]) or seen[1] != last[1] or seen[2] != last[2]:
		var w: Array = st["world"]
		q.append([now, seen[0], seen[1], seen[2], w[0], w[1]])
		st["seen"] = seen
	var wait := int(Net.lag * 500.0)        # (believed half of the testing lag late, as core/net_body.gd does)
	while q.size() > 1 and now - int(q[1][0]) >= wait:
		q.pop_front()
	var use: Array = q[0]
	var name_now: String = str(use[1])
	var body := find(p.get_tree(), name_now)
	var ok := body != null
	if ok and p.multiplayer.is_server():
		ok = _host_takes(p, st, body, name_now, use[2])
	var at: Vector3
	var yaw: float
	if ok:
		at = body.global_transform * Vector3(use[2])
		yaw = float(use[3]) + yaw_of(body.global_basis)
	else:
		var late_world: bool = wait > 0 and lag_world
		at = use[4] if late_world else st["world"][0]
		yaw = float(use[5]) if late_world else float(st["world"][1])
	if name_now == "" and q.size() == 1:        # off, and all of it shown: back to the synchroniser's own
		for k in ["late", "seen", "drawn", "claim", "claim_ok", "world"]:
			st.erase(k)
		return
	st["late"] = q
	p.global_position = at
	p.rotation.y = yaw
	st["drawn"] = [p.position, p.rotation.y]


## The host's check of a claim: its own last place for the player (before the claim) within
## claim_reach of the thing's inside, and the place in its space within margin of it, each time.
##
## A claim is judged from where the host last drew them: before their first claim that is the world
## place they sent; passing from one car to the next, it is their place in the car they leave (item
## 211: it was always the place from before the first claim, so once a train had gone 3 m every
## next car was refused, and someone standing still in it was drawn at the world places they sent,
## which arrive in steps behind a car that moves every frame: seen walking and jittering on the spot).
## A place out of the margin is refused for itself (drawn at the world place) and counted once for
## each run of them; the claim stands for the places in it after (it used to be lost for good).
static var break_claim := false  # tests: judge every claim from the place before the first, and lose it at one place out of the margin, as before item 211 (tools/still_guest.gd --stillguest-break=claim: G5 must FAIL)

static func _host_takes(p: CharacterBody3D, st: Dictionary, body: Node3D, body_name: String, at) -> bool:
	var c := conf()
	if str(st.get("claim", "")) != body_name:
		var from: Vector3 = st.get("last_world", p.position)
		if st.has("drawn") and not break_claim:
			from = st["drawn"][0]
		var near := reach(body, from) <= float(c["claim_reach"])
		st["claim"] = body_name
		st["claim_ok"] = near
		st.erase("out")
		if not near:
			p.aboard_refused += 1
			print("ABOARD refused %s's claim to be in %s: the host has them %.1f m from its inside" % [p.name, body_name, reach(body, from)])
	if not bool(st.get("claim_ok", false)):
		return false
	if reach_local(body, Vector3(at)) > float(c["margin"]):
		if not st.has("out"):
			p.aboard_refused += 1
			print("ABOARD refused %s's place in %s: %.1f m outside its inside" % [p.name, body_name, reach_local(body, Vector3(at))])
		st["out"] = true
		if break_claim:
			st["claim_ok"] = false
		return false
	st.erase("out")
	return true
