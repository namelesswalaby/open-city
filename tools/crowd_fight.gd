extends Node
## Development tool: a crowd meets a fight and a gunfight (P68; core/npc.gd see_fight, the
## pedestrian file's "crowd", police/response.json "called_heat").
##     -- --host --crowdfight --map=base:region [--port=N]   (the town map has no pub or metro: part 2 fails there)
## Part 1, the stage (a floor of its own, high over the map), people whose nerve and temper are
## set: a player punches someone, and the hot-tempered one who hits back joins in, the timid one
## runs, the calm one watches and calls the police (the player's heat goes to the first level),
## the ordinary one watches and does not call; one too far off and one behind a wall do nothing;
## a watcher stands still and faces the fight. A pistol fired further off than the bold run
## from, a metre over the head of somebody standing off to the side (a gun used on a person: since
## item 169 only that is phoned in, a shot into scenery or the air is not; tools/scenery_shots.gd):
## the bold stop and watch, the timid run. Every line is a verdict.
## Part 2, three real places: the busiest pavement near the start, the pub (base:stanehollow_pub)
## and a metro platform. Ordinary people (nerve and temper drawn from the file) stand round
## someone the player punches, then a pistol is fired there; what each did is counted and
## printed (CROWD place lines). Verdicts here only that the place was found and somebody met
## the fight; the counts are for the DEVLOG to judge.
## Each place also checks that nobody within 14 m with a clear line from eye to chest did
## nothing at the punch. Breaks: --crowd-break=blind (nobody sees a blow) and =nocall (the police
## ignore calls) must FAIL. (=hip, the old hip-high sight line, passes at the pub's open spot: it is
## no break of this tool.) Ends with CROWD: PASS or FAIL.

const AT := Vector3(0, 0, 0)
const FLOOR := 300.0
const KIND := "base:pedestrian"
const PUB := "base:stanehollow_pub"
const STATION := "yards"

var main: Node
var combat: Node
var cops: Node
var me: Node3D
var failed := 0
var _made: Array = []
var _walkers := 0                   # the rule base:pedestrians as it was (a number of people)
var _start := Vector3.ZERO          # where the player came in: the busy pavement is looked for there


