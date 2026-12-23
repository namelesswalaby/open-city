extends "res://tools/pistol_aim.gd"
## Check: the launcher's shell comes down where the crosshair is (card Q11's second piece; a play report of
## 2026-12-12 said the grenade launcher aims wrong, not how). The marks, the view and the clicks are the
## pistol check's (tools/pistol_aim.gd): the player's own camera and the player's own trigger.
##     -- --host --launcheraim                                        the host's own
##     -- --host --launcheraim=guest  and  -- --join=127.0.0.1 --launcheraim=guest      a guest's
## On a floor of its own high over the map: the ground 10 to 95 m off (the file's range is 100), from the
## hip, down the sights, crouched and in first person; marks above and below, near and far; walking; past the
## range (no verdict); a roof's edge in the way of the arc; and two launchers of other kinds, as a mod's.
##   lands   the shell bursts within NEAR metres of what the crosshair was on when it was fired
##   roof    a shell whose arc meets a roof on the way bursts there, not beyond it
##   mark    with a wall's edge 0.5 to 2 m ahead the crosshair says so when the shell will burst on it, and only
##           then (core/player.gd shot_stopped); and a shell never starts beyond a wall stood against
##   lift    no shot leaves more than the file's "loft" above the line to that point
##   near    a shot the file's own speed reaches leaves at that speed
##   harm    a box beside the mark takes the file's blast, no more and no less, at 20 m and at 80 m
##   guest   the same landing for a guest's shell, where the host bursts it
## Made fault, `--launcheraim-break=speed`: the shell always leaves at the file's speed, as it did until
## this check: past about 55 m it must FAIL. Ends LAUNCHERAIM: PASS or FAIL (n) (LAUNCHERAIM_GUEST).

const GROUND := [10.0, 20.0, 40.0, 60.0, 80.0, 95.0]
const NEAR := 1.75                  # a quarter of its blast's radius

## A box that adds up the harm done to it (core/combat.gd damage() calls hurt).
class Harmed extends StaticBody3D:
	var took := 0.0
	func hurt(amount: float, _by: int = 0, _info: Dictionary = {}) -> void:
		took += amount


var _burst := Vector3.INF


func run(m: Node, which: String = "") -> void:
	gun = "base:grenade_launcher"
	Hooks.on("explosion", func(info: Dictionary): _burst = info.at)
	if m.combat.has_method("_launch_push") and "--launcheraim-break=speed" in OS.get_cmdline_user_args():
		m.combat.launch_hardest = 1.0
	await super.run(m, which)


func _title() -> String:
	return "LAUNCHERAIM"


func _stage() -> void:
	super._stage()
	Rules.set_value("base:damage", 0)             # (its own blast is not under test)


