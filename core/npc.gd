extends "res://core/prop.gd"
## A walking character built from a data file in a mod's npcs/ folder.
## It is a physics object first: it can be grabbed, welded, thrown, or hit by a car.
## When something knocks it hard it falls over, lies there limp (arms, legs and head hang
## loose: see core/limp.gd), then gets back up.
## Empty hands punch someone who is on their feet and pick up someone who is down
## ("grab_standing": true in the data file for someone who can be picked up standing).
##
## Hit by a player with a fist (any "melee" weapon), someone who lives through it gets up
## and either runs from whoever did it or goes after them with their own fists:
##     "fights_back": 0.3      how many of these people hit back (0 = none, 1 = all). Which
##                             ones is settled by who they are, so the same person always does.
##     "fights_with": ""       the weapon they hit with ("" = what empty hands use: base:fists)
##     "strike_every": 0.9     seconds between their blows
##     "anger_time": 20        how long they keep after you
##     "stands_blows": 25      a blow from a hand weapon weaker than this does not put them down (nor does any blow
##                             that weak once they are in a fight), unless it is a move that floors (see weapons/)
## Spawn data can settle it for one person: "fighter": true or false.
## The rule base:fight_back switches all of it off. Events: npc_angry {entity, at},
## npc_struck {entity, at, hits}.

var walk_speed := 1.6
var path: Array = []          # points to walk between, in a loop
var path_i := 0
var knocked := 0.0            # seconds left lying on the ground
var _stuck := 0.0
var walked := 0.0             # total metres walked, for tests and stats
var dead := false
var corpse_time := 20.0       # seconds a dead body stays before it is cleared away
var run_speed := 4.5
var flees := true             # runs from gunfire ("flees": false in the data file for someone who does not)
var scared := 0.0             # seconds left running away
var _danger := Vector3.ZERO
var _haven = null             # while frightened: a place to make for first (see make_for); null when there is none
var figure: Node3D            # the modelled body, if the data file names one ("figure": "base:person")
var lost := ""                # parts that have been cut off, comma separated. Set by the host, shared with everyone.
var bleed := 0.0              # health lost per second (host only)
var cut := 0.0                # ...and from a cut, which stops (a weapon that "bleeds"): the rate, and
var cut_left := 0.0           # the seconds it has left
var legless := false          # cannot get up again (host only)
var lying_friction := 0.9      # how well the body grips the ground when it is down ("lying_friction" in the data file)
var roll_brake := 6.0          # how hard a body that is down resists rolling, in turns of speed lost a second (rad/s each second; "roll_brake")
var grab_standing := false    # empty hands pick this person up even on their feet, instead of punching them
var fighter := false          # one of those who hit back (host only)
var fights_with := ""
var strike_every := 0.9
var anger_time := 20.0
var stands_blows := 25.0
var angry := 0.0              # seconds left going after `foe` (host only)
var foe := 0                  # the player they are after (peer id; host only)
var guard := false            # fists up. Set by the host, shared with everyone.
var strikes := 0              # blows thrown. Set by the host, shared: each machine swings the arm when it goes up.
var _stun := 0.0              # seconds left reeling from a blow taken standing (host only)
var _next_strike := 0.0
var _strikes_shown := 0
var _strike_left := 0.0
var limp := false             # lying loose: limbs hang and flop. Set by the host, shared with everyone.
var _limp_shown := false
var _limp: Node               # the ragdoll (core/limp.gd), if the figure describes one
var _lost_shown := ""
var _wear: Dictionary = {}    # damage taken per part (host only)
var _bled_by := 0

const Figure := preload("res://core/figure.gd")
const Limp := preload("res://core/limp.gd")


