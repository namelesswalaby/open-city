extends Node
## Development tool: crouching, falls and stamina, tried on a stage built for it.
##     -- --host --footing        (needs no window)
## The stage is a floor high in the air, with a low beam to crouch under, a ramp to run
## down and a high platform, so nothing in the city gets in the way. The host's own player
## is put through: crouching (lower, slower, a smaller thing to hit, steadier, no standing
## up under a beam); drops of 1, 2.5, 4 and 8 metres (the fall and land stances, the stagger,
## the health the host takes); a drop that kills; the rule switched off; the things that
## must not count as falls (being moved by hand, running down a steep ramp at twice the
## speed, landing in the sea); a fall the player's own machine never owned up to; and
## stamina (spent by running, back after a rest, the rule off, swimming fast).
## Prints one FOOTING line per check and ends with FOOTING: PASS or FAIL.

const Movement := preload("res://core/movement.gd")

const FLOOR := 60.0            # how high the stage floor is
const AT := Vector3(300.0, 0.0, 300.0)

var main: Node
var me: Node3D
var combat: Node
var failed := 0
var _stances: Array = []
var _fell: Array = []
var _landed: Array = []
var _winded: Array = []
var _respawned := 0


func run(m: Node) -> void:
	main = m
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	combat = main.combat
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	Rules.set_value("base:respawn_time", 1.0)
	Hooks.on("player_stance", func(info): _stances.append(str(info["stance"])))
	Hooks.on("player_fell", func(info): _fell.append(info))
	Hooks.on("player_landed", func(info): _landed.append(info))
	Hooks.on("player_winded", func(info): _winded.append(bool(info["winded"])))
	Hooks.on("player_respawned", func(_info): _respawned += 1)
	var conf: Dictionary = Movement.conf()
	var low: Dictionary = conf["crouch"]
	var fall: Dictionary = conf["fall"]
	var tire: Dictionary = conf["stamina"]
	var g: float = me.get_gravity().length()

	_box(Vector3(0, -0.5, 0), Vector3(140, 1, 140))                 # the floor: its top is at FLOOR
	_box(Vector3(0, 1.4 + 0.25, -6.0), Vector3(4.0, 0.5, 2.0))      # a beam whose underside is 1.4 m up, from z = -5 to -7
	_box(Vector3(40, 20.0, 0), Vector3(4, 1, 4))                    # a platform whose top is 20.5 m up
	var slope := deg_to_rad(40.0)
	_ramp(Vector3(-30, 0, 0), slope, 50.0)
	await _wait(0.3)

	# 1. Crouching: C goes down. Lower, slower, and the legs take it while the arms go on as they were.
	await _stand(Vector3(0, 0, 0))
	var capsule: CapsuleShape3D = me.col.shape
	var tall: float = capsule.height
	await _tap("crouch")
	await _wait(0.5)
	var from: Vector3 = me.global_position
	Input.action_press("move_fwd")
	await _wait(1.0)
	var crept := Vector2(me.velocity.x, me.velocity.z).length()
	Input.action_release("move_fwd")
	await _wait(0.2)
	_say(me.stance == "crouch" and is_equal_approx(capsule.height, float(low["height"])) and absf(me.body_mesh.position.y - float(low["body_at"])) < 0.01
			and (me.figure == null or (me.figure.under == str(low["pose"]) and me.figure.pose != str(low["pose"]))) and absf(crept - float(low["speed"])) < 0.1
			and is_equal_approx(me.shot_height(), float(low["muzzle"])) and is_equal_approx(me.steadiness(), float(low["spread"])),
		"C crouches: stance '%s', the body %.2f m tall to hit (standing %.2f), its chest %.2f m up (set %.2f), legs in the pose '%s' under the arms' '%s', creeping at %.2f m/s (set %.2f), shots from %.2f m up, spread x%.2f" % [
			me.stance, capsule.height, tall, me.body_mesh.position.y, low["body_at"], me.figure.under if me.figure else "?", me.figure.pose if me.figure else "?", crept, low["speed"], me.shot_height(), me.steadiness()])

	# 2. A smaller thing to hit: a ray across at head height finds the body standing, not crouched.
	var crouched_hit := _ray_hits(1.5)
	var crouched_low := _ray_hits(0.6)
	await _tap("crouch")
	await _wait(0.4)
	var standing_hit := _ray_hits(1.5)
	_say(me.stance == "" and standing_hit and not crouched_hit and crouched_low and is_equal_approx(capsule.height, tall) and absf(me.body_mesh.position.y - 0.9) < 0.01,
		"C again stands: stance '%s', %.2f m tall. A ray across at 1.5 m up hits the body standing %s, crouched %s (and at 0.6 m, crouched, %s)" % [me.stance, capsule.height, standing_hit, crouched_hit, crouched_low])

	# 3. Steadier: the same shot's pellets leave in a tighter cone crouched.
	var gun: Dictionary = combat.weapons.get("base:shotgun", {})
	var muzzle: Vector3 = me.global_position + Vector3.UP * 1.4
	var aim_at: Vector3 = muzzle + Vector3(0, 0, -30)
	var wide := _widest(combat._spray(gun, muzzle, aim_at, 0.0, 77), Vector3(0, 0, -1))
	var tight := _widest(combat._spray(gun, muzzle, aim_at, -float(gun.get("spread", 0.0)) * (1.0 - float(low["spread"])), 77), Vector3(0, 0, -1))
	_say(not gun.is_empty() and wide > 0.0 and absf(tight / maxf(0.0001, wide) - float(low["spread"])) < 0.03,
		"crouched, a shotgun's pellets leave within %.2f degrees of the aim against %.2f standing (x%.2f, set x%.2f)" % [rad_to_deg(tight), rad_to_deg(wide), tight / maxf(0.0001, wide), low["spread"]])

	# 4. The beam: too low to walk under, crouched you go under it, and under it you cannot stand.
	await _stand(Vector3(0, 0, -2.0))
	Input.action_press("move_fwd")
	await _wait(1.5)
	Input.action_release("move_fwd")
	var stopped_at := _z()
	await _stand(Vector3(0, 0, -2.0))
	await _tap("crouch")
	await _wait(0.3)
	Input.action_press("move_fwd")
	await _until(func(): return _z() < -6.0, 4.0)
	Input.action_release("move_fwd")
	await _wait(0.2)
	var under_at := _z()
	var rose: bool = me.stand_up()
	await _tap("crouch")
	await _wait(0.2)
	var key_stance: String = me.stance
	await _tap("jump")
	await _wait(0.2)
	var jump_stance: String = me.stance
	var jump_y: float = me.global_position.y - FLOOR
	Input.action_press("move_fwd")
	await _until(func(): return _z() < -8.0, 4.0)
	Input.action_release("move_fwd")
	await _wait(0.2)
	var beyond_rose: bool = me.stand_up()
	await _wait(0.3)
	_say(stopped_at > -5.0 and under_at < -5.6 and under_at > -7.0 and not rose and key_stance == "crouch" and jump_stance == "crouch" and jump_y < 0.1 and beyond_rose and me.stance == "",
		"a beam 1.4 m up: standing, walking stops at %.2f (its near edge is at -5); crouched you are under it at %.2f; there, standing is refused (asked %s, the key leaves '%s', the jump key leaves '%s' %.2f m up); past it you stand (%s)" % [
			stopped_at, under_at, not rose, key_stance, jump_stance, jump_y, beyond_rose])

	# 5. The jump key and the run key stand you up.
	await _stand(Vector3(10, 0, 0))
	await _tap("crouch")
	await _wait(0.3)
	var was: String = me.stance
	await _tap("jump")
	await _wait(0.15)
	var after_jump: String = me.stance
	var rose_by: float = me.global_position.y - FLOOR
	await _wait(0.3)
	await _tap("crouch")
	await _wait(0.3)
	Input.action_press("move_fwd")
	Input.action_press("sprint")
	await _wait(1.0)
	var ran := Vector2(me.velocity.x, me.velocity.z).length()
	var after_run: String = me.stance
	Input.action_release("move_fwd")
	Input.action_release("sprint")
	await _wait(0.2)
	_say(was == "crouch" and after_jump == "" and rose_by < 0.1 and after_run == "" and absf(ran - float(conf["sprint"])) < 0.2,
		"from a crouch the jump key stands you up without jumping ('%s', %.2f m up), and running stands you up too ('%s', %.2f m/s)" % [after_jump, rose_by, after_run, ran])

	# 6. Drops. 1 m: nothing. 2.5 m: the fall stance, no stagger. 4 m: a stagger, no harm. 8 m: harm.
	var drops: Array = []
	for height in [1.0, 2.5, 4.0, 8.0]:
		drops.append(await _drop(height, true))
	var d8: Dictionary = drops[3]
	var want8: float = float(fall["harm"]) * (sqrt(2.0 * g * 8.0) - float(fall["safe"])) / (float(fall["dead"]) - float(fall["safe"]))
	_say(drops[0]["stances"] == [] and drops[0]["lost"] == 0.0
			and drops[1]["stances"] == ["fall", ""] and drops[1]["lost"] == 0.0 and drops[1]["landings"] == 0
			and drops[2]["stances"] == ["fall", "land", ""] and drops[2]["lost"] == 0.0 and drops[2]["landings"] == 1 and drops[2]["crept"] < 0.15
			and d8["stances"] == ["fall", "land", ""] and d8["fell"].size() == 1 and absf(float(d8["fell"][0]["speed"]) - sqrt(2.0 * g * 8.0)) < 0.5 and absf(d8["lost"] - want8) < 4.0 and d8["under"] == str(fall["land_pose"]),
		"drops: %s. From 8 m the host saw %.2f m/s (it was %.2f) and took %.1f health (%.1f by the numbers); bent double you go nowhere (%.2f m with W held), the legs in '%s'" % [
			drops.map(func(d): return "%.1f m: %s, lost %.1f, staggered %d" % [d["height"], d["stances"], d["lost"], d["landings"]]),
			float(d8["fell"][0]["speed"]) if d8["fell"].size() == 1 else -1.0, sqrt(2.0 * g * 8.0), d8["lost"], want8, drops[2]["crept"], d8["under"]])

	# 7. The rule off: the same 8 m costs nothing and does not stagger.
	Rules.set_value("base:fall_harm", 0)
	var off: Dictionary = await _drop(8.0, false)
	Rules.set_value("base:fall_harm", 1)
	await _wait(0.2)
	_say(off["lost"] == 0.0 and off["landings"] == 0 and off["stances"] == ["fall", ""], "with the rule off, 8 m costs %.1f and does not stagger (stances %s)" % [off["lost"], off["stances"]])

	# 8. A fall the player's own machine never owns up to (no "fall" stance): the host still counts it,
	#    because nothing drops that steeply running downhill.
	var flail: float = float(fall["flail"])
	fall["flail"] = 1000.0
	var hidden: Dictionary = await _drop(8.0, false)
	fall["flail"] = flail
	_say(not hidden["stances"].has("fall") and hidden["fell"].size() == 1 and absf(hidden["lost"] - want8) < 4.0,
		"a fall of 8 m with the 'fall' stance never said still costs %.1f health (stances %s)" % [hidden["lost"], hidden["stances"]])

	# 9. Moved by hand is not a fall: from the platform 20.5 m up straight to the floor.
	combat.heal(me.peer_id)
	await _stand(Vector3(40, 20.5, 0))
	await _wait(0.4)
	var before: float = combat.health_of(me.peer_id)
	var taken_before: int = combat.falls["taken"]
	me.global_position = AT + Vector3(30, FLOOR + 0.02, 0)
	me.velocity = Vector3.ZERO
	await _wait(0.8)
	_say(combat.health_of(me.peer_id) == before and combat.falls["taken"] == taken_before, "put down 20.5 m lower by hand: no fall counted (health %.0f, was %.0f)" % [combat.health_of(me.peer_id), before])

	# 10. Running down a 40 degree ramp at twice the speed drops faster than a harmful fall, and is not one.
	Rules.set_value("base:player_speed", 2.0)
	Rules.set_value("base:stamina", 0)
	var top := Vector3(-30, 0, 0) + Vector3(0, sin(slope), cos(slope)) * 22.0 + Vector3(0, cos(slope), -sin(slope)) * 0.55
	await _stand(top)
	await _wait(0.3)
	before = combat.health_of(me.peer_id)
	taken_before = combat.falls["taken"]
	var stance_count := _stances.size()
	Input.action_press("move_fwd")
	Input.action_press("sprint")
	var fastest_down := 0.0
	var last_y: float = me.global_position.y
	var window: Array = []
	for i in 240:
		await get_tree().physics_frame
		window.append(me.global_position.y)
		if window.size() > 10:
			window.pop_front()
			fastest_down = maxf(fastest_down, (float(window[0]) - float(window[9])) * 60.0 / 9.0)
		if me.global_position.y - FLOOR < 0.2 and i > 30:
			break
	Input.action_release("move_fwd")
	Input.action_release("sprint")
	await _wait(0.6)
	Rules.set_value("base:player_speed", 1.0)
	Rules.set_value("base:stamina", 1)
	_say(fastest_down > float(fall["safe"]) and combat.health_of(me.peer_id) == before and combat.falls["taken"] == taken_before and me.global_position.y - FLOOR < 0.3 and me.global_position.y < last_y - 10.0,
		"down a 40 degree ramp at twice the speed: dropping at up to %.1f m/s (a fall hurts from %.1f), %.1f m down, no fall counted, health %.0f (stances said: %s)" % [
			fastest_down, fall["safe"], last_y - me.global_position.y, combat.health_of(me.peer_id), _stances.slice(stance_count)])

	# 11. A drop that kills, and standing again afterwards.
	combat.heal(me.peer_id)
	var fell_before := _fell.size()
	await _stand(Vector3(20, 32.0, 0))
	await _until(func(): return combat.is_dead(me.peer_id), 5.0)
	var died: bool = combat.is_dead(me.peer_id)
	var deadly: float = float(_fell[-1]["speed"]) if _fell.size() > fell_before else -1.0
	await _until(func(): return _respawned > 0 and not combat.is_dead(me.peer_id), 6.0)
	await _wait(0.5)
	_say(died and deadly > float(fall["dead"]) and _respawned == 1 and combat.health_of(me.peer_id) == combat.max_health() and me.stance == "",
		"32 m: the host saw %.1f m/s (death is from %.1f) and the player died (%s), then stood again whole (health %.0f, stance '%s')" % [deadly, fall["dead"], died, combat.health_of(me.peer_id), me.stance])

	# 12. Stamina, with a store of two seconds: running spends it, spent you walk, rested you run again.
	var store: float = float(tire["sprint"])
	var back: float = float(tire["back"])
	tire["sprint"] = 2.0
	tire["back"] = 2.0
	await _stand(Vector3(-60, 0, 60))
	Input.action_press("move_fwd")
	Input.action_press("sprint")
	await _wait(1.0)
	var fresh_speed := Vector2(me.velocity.x, me.velocity.z).length()
	var half: float = me.stamina
	await _wait(1.4)
	var spent_speed := Vector2(me.velocity.x, me.velocity.z).length()
	var spent: bool = me.winded
	var bar_spent: bool = main.stamina_view.spent
	var bar_shown: float = main.stamina_view.shown
	Input.action_release("move_fwd")
	Input.action_release("sprint")
	await _wait(0.25)
	var still_spent: bool = me.winded
	await _until(func(): return not me.winded, 3.0)
	var back_at: float = me.stamina
	Input.action_press("move_fwd")
	Input.action_press("sprint")
	await _wait(0.4)
	var again_speed := Vector2(me.velocity.x, me.velocity.z).length()
	Input.action_release("move_fwd")
	Input.action_release("sprint")
	_say(absf(fresh_speed - float(conf["sprint"])) < 0.2 and absf(half - 0.5) < 0.06 and spent and absf(spent_speed - float(conf["walk"])) < 0.2 and bar_spent and bar_shown < 0.05
			and still_spent and absf(back_at - float(tire["again"])) < 0.05 and absf(again_speed - float(conf["sprint"])) < 0.2 and _winded == [true, false],
		"stamina (a store of 2 s): running at %.2f m/s, half gone after a second (%.2f); spent after two, and then %.2f m/s with the run key still held (the bar shows %.2f, in its low colour %s); still spent a moment later (%s), running again at %.2f m/s once %.2f was back (set %.2f); said: %s" % [
			fresh_speed, half, spent_speed, bar_shown, bar_spent, still_spent, again_speed, back_at, tire["again"], _winded])

	# 13. The rule off: run for ever.
	await _wait(3.0)
	Rules.set_value("base:stamina", 0)
	await _stand(Vector3(-60, 0, 60))
	Input.action_press("move_fwd")
	Input.action_press("sprint")
	await _wait(3.0)
	var tireless := Vector2(me.velocity.x, me.velocity.z).length()
	var left: float = me.stamina
	Input.action_release("move_fwd")
	Input.action_release("sprint")
	Rules.set_value("base:stamina", 1)
	_say(absf(tireless - float(conf["sprint"])) < 0.2 and left == 1.0 and not me.winded, "with the rule off, three seconds of running leaves %.2f m/s and stamina %.2f" % [tireless, left])

	# 14. The sea: a 12 m drop into deep water is soft, and swimming fast tires as running does.
	var city: Node = main.city
	var level := float(city.water_level)
	var deep := Vector3.ZERO
	var found := false
	for ring in range(1, 400):
		for way in 8:
			var d := Vector3(sin(way * PI / 4.0), 0.0, cos(way * PI / 4.0))
			var p := d * ring * 4.0
			if not found and city.height(p.x, p.z) < level - 4.0:
				deep = p
				found = true
		if found:
			break
	if found:
		combat.heal(me.peer_id)
		before = combat.health_of(me.peer_id)
		taken_before = combat.falls["taken"]
		var landings_before: int = me.landings
		me.global_position = Vector3(deep.x, level + 12.0, deep.z)
		me.velocity = Vector3.ZERO
		var fastest := 0.0
		for i in 400:
			await get_tree().physics_frame
			fastest = maxf(fastest, -me.velocity.y)
			if me.stance == "swim" and absf(me.velocity.y) < 0.2 and i > 60:
				break
		await _wait(0.5)
		var soft: bool = combat.health_of(me.peer_id) == before and combat.falls["taken"] == taken_before and me.landings == landings_before
		Input.action_press("move_fwd")
		Input.action_press("sprint")
		await _wait(1.0)
		var swim_fast := Vector2(me.velocity.x, me.velocity.z).length()
		await _wait(1.8)
		var swim_spent := Vector2(me.velocity.x, me.velocity.z).length()
		var swim_winded: bool = me.winded
		Input.action_release("move_fwd")
		Input.action_release("sprint")
		_say(soft and fastest > float(fall["safe"]) and me.stance == "swim" and absf(swim_fast - float(conf["swim"]["fast"])) < 0.2 and swim_winded and absf(swim_spent - float(conf["swim"]["speed"])) < 0.2,
			"into the sea from 12 m at %.1f m/s: no fall counted, health %.0f, afloat ('%s'); swimming fast at %.2f m/s spends the same store, and spent it is %.2f m/s (winded %s)" % [
				fastest, combat.health_of(me.peer_id), me.stance, swim_fast, swim_spent, swim_winded])
	else:
		_say(false, "no deep water found to fall into")
	tire["sprint"] = store
	tire["back"] = back

	print("FOOTING: ", "PASS" if failed == 0 else "FAIL (%d)" % failed)
	get_tree().quit()


