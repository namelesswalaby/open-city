extends Node
## A line for its company's staff only (item 355; walaby, 2026-12-08: "an employees only megacorp
## metro"). A line's kind file (mods/<mod>/lines/<kind>.json) turns it on with "staff_only"
## (mods/base/lines/megacorp.json has every key, with what each does). Made on every machine
## as main's child "StaffLine"; everything but the words on a player's screen is the host's.
##
## WHO RIDES. core/trains.gd asks rider_kind(form, hour) when it peoples a car (L8): on a
## staff line, the people aboard are of the "uniform" kind (in the company's colours) in place
## of the kind file's aboard.kind, aboard.each_car of them at shift times, "off_shift_each_car"
## at other hours (0: the trains run empty). Shift times come from the people's day: every job
## in people/jobs.json with a "company" of "companies" starts or ends a shift, and riders ride
## from "shift_window" hours before a start until that long after, and the same about an end.
##
## THE PASS. A player gets one by:
##   - taking it: walking within pass.take_within metres of one of the uniform kind who is down
##     (knocked down or dead). Each body gives one pass, once.
##   - buying it: talking to one of them (mods/base/scripts/talk.gd; the event person_talked)
##     who is crooked (their number's share under pass.crooked) costs pass.price from the
##     player's purse (core/economy.gd, purse "peer N"); the rest say no ("words").
##   A pass is kept for the session, by peer, on the host. Losing it is not built.
##
## THE SECURITY LINE. "Past the line" is under one of the line's station halls or on its
## stairs (core/lines.gd under_at: the hall and the stair down from the turnstiles at the
## stair's top), in its tunnels, or in one of its cars (the player's "aboard"). A player past
## it without a pass: Megacorp's security first, then the police (until item 252's seven
## stars says otherwise): at once, security.count people of security.kind are stood
## security.near metres from them and set on them (fists, no guns: hold_fire) and the player
## is told to leave ("words.warned"); if still past the line security.warn seconds later,
## the event "event" {by} is raised every "every" seconds while they stay: the crime file
## (mods/base/crimes/staff_trespass.json) makes it heat, and the police come (on a train, its
## platform officers too: core/trains.gd L8). Leaving, or getting a pass, ends it; the guards
## are called off.
##
## For tools: passes, stats {warned, reported, sold, refused, taken, guards}, past_line(p),
## shift_now(cfg, hour), rider_kind(form, hour), give_pass(peer).
## Made faults (tools/staff_line.gd): --staffline-break=kind (riders keep aboard.kind: the
## line's "uniform" check must FAIL); --staffline-break=pass (a pass is ignored: "with a pass"
## must FAIL); --staffline-break=line (nobody is ever past the line: "without a pass" must FAIL).

const HoursKeeper := preload("res://core/hours_keeper.gd")
const People := preload("res://core/people.gd")

var main: Node
var passes: Dictionary = {}       # host: peer -> true
var stats := {"warned": 0, "reported": 0, "sold": 0, "refused": 0, "taken": 0, "guards": 0}
var _cases: Dictionary = {}       # host: peer -> {line, since, guards: [], said: s}
var _taken: Dictionary = {}       # host: instance id of a body whose pass is gone
var _tick := 0.0
var hour_override := -1.0        # tools: the hour riders are made for (-1: the clock's)
var break_kind := false
var break_pass := false
var break_line := false


func _ready() -> void:
	name = "StaffLine"
	for arg in OS.get_cmdline_user_args():
		if arg == "--staffline-break=kind":
			break_kind = true
		elif arg == "--staffline-break=pass":
			break_pass = true
		elif arg == "--staffline-break=line":
			break_line = true
	Hooks.on("person_talked", _on_talked)


func setup(m: Node) -> void:
	main = m


## The line kind's staff_only record, or {} for a line anyone rides.
static func conf_of(form: Dictionary) -> Dictionary:
	return form.get("staff_only", {}) if form.get("staff_only") is Dictionary else {}


