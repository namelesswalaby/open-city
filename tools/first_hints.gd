extends Node
## Check: what a first player was not told (item 231, playtesters, clip 13:09: "I can't see my
## health"; "I don't know how to get out"; "Is S my only brake?"; at the free cottage "I don't
## know how to" with "hold Use to take it"; a carried bed, "I can't get rid of this one"; "it's
## all foggy. Is it always?").
##     -- --host --firsthints                 (headless is fine)
##     -- --host --firsthints --putdown-break    the carried thing kept in the hands as before: must FAIL
##     -- --host --firsthints --healthbar-break  the health bar never seen on foot: must FAIL
## Parts:
##   health    at full health with free hands, the health bar and its number are seen on the
##             HUD, wholly on the screen, at every text size (core/options.gd TEXT_SIZES, item 216)
##   hints     get out, brake and handbrake, get out of an aircraft, "hold", put down and fog:
##             each comes when its situation does, names the key it is bound to now (and a key
##             rebound in the Keys tab), and comes once: not again when its situation comes back
##   keep      while carrying, the put-down key stays on the screen, with the hints switched off too
##   doorway   a bed carried into a cottage's doorway is put down by letting go of the button;
##             one carried there while a menu opens over the game (the button's let-go goes to
##             the menu) is put down too, and neither stays in the hands
## Ends FIRST_HINTS: PASS or FAIL (n).

const Options := preload("res://core/options.gd")
const Hints := preload("res://core/hints.gd")
const Controls := preload("res://core/controls.gd")
const ONCE := ["base:get_out", "base:brake", "base:get_out_air", "base:hold_use", "base:put_down", "base:fog"]
const EXPECT := 5               # verdicts: a script error part way must not pass

var main: Node
var hints: Node
var me: Node3D
var failed := 0
var said := 0
var door: Node3D                 # the door of the check's own cottage (free: its prompt asks for the use key held)
var _why := ""


func _ready() -> void:
	main = get_parent()
	_run.call_deferred()


func _physics_process(_delta: float) -> void:
	if main != null and main.get("combat") != null:
		main.combat._fall_of.clear()          # (the check's teleports are not falls)


func _run() -> void:
	while not main.in_game or main.local_player() == null:
		await get_tree().physics_frame
	me = main.local_player()
	hints = main.hints
	for rule in ["base:pedestrians", "base:traffic", "base:police"]:
		Rules.set_value(rule, 0)
	if me.cam == null:
		me.make_view()
	Net.ui_open = false
	await _wait(1.0)
	await _health_part()
	await _stand_cottage()
	await _hints_part()
	await _doorway_part()
	_say(said == EXPECT, "%d verdicts of %d said" % [said, EXPECT])
	print("FIRST_HINTS: %s" % ("PASS" if failed == 0 else "FAIL (%d)" % failed))
	get_tree().quit(0 if failed == 0 else 1)


# --- health ---

func _health_part() -> void:
	var combat: Node = main.combat
	var rows: Array = []
	var ok := true
	# A bar is hidden at full health with free hands (Iteration 650) and shown, inside the screen, when hurt.
	for injured in [false, true]:
		if injured:
			combat.damage(me, 20.0)
		for size in ["small", "normal", "large", "larger"]:
			Options.set_text_size(size, false)
			await _wait(0.6)
			var bar = combat.get("_health_bar")
			var seen := false
			var inside := false
			var words := "-"
			if bar != null and is_instance_valid(bar):
				var group := bar.get_parent() as Control
				seen = group.visible and group.modulate.a > 0.9 and main.vitals_panel.visible and main.vitals_panel.modulate.a > 0.9 and group.is_visible_in_tree()
				var screen: Rect2 = get_viewport().get_visible_rect()
				inside = screen.encloses(group.get_global_rect())
				words = str(combat._health_label.text)
			var good: bool = ((seen and inside) if injured else not seen) and words == str(int(ceil(combat.health_of(me.peer_id))))
			ok = ok and good
			rows.append("%s: seen %s, on the screen %s, reads '%s'" % [size, seen, inside, words])
	combat.heal(me.peer_id)
	Options.set_text_size("normal", false)
	_say(ok and not me.armed(), "health: hidden at full health and visible inside the screen when hurt at every text size (%s)" % "; ".join(rows))