func run(m: Node) -> void:
	main = m
	combat = m.combat
	for rule in ["base:traffic", "base:bleeding"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:time_of_day", 13.0)
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	_start = me.global_position
	_walkers = int(Rules.get_value("base:pedestrians", 0))
	cops = Hooks.get_node_or_null("base_police")
	var crowd_def: Dictionary = Mods.defs[KIND].get("crowd", {})
	_say(not crowd_def.is_empty(), "the pedestrian file has a crowd block: %s" % str(crowd_def.keys()))
	await _stage(crowd_def)
	await _busy_pavement()
	await _pub()
	await _platform()
	print("CROWD: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	main.quit_quietly()


# --- part 1: the stage -----------------------------------------------------------------------

func _stage(crowd_def: Dictionary) -> void:
	Rules.set_value("base:pedestrians", 0)
	var stage := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(260, 1, 260)
	shape.shape = box
	stage.add_child(shape)
	main.add_child(stage)
	stage.global_position = AT + Vector3(0, FLOOR - 0.5, 0)
	var wall := StaticBody3D.new()           # a wall between the fight and one of them
	var wshape := CollisionShape3D.new()
	var wbox := BoxShape3D.new()
	wbox.size = Vector3(4, 4, 0.4)
	wshape.shape = wbox
	wall.add_child(wshape)
	main.add_child(wall)
	wall.global_position = _on(Vector3(0, 0, -3), 2.0)
	await _wait(0.3)
	me.velocity = Vector3.ZERO
	me.global_position = _on(Vector3(1.5, 0, 0), 0.05)
	await _wait(0.5)
	var victim: Node3D = await _someone(_on(Vector3(0, 0, 0), 0.95), {"fighter": false, "nerve": 0.5, "temper": 0.0})
	victim.flees = false
	var hot: Node3D = await _someone(_on(Vector3(5, 0, 0), 0.95), {"fighter": true, "nerve": 0.9, "temper": 0.9})
	var timid: Node3D = await _someone(_on(Vector3(-6, 0, 0), 0.95), {"fighter": false, "nerve": 0.1, "temper": 0.5})
	var calm: Node3D = await _someone(_on(Vector3(0, 0, 7), 0.95), {"fighter": false, "nerve": 0.7, "temper": 0.1})
	var plain: Node3D = await _someone(_on(Vector3(4, 0, 6), 0.95), {"fighter": false, "nerve": 0.6, "temper": 0.6})
	var far: Node3D = await _someone(_on(Vector3(0, 0, 30), 0.95), {"fighter": false, "nerve": 0.6, "temper": 0.1})
	var hidden: Node3D = await _someone(_on(Vector3(0, 0, -6), 0.95), {"fighter": false, "nerve": 0.6, "temper": 0.1})
	if cops:
		cops.heat.erase(1)
	var calls_before: int = int(cops.stats.get("calls", 0)) if cops else 0
	var struck_at: Vector3 = victim.global_position
	combat.damage(victim, 5.0, 1, {"weapon": "base:fists"})
	await get_tree().physics_frame
	_say(hot.angry > 0.0 and hot.foe == 1 and hot.reaction == "joined", "a punch 5 m off: the one who hits back with temper 0.9 joins in against the player (anger %.0f s, foe %d, %s)" % [hot.angry, hot.foe, hot.reaction])
	_say(timid.scared > 0.0 and timid.reaction == "fled", "6 m off, the one with nerve 0.1 runs (%.1f s, %s; at %s from the one struck)" % [timid.scared, timid.reaction, _v(timid.global_position - victim.global_position)])
	_say(calm.watching > 0.0 and plain.watching > 0.0 and calm.scared == 0.0 and plain.scared == 0.0, "7 m off, nerve 0.7 and 0.6: both stop to watch (%.1f s and %.1f s)" % [calm.watching, plain.watching])
	_say(far.reaction == "" and hidden.reaction == "", "30 m off, and 6 m off behind a wall, nobody turns (%s, %s; the second at %s)" % [_r(far), _r(hidden), _v(hidden.global_position - victim.global_position)])
	await _wait(1.0)
	var look: Vector3 = struck_at - calm.global_position
	var facing := Vector3(sin(calm.rotation.y), 0, cos(calm.rotation.y))
	var dot := facing.dot(Vector3(look.x, 0, look.z).normalized())
	var speed := Vector2(calm.linear_velocity.x, calm.linear_velocity.z).length()
	_say(calm.watching > 0.0 and speed < 0.3 and dot > 0.8, "a second on, the watcher stands (%.2f m/s) facing the fight (%.2f of straight at it)" % [speed, dot])
	await _wait(float(crowd_def.get("call_secs", 4.0)) + 0.5)
	var heat: float = float(cops.heat.get(1, 0.0)) if cops else -1.0
	var calls: int = (int(cops.stats.get("calls", 0)) if cops else 0) - calls_before
	_say(calm.called and not plain.called, "the one with temper 0.1 has called the police, the one with 0.6 has not (%s, %s)" % [calm.called, plain.called])
	_say(calls == 1 and heat >= float(cops.response.get("called_heat", 1.0)) if cops else false, "the police took %d call; the player's heat is %.1f (assault 1.0, the call keeps it at least %.1f)" % [calls, heat, float(cops.response.get("called_heat", 1.0)) if cops else 0.0])
	for p in [victim, hot, timid, calm, plain, far, hidden]:
		p.queue_free()
	if cops:
		cops.heat.erase(1)
	await _wait(0.5)

	# a gunshot from further off than the bold run from
	var noise := float(combat.weapons["base:pistol"].get("noise", 45.0))
	var bold: Node3D = await _someone(_on(Vector3(3, 0, 35), 0.95), {"fighter": false, "nerve": 0.9, "temper": 0.1})
	var shy: Node3D = await _someone(_on(Vector3(-3, 0, 35), 0.95), {"fighter": false, "nerve": 0.1, "temper": 0.5})
	var deaf: Node3D = await _someone(_on(Vector3(0, 0, 60), 0.95), {"fighter": false, "nerve": 0.9, "temper": 0.1})
	var runner: Node3D = await _someone(_on(Vector3(-6, 0, 33), 0.95), {"fighter": false, "nerve": 0.1, "temper": 0.1})
	var mark: Node3D = await _someone(_on(Vector3(9, 0, -4), 0.95), {"fighter": false, "nerve": 0.95, "temper": 0.9})      # (the one shot at, missed: a metre over their head)
	mark.flees = false
	var from := me.global_position + Vector3.UP * 1.3
	var over: Vector3 = mark.global_position + Vector3.UP * 2.0
	combat.shoot("base:pistol", from, from + (over - from) * 4.0, 1, [me.get_rid()])
	await get_tree().physics_frame
	_say(bold.watching > 0.0 and bold.scared == 0.0 and shy.scared > 0.0, "a pistol (heard to %.0f m) 35 m off: nerve 0.9 stops to watch (%.1f s), nerve 0.1 runs (%.1f s)" % [noise, bold.watching, shy.scared])
	_say(deaf.reaction == "", "60 m off, past its noise, nobody turns (%s)" % _r(deaf))
	await _wait(float(crowd_def.get("call_secs", 4.0)) + 0.5)
	var gheat: float = float(cops.heat.get(1, 0.0)) if cops else -1.0
	_say(bold.called and gheat >= 1.0 and mark.health >= 1000.0, "a shot that hurt nobody but was at somebody (a metre over their head), called in by the calm watcher: the player's heat is %.1f (no crime file counts a shot)" % gheat)
	_say(not runner.called and not shy.called, "the two who ran have not called yet (they run first)")
	await _wait(float(crowd_def.get("runner_calls", 8.0)) - float(crowd_def.get("call_secs", 4.0)))
	_say(runner.called and not shy.called, "%.0f s on, the one who ran with temper 0.1 has called from where they ran to; the one with 0.5 has not (%s, %s)" % [float(crowd_def.get("runner_calls", 8.0)), runner.called, shy.called])
	_say(cops != null and int(cops.stats.get("calls", 0)) - calls_before == 3, "the police have taken 3 calls in all (%d)" % ((int(cops.stats.get("calls", 0)) if cops else 0) - calls_before))
	for p in [bold, shy, deaf, runner, mark]:
		p.queue_free()
	if cops:
		cops.heat.erase(1)
	stage.queue_free()
	wall.queue_free()
	await _wait(0.5)


# --- part 2: the real places -----------------------------------------------------------------

func _busy_pavement() -> void:
	Rules.set_value("base:pedestrians", maxi(_walkers, 40))
	me.velocity = Vector3.ZERO
	me.global_position = _start
	await _wait(8.0)
	var best: Node3D = null
	var most := 0
	for p in get_tree().get_nodes_in_group("npcs"):
		if p.dead or p.has_meta("police_unit") or p.path.size() < 2:
			continue
		var n := 0
		for q in get_tree().get_nodes_in_group("npcs"):
			if q != p and not q.dead and q.global_position.distance_to(p.global_position) < 14.0:
				n += 1
		if n > most:
			most = n
			best = p
	_say(best != null, "the busiest pavement near the start: %d people within 14 m of one" % most)
	if best == null:
		return
	var at: Vector3 = best.global_position
	await _scene("pavement", best, at, false)


func _pub() -> void:
	var city: Node = main.city
	var cell = null
	for c: Vector2i in city.cells:
		if str(city.cells[c].get("block_id", "")) == PUB:
			cell = c
			break
	_say(cell != null, "the pub (%s) is on the map%s" % [PUB, "" if cell == null else " at cell %s" % str(cell)])
	if cell == null:
		return
	var mid := Vector3(cell.x * city.cell_size, 0, cell.y * city.cell_size)
	me.global_position = mid + Vector3.UP * 3.0       # (first, so the squares round it are built)
	await _wait(4.0)
	var ground := me.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(mid + Vector3.UP * 600.0, mid + Vector3.DOWN * 200.0))
	me.global_position = (ground["position"] if not ground.is_empty() else mid) + Vector3.UP * 3.0
	await _wait(6.0)
	var inside = _indoor_floor(mid, city.cell_size * 0.5)
	_say(inside != null, "a floor under a roof inside the pub's block%s" % ("" if inside == null else " at %s" % str(inside)))
	if inside == null:
		return
	var open_at = _open_spot(inside, 6.0, true)
	_say(open_at != null, "room to stand round a fight there%s" % ("" if open_at == null else " at %s (%s open)" % [_v(open_at), _v(open_at - inside)]))
	if open_at == null:
		return
	await _scene("pub", null, open_at, true)


func _platform() -> void:
	var trains: Node = main.trains
	var waited := 0.0
	while (trains.circuits.is_empty() or not trains.clock_known()) and waited < 20.0:
		await _wait(0.5)
		waited += 0.5
	var line := ""
	var stop: Dictionary = {}
	for l: String in trains.circuits:
		for s: Dictionary in trains.circuits[l]["segs"]:
			if s["kind"] == "dwell" and s["station"] == STATION and s["leg"] == "out":
				line = l
				stop = {"x": float(s["x0"]), "leg": s["leg"], "station": s["station"]}
	_say(line != "", "a metro platform: a ride stops at %s" % STATION)
	if line == "":
		return
	var spot: Transform3D = trains.platform_spot(line, stop, 1)
	me.global_position = spot.origin + Vector3.UP * 0.3
	await _wait(3.0)
	var floor_hit := me.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(spot.origin + Vector3.UP * 1.0, spot.origin + Vector3.DOWN * 2.0))
	var open_at = _open_spot(floor_hit["position"] if not floor_hit.is_empty() else spot.origin, 6.0, false)
	_say(open_at != null, "room to stand round a fight on the platform%s" % ("" if open_at == null else " at %s" % _v(open_at)))
	if open_at == null:
		return
	await _scene("platform", null, open_at, true)