## Is it shift time on a staff line (its companies' jobs starting or ending within the window)?
static func shift_now(cfg: Dictionary, hour: float) -> bool:
	var companies: Array = cfg.get("companies", [])
	var w := float(cfg.get("shift_window", 1.0))
	for j in People.jobs:
		if not j is Dictionary or not companies.has(str(j.get("company", ""))):
			continue
		var hrs: Array = j.get("hours", [])
		if hrs.size() < 2:
			continue
		for edge in [float(hrs[0]), float(hrs[1])]:
			var d := absf(fposmod(hour - edge + 12.0, 24.0) - 12.0)     # (hours apart, round the clock)
			if d <= w:
				return true
	return false


## [kind, each_car] for the people aboard a car of a line of this kind at `hour`.
func rider_kind(form: Dictionary, hour: float) -> Array:
	var ab: Dictionary = form.get("aboard", {}) if form.get("aboard") is Dictionary else {}
	var kind := str(ab.get("kind", "base:pedestrian"))
	var each := int(ab.get("each_car", 0))
	var cfg := conf_of(form)
	if cfg.is_empty() or break_kind:
		return [kind, each]
	kind = str(cfg.get("uniform", kind))
	if not shift_now(cfg, hour):
		each = int(cfg.get("off_shift_each_car", 0))
	return [kind, each]


## The hour the riders are made for: the clock's (base:time_of_day), or a tool's.
func hour() -> float:
	return hour_override if hour_override >= 0.0 else HoursKeeper.hour_now()


func give_pass(peer: int) -> void:
	passes[peer] = true


func has_pass(peer: int) -> bool:
	return passes.has(peer) and not break_pass


## The staff line a player is past the security line of ("" if none).
func past_line(p: Node) -> String:
	if break_line or main == null or main.trains == null or main.trains.lines == null:
		return ""
	var lines = main.trains.lines
	var car := str(p.get("aboard")) if p.get("aboard") != null else ""
	if car.begins_with("Train_"):
		var bits := car.trim_prefix("Train_").rsplit("_", true, 2)
		if bits.size() >= 3 and _staff(lines, bits[0]):
			return bits[0]
	var u: Dictionary = lines.under_at((p as Node3D).global_position)
	if not u.is_empty() and _staff(lines, str(u.get("line", ""))):
		return str(u["line"])
	return ""


static func _staff(lines: Object, line: String) -> bool:
	return lines.list.has(line) and not conf_of(lines.list[line].get("form", {})).is_empty()


func _cfg(line: String) -> Dictionary:
	return conf_of(main.trains.lines.list[line].get("form", {}))


## The first staff line's record, for what is not tied to one line (the pass).
func _any_cfg() -> Dictionary:
	if main == null or main.trains == null or main.trains.lines == null:
		return {}
	for line in main.trains.lines.list:
		var c := conf_of(main.trains.lines.list[line].get("form", {}))
		if not c.is_empty():
			return c
	return {}


func _physics_process(delta: float) -> void:
	if main == null or not multiplayer.is_server() or main.get("players") == null:
		return
	_tick += delta
	if _tick < 0.25:
		return
	_tick = 0.0
	var now := Time.get_ticks_msec() / 1000.0
	var cfg0 := _any_cfg()
	if cfg0.is_empty():
		return
	var seen := {}
	for p: Node in main.players.get_children():
		var peer := int(p.get("peer_id")) if p.get("peer_id") != null else str(p.name).to_int()
		seen[peer] = true
		_take_from_the_down(p, peer, cfg0)
		var line := past_line(p)
		if line == "" or has_pass(peer):
			_close(peer)
			continue
		var cfg := _cfg(line)
		var sec: Dictionary = cfg.get("security", {})
		if not _cases.has(peer):
			_cases[peer] = {"line": line, "since": now, "guards": [], "said": -1000.0}
			stats["warned"] += 1
			tell(peer, str(cfg.get("words", {}).get("warned", "Employees only.")))
			_send_guards(p, peer, sec, _cases[peer])
			print("STAFFLINE: player %d past %s's security line without a pass: %d guards sent" % [peer, line, _cases[peer]["guards"].size()])
		var c: Dictionary = _cases[peer]
		if now - float(c["since"]) >= float(sec.get("warn", 8.0)) and now - float(c["said"]) >= float(cfg.get("every", 1.0)):
			c["said"] = now
			stats["reported"] += 1
			Hooks.emit(str(cfg.get("event", "staff_trespass")), {"by": peer, "line": line})
	for peer in _cases.keys():
		if not seen.has(peer):
			_close(peer)