func setup(def: Dictionary, data: Dictionary) -> void:
	# Pick a clothing colour that is the same on every player's machine.
	# (data "pick" names the person outright: a driver put out of a car is the same person
	# who was seen at the wheel. data "colors": {role: "#rrggbb"} fixes single colours: a uniform.)
	var at: Vector3 = data.get("xform", Transform3D.IDENTITY).origin
	var pick := int(data["pick"]) if data.has("pick") else absi(int(at.x * 7.0 + at.z * 13.0))
	if not data.has("color") and def.get("colors", []).size() > 0:
		data = data.duplicate()
		data["color"] = def["colors"][pick % def["colors"].size()]
	super.setup(def, data)
	add_to_group("npcs")
	walk_speed = float(def.get("speed", 1.6))
	health = float(def.get("health", 100.0))
	corpse_time = float(def.get("corpse_time", 20.0))
	run_speed = float(def.get("run_speed", 4.5))
	flees = bool(def.get("flees", true))
	path = data.get("path", [])
	path_i = int(data.get("path_i", 0))
	lying_friction = float(def.get("lying_friction", 0.9))
	roll_brake = float(def.get("roll_brake", 6.0))
	grab_standing = bool(def.get("grab_standing", false))
	fights_with = str(def.get("fights_with", ""))
	strike_every = float(def.get("strike_every", 0.9))
	anger_time = float(def.get("anger_time", 20.0))
	stands_blows = float(def.get("stands_blows", 25.0))
	fighter = bool(data["fighter"]) if data.has("fighter") else Figure.number_for(pick, "nerve") % 1000 < int(float(def.get("fights_back", 0.0)) * 1000.0)
	var slippery := PhysicsMaterial.new()
	slippery.friction = 0.0
	physics_material_override = slippery
	_upright(true)

	# The body: a model in parts if the data file names a figure, else a capsule with a head.
	# "looks": {"trousers": [...], "hair": [...], "skin": [...]} lists colours to pick from per role.
	var colors := {"shirt": Color.from_string(str(data.get("color", def.get("color", "#888888"))), Color.GRAY), "skin": Color.from_string(str(def.get("skin", "#d9a77f")), Color.BEIGE)}
	var looks: Dictionary = def.get("looks", {})
	for role in looks:
		if looks[role].size() > 0:
			colors[role] = Color.from_string(str(looks[role][Figure.number_for(pick, str(role)) % looks[role].size()]), Color.GRAY)
	var fixed: Dictionary = data.get("colors", {})
	for role in fixed:
		colors[role] = Color.from_string(str(fixed[role]), Color.GRAY)
	# "build": {"height": [0.93, 1.07], "width": [0.9, 1.16]} makes each one a little taller
	# or shorter, broader or slighter. The same person is the same on every machine.
	var build: Dictionary = def.get("build", {})
	var tall := _between(build.get("height", [1.0, 1.0]), pick, "tall")
	var wide := _between(build.get("width", [1.0, 1.0]), pick, "wide")
	figure = Figure.new()
	if def.has("figure") and figure.build(str(def["figure"]), colors, {"pick": pick, "size": Vector3(tall * wide, tall, tall)}):
		for child in get_children():
			if child is MeshInstance3D:
				child.queue_free()        # the stand-in capsule
		figure.position.y = -float(def.get("height", 1.7)) * 0.5
		add_child(figure)
		_limp = Limp.new()
		add_child(_limp)
		_limp.setup(figure, self)
	else:
		figure.free()
		figure = null
		var head := MeshInstance3D.new()
		var sphere := SphereMesh.new()
		sphere.radius = 0.2
		sphere.height = 0.4
		sphere.radial_segments = 8
		sphere.rings = 4
		head.mesh = sphere
		head.position.y = float(def.get("height", 1.7)) * 0.5 - 0.05
		head.material_override = Look.mat(colors["skin"])
		add_child(head)


## A number between range[0] and range[1], always the same for the same pick and name.
func _between(span, pick: int, what: String) -> float:
	if not span is Array or span.size() < 2:
		return 1.0
	return lerpf(float(span[0]), float(span[1]), (Figure.number_for(pick, what) % 1000) / 999.0)


func _net_extras() -> Array:
	return [".:lost", ".:limp", ".:guard", ".:strikes"]


func can_pick_up() -> bool:
	return limp or dead or grab_standing


func _process(delta: float) -> void:
	if lost != _lost_shown:
		_show_lost(false)
	if figure:
		# Fists up while in a fight, and a swing each time a blow is thrown.
		if strikes != _strikes_shown:
			_strikes_shown = strikes
			_strike_left = 0.18
			figure.pose = "punch"
			figure.flip = strikes % 2 == 0         # one hand, then the other: the same on every machine
		elif _strike_left > 0.0:
			_strike_left -= delta
		else:
			var wanted := "guard" if guard and not limp else ""
			figure.flip = false
			if figure.pose != wanted:
				figure.pose = wanted
	if limp != _limp_shown:
		_limp_shown = limp
		if _limp:
			if limp:
				_limp.start()
			else:
				_limp.stop()


