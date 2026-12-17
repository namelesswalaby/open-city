extends Node
## One offer at a time (docs/objects.md, section 6; objects job 5). On every machine, for its own
## player on foot: everything the player could do with the use key here (a car to get into, a board
## to ride, a seat to sit on, somebody to talk to) is collected as offers, ONE WINS, one prompt is
## shown, and one press does that one thing. So two things in reach never both fire, and the prompt
## never says one thing while the key does another.
##
## An offer is a Dictionary:
##     verb     "car", "ride" (a passenger seat at a door for riding), "board", "seat", "talk", ... (a mod's own word for its own)
##     label    what the prompt says after the key: "Get in", "Ride", "Sit", "Talk"
##     action   the control whose key the prompt names ("use"; "talk" for talking on a keyboard)
##     at       where the thing is offered from (a car's nearest door, a seat's top), world space
##     d        how far that is from the player, metres
##     faced    the body looks at it (within "facing" degrees, movement/on_foot.json "offer")
##     thing    the node (a seat's name for a seat)
##     do       a Callable: what one press does
##
## Who wins: what the body faces, the nearest; else the nearest. (The crosshair's own pick, the
## design's first rule, comes with the props' verbs, job 7: nothing offered today is aimed at.)
##
## Providers: the built-in ones are below (cars, boards, seats). Any node in the group
## "offer_providers" with offers_for(player) -> Array of offers joins the same choice: the talk mod
## (mods/base/scripts/talk.gd) is one. The talk key and the use key both press the winner when it is
## talking (the pad has no button of its own for talk: it shares the use button, a person faced before
## a car); the use key does nothing else while somebody faced wins, and the talk key nothing but talk.
## Getting out of a car, off a board or up from a seat stays the player's own (core/player.gd _use):
## in a car the only offer is getting out, so none of this runs there.
##
## For tools: look(player) -> the winner ({} for none), offers (every candidate at the last look),
## winner, prompt_text() ("" when hidden), done (what each press did: [verb, thing name], newest last).

const Controls := preload("res://core/controls.gd")
const Movement := preload("res://core/movement.gd")

var main: Node
var offers: Array = []
var winner: Dictionary = {}
var done: Array = []
var fault := ""                      # tools/offers.gd --offers-break=all: every offer in reach fires (the old way, with nothing choosing); "doors": every door gives the wheel (tools/busdoor.gd must FAIL)
var _look_in := 0.0
var _prompt: Label


func setup(m: Node) -> void:
	main = m
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--offers-break="):
			fault = arg.get_slice("=", 1)
	var layer := CanvasLayer.new()
	layer.layer = 4
	add_child(layer)
	_prompt = Label.new()
	_prompt.name = "OfferPrompt"
	_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_prompt.position.y -= 150
	_prompt.add_theme_font_size_override("font_size", 20)
	_prompt.add_theme_color_override("font_outline_color", Color.BLACK)
	_prompt.add_theme_constant_override("outline_size", 6)
	_prompt.hide()
	layer.add_child(_prompt)


## The numbers ("offer" in movement/on_foot.json).
static func conf() -> Dictionary:
	var c := {"facing": 55.0, "every": 0.1, "car_reach": 4.0}
	var f = Movement.conf().get("offer", {})
	if f is Dictionary:
		for k in f:
			c[k] = f[k]
	return c


func prompt_text() -> String:
	return _prompt.text if _prompt.visible else ""


func _physics_process(delta: float) -> void:
	if main == null:
		return
	var me: Node3D = main.local_player() if main.in_game else null
	if me == null or Net.ui_open or bool(me.get("dead")):
		_clear()
		return
	if str(me.get("seat")) != "":
		_clear()
		_prompt.text = "Seated. [%s], jump or walk to get up." % _key("use")
		_prompt.show()
		return
	_look_in -= delta
	if _look_in <= 0.0:
		_look_in = float(conf()["every"])
		look(me)
	if winner.is_empty():
		_prompt.hide()
		return
	_prompt.text = "[%s] %s" % [_key(str(winner["action"])), str(winner["label"])]
	_prompt.show()


func _clear() -> void:
	_prompt.hide()
	offers = []
	winner = {}
	if main != null and main.get("seats") != null:
		main.seats.offered = ""


## The key named for a control: the pad's button when a pad was touched last. Talking has no button on
## a pad: there the use button does it (see above).
func _key(action: String) -> String:
	if Controls.pad:
		var b := Controls.bound_text("use" if action == "talk" else action, "buttons")
		if b != "":
			return b.get_slice(" / ", 0)
	return Controls.bound_text(action, "keys").get_slice(" / ", 0)


## Look now: collect every offer for `me` and choose one. The winner, or {}.
func look(me: Node3D) -> Dictionary:
	offers = collect(me)
	winner = choose(offers)
	if main != null and main.get("seats") != null:
		main.seats.offered = str(winner["thing"]) if str(winner.get("verb", "")) == "seat" else ""
	return winner