func _send_guards(p: Node, peer: int, sec: Dictionary, c: Dictionary) -> void:
	var kind := str(sec.get("kind", ""))
	if kind == "" or not Mods.defs.has(kind):
		return
	var at: Vector3 = (p as Node3D).global_position
	var back: Vector3 = (p as Node3D).global_transform.basis.z
	back.y = 0.0
	back = back.normalized() if back.length() > 0.01 else Vector3.BACK
	var side := back.cross(Vector3.UP)
	var n := int(sec.get("count", 2))
	for i in n:
		var off := back * float(sec.get("near", 3.0)) + side * (float(i) - (n - 1) * 0.5) * 1.2
		var g: Node3D = main.spawn_entity({"id": kind, "xform": Transform3D(Basis(), at + off + Vector3.UP * 0.2), "path": [], "transient": true})
		if g == null:
			continue
		g.set("hold_fire", true)
		if g.has_method("go_after"):
			g.go_after(peer, float(sec.get("chase", 45.0)))
		c["guards"].append(g)
		stats["guards"] += 1


func _close(peer: int) -> void:
	if not _cases.has(peer):
		return
	for g in _cases[peer]["guards"]:
		if is_instance_valid(g) and not g.get("dead") and g.has_method("calm"):
			g.calm()
	_cases.erase(peer)


## Taking a pass: within take_within metres of one of the uniform kind who is down.
func _take_from_the_down(p: Node, peer: int, cfg: Dictionary) -> void:
	if passes.has(peer):
		return
	var kind := str(cfg.get("uniform", ""))
	var reach := float(cfg.get("pass", {}).get("take_within", 2.5))
	var at: Vector3 = (p as Node3D).global_position
	for o in get_tree().get_nodes_in_group("npcs"):
		if str(o.get("def_id")) != kind or _taken.has(o.get_instance_id()):
			continue
		if not (bool(o.get("dead")) or float(o.get("knocked")) > 0.0):
			continue
		if (o as Node3D).global_position.distance_to(at) > reach:
			continue
		_taken[o.get_instance_id()] = true
		give_pass(peer)
		stats["taken"] += 1
		tell(peer, str(cfg.get("words", {}).get("taken", "You take their pass.")))
		return


## Buying one: talking to one of the uniform kind who is crooked.
func _on_talked(info: Dictionary) -> void:
	if not multiplayer.is_server() or bool(info.get("declined", false)):
		return
	var body = info.get("entity")
	var cfg := _any_cfg()
	if cfg.is_empty() or not is_instance_valid(body) or str(body.get("def_id")) != str(cfg.get("uniform", "")):
		return
	var peer := int(info.get("peer", 0))
	if passes.has(peer):
		return
	var pc: Dictionary = cfg.get("pass", {})
	var words: Dictionary = cfg.get("words", {})
	if not is_crooked(int(body.get("person")), float(pc.get("crooked", 0.15))):
		stats["refused"] += 1
		tell(peer, str(words.get("refused", "")))
		return
	var price := int(pc.get("price", 150))
	var e = main.get("economy")
	if e != null and not e.charge("peer %d" % peer, price, "town", "a Megacorp pass"):
		tell(peer, str(words.get("too_dear", "")).replace("{price}", str(price)))
		return
	give_pass(peer)
	stats["sold"] += 1
	tell(peer, str(words.get("sold", "")).replace("{price}", str(price)))


## The same answer on every machine, from the person's number.
static func is_crooked(person: int, share: float) -> bool:
	return float(absi(hash("crooked/%d" % person)) % 1000) / 1000.0 < share


## Words on one player's screen.
func tell(peer: int, text: String) -> void:
	if text == "":
		return
	if peer == multiplayer.get_unique_id():
		_tell(text)
	elif multiplayer.get_peers().has(peer):
		_tell.rpc_id(peer, text)


@rpc("authority", "call_remote", "reliable")
func _tell(text: String) -> void:
	if main != null and main.has_method("toast"):
		main.toast(text)