## A fight at `at`: ordinary people round a victim (or round `victim`, someone already there), a
## punch, the count; then a pistol, the count.
func _scene(label: String, victim: Node3D, at: Vector3, fill: bool) -> void:
	Rules.set_value("base:pedestrians", 0 if fill else maxi(_walkers, 40))
	if cops:
		cops.heat.erase(1)
	if victim == null:
		victim = await _someone(at + Vector3.UP * 0.95, {"fighter": false})
	if not is_instance_valid(victim) or victim.dead:
		_say(false, "%s: the one to be struck is still there a moment after being put there" % label)
		return
	victim.flees = false
	victim.path = [victim.global_position]
	victim.path_i = 0
	var space := me.get_world_3d().direct_space_state
	if fill:
		var made := 0
		for i in 40:
			if made >= 16:
				break
			var ang := float(i) * 2.399
			var r := 3.0 + float(i % 6) * 1.6
			var spot := at + Vector3(cos(ang) * r, 0.0, sin(ang) * r)
			var up := space.intersect_ray(PhysicsRayQueryParameters3D.create(spot + Vector3.UP * 1.2, spot + Vector3.DOWN * 1.5))
			var side := space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * 1.25, spot + Vector3.UP * 1.65, 0xFFFFFFFF, [victim.get_rid()]))      # (their eye to the chest of the one struck)
			if side.is_empty():          # (and back: a ray started inside a solid does not see it)
				side = space.intersect_ray(PhysicsRayQueryParameters3D.create(spot + Vector3.UP * 1.65, at + Vector3.UP * 1.25, 0xFFFFFFFF, [victim.get_rid()]))
			if up.is_empty() or not side.is_empty() or up["collider"] is AnimatableBody3D or absf(up["position"].y - at.y) > 0.6:
				continue            # (no floor there, a wall between, or in a train or on another level: not this spot)
			var p: Node3D = main.spawn_entity({"id": KIND, "xform": Transform3D(Basis(), up["position"] + Vector3.UP * 0.95), "path": [up["position"] + Vector3.UP * 0.95], "pick": 900 + i * 53 + label.length() * 7, "transient": true})
			_made.append(p)
			made += 1
	me.velocity = Vector3.ZERO
	me.global_position = victim.global_position + Vector3(1.4, 0.0, 0.0)
	await _wait(1.0)
	var near := _near(victim, 14.0)
	victim.health = 1000.0
	var lines := _sight(near, victim)        # (in the frame of the blow: a train between then may be gone 0.6 s on, item 312)
	combat.damage(victim, 5.0, 1, {"weapon": "base:fists"})
	await _wait(0.6)
	var t1 := _tally(near)
	var missed: Array = []
	print("CROWD %s: why the ones who did nothing did: %s" % [label, _why_not(near, victim, lines, missed)])
	_say(missed.is_empty(), "%s: nobody within 14 m with a clear line from eye to chest did nothing at the punch (%d did)" % [label, missed.size()])
	await _wait(9.0)
	var calls := near.filter(func(p): return is_instance_valid(p) and p.called).size()
	print("CROWD %s punch: %d people within 14 m; %s; %d called the police; the player's heat %.1f" % [label, near.size(), _said(t1), calls, float(cops.heat.get(1, 0.0)) if cops else -1.0])
	_say(near.is_empty() or t1["fled"] + t1["watched"] + t1["joined"] > 0, "%s: somebody of the %d near met the punch" % [label, near.size()])
	for p in near:
		if is_instance_valid(p) and not p.dead:
			p.calm()
			p.scared = 0.0
			p.watching = 0.0
			p.reaction = ""
			p.called = false
	if cops:
		cops.heat.erase(1)
	await _wait(0.5)
	var near2 := _near(victim, 45.0)
	var from := me.global_position + Vector3.UP * 1.3
	combat.shoot("base:pistol", from, from + Vector3(0.5, 60.0, 0.0), 1, [me.get_rid()])
	await _wait(0.6)
	var t2 := _tally(near2)
	var idle: Array = []
	for p in near2:
		if is_instance_valid(p) and p.angry <= 0.0 and p.scared <= 0.0 and p.watching <= 0.0 and idle.size() < 6:
			idle.append("%.0f m, nerve %.2f%s%s%s" % [p.global_position.distance_to(from), p.nerve, ", frozen" if p.freeze else "", ", held" if p.holder != 0 else "", ", down" if p.knocked > 0.0 else ""])
	print("CROWD %s: who did nothing at the shot: %s" % [label, "; ".join(idle) if not idle.is_empty() else "none"])
	await _wait(9.0)
	var calls2 := near2.filter(func(p): return is_instance_valid(p) and p.called).size()
	print("CROWD %s gunshot: %d people within 45 m; %s; %d have called the police; the player's heat %.1f" % [label, near2.size(), _said(t2), calls2, float(cops.heat.get(1, 0.0)) if cops else -1.0])
	for p in _made:
		if is_instance_valid(p):
			p.queue_free()
	_made.clear()
	if is_instance_valid(victim):
		victim.queue_free()
	if cops:
		cops.heat.erase(1)
	await _wait(0.5)