func _own_part() -> void:
	await _wait(0.4)
	for way in WAYS:
		for far in GROUND:
			await _take(way, _bay(), _bay() + Vector3(0, 0, -far))
			await _drop("%s, the ground %.0f m off" % [way, far])
	for far in [20.0, 60.0, 80.0, 95.0]:       # up at a plate in the air; down at the floor from a tower
		var plate := _box(_bay() + Vector3(0, 1.6, 0) + Vector3(0, sin(0.26), -cos(0.26)) * far, Vector3(6, 6, 0.3))
		await _take("hip", _bay(), plate.global_position + Vector3(0, 0, 0.15))
		await _drop("hip, %.0f m off and 15 degrees up" % far)
		plate.queue_free()
	for far in [40.0, 60.0, 80.0, 95.0]:
		await _take("hip", _spot(3), _spot(3) + Vector3(LANE * 0.5, -20.0, -sqrt(far * far - 800.0)))
		await _drop("hip, the ground %.0f m off from a tower 20 m high" % far)
	for far in [20.0, 80.0]:
		await _take("hip", _bay() + Vector3(-8, 0, 0), _bay() + Vector3(-8, 0, -far))
		Input.action_press("move_right")
		await _wait(0.4)
		await _drop("hip, the ground %.0f m off, walking" % far)
		Input.action_release("move_right")
	# A roof's edge over the way: the crosshair sees under it, the arc does not.
	await _take("hip", _bay(), _bay() + Vector3(0, 0, -80))
	var roof := _box(_bay() + Vector3(0, 6.5, -40), Vector3(12, 5, 4))
	_burst = Vector3.INF
	await _volley(1)
	await _down()
	_say(_burst.distance_to(roof.global_position) < 4.5, "a roof 4 m up and 40 m off, the crosshair on the ground 80 m off under it: the shell bursts on the roof (%.1f m from its middle)" % _burst.distance_to(roof.global_position))
	roof.queue_free()
	# The burst is the file's, however fast the shell came: the harm to a box beside the mark, near and far.
	Rules.set_value("base:damage", 1)
	var blast: Dictionary = combat.weapons[gun]["blast"]
	var harms: Array = []
	for far in [20.0, 80.0]:
		var box := _box(_bay() + Vector3(2.5, 0.5, -far), Vector3(0.5, 0.5, 0.5))
		box.set_script(Harmed)
		await _take("hip", _bay(), _bay() + Vector3(0, 0, -far))
		_burst = Vector3.INF
		await _volley(1)
		await _down()
		var share := clampf(1.0 - maxf(0.0, _burst.distance_to(box.global_position) - 0.3) / float(blast.radius), 0.0, 1.0)
		harms.append([box.took, float(blast.damage) * share])
		box.queue_free()
	Rules.set_value("base:damage", 0)
	_say(harms.all(func(h: Array) -> bool: return h[0] > 1.0 and absf(h[0] - h[1]) < 0.5), "a box 2.5 m beside the mark is hurt %.1f at 20 m and %.1f at 80 m: the file's %.1f and %.1f for where each shell burst" % [harms[0][0], harms[1][0], harms[0][1], harms[1][1]])
	# A wall's edge close by: the mark, and where the shell bursts.
	var wrong: Array = []
	var ups := 0
	for ahead in [0.5, 1.0, 2.0]:
		for edge in [-0.13, 0.12, 0.27, 0.42, 0.67]:
			var wall := _box(_bay() + Vector3(edge - 2.0, 1.5, -ahead - 0.15), Vector3(4, 3, 0.3))
			await _take("hip", _bay(), _bay() + Vector3(0.5, 0, -30))
			_burst = Vector3.INF
			var got := await _volley(1)
			await _down()
			var near: bool = _burst.distance_to(_bay() + Vector3.UP * 1.4) < 3.0
			var on_it: bool = not got.is_empty() and got[0].what == wall
			var marked: bool = not got.is_empty() and got[0].stopped
			ups += int(marked)
			if got.is_empty() or near != (marked or on_it) or (on_it and marked):
				wrong.append("edge %.2f at %.1f m: bursts %.1f m off, the mark %s, the crosshair %s" % [edge, ahead, _burst.distance_to(me.global_position), "up" if marked else "down", "on the wall" if on_it else "past it"])
			wall.queue_free()
			await _wait(0.8)
	_say(wrong.is_empty() and ups >= 6, "a wall's edge 0.5 to 2 m ahead: the mark is up (%d of 15) when the shell will burst on it, and only then; wrong: %s" % [ups, wrong])
	# Past its range: the point aimed at is the range away, on the line.
	for far in [120.0, 150.0]:
		await _take("hip", _bay(), _bay() + Vector3(0, 0, -far))
		_burst = Vector3.INF
		await _volley(1)
		await _down()
		print("LAUNCHERAIM      past its range, the ground %.0f m off (no verdict): it comes down %.0f m off" % [far, _burst.distance_to(me.global_position)])
	# Two of other kinds, as a mod might bring them: a slow mortar with a high loft, and a rocket nothing pulls down.
	var kept := gun
	for other in [["test:mortar", {"speed": 20.0, "loft": 30.0, "range": 60.0}, [15.0, 40.0, 55.0]], ["test:rocket", {"speed": 60.0, "drop": 0.0, "range": 90.0}, [20.0, 80.0]]]:
		var def: Dictionary = combat.weapons[kept].duplicate(true)
		def.merge(other[1], true)
		if other[0] == "test:rocket":
			def.erase("loft")
		combat.weapons[other[0]] = def
		gun = other[0]
		for far in other[2]:
			await _take("hip", _bay(), _bay() + Vector3(0, 0, -far))
			await _drop("%s (speed %.0f), the ground %.0f m off" % [gun, float(def.speed), far])
	gun = kept
	me.weapon = gun


## An empty stretch of the floor, with 130 m of it ahead.
func _bay() -> Vector3:
	return Vector3(180, OVER, 60)