# --- the hints, once each, with their keys ---

func _hints_part() -> void:
	var all: Dictionary = Mods.data("hints")
	Options.hints_on = true
	Options.hints_seen = {}
	for id in all:
		if not id in ONCE:
			Options.hints_seen[id] = 99          # (the rest out of the way: each of these is checked alone)
	hints.begin()
	var rows: Array = []
	var ok := true
	var done: Array = []
	for id in ONCE:
		for other in ONCE:
			if other != id and not other in done:
				Options.hints_seen[other] = 99      # (two share the driver's seat: only this one may come now)
		if not all.has(id):
			ok = false
			rows.append("%s: no such file" % id)
			continue
		var def: Dictionary = all[id]
		var when := str(def.get("when", ""))
		_situation(when, true)
		hints._until = 0.0
		hints._quiet_until = 0.0
		var t := 0.0
		while hints.showing != id and t < 5.0:
			await _wait(0.1)
			t += 0.1
		var came: bool = hints.showing == id
		var text: String = hints.text
		var keys := _keys_in(str(def.get("text", "")))
		var named := true
		for k in keys:
			named = named and text.contains(k)
		_situation(when, false)
		await _wait(0.5)
		var went: bool = hints.showing != id
		_situation(when, true)                     # its situation comes back: not shown again
		hints._quiet_until = 0.0
		await _wait(1.6)
		var again: bool = hints.showing == id or hints.shown_log.count(id) > 1
		_situation(when, false)
		hints._until = 0.0
		await _wait(0.3)
		var good: bool = came and named and went and not again and not text.contains("<")
		ok = ok and good
		rows.append("%s: came %s, '%s' names %s %s, went %s, again %s" % [id.get_slice(":", 1), came, text, keys, named, went, again])
		done.append(id)
		for other in ONCE:
			if not other in done:
				Options.hints_seen.erase(other)
	_say(ok, "hints: each comes once and names its bound key (%s)" % " | ".join(rows))
	# A key moved in the Keys tab moves in the hint.
	var was = Controls.user.get("use")
	Controls.user["use"] = {"keys": ["J"]}
	var moved := Controls.plain(Hints.line_of(all.get("base:get_out", {})))
	if was == null:
		Controls.user.erase("use")
	else:
		Controls.user["use"] = was
	var back := Controls.plain(Hints.line_of(all.get("base:get_out", {})))
	_say(moved.contains("J") and not moved.contains("E ") and back.contains("E"), "hints: use moved to J in the Keys tab, getting out reads '%s'; put back, '%s'" % [moved, back])


## Bring a situation about, or end it: at the free cottage's door for "hold" (core/home.gd
## sets that one itself, every frame), a flag for the rest.
func _situation(when: String, on: bool) -> void:
	if when == "near_hold" and door != null:
		me.global_position = door.global_position + door.global_transform.basis * Vector3(0, -0.95, 1.2 if on else 25.0)
	else:
		Hints.flags[when] = on


## The keys a hint's line should name, as the player's bindings have them now.
func _keys_in(line: String) -> Array:
	var out: Array = []
	var i := line.find("<")
	while i >= 0:
		var end := line.find(">", i)
		if end < 0:
			break
		var plain := Controls.plain(Hints.keyed(line.substr(i, end - i + 1), false))
		if not plain in out:
			out.append(plain)
		i = line.find("<", end)
	return out


# --- a bed in a doorway ---