func _near(victim: Node3D, within: float) -> Array:
	return get_tree().get_nodes_in_group("npcs").filter(func(p): return p != victim and not p.dead and not p.has_meta("police_unit") and p.global_position.distance_to(victim.global_position) <= within)


## For each one near who did nothing at a blow: how far, and what stands between (the line
## core/npc.gd _crowd_alarm looks along).
## Their lines of sight (as core/npc.gd _crowd_alarm draws them, at the moment it does): for
## each one near, what the line from eye to chest meets first, {} for nothing.
func _sight(people: Array, victim: Node3D) -> Dictionary:
	var space := me.get_world_3d().direct_space_state
	var out := {}
	for p in people:
		if is_instance_valid(p) and is_instance_valid(victim):
			out[p] = space.intersect_ray(PhysicsRayQueryParameters3D.create(p.global_position + Vector3.UP * 0.7, victim.global_position + Vector3.UP * 0.3, 1, [victim.get_rid(), p.get_rid()]))
	return out


func _why_not(people: Array, victim: Node3D, lines: Dictionary, missed: Array) -> String:
	var said: Array = []
	for p in people:
		if not is_instance_valid(p) or not is_instance_valid(victim) or p.angry > 0.0 or p.scared > 0.0 or p.watching > 0.0 or not lines.has(p):
			continue
		var hit: Dictionary = lines[p]
		var gone := not hit.is_empty() and not is_instance_valid(hit.get("collider"))
		if (hit.is_empty() or not (hit.collider is StaticBody3D)) and not gone and p.knocked <= 0.0:
			missed.append(p)
		var what := "nothing between" if hit.is_empty() else ("something since gone" if gone else "%s (%s)" % [hit.collider.name, hit.collider.get_class()])
		said.append("%.1f m, %s, %.1f m above it (%s, sees %.0f m%s%s%s%s)" % [p.global_position.distance_to(victim.global_position), what, p.global_position.y - victim.global_position.y, p.name, float(p._crowd.get("sees_blow", 0.0)), ", frozen" if p.freeze else "", ", aboard " + str(p.aboard) if p.aboard != "" else "", ", held" if p.holder != 0 else "", ", sitting" if p.sitting else ""])
		if said.size() >= 6:
			break
	return "; ".join(said) if not said.is_empty() else "none"