## One shell, from the click to the burst.
func _drop(what: String) -> void:
	_burst = Vector3.INF
	var got := await _volley(1)
	if got.is_empty() or got[0].on == Vector3.INF or combat.shells.is_empty():
		_say(false, "%s: a shell left, with the crosshair on something" % what)
		return
	var s: Dictionary = got[0]
	await _down()
	var file: Dictionary = combat.weapons[gun]
	var out: Vector3 = combat._launch_push(file, s.from, s.on) if combat.has_method("_launch_push") else combat._launch_way(file, s.from, s.on)
	var line: Vector3 = s.on - s.from
	var lift: float = rad_to_deg(asin(out.normalized().y) - asin(line.normalized().y))
	var speed: float = out.length() * float(file.speed)
	var off: float = _burst.distance_to(s.on)
	_say(_burst != Vector3.INF and off <= NEAR, "%s: it bursts %.2f m from the crosshair, which was on a point %.0f m off (%.2f s, %.0f m/s, lifted %.1f degrees)" % [what, off, line.length(), _took, speed, lift])
	if lift > float(file.get("loft", 90.0)) + 0.1 or lift < -0.1:
		_say(false, "%s: lifted %.1f degrees, the file's loft is %.0f" % [what, lift, float(file.get("loft", 90.0))])
	if gun == "base:grenade_launcher" and line.length() < 45.0 and absf(speed - float(file.speed)) > 0.1:
		_say(false, "%s: a near shot leaves at the file's %.0f m/s, not %.1f" % [what, float(file.speed), speed])


var _took := 0.0

func _down() -> void:
	_took = 0.0
	while _burst == Vector3.INF and _took < 7.0:
		await get_tree().physics_frame
		_took += 1.0 / Engine.physics_ticks_per_second
	await _wait(0.1)


# --- a guest's launcher ---

const GUEST_GROUND := [20.0, 60.0, 90.0]
var _bursts: Array = []             # the host: where each shell of the guest's burst, in order
var _aims: Array = []               # the host: [what, where the guest's crosshair was, where the guest's own shell came down], in order


func _guest_part() -> void:
	Hooks.on("explosion", func(info: Dictionary):
		if int(info.by) == guest:
			_bursts.append(info.at))
	var waited := 0.0
	while main.players.get_child_count() < 2 and waited < 60.0:
		await _wait(0.5)
		waited += 0.5
	for p in main.players.get_children():
		if int(p.peer_id) != me.peer_id:
			guest = int(p.peer_id)
	_say(guest != 0, "a guest joined (after %.0f s)" % waited)
	if guest == 0:
		return
	me.global_position = _spot(4)
	await _wait(1.0)
	_go.rpc_id(guest)
	waited = 0.0
	while not _guest_done and waited < 150.0 and guest in multiplayer.get_peers():
		await _wait(0.25)
		waited += 0.25
	await _wait(0.5)
	_say(_guest_done and _aims.size() == WAYS.size() * GUEST_GROUND.size() and _bursts.size() == _aims.size(), "the guest fired its shells and the host burst each: %d and %d" % [_aims.size(), _bursts.size()])
	for i in mini(_aims.size(), _bursts.size()):
		var off: float = (_bursts[i] as Vector3).distance_to(_aims[i][1])
		var apart: float = (_bursts[i] as Vector3).distance_to(_aims[i][2])
		_say(off <= NEAR, "guest, %s: the host bursts it %.2f m from the guest's crosshair" % [_aims[i][0], off])
		_say(apart <= 1.0, "guest, %s: and %.2f m from where the guest's own shell came down" % [_aims[i][0], apart])


@rpc("any_peer", "reliable")
func _aimed_at(what: String, on: Vector3, down: Vector3) -> void:
	if multiplayer.is_server():
		_aims.append([what, on, down])


func _guest_half() -> void:
	var waited := 0.0
	while not _guest_go and waited < 120.0 and _joined():
		await _wait(0.25)
		waited += 0.25
	var sent := 0
	for way in WAYS:
		for far in GUEST_GROUND:
			if not _guest_go or not _joined():
				break
			await _take(way, _bay(), _bay() + Vector3(0, 0, -far))
			await _wait(1.0)
			var last: int = int(combat.last_own_shot.get("number", 0))
			var v := _view()
			_click(true)
			for k in 60:
				await get_tree().physics_frame
				if int(combat.last_own_shot.get("number", 0)) != last:
					break
			_click(false)
			if int(combat.last_own_shot.get("number", 0)) == last:
				continue
			sent += 1
			var down := Vector3.INF
			for k in 420:                     # (its own copy of the shell stops where it lands)
				if not combat.shells.is_empty():
					down = combat.shells.back().at
				elif down != Vector3.INF:
					break
				await get_tree().physics_frame
			_aimed_at.rpc_id(1, "%s, the ground %.0f m off" % [way, far], _on(v).get("position", Vector3.INF), down)
			await _wait(1.2)                  # (the launcher's own rate)
	if _joined():
		_finished.rpc_id(1)
	print("LAUNCHERAIM guest: %s (%d shells)" % ["done" if sent == WAYS.size() * GUEST_GROUND.size() else "short", sent])
	while _joined() and waited < 260.0:
		await _wait(0.5)
		waited += 0.5
	get_tree().quit(0)