## Make the body match `lost`. Quiet = no flying pieces (someone who joined afterwards).
func _show_lost(quiet: bool) -> void:
	_lost_shown = lost
	if figure:
		figure.set_lost(Array(lost.split(",", false)), quiet)


func _ready() -> void:
	if lost != "":                # arrived already missing something
		_show_lost(true)
	# Spawned from the menu with nowhere to go: wander around the spawn point.
	if multiplayer.is_server() and path.is_empty():
		for i in 4:
			path.append(global_position + Vector3(randf_range(-8, 8), 0, randf_range(-8, 8)))


func _physics_process(delta: float) -> void:
	super._physics_process(delta)
	if cut_left > 0.0:
		cut_left -= delta
	var losing: float = bleed + (cut if cut_left > 0.0 else 0.0)
	if losing > 0.0 and not dead and multiplayer.is_server():
		health -= losing * float(Rules.get_value("base:bleeding", 1.0)) * delta
		if health <= 0.0:
			_die(_bled_by)
	if multiplayer.is_server():
		limp = dead or legless or knocked > 0.0      # down for now or for good: the limbs let go
		# A body that is down and nearly still resists rolling. Grip stops a slide but not a
		# roll, and spin damping only slows one: lying across a hillside a body rolled down it
		# like a log at a steady walking pace for good. This is a steady brake on its spin, so
		# on an ordinary slope it comes to rest; down a steep bank it still tumbles.
		if limp and not freeze and holder == 0 and linear_velocity.length() < 1.5:
			var spin := angular_velocity.length()
			angular_velocity = Vector3.ZERO if spin <= roll_brake * delta else angular_velocity * (1.0 - roll_brake * delta / spin)
	if not multiplayer.is_server() or holder != 0 or freeze or dead:
		return
	var flat := Vector3(linear_velocity.x, 0, linear_velocity.z)

	if knocked > 0.0:
		knocked -= delta
		if knocked <= 0.0:
			if legless:
				knocked = 1.0      # nothing to stand on
			elif linear_velocity.length() < 0.6:
				_upright(true)
				global_position.y += 0.4
				rotation = Vector3(0, rotation.y, 0)
				angular_velocity = Vector3.ZERO
			else:
				knocked = 0.5      # still tumbling, check again shortly
		return

	# Moving much faster than our own pace means something hit or threw us.
	var pace := run_speed if scared > 0.0 or angry > 0.0 else walk_speed
	if flat.length() > pace + 1.5:
		_upright(false)
		knocked = 4.0
		var by := culprit()
		if by == 0:
			for v in get_tree().get_nodes_in_group("vehicles"):
				if v.driver_id != 0 and v.global_position.distance_to(global_position) < 5.0:
					by = v.driver_id
		Hooks.emit("npc_knocked", {"entity": self, "by": by})
		return

	if angry > 0.0:                # after whoever hit them
		_fight(delta, flat, pace)
		return

	if scared > 0.0:               # run straight away from the danger
		scared -= delta
		var away := global_position - _danger
		if _haven != null:         # ...but first to somewhere safer, if they were given one (make_for)
			var to_haven: Vector3 = (_haven as Vector3) - global_position
			to_haven.y = 0.0
			if to_haven.length() < 1.5 or scared <= 0.0:
				_haven = null
			else:
				away = to_haven
		away.y = 0.0
		var flee_dir := away.normalized() if away.length() > 0.1 else Vector3.RIGHT
		_stuck = _stuck + delta if flat.length() < pace * 0.3 else 0.0
		if _stuck > 0.4:            # something in the way: slide along it
			flee_dir = (flee_dir + flee_dir.cross(Vector3.UP) * 1.5).normalized()
		if scared <= 0.0:           # calm again: drop to a walk at once, so the slowdown is not taken for a blow
			pace = walk_speed
			_stuck = 0.0
		linear_velocity = Vector3(flee_dir.x * pace, linear_velocity.y, flee_dir.z * pace)
		angular_velocity.y = wrapf(atan2(flee_dir.x, flee_dir.z) - rotation.y, -PI, PI) * 6.0
		walked += flat.length() * delta
		return

	if path.is_empty():
		return
	var to: Vector3 = path[path_i] - global_position
	to.y = 0.0
	_stuck = _stuck + delta if flat.length() < walk_speed * 0.3 else 0.0
	walked += flat.length() * delta
	if to.length() < 0.7 or _stuck > 6.0:
		path_i = (path_i + 1) % path.size()
		_stuck = 0.0
		return
	var dir := to.normalized()
	# Blocked for a moment (someone coming the other way, a bench): step around to the right.
	if _stuck > 0.6:
		dir = (dir + dir.cross(Vector3.UP) * 1.5).normalized()
	linear_velocity = Vector3(dir.x * walk_speed, linear_velocity.y, dir.z * walk_speed)
	angular_velocity.y = wrapf(atan2(dir.x, dir.z) - rotation.y, -PI, PI) * 6.0