func _tally(people: Array) -> Dictionary:
	var t := {"fled": 0, "watched": 0, "joined": 0, "other": 0, "nothing": 0, "nerve_fled": [], "nerve_watched": []}
	for p in people:
		if not is_instance_valid(p):
			continue
		var r: String = p.reaction if p.reaction != "" and (p.angry > 0.0 or p.scared > 0.0 or p.watching > 0.0) else ("other" if p.angry > 0.0 or p.scared > 0.0 else "nothing")      # (other: running or fighting for some other reason, a train's dodge)
		t[r] += 1
		if r == "fled" or r == "watched":
			t["nerve_" + r].append(p.nerve)
	return t


func _said(t: Dictionary) -> String:
	var avg := func(a: Array) -> String: return "-" if a.is_empty() else "%.2f" % (a.reduce(func(x, y): return x + y, 0.0) / a.size())
	return "%d fled (mean nerve %s), %d watched (mean nerve %s), %d joined in, %d running or fighting for another reason, %d did nothing" % [t["fled"], avg.call(t["nerve_fled"]), t["watched"], avg.call(t["nerve_watched"]), t["joined"], t["other"], t["nothing"]]


## A floor with a roof over it (2.2 to 7 m up) within `half` metres of `mid`, nearest first.
func _indoor_floor(mid: Vector3, half: float) -> Variant:
	var space := me.get_world_3d().direct_space_state
	for ring in range(0, int(half), 2):
		var round_n := maxi(8, ring * 3)
		for k in round_n:
			var ang := TAU * k / float(round_n)
			var p := mid + Vector3(cos(ang), 0, sin(ang)) * float(ring)
			var top := p + Vector3.UP * 600.0
			var skip: Array = []
			for n in 8:
				var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(top, p + Vector3.DOWN * 200.0, 0xFFFFFFFF, skip))
				if hit.is_empty():
					break
				var y: float = hit["position"].y
				var roof := space.intersect_ray(PhysicsRayQueryParameters3D.create(hit["position"] + Vector3.UP * 0.3, hit["position"] + Vector3.UP * 7.0))
				if not roof.is_empty() and roof["position"].y - y > 2.2 and hit["normal"].y > 0.9:
					return hit["position"]
				top = Vector3(p.x, y - 0.05, p.z)
	return null