func _stand_cottage() -> void:
	var homes: Node = main.homes
	var s: Array = main.map.get("spawn", [0, 1, 6])
	var at := Vector3(float(s[0]) + 18.0, float(s[1]), float(s[2]) + 4.0)
	var g: float = main.ground(Vector3(at.x, at.y + 30.0, at.z)).y
	var why: String = homes.place({"id": "_firsthints", "home": "base:cottage", "at": [at.x, at.z], "yaw": 0, "height": g})
	await _wait(0.8)
	_why = why
	if why == "" and homes.places.has("_firsthints"):
		door = homes.places["_firsthints"]["door"]


func _doorway_part() -> void:
	if door == null:
		_say(false, "doorway: no cottage stood (%s)" % _why)
		_say(false, "keep: not reached")
		return
	var r1 := await _carry_in(door, false)
	var r2 := await _carry_in(door, true)
	_say(r1[0] and r2[0], "doorway: a bed carried into the doorway and let go is put down (%s); one carried there while a menu opens is put down too (%s)" % [r1[1], r2[1]])


## Carry a new bed into the doorway, then let go of the button (with a menu over the game if
## `menu`). [put down, report]
func _carry_in(_door: Node3D, menu: bool) -> Array:
	var outside: Vector3 = door.global_position + door.global_transform.basis * Vector3(0, -0.95, 2.5)
	me.teleport(outside)
	var yaw: float = door.global_rotation.y
	me.rotation.y = yaw
	me.pitch = -0.15
	me.pivot.rotation.x = me.pitch
	await _wait(0.4)
	var bed: Node = main.spawn_entity({"id": "base:bed", "xform": Transform3D(Basis(), me.global_position + (-door.global_basis.z) * 2.0 + Vector3.UP * 1.0), "transient": true})
	await _wait(0.3)
	if bed == null:
		return [false, "no bed"]
	me.held = bed
	me.hold_dist = 1.6
	bed.pick_up()
	await _wait(0.6)
	print("FIRST_HINTS note: picked up: held %s, holder %d, ui_open %s, bed at %s, me at %s" % [me.held == bed, int(bed.holder), Net.ui_open, bed.global_position, me.global_position])
	me.global_position = door.global_position + door.global_transform.basis * Vector3(0, -0.95, 0.3)      # standing in the doorway, the bed through it (moved, not teleported: a teleport lets go)
	me.rotation.y = yaw
	await _wait(1.0)
	var carried: bool = me.held == bed and int(bed.holder) == int(me.peer_id)
	var kept := ""
	if menu:
		Options.hints_on = false
		await _wait(0.4)
		kept = str(hints.keep_text)
		main._set_ui_open(true)
		var up := InputEventMouseButton.new()
		up.button_index = MOUSE_BUTTON_LEFT
		up.pressed = false
		Input.parse_input_event(up)                # (the let-go: an open menu takes it)
		await _wait(0.4)
		main._set_ui_open(false)
		Options.hints_on = true
		_say(kept.contains("Left mouse") and kept.contains("put it down"), "keep: carrying, with the hints off, the line under them reads '%s'" % kept)
	else:
		me._primary(false)                         # (what letting go of the left button calls)
	await _wait(2.5)
	var pos: Vector3 = bed.global_position
	var floor_y: float = me.global_position.y                  # (the doorway's floor, where the feet are)
	var lying: bool = pos.y - floor_y < 1.5 and (bed as RigidBody3D).linear_velocity.length() < 0.6
	var near := Vector2(pos.x - door.global_position.x, pos.z - door.global_position.z).length()
	var down: bool = carried and me.held == null and int(bed.holder) == 0 and lying and near < 6.0
	var report := "carried %s, in the hands after %s, holder %d, %.2f m over the floor, %.2f m/s, %.1f m from the door" % [carried, me.held != null, int(bed.holder), pos.y - floor_y, (bed as RigidBody3D).linear_velocity.length(), near]
	me._release(false)
	bed.queue_free()
	return [down, report]


func _say(ok: bool, what: String) -> void:
	said += 1
	print("FIRST_HINTS %s: %s" % ["ok" if ok else "FAIL", what])
	if not ok:
		failed += 1


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