## A gun went off. Called on everyone on foot; those close enough run.
func hear_shot(from: Vector3, radius: float) -> void:
	if not multiplayer.is_server() or dead or not flees or freeze or holder != 0:
		return
	if global_position.distance_to(from) > radius:
		return
	if scared <= 0.0:
		Hooks.emit("npc_scared", {"entity": self, "from": from})
	scared = randf_range(6.0, 9.0)
	_danger = from
	_haven = null
	sleeping = false


## For script mods: a frightened person makes for this place first, and runs on from the
## danger once they are there. (Somebody thrown out of a car in the road is sent to the
## kerb this way.) Forgotten when they calm down or something new frightens them.
func make_for(place: Vector3) -> void:
	_haven = place


## Something hurt this person. They go down; with no health left they stay down.
## A hit that lands somewhere (info "at") lands on a body part: a head shot counts double,
## a limb less, and a part that takes enough comes off. That works on the dead too.
func hurt(amount: float, by: int, info: Dictionary) -> void:
	var fatal := false
	if figure and info.has("at"):
		var can_sever: bool = bool(Rules.get_value("base:gore", true)) and bool(info.get("sever", true))
		var r: Dictionary = figure.hit(info["at"], amount, _wear, can_sever)
		amount = r["amount"]
		if r["severed"] != "":
			lost = r["severed"] if lost == "" else lost + "," + r["severed"]
			_show_lost(false)          # at once, so the next pellet of the same blast finds it gone
			bleed += float(r["bleed"])
			_bled_by = by
			if bool(r["falls"]) and not legless:
				legless = true
				_topple()
			fatal = bool(r["fatal"])
			Hooks.emit("limb_severed", {"entity": self, "part": r["severed"], "by": by})
	if dead:
		return
	health -= amount
	sleeping = false
	if info.get("bleeds") is Dictionary:           # a cut: it goes on bleeding for a while
		cut = float(info["bleeds"].get("rate", 2.0))
		cut_left = float(info["bleeds"].get("time", 8.0))
		_bled_by = by
	var combat_now = get_tree().current_scene.get("combat")
	var by_hand: bool = combat_now != null and str(combat_now.weapons.get(str(info.get("weapon", "")), {}).get("kind", "")) == "melee"
	if (angry > 0.0 or by_hand) and amount < stands_blows and not legless and health > 0.0 and not fatal and not bool(info.get("floors", false)):
		_stun = 0.35                 # a light blow from a hand, or any light blow in a fight, is taken standing; it stops them for a moment
	else:
		_upright(false)
		knocked = 4.0
	Hooks.emit("npc_hurt", {"entity": self, "by": by, "amount": amount})
	if health <= 0.0 or fatal:
		_die(by)
	elif by != 0:
		_provoked(by, info)


## A player hurt this person and they lived. With a fist: fight or run. Host only.
func _provoked(by: int, info: Dictionary) -> void:
	var scene := get_tree().current_scene
	var combat = scene.get("combat")
	var weapon: Dictionary = combat.weapons.get(str(info.get("weapon", "")), {}) if combat else {}
	if str(weapon.get("kind", "")) != "melee" or freeze:
		return                       # (guns are loud: hear_shot() has already sent them running)
	var who: Node3D = scene.players.get_node_or_null(str(by))
	if fighter and bool(Rules.get_value("base:fight_back", true)):
		if angry <= 0.0:
			Hooks.emit("npc_angry", {"entity": self, "at": by})
		angry = anger_time
		foe = by
		scared = 0.0
	elif flees and who != null and angry <= 0.0:
		if scared <= 0.0:
			Hooks.emit("npc_scared", {"entity": self, "from": who.global_position})
		scared = randf_range(6.0, 9.0)
		_danger = who.global_position
		_haven = null