## The most open floor within `radius` of `from`, at its level (0.4 m), with room to stand
## (_room), not on a train, under a roof if `roofed`: the point whose chest-high lines out to
## 5 m, in 16 ways, are clearest. null if there is none.
func _open_spot(from: Vector3, radius: float, roofed: bool) -> Variant:
	var space := me.get_world_3d().direct_space_state
	var best = null
	var best_n := -1
	for ring in range(0, int(radius) + 1):
		var round_n := maxi(1, ring * 6)
		for k in round_n:
			var p := from + Vector3(cos(TAU * k / round_n), 0, sin(TAU * k / round_n)) * float(ring)
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.5, p + Vector3.DOWN * 0.5))
			if hit.is_empty() or hit["collider"] is AnimatableBody3D or not (hit["collider"] is StaticBody3D) or hit["normal"].y < 0.9:
				continue
			var at: Vector3 = hit["position"]
			if not _room(at):
				continue
			if roofed and space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * 2.2, at + Vector3.UP * 8.0)).is_empty():
				continue
			var n := 0
			for w in 16:
				var way := Vector3(cos(TAU * w / 16.0), 0, sin(TAU * w / 16.0))
				if space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * 1.25, at + Vector3.UP * 1.25 + way * 5.0)).is_empty():
					n += 1
			if n > best_n:
				best_n = n
				best = at
	return best