## Let the player fall `height` metres onto the stage floor: what happened.
func _drop(height: float, hold_forward: bool) -> Dictionary:
	combat.heal(me.peer_id)
	await _stand(Vector3(20, 0, 0))
	var health_before: float = combat.health_of(me.peer_id)
	var said := _stances.size()
	var fell := _fell.size()
	var landings: int = me.landings
	me.global_position = AT + Vector3(20, FLOOR + height, 0)
	me.velocity = Vector3.ZERO
	await get_tree().physics_frame
	await _until(func(): return me.is_on_floor(), 6.0)
	var at: Vector3 = me.global_position
	var under: String = ""
	if hold_forward:
		Input.action_press("move_fwd")
	for i in 15:                  # a quarter of a second, bent double if it was hard
		await get_tree().physics_frame
		if me.figure and me.figure.under != "":
			under = me.figure.under
	var crept: float = Vector2(me.global_position.x - at.x, me.global_position.z - at.z).length()
	Input.action_release("move_fwd")
	await _wait(1.2)
	return {"height": height, "stances": _stances.slice(said), "lost": snappedf(health_before - combat.health_of(me.peer_id), 0.01), "fell": _fell.slice(fell),
		"landings": me.landings - landings, "crept": crept, "under": under}


## Does a ray across the player's body at this height above the feet hit it?
func _ray_hits(up: float) -> bool:
	var at: Vector3 = me.global_position + Vector3.UP * up
	var q := PhysicsRayQueryParameters3D.create(at + Vector3(3, 0, 0), at - Vector3(3, 0, 0))
	var hit: Dictionary = me.get_world_3d().direct_space_state.intersect_ray(q)
	return not hit.is_empty() and hit["collider"] == me