## Every offer for `me` on foot, each with "faced" filled in.
func collect(me: Node3D) -> Array:
	var out: Array = []
	if me == null or bool(me.get("dead")) or me.get("vehicle") != null or me.get("board") != null or str(me.get("seat")) != "":
		return out
	var c := conf()
	var pos := me.global_position
	# Cars: at the wheel if nobody (no player) drives; beside a player who does, if there is a seat.
	# A vehicle that names its "drive_doors" (a bus, item 230) gives the wheel only from those: at its
	# other doors the offer is a passenger seat ("Ride"), whoever drives.
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.get("reserved_for") and v.reserved_for != me.get("peer_id"):
			continue
		var d: float = v.reach_from(pos)
		if d >= float(c["car_reach"]):
			continue
		var role: String = v.door_role(pos) if v.has_method("door_role") and fault != "doors" else ""
		if role == "ride":
			if v.riders.has(0) and v.driver_id != me.get("peer_id") and not v.wrecked:
				out.append({"verb": "ride", "label": "Ride", "action": "use", "at": _door(v, pos), "d": d,
					"thing": v, "do": me._get_in.bind(v, true)})
			continue
		if v.driver_id == 0 or (v.driver_id != me.get("peer_id") and v.riders.has(0) and not v.wrecked):
			var beside: bool = v.driver_id != 0
			out.append({"verb": "car", "label": "Get in beside" if beside else "Get in", "action": "use",
				"at": _door(v, pos), "d": d, "thing": v, "do": me._get_in.bind(v, beside)})
	# Boards: each within its own reach, free and not carried.
	for b in get_tree().get_nodes_in_group("rides"):
		var d: float = pos.distance_to(b.global_position)
		if d < float(b.ride["reach"]) and b.rider == 0 and b.holder == 0:
			out.append({"verb": "board", "label": "Ride", "action": "use", "at": b.global_position, "d": d,
				"thing": b, "do": me.mount.bind(b)})
	# Seats: the nearest free one faced (core/seats.gd chooses among seats; a seat is only offered faced).
	if me.has_method("can_sit") and me.can_sit() and main != null and main.get("seats") != null:
		var o: Array = main.seats.offer_for(me)
		if str(o[0]) != "":
			var xf = main.seats.place(str(o[0]))
			out.append({"verb": "seat", "label": "Sit", "action": "use",
				"at": (xf as Transform3D).origin if xf != null else pos, "d": float(o[1]), "thing": str(o[0]),
				"do": me.sit.bind(str(o[0]))})
	for p in get_tree().get_nodes_in_group("offer_providers"):
		if p.has_method("offers_for"):
			for o in p.offers_for(me):
				if o is Dictionary and o.has("do"):
					out.append(o)
	var ahead := -me.global_basis.z
	ahead.y = 0.0
	ahead = ahead.normalized() if ahead.length() > 0.01 else Vector3.FORWARD
	var cos_most := cos(deg_to_rad(float(c["facing"])))
	for o in out:
		if not o.has("at"):
			o["at"] = pos
		if not o.has("d"):
			o["d"] = Vector2((o["at"] as Vector3).x - pos.x, (o["at"] as Vector3).z - pos.z).length()
		if not o.has("action"):
			o["action"] = "use"
		if not o.has("faced"):
			var to: Vector3 = (o["at"] as Vector3) - pos
			to.y = 0.0
			o["faced"] = to.length() < 0.15 or ahead.dot(to.normalized()) >= cos_most
	return out


## The one that wins: faced before not, then the nearest.
static func choose(list: Array) -> Dictionary:
	var best: Dictionary = {}
	for o in list:
		if best.is_empty() or (bool(o["faced"]) and not bool(best["faced"])) \
				or (bool(o["faced"]) == bool(best["faced"]) and float(o["d"]) < float(best["d"])):
			best = o
	return best


## A key was pressed (`action`: "use" or "talk"): look again (what is in front now) and do the winner,
## if this key is one that does it. The offer done, or {}.
func press(me: Node3D, action: String) -> Dictionary:
	if me == null:
		return {}
	look(me)
	if fault == "all":                 # the old way: every reader of the key acts on what it finds
		for o in offers:
			if str(o["action"]) == action or action == "use":
				_do(o)
		return winner
	if winner.is_empty():
		return {}
	var verb := str(winner["verb"])
	if action == "talk" and verb != "talk":
		return {}
	_do(winner)
	return winner


func _do(o: Dictionary) -> void:
	var t: Variant = o.get("thing")
	done.append([str(o["verb"]), str(t.name) if t is Node else str(t)])
	if done.size() > 32:
		done.pop_front()
	(o["do"] as Callable).call()
	Hooks.emit("offer_taken", {"verb": str(o["verb"]), "thing": t})


## A vehicle's nearest door (an entrance), else its middle.
static func _door(v: Node3D, from: Vector3) -> Vector3:
	var best := v.global_position
	var best_d := INF
	var ents: Variant = v.get("entrances")
	if ents is Array:
		for at in ents:
			var w: Vector3 = v.to_global(at if at is Vector3 else Vector3(at[0], at[1], at[2]))
			if from.distance_to(w) < best_d:
				best = w
				best_d = from.distance_to(w)
	return best