## Room to stand at a floor point: nothing at chest height within 1.5 m in eight ways, and a
## line up from the chest out of any solid it might be inside (a ray started inside one does not
## see it, so one from above down to the chest is cast too).
func _room(at: Vector3) -> bool:
	var space := me.get_world_3d().direct_space_state
	var chest := at + Vector3.UP * 1.25
	if not space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * 2.1, at + Vector3.UP * 0.2)).is_empty():
		return false
	for k in 8:
		var way := Vector3(cos(TAU * k / 8.0), 0, sin(TAU * k / 8.0))
		if not space.intersect_ray(PhysicsRayQueryParameters3D.create(chest, chest + way * 1.5)).is_empty():
			return false
		if not space.intersect_ray(PhysicsRayQueryParameters3D.create(chest + way * 1.5, chest)).is_empty():
			return false
	return true


func _someone(at: Vector3, more: Dictionary) -> Node3D:
	var data := {"id": KIND, "xform": Transform3D(Basis(), at), "path": [at], "transient": true}      # (a path of one point: they stand there)
	data.merge(more)
	var who: Node3D = main.spawn_entity(data)
	_made.append(who)
	await _wait(0.4)
	who.health = 1000.0
	return who


func _v(v: Vector3) -> String:
	return "(%.1f, %.1f, %.1f)" % [v.x, v.y, v.z]


func _r(p: Node3D) -> String:
	return p.reaction if p.reaction != "" else "nothing"


func _on(v: Vector3, up: float) -> Vector3:
	return Vector3(AT.x + v.x, AT.y + FLOOR + up, AT.z + v.z)


func _say(ok: bool, what: String) -> void:
	print("CROWD %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, true).timeout      # (in physics time, as the countdowns it waits on: a slow frame drops physics steps, and an idle timer ran 0.5 s ahead of a runner's call, item 312)