func _calm() -> void:
	angry = 0.0
	foe = 0
	guard = false
	_stuck = 0.0
	linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)      # (to a stop at once, so the slowdown is not taken for a blow)


## In a fight (host only): run at the one who hit them and, in reach, hit back.
func _fight(delta: float, flat: Vector3, pace: float) -> void:
	angry -= delta
	var scene := get_tree().current_scene
	var who: Node3D = scene.players.get_node_or_null(str(foe))
	var to := (who.global_position - global_position) if who != null else Vector3.ZERO
	to.y = 0.0
	if angry <= 0.0 or who == null or who.dead or who.in_car or to.length() > 45.0 or not bool(Rules.get_value("base:fight_back", true)):
		_calm()
		return
	guard = true
	var way := to.normalized() if to.length() > 0.05 else Vector3.FORWARD
	angular_velocity.y = wrapf(atan2(way.x, way.z) - rotation.y, -PI, PI) * 8.0
	if _stun > 0.0:
		_stun -= delta
		linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
		return
	if to.length() > 1.5:
		_stuck = _stuck + delta if flat.length() < pace * 0.3 else 0.0
		if _stuck > 0.4:            # something in the way: slide along it
			way = (way + way.cross(Vector3.UP) * 1.5).normalized()
		linear_velocity = Vector3(way.x * pace, linear_velocity.y, way.z * pace)
		walked += flat.length() * delta
		return
	linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
	_stuck = 0.0
	var now := Time.get_ticks_msec() / 1000.0
	if now < _next_strike or absf(who.global_position.y - global_position.y) > 2.0:
		return                       # (someone on a roof or a floor above is out of reach, however near on the map)
	_next_strike = now + strike_every
	strikes += 1
	var combat = scene.combat
	var with: String = fights_with if fights_with != "" else combat.bare
	var hits: int = combat.shoot(with, global_position + Vector3.UP * 0.4, who.global_position + Vector3.UP * 0.3, 0, [get_rid()])
	if hits > 0:
		who.shove.rpc_id(foe, way * 2.5)
	Hooks.emit("npc_struck", {"entity": self, "at": foe, "hits": hits})


## Thrown down by something that is not a blow (put out of a car): on the ground, limp,
## for `down` seconds, moving with `push`; then up and, if this is someone who runs,
## running away from `from` for `run` seconds. Host only. Nobody is blamed for it.
func thrown(from: Vector3, push: Vector3, down: float = 1.8, run: float = 7.0) -> void:
	if not multiplayer.is_server() or dead:
		return
	_upright(false)
	knocked = down
	sleeping = false
	linear_velocity = push
	angular_velocity = push.cross(Vector3.DOWN) * 1.6        # tips over the way it is going
	if flees:
		scared = run
		_danger = from
		_haven = null


## Fall over, whichever way. (A body standing dead upright is balanced until something pushes it.)
func _topple() -> void:
	_upright(false)
	sleeping = false
	if not freeze:
		var way := randf() * TAU
		angular_velocity += Vector3(cos(way), 0, sin(way)) * 3.5


func _die(by: int) -> void:
	if dead:
		return
	dead = true
	health = 0.0
	_topple()
	Hooks.emit("npc_killed", {"entity": self, "by": by})
	get_tree().create_timer(corpse_time).timeout.connect(queue_free)


func _upright(on: bool) -> void:
	axis_lock_angular_x = on
	axis_lock_angular_z = on
	# On its feet a body has no grip: it is moved by setting its speed, and must not catch
	# on the ground. Lying down it grips like anything else, and does not roll like a log.
	# (Without that, someone knocked down on a hill slid down it for good, never slow
	# enough to get up, and a body on the flat coasted for ten seconds.)
	if physics_material_override:
		physics_material_override.friction = 0.0 if on else lying_friction
	angular_damp = 0.0 if on else 2.5