## The widest angle (radians) any of these directions makes with the aim.
func _widest(dirs: Array, aim: Vector3) -> float:
	var most := 0.0
	for d: Vector3 in dirs:
		most = maxf(most, d.normalized().angle_to(aim))
	return most


## Press a key for two physics steps and let it go.
func _tap(key: String) -> void:
	await get_tree().physics_frame
	Input.action_press(key)
	await get_tree().physics_frame
	await get_tree().physics_frame
	Input.action_release(key)
	await get_tree().physics_frame


## Put the player on the stage at this spot (y is height above the floor), facing -Z, standing, and let them settle.
func _stand(spot: Vector3) -> void:
	for key in ["move_fwd", "sprint", "jump", "crouch"]:
		Input.action_release(key)
	if me.stance == "crouch":
		me.stance = ""
	me.velocity = Vector3.ZERO
	me.rotation.y = 0.0
	me.global_position = AT + Vector3(spot.x, FLOOR + spot.y + 0.03, spot.z)
	for i in 14:
		await get_tree().physics_frame


func _z() -> float:
	return me.global_position.z - AT.z


func _box(center: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	var mesh := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mesh.mesh = bm
	body.add_child(mesh)
	main.add_child(body)
	body.global_position = AT + Vector3(center.x, FLOOR + center.y, center.z)
	return body


## A ramp 6 m wide and `length` long, going down towards -Z at this angle; its low end meets the floor.
func _ramp(foot: Vector3, angle: float, length: float) -> void:
	var body := _box(Vector3.ZERO, Vector3(6.0, 1.0, length))
	body.rotation.x = -angle
	var along := Vector3(0, sin(angle), cos(angle))          # up the ramp
	var out := Vector3(0, cos(angle), -sin(angle))           # out of its top face
	body.global_position = AT + Vector3(foot.x, FLOOR, foot.z) + along * (length * 0.5 - 2.0) - out * 0.5


func _until(done: Callable, most: float) -> void:
	var t := 0.0
	while t < most and not done.call():
		await get_tree().physics_frame
		t += 1.0 / 60.0


func _say(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
	print("FOOTING ", "ok" if ok else "FAIL", ": ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
