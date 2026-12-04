extends VehicleBody3D
## A drivable vehicle built from a data file in a mod's vehicles/ folder.
## The front of the vehicle points along +Z.
##
## Someone at the wheel. A vehicle file can say who is seen driving it:
##     "driver": { "model": "models/driver.glb", "seat": [0.38, 0.95, 0.33],
##                 "looks": "base:pedestrian", "colors": { "shirt": "#27324d" } }
##   model    a model in the same mod: a driver from the waist up, its zero at the seat
##            point, facing +Z (art/driver.py makes the base game's)
##   seat     where that zero goes in the vehicle's own space: on the waist line (where
##            the glass starts), under the driver's spine. +X is the vehicle's left.
##   looks    for traffic: the character (in npcs/) whose "colors" and "looks" lists the
##            driver's shirt, skin and hair are picked from. The same car has the same
##            driver on every machine.
##   colors   roles that are always one colour, whoever drives (a uniform)
##   wheel_turn  degrees the steering wheel turns at full lock (75 if not given)
##   eye      where the driver's eyes are, from the seat point, for a model with no
##            `head` part ([0, 0.42, 0.1] if not given)
## The driver shows while someone drives: a player (in that player's own colours) or
## the game itself (`autopilot`, traffic and police). No "driver": nobody is shown.
##
## Sound (optional):  "sounds": "base:car", "sound_pitch": 0.86, "horn_pitch": 0.9
## names a sound set (a file in a mod's car_sounds/ folder: engine, tyres, horn, crashes)
## and how much higher or lower than the recording this vehicle's engine and horn are.
## See core/car_sound.gd. The horn is `horn`, shared with everyone: honk() for a driver,
## honk_for(seconds) for the game.
##
## A driver model can be one piece and just sit there. If it has parts with these names,
## the game moves them (each is optional):
##   wheel            the steering wheel. It turns with the steering about its own up
##                    axis (model it lying flat like a plate, then lean it into place).
##                    Whatever hangs from it goes round with it: hand_l and hand_r.
##   upper_l, fore_l  an arm in two pieces (and upper_r, fore_r): zeros at the shoulder
##                    and at the elbow, modelled with the forearm's end on hand_l's zero.
##                    The game bends the elbow to keep it there as the wheel turns.
##   head             its zero is where the eyes are. The view from the driver's seat
##                    (V while driving) is from that point, and does not draw the head.
## The steering is shared in sixteen steps (`steer_seen`), so everybody sees the same
## hands, and the same front wheels, turn.
##
## Who moves it. The host runs every vehicle's physics and its word is final. For
## everyone else a vehicle is a body that glides to where the host says it is, with one
## exception: the car a guest is driving. That one is simulated on the guest's machine
## too, from the guest's own controls, so it answers at once instead of after a trip to
## the host and back. Each step's controls go to the host with a number. The host's
## replies carry its own count of steps and the number of the controls that step used.
## Controls reach the host in bunches (two in one step, none in the next), so the guest
## does not trust any one reply's pairing: it takes the usual gap between the two counts
## over the last half second, and compares the host's car after its step T with its own
## car after its step T + that gap. It moves itself part of the way to agree (all the
## way, at once, if they are far apart). Nothing the guest says about where the car is
## ever reaches the host: only the controls do.
## Things the host's car shoves aside (people, light props) the guest's copy drives
## through; the host's answer then slows it as much as the shove really did.
## Net.predict = false switches this off (the old way), for comparing.

const NetBody := preload("res://core/net_body.gd")
const Look := preload("res://core/look.gd")
const Figure := preload("res://core/figure.gd")

var def_id := ""
var driver_id := 0                 # peer id of the driver, 0 = empty. Shared with everyone.
var autopilot := false             # the game is driving (traffic, police, tests), not a player. Set by the host, shared with everyone.
var lights_on := false            # headlights and tail lights. Set by the host, shared with everyone.
var wrecked := false              # out of health: will not drive again. Shared with everyone.
var radio := "?"                  # the station its radio is on: a station id, "" = off, "?" = never switched on. Set by the host, shared with everyone (core/radio.gd).
var has_radio := true             # "radio": false in the vehicle's file = it has none
var health := 300.0
var shot_through := 0.35          # share of a shot's damage that reaches the driver ("shot_through")
var body_size := Vector3(1.8, 0.7, 4.2)

var engine_power := 3000.0
var brake_power := 40.0
var max_steer := 0.5

var in_throttle := 0.0
var in_steer := 0.0
var in_brake := 0.0
var in_pitch := 0.0               # aircraft: +1 pulls the nose up, -1 pushes it down
var chase := 7.0                  # how far behind it the driver's camera sits ("chase_distance"; a wide aircraft wants more)

# An aircraft is a vehicle whose file has "flight" (see _fly). Everything else here is the same
# for it: wheels, a driver, damage, sound, who moves it.
var fly: Dictionary = {}          # "flight" from the vehicle's file; empty for something that does not fly
var air_seen := Vector3.ZERO      # aircraft: the throttle, pitch and roll in use, in quarters. Set by the host, shared with everyone (so all see the propeller and the flaps move)
var flight := {"airspeed": 0.0, "aoa": 0.0, "slip": 0.0, "lift": 0.0, "stalled": false}      # aircraft: the last step's sums, for the HUD and the tests
var _want_pitch := 0.0            # guest: the pitch asked for
var _air_parts: Dictionary = {}   # aircraft: part name -> [the part, how it sits at rest]
var _prop_speed := 0.0
var _prop_angle := 0.0
var _blades: Array = []           # aircraft: [mesh, surface] of each propeller blade
var _blur: MeshInstance3D         # ...and the disc shown in their place while it turns fast
var _blade_gone: Material
var _blurred := false

var figure: Node3D                # the modelled body in parts, if the data file names one ("figure": "base:sedan")
var lost := ""                    # parts that have come off, comma separated. Set by the host, shared with everyone.
var crash_from := 3.5             # a knock that changes the speed by more than this (m/s) does damage
var crash_damage := 12.0          # damage per m/s over that

var _lost_shown := ""
var _wear: Dictionary = {}        # damage taken per part (host only)
var _wheels: Dictionary = {}      # part name -> its VehicleWheel3D
var _steered: Array = []          # the wheels that steer
var _last_vel := Vector3.ZERO
var _last_dv := 0.0
var _bumped := 0                  # physics frames since something touched the body
var _bumped_by := 0
var _age := 0
var _beam: SpotLight3D
var _lamp_mats: Array = []
var _lights_shown := false
var _body_mats: Array = []
var _wreck_shown := false
var _driver: Node3D               # who is seen at the wheel (see "driver" above)
var _driver_for := -1             # who that was made for: a player's id, 0 for the game driving, -1 for nobody
var _driver_def: Dictionary = {}
var steer_seen := 0               # the steering, -8 (full right) to 8 (full left). Shared with everyone.
var horn := false                 # the horn is sounding. Shared with everyone.
var sound_set := ""               # "mod:file" of the sound set (core/car_sound.gd); "" = the first there is
var sound_pitch := 1.0            # the engine, against the recording
var horn_pitch := 1.0
var _horn_wish: Array = []        # a guest's own horn, heard before the host says so: [on, until (ms)]
var _horn_off := 0                # host: when (ms) a horn the game is sounding stops
var _wheel_part: Node3D           # the driver model's steering wheel, if it has one
var _wheel_rest := Basis()
var _wheel_turn := 1.31           # how far it turns at full lock, in radians
var _wheel_shown := 99.0          # the angle the wheel and arms were last put at
var _head_part: Node3D
var _arms: Array = []             # one per arm the model has: see _show_driver
var arm_spare := 9.0              # tests: the least reach an arm has had to spare, m (below 0: a hand it could not get to)
var _mod_dir := ""
var _pick := 0                    # a number that is the same for this vehicle on every machine

# --- a guest driving (see "Who moves it" above) ---
const PULL := 0.2                 # share of a disagreement with the host put right on each of its replies
const SNAP := 3.0                 # metres apart at which the guest's car simply jumps to where the host has it
const LIGHT := 250.0              # props lighter than this (kg) a guest's own car drives through; the host's car shoves them
var net_seq := 0                  # host: the number of the driver's controls that the step behind the shared position used. Shared.
var net_tick := 0                 # host: how many steps it has run with a guest driving, at that same moment. Shared.
var net_vel := Vector3.ZERO       # host: speed and spin at that moment. Shared, and only filled in while a guest drives.
var net_spin := Vector3.ZERO
var predicting := false           # this machine is a guest and its own player is driving this
var predict_stats := {"steps": 0, "replies": 0, "matched": 0, "pulls": 0, "snaps": 0, "worst": 0.0, "last": 0.0, "sum": 0.0}
var _want := Vector3.ZERO         # guest: the controls asked for (throttle, steer, brake)
var _want_fresh := false
var _seq := 0                     # guest: number of the last controls sent
var _in_seq := 0                  # host: number of the last controls received
var _used_seq := 0                # host: the number the last physics step used
var _lead: Array = []             # guest: the last replies' (controls number - host step count)
var _gap := 0                     # guest: the usual value of that
var _history: Array = []          # guest: [number, position, rotation, speed, spin] after each step
var _seen_seq := -1
var _outbox: Array = []           # testing a slow network: [when to send (ms), controls]
var _inbox: Array = []            # ...and [when to believe it (ms), the host's reply]
var _told: Array = []
var _excepted: Array = []         # bodies the guest's car is not stopped by while it is predicted
var _except_in := 0


func setup(def: Dictionary, data: Dictionary) -> void:
	def_id = def["id"]
	name = def_id.get_slice(":", 1)
	add_to_group("vehicles")
	has_radio = bool(def.get("radio", true))
	if not has_radio:
		radio = ""
	mass = float(def.get("mass", 1100.0))
	engine_power = float(def.get("engine_force", 3000.0))
	brake_power = float(def.get("brake", 40.0))
	max_steer = float(def.get("max_steer", 0.5))
	health = float(def.get("health", 300.0))
	shot_through = float(def.get("shot_through", 0.35))
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector3(0, 0.3, 0)
	fly = def.get("flight", {})
	if not fly.is_empty():
		center_of_mass = _v3(fly.get("center_of_mass"), Vector3(0, 0.9, 0.1))
		# How hard it is to turn about its left, up and forward axes (kg m2 for each kg): given
		# here rather than left to the shapes, because _fly's sums count on them.
		inertia = _v3(fly.get("inertia"), Vector3(2.0, 3.0, 1.5)) * mass
		# The engine's own damping (a tenth of its speed a second, which a car's engine does
		# not notice) is a brake of 2,700 N on this at take-off speed. _fly does the air's work.
		linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
		linear_damp = 0.0
		angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
		angular_damp = 0.0

	crash_from = float(def.get("crash_from", 3.5))
	crash_damage = float(def.get("crash_damage", 12.0))
	sound_set = str(def.get("sounds", ""))
	sound_pitch = float(def.get("sound_pitch", 1.0))
	chase = float(def.get("chase_distance", 7.0))
	horn_pitch = float(def.get("horn_pitch", 1.0))
	_driver_def = def.get("driver", {})
	_mod_dir = str(def.get("mod_dir", ""))
	var made_at: Vector3 = data.get("xform", Transform3D.IDENTITY).origin
	_pick = absi(int(made_at.x * 7.0 + made_at.z * 13.0))
	var color := Color.from_string(str(data.get("color", def.get("color", "#a02c2c"))), Color.RED)
	body_size = _v3(def.get("body"), Vector3(1.8, 0.7, 4.2))
	var cabin_size := _v3(def.get("cabin"), Vector3(1.6, 0.6, 2.0))
	var roof_color := Color.from_string(str(def.get("roof_color", def.get("cabin_color", ""))), color)
	# The body you see: a model in parts if the data file names a figure, else two boxes.
	# Either way the body you bump into is two boxes.
	figure = Figure.new()
	if def.has("figure") and figure.build(str(def["figure"]), {"paint": color, "roof": roof_color, "glass": Color.from_string(str(def.get("glass_color", "#8fb4c858")), Color(0.56, 0.7, 0.78, 0.5))}):
		add_child(figure)
		for role in ["paint", "roof"]:
			if figure.roles.has(role):
				_body_mats.append(figure.roles[role])
	else:
		figure.free()
		figure = null
	_add_box(body_size, Vector3(0, 0.25 + body_size.y * 0.5, 0), color, true, figure == null)
	# "cabin_at": how far forward of the middle the cabin sits (a pickup's is well forward).
	_add_box(cabin_size, Vector3(0, 0.25 + body_size.y + cabin_size.y * 0.5, float(def.get("cabin_at", -0.2))), roof_color if def.has("roof_color") or def.has("cabin_color") else color.darkened(0.45), true, figure == null)
	# "solid": more boxes to bump into, for shapes two boxes cannot make (the walls of a load bed):
	# [{"size": [x, y, z], "pos": [x, y, z]}], measured like the model, front towards +Z.
	for extra in def.get("solid", []):
		_add_box(_v3(extra.get("size"), Vector3.ONE * 0.2), _v3(extra.get("pos"), Vector3.ZERO), color, true, figure == null)
	for l in def.get("lights", []):
		var lamp := MeshInstance3D.new()
		var lamp_mesh := BoxMesh.new()
		lamp_mesh.size = _v3(l.get("size"), Vector3(0.3, 0.1, 0.2))
		lamp.mesh = lamp_mesh
		lamp.position = _v3(l.get("pos"), Vector3(0, 1.6, 0))
		lamp.material_override = Look.mat(l.get("color", "#ffffff"), {"glow": l.get("color", "#ffffff")})
		add_child(lamp)

	# Headlights at the front (+Z), tail lights at the back. "headlights": false leaves them off.
	if def.get("headlights", true):
		var y := 0.25 + body_size.y * 0.62
		var x := body_size.x * 0.5 - 0.32
		if figure:                    # the model has its own lamps: they glow by role
			for lamp in [["headlight", Color(1.0, 0.95, 0.8)], ["taillight", Color(0.9, 0.08, 0.05)]]:
				if figure.roles.has(lamp[0]):
					Look.glow(figure.roles[lamp[0]], lights_on, lamp[1], 2.5)
					_lamp_mats.append(figure.roles[lamp[0]])
		else:
			for side in [-1.0, 1.0]:
				_add_lamp(Vector3(side * x, y, body_size.z * 0.5), Color(1.0, 0.95, 0.8))
				_add_lamp(Vector3(side * x, y, -body_size.z * 0.5), Color(0.9, 0.08, 0.05))
		_beam = SpotLight3D.new()
		_beam.position = Vector3(0, y, body_size.z * 0.5 + 0.1)
		_beam.rotation = Vector3(deg_to_rad(-6.0), PI, 0)       # a spot light shines along -Z; turn it to face forward
		_beam.spot_range = float(def.get("headlight_range", 30.0))
		_beam.spot_angle = 34.0
		_beam.light_energy = 4.0
		_beam.light_color = Color(1.0, 0.95, 0.82)
		_beam.visible = false
		add_child(_beam)

	var radius := float(def.get("wheel_radius", 0.34))
	var half_track := float(def.get("track", 1.5)) * 0.5
	var half_base := float(def.get("wheel_base", 2.6)) * 0.5
	# For a shape that is not a car's (an aircraft's three wheels): "front_track" (0 = both
	# front wheels in one place, a nose wheel), "front_z" and "rear_z" (how far ahead of the
	# middle each axle is), "wheel_y" (the height of the wheels' mounts), "front_wheel_radius".
	var front_half_track := float(def.get("front_track", half_track * 2.0)) * 0.5
	var front_z := float(def.get("front_z", half_base))
	var rear_z := float(def.get("rear_z", -half_base))
	for side in [-1.0, 1.0]:
		for end in [-1.0, 1.0]:
			var w := VehicleWheel3D.new()
			w.position = Vector3(side * (front_half_track if end > 0.0 else half_track), float(def.get("wheel_y", 0.45)), front_z if end > 0.0 else rear_z)
			w.wheel_radius = float(def.get("front_wheel_radius", radius)) if end > 0.0 else radius
			w.wheel_rest_length = 0.15
			w.suspension_travel = 0.2
			w.suspension_stiffness = float(def.get("suspension_stiffness", 45.0))
			w.damping_compression = 3.5
			w.damping_relaxation = 4.2
			w.wheel_friction_slip = float(def.get("grip", 2.6))
			w.use_as_steering = end > 0.0
			if end > 0.0:
				_steered.append(w)
			w.use_as_traction = end < 0.0
			# The model's wheel rides on the physics wheel, so it follows the suspension and steering.
			var modelled := ""
			if figure:
				for part_name in figure.def.get("wheels", {}):
					var where: Array = figure.def["wheels"][part_name]
					if float(where[0]) == side and float(where[1]) == end and figure.parts.has(part_name):
						modelled = part_name
			if modelled != "":
				var mesh: Node3D = figure.parts[modelled]
				mesh.get_parent().remove_child(mesh)
				mesh.transform = Transform3D.IDENTITY
				w.add_child(mesh)
				_wheels[modelled] = w
			elif figure == null:          # (a model that has no wheel here shows none: a nose wheel is two wheels in one place)
				var tyre := MeshInstance3D.new()
				var cyl := CylinderMesh.new()
				cyl.top_radius = radius
				cyl.bottom_radius = radius
				cyl.height = 0.22
				cyl.radial_segments = 10
				tyre.mesh = cyl
				tyre.rotation.z = PI * 0.5
				tyre.material_override = Look.mat(Color(0.08, 0.08, 0.08))
				w.add_child(tyre)
			add_child(w)

	if figure and not fly.is_empty():
		for part_name in ["propeller", "elevator", "rudder", "aileron_l", "aileron_r"]:
			if figure.parts.has(part_name):
				_air_parts[part_name] = [figure.parts[part_name], figure.parts[part_name].transform]
		# A propeller turning fast is a blur, not two blades: the blades (the model's "prop"
		# role) are swapped for a faint disc while it is. The disc goes where the propeller goes.
		if _air_parts.has("propeller") and figure.roles.has("prop"):
			var hub: Node3D = _air_parts["propeller"][0]
			var reach := 0.3
			for mi: MeshInstance3D in hub.find_children("*", "MeshInstance3D", true, false) + ([hub] if hub is MeshInstance3D else []):
				for i in mi.mesh.get_surface_count() if mi.mesh else 0:
					if mi.get_surface_override_material(i) == figure.roles["prop"]:
						_blades.append([mi, i])
						var box: AABB = mi.mesh.get_aabb()
						reach = maxf(reach, maxf(maxf(absf(box.position.x), absf(box.end.x)), maxf(absf(box.position.y), absf(box.end.y))))
			if not _blades.is_empty():
				_blur = MeshInstance3D.new()
				_blur.name = "PropellerBlur"
				var disc := CylinderMesh.new()
				disc.top_radius = reach
				disc.bottom_radius = reach
				disc.height = 0.012
				disc.radial_segments = 20
				disc.rings = 0
				_blur.mesh = disc
				_blur.rotation.x = PI * 0.5            # the disc faces along the aircraft
				_blur.material_override = Look.mat(Color(0.12, 0.12, 0.13, 0.2), {"snap": false})
				_blur.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				_blur.visible = false
				hub.add_child(_blur)
				_blade_gone = Look.mat(Color(0, 0, 0, 0))

	transform = data.get("xform", Transform3D.IDENTITY)
	var nb := NetBody.new()
	var shared: Array = [".:driver_id", ".:autopilot", ".:lights_on", ".:wrecked", ".:lost", ".:radio", ".:steer_seen", ".:horn", ".:net_seq", ".:net_tick", ".:net_vel", ".:net_spin"]
	if not fly.is_empty():
		shared.append(".:air_seen")
	nb.attach(self, shared)
	nb.prime()


func _ready() -> void:
	# On the host, other players' bodies arrive a moment late over the network. Cars ignore
	# them physically; being hit is handled in core/combat.gd, which throws the player clear.
	if multiplayer.is_server():
		for p in get_tree().current_scene.players.get_children():
			if not p.is_multiplayer_authority():
				add_collision_exception_with(p)
		contact_monitor = true          # so a crash can be told from hard braking
		max_contacts_reported = 4
		body_entered.connect(_on_touched)
	if lost != "":                      # arrived already missing something
		_show_lost(true)


func _on_touched(other: Node) -> void:
	_bumped = 3
	var their_driver = other.get("driver_id")
	_bumped_by = int(their_driver) if their_driver else 0


## Make the body match `lost`. Quiet = no flying pieces (someone who joined afterwards).
func _show_lost(quiet: bool) -> void:
	_lost_shown = lost
	if figure == null:
		return
	figure.set_lost(Array(lost.split(",", false)), quiet)
	if _beam:                           # each headlight shot out dims the beam
		var lamps := 0
		for part_name in ["headlight_l", "headlight_r"]:
			if figure.parts.has(part_name):
				lamps += 1
		_beam.light_energy = 2.0 * lamps


func _add_lamp(at: Vector3, color: Color) -> void:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.38, 0.16, 0.06)
	mi.mesh = bm
	mi.position = at
	var m := Look.mat(color.darkened(0.35), {"glow": color, "glow_on": lights_on})
	mi.material_override = m
	_lamp_mats.append(m)
	add_child(mi)


func _process(_delta: float) -> void:
	if lost != _lost_shown:
		_show_lost(false)
	if lights_on != _lights_shown:
		_lights_shown = lights_on
		for m in _lamp_mats:
			Look.glow(m, lights_on)
		if _beam:
			_beam.visible = lights_on
	var at_wheel := driver_id if driver_id != 0 else (0 if autopilot else -1)
	if at_wheel != _driver_for:
		_show_driver(at_wheel)
	if is_instance_valid(_driver):
		if _driver_for > 0:
			# The player driving, looking out through their own eyes, does not see their own
			# head (or, if the model is all one piece, any of themselves).
			var player: Node = get_tree().current_scene.players.get_node_or_null(str(_driver_for))
			var from_seat: bool = player != null and player.get("is_local") == true and player.get("first_person") == true
			if _head_part:
				_head_part.visible = not from_seat
			else:
				_driver.visible = not from_seat
		_pose_driver()
	if freeze and not _steered.is_empty():
		# A copy that only glides to where the host says: while it stands still nothing
		# turns its front wheels, so do it here. A wheel that has rolled is turned about
		# the car's up axis from wherever it is: its heading is read from its axle, which
		# rolling does not move. (Setting its "rotation.y" would flip a wheel that has
		# rolled past a quarter turn.)
		for w: VehicleWheel3D in _steered:
			var off := wrapf(steering - _heading_of(w), -PI, PI)
			if absf(off) > 0.002:
				w.basis = Basis(Vector3.UP, off) * w.basis
	if not _air_parts.is_empty():
		_show_air(_delta)
	if wrecked and not _wreck_shown:
		_wreck_shown = true
		for m in _body_mats:              # burnt out
			Look.tint(m, Look.color_of(m).lerp(Color(0.05, 0.05, 0.05), 0.85))
			m.set_shader_parameter("rough", 1.0)
		_add_smoke()


## Put the right person at the wheel, or nobody. who: a player's id, 0 for the game
## driving, -1 for nobody.
func _show_driver(who: int) -> void:
	var colors: Dictionary = {}
	if who > 0:
		# A player: the colours of that player's own body. (It may not have arrived on this
		# machine yet: then try again next frame.)
		var player: Node = get_tree().current_scene.players.get_node_or_null(str(who))
		if player == null:
			return
		var theirs: Node3D = player.get("figure")
		if theirs != null:
			for role in theirs.roles:
				colors[role] = Look.color_of(theirs.roles[role])
	elif who == 0:
		# Traffic: picked from a character's lists, by this vehicle's own number.
		var npc: Dictionary = Mods.defs.get(str(_driver_def.get("looks", "")), {})
		var shirts: Array = npc.get("colors", [])
		if shirts.size() > 0:
			colors["shirt"] = Color.from_string(str(shirts[_pick % shirts.size()]), Color.GRAY)
		var looks: Dictionary = npc.get("looks", {})
		for role in looks:
			if looks[role].size() > 0:
				colors[role] = Color.from_string(str(looks[role][Figure.number_for(_pick, str(role)) % looks[role].size()]), Color.GRAY)
		var fixed: Dictionary = _driver_def.get("colors", {})
		for role in fixed:
			colors[role] = Color.from_string(str(fixed[role]), Color.GRAY)
	_driver_for = who
	if is_instance_valid(_driver):
		_driver.queue_free()
	_driver = null
	if who < 0 or not _driver_def.has("model"):
		return
	_driver = Mods.model(_mod_dir.path_join(str(_driver_def["model"])))
	if _driver == null:
		return
	_driver.name = "Driver"
	Look.convert(_driver, colors, true)       # (shared: every driver in the same colours uses the same materials)
	for mi in _driver.find_children("*", "GeometryInstance3D", true, false):
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = 140.0        # further off than this a driver is a few dots behind glass
	_driver.position = _v3(_driver_def.get("seat"), Vector3(0.38, 0.95, 0.3))
	add_child(_driver)
	# The parts the game moves, if the model has them.
	_wheel_part = _driver.get_node_or_null("wheel")
	_head_part = _driver.get_node_or_null("head")
	_wheel_turn = deg_to_rad(float(_driver_def.get("wheel_turn", 75.0)))
	_wheel_shown = 99.0
	_arms.clear()
	if _wheel_part:
		_wheel_rest = _wheel_part.basis
		for tag in ["l", "r"]:
			var upper: Node3D = _driver.get_node_or_null("upper_" + tag)
			var fore: Node3D = _driver.get_node_or_null("fore_" + tag)
			var hand: Node3D = _wheel_part.get_node_or_null("hand_" + tag)
			if upper == null or fore == null or hand == null:
				continue
			var grip: Vector3 = _wheel_part.transform * hand.position
			_arms.append({
				"upper": upper, "fore": fore, "hand": hand,
				"shoulder": upper.position,
				"upper_len": upper.position.distance_to(fore.position),
				"fore_len": fore.position.distance_to(grip),
				"upper_way": (fore.position - upper.position).normalized(),     # as modelled
				"fore_way": (grip - fore.position).normalized(),
				"upper_rest": upper.basis, "fore_rest": fore.basis,
				"bend": fore.position - upper.position,                          # the side the elbow sticks out on
			})


## Someone is taking this vehicle from the driver the game shows at its wheel: that
## driver lands on the road beside their door, the same person in the same colours, goes
## down, gets up and runs. Host only. Returns the person, or null if the vehicle file
## names nobody ("driver" with "looks": a character in npcs/). Mods hear of it as the
## hook "driver_put_out" {vehicle, driver, by}.
func put_out_driver(by: int = 0) -> Node:
	var main: Node = get_tree().current_scene
	var looks := str(_driver_def.get("looks", ""))
	if not multiplayer.is_server() or not Mods.defs.has(looks):
		return null
	# Beside the driver's door if there is room; else the other side; else further back.
	var seat := _v3(_driver_def.get("seat"), Vector3(0.38, 0.95, 0.3))
	var side := 1.0 if seat.x >= 0.0 else -1.0
	var out_by: float = body_size.x * 0.5 + 0.75
	var spots: Array = [Vector3(side * out_by, 0, seat.z), Vector3(-side * out_by, 0, seat.z), Vector3(side * out_by, 0, seat.z - 1.6), Vector3(-side * out_by, 0, seat.z - 1.6)]
	var ball := SphereShape3D.new()
	ball.radius = 0.4
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = ball
	query.exclude = [get_rid()]
	var chosen: Vector3 = spots[0]
	var at := Vector3.ZERO
	for spot: Vector3 in spots:
		var flat: Vector3 = global_transform * spot
		at = main.ground(Vector3(flat.x, 0.95, flat.z))
		query.transform = Transform3D(Basis(), at + Vector3.UP * 0.25)
		query.exclude = [get_rid()] + main.players.get_children().map(func(p): return p.get_rid())     # (whoever is getting in is about to be inside)
		if get_world_3d().direct_space_state.intersect_shape(query, 1).is_empty():
			chosen = spot
			break
	var flat_chosen: Vector3 = global_transform * chosen
	at = main.ground(Vector3(flat_chosen.x, 0.95, flat_chosen.z))
	var away: Vector3 = (global_basis.x * signf(chosen.x)) * Vector3(1, 0, 1)
	away = away.normalized() if away.length() > 0.01 else Vector3.RIGHT
	var data := {"id": looks, "xform": Transform3D(Basis(Vector3.UP, atan2(away.x, away.z)), at), "pick": _pick, "transient": true}
	if not _driver_def.get("colors", {}).is_empty():
		data["colors"] = _driver_def["colors"]
	var person: Node = main.spawn_entity(data)
	if person == null:
		return null
	if person.has_method("thrown"):
		person.thrown(global_position, away * 2.4 + Vector3.UP * 1.2 + linear_velocity * Vector3(1, 0, 1) * 0.5)
	Hooks.emit("driver_put_out", {"vehicle": self, "driver": person, "by": by})
	return person


## Which way a wheel is steered, in radians (more than 0: left), whatever it has rolled.
func _heading_of(w: Node3D) -> float:
	return atan2(-w.basis.x.z, w.basis.x.x)


## For tests: the heading of the first steered wheel.
func front_wheel_heading() -> float:
	return _heading_of(_steered[0]) if not _steered.is_empty() else 0.0


## Where the driver's eyes are, in the vehicle's own space.
func eye_point() -> Vector3:
	var seat := _v3(_driver_def.get("seat"), Vector3(0.38, 0.95, 0.3))
	if _head_part:
		return seat + _head_part.position
	return seat + _v3(_driver_def.get("eye"), Vector3(0.0, 0.42, 0.1))


## Turn the steering wheel to match the steering, and keep the hands' arms on it.
func _pose_driver() -> void:
	if _wheel_part == null:
		return
	var angle := clampf(steering / maxf(max_steer, 0.01), -1.0, 1.0) * _wheel_turn
	if absf(angle - _wheel_shown) < 0.004:
		return
	_wheel_shown = angle
	_wheel_part.basis = _wheel_rest * Basis(Vector3.UP, angle)
	for arm: Dictionary in _arms:
		# Shoulder and hand are given; the two lengths are fixed; that leaves a ring the
		# elbow can be on. Take the point of it on the side the model's elbow was.
		var shoulder: Vector3 = arm["shoulder"]
		var to: Vector3 = _wheel_part.transform * arm["hand"].position - shoulder
		var l1: float = arm["upper_len"]
		var l2: float = arm["fore_len"]
		arm_spare = minf(arm_spare, l1 + l2 - to.length())
		var d := clampf(to.length(), absf(l1 - l2) + 0.002, l1 + l2 - 0.002)
		var way := to.normalized()
		var along := (l1 * l1 - l2 * l2 + d * d) / (2.0 * d)
		var out: Vector3 = arm["bend"] - way * arm["bend"].dot(way)
		out = out.normalized() if out.length() > 0.001 else Vector3.DOWN
		var elbow := shoulder + way * along + out * sqrt(maxf(l1 * l1 - along * along, 0.0))
		var wrist := shoulder + way * d
		arm["upper"].basis = Basis(Quaternion(arm["upper_way"], (elbow - shoulder).normalized())) * arm["upper_rest"]
		arm["fore"].position = elbow
		arm["fore"].basis = Basis(Quaternion(arm["fore_way"], (wrist - elbow).normalized())) * arm["fore_rest"]


## For tests: how the steering wheel and the arms stand. Lengths in metres, in the
## driver model's own space.
func wheel_seen() -> Dictionary:
	var out := {"has_wheel": _wheel_part != null, "arms": _arms.size(), "angle": _wheel_shown, "top": Vector3.ZERO, "off_hand": 0.0, "off_length": 0.0, "spare": arm_spare}
	if _wheel_part == null:
		return out
	# The point of the rim that is at the top when driving straight: which way has it gone?
	out["top"] = _wheel_part.transform * Vector3(0, 0, 0.15) - _wheel_part.position
	for arm: Dictionary in _arms:
		var grip: Vector3 = _wheel_part.transform * arm["hand"].position
		var elbow: Vector3 = arm["fore"].position
		var wrist: Vector3 = elbow + arm["fore"].basis * arm["fore_rest"].inverse() * arm["fore_way"] * arm["fore_len"]
		out["off_hand"] = maxf(out["off_hand"], wrist.distance_to(grip))
		out["off_length"] = maxf(out["off_length"], absf(elbow.distance_to(arm["shoulder"]) - arm["upper_len"]))
	return out


## For tests: turn the wheel from lock to lock and back to where it was, and say the
## worst the arms did on the way.
func wheel_sweep() -> Dictionary:
	var worst := {"steps": 0, "off_hand": 0.0, "off_length": 0.0, "spare": 9.0}
	var keep := steering
	for i in 41:
		steering = (i - 20) / 20.0 * max_steer
		_pose_driver()
		var seen := wheel_seen()
		worst["steps"] += 1
		worst["off_hand"] = maxf(worst["off_hand"], seen["off_hand"])
		worst["off_length"] = maxf(worst["off_length"], seen["off_length"])
		worst["spare"] = minf(worst["spare"], seen["spare"])
	steering = keep
	_pose_driver()
	return worst


## For tests: who is seen at the wheel (-1 nobody, 0 the game, or a player's id) and in which colours.
func driver_seen() -> Dictionary:
	var out := {"who": _driver_for if is_instance_valid(_driver) else -1, "colors": {}}
	if is_instance_valid(_driver):
		for mi in _driver.find_children("*", "MeshInstance3D", true, false):
			for i in mi.mesh.get_surface_count():
				var src: Material = mi.mesh.surface_get_material(i)
				var m := mi.get_surface_override_material(i) as ShaderMaterial
				if src and m:
					out["colors"][str(src.resource_name)] = Look.color_of(m).to_html(false)
	return out


## Something hurt this vehicle. A hit that lands somewhere (info "at") lands on a part:
## panels and glass soak up some of it, and a part that takes enough comes off.
## Out of health, it is a wreck: the engine is dead for good. Wrecks still lose parts.
func hurt(amount: float, by: int, info: Dictionary) -> void:
	if figure and (info.has("at") or info.has("part")):
		var can_sever: bool = bool(Rules.get_value("base:vehicle_damage", true)) and bool(info.get("sever", true))
		var r: Dictionary = figure.hit_part(str(info["part"]), amount, _wear, can_sever) if info.has("part") else figure.hit(info["at"], amount, _wear, can_sever)
		amount = r["amount"]
		if r["severed"] != "":
			lost = r["severed"] if lost == "" else lost + "," + r["severed"]
			_show_lost(false)          # at once, so the next hit finds it gone
			_part_gone(r["severed"])
			Hooks.emit("vehicle_part_lost", {"vehicle": self, "part": r["severed"], "by": by})
	if wrecked:
		return
	health -= amount
	if health <= 0.0:
		wrecked = true
		Hooks.emit("vehicle_wrecked", {"vehicle": self, "by": by})


## Host only: what losing a part does to the driving.
func _part_gone(part_name: String) -> void:
	var w: VehicleWheel3D = _wheels.get(part_name)
	if w:                               # running on the bare hub: no drive, no grip, that corner sags
		w.use_as_traction = false
		w.wheel_friction_slip = 0.5
		w.wheel_rest_length = 0.02
		w.wheel_radius = maxf(0.14, w.wheel_radius * 0.5)


## Host only: a knock hard enough to change the speed sharply damages whatever part took it.
func _crash(dv: Vector3) -> void:
	var damage := (dv.length() - crash_from) * crash_damage
	if damage <= 0.0:
		return
	# The push came from the side opposite to the change in speed: hit a wall nose first and
	# the car is shoved backwards, so the damage is at the nose.
	var local: Vector3 = global_basis.inverse() * (-dv.normalized())
	var half := body_size * 0.5
	var reach: float = minf(half.x / maxf(0.001, absf(local.x)), half.z / maxf(0.001, absf(local.z)))
	var at: Vector3 = global_transform * (Vector3(local.x, 0, local.z) * reach + Vector3(0, 0.45, 0))
	var side := ("front" if local.z > 0.0 else "back") if absf(local.z) * half.x > absf(local.x) * half.z else ("left" if local.x > 0.0 else "right")
	damage *= float(Rules.get_value("base:damage", 1.0))
	Hooks.emit("vehicle_crashed", {"vehicle": self, "speed": dv.length(), "damage": damage, "side": side, "by": _bumped_by})
	# The blow works through the parts on that side in the order the data file lists them
	# (bumper, lamps, bonnet): each takes what it can stand and comes off, the rest carries on.
	# A light knock stops at the bumper; a hard one strips the nose. What is left over reaches the body.
	if figure:
		for part_name in figure.def.get("crash", {}).get(side, []):
			if damage <= 0.0:
				break
			if not figure.parts.has(part_name):
				continue
			var stands: float = float(figure.def.get("parts", {}).get(part_name, {}).get("health", 0.0)) - float(_wear.get(part_name, 0.0))
			var blow := minf(damage, maxf(stands, 1.0))
			hurt(blow, _bumped_by, {"part": part_name, "crash": true})
			damage -= blow
	if damage > 0.0:
		hurt(damage, _bumped_by, {"at": at, "crash": true})


func _add_smoke() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var smoke := CPUParticles3D.new()
	smoke.position = Vector3(0, 1.0, 1.2)
	smoke.amount = 20
	smoke.lifetime = 2.6
	smoke.local_coords = false
	var puff := SphereMesh.new()
	puff.radius = 0.3
	puff.height = 0.6
	puff.radial_segments = 6
	puff.rings = 3
	var soot := StandardMaterial3D.new()
	soot.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	soot.albedo_color = Color(0.09, 0.09, 0.09, 0.55)
	soot.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	puff.material = soot
	smoke.mesh = puff
	smoke.direction = Vector3.UP
	smoke.spread = 12.0
	smoke.gravity = Vector3(0, 0.6, 0)
	smoke.initial_velocity_min = 1.0
	smoke.initial_velocity_max = 2.0
	smoke.scale_amount_min = 0.6
	smoke.scale_amount_max = 1.7
	add_child(smoke)


func _add_box(size: Vector3, at: Vector3, color: Color, solid: bool, shown: bool = true) -> void:
	if shown:
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = size
		mi.mesh = bm
		mi.position = at
		var m := Look.mat(color, {"rough": 0.5})
		mi.material_override = m
		_body_mats.append(m)
		add_child(mi)
	if solid:
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = size
		cs.shape = bs
		cs.position = at
		add_child(cs)


func _physics_process(delta: float) -> void:
	if not multiplayer.is_server():
		_guest_step(delta)
		return
	if driver_id > 1:                 # a guest is driving: say which of its controls this position is the result of
		net_seq = _used_seq
		net_vel = linear_velocity
		net_spin = angular_velocity
		_used_seq = _in_seq
		net_tick += 1
	# Crashes: a sharp change of speed in the frames just after something touched the body.
	var dv := linear_velocity - _last_vel
	_last_vel = linear_velocity
	_age += 1
	if _bumped > 0:
		_bumped -= 1
		if _age > 30 and maxf(dv.length(), _last_dv) > crash_from:
			_bumped = 0
			_crash(dv)
	_last_dv = dv.length()
	# Lights are on when someone is driving and it is dark.
	var hour := float(Rules.get_value("base:time_of_day", 13.0))
	lights_on = (driver_id != 0 or autopilot) and (hour < 6.5 or hour >= 17.5) and not wrecked
	if horn and ((_horn_off > 0 and Time.get_ticks_msec() >= _horn_off) or wrecked or (driver_id == 0 and not autopilot)):
		horn = false
		_horn_off = 0
	if (driver_id == 0 and not autopilot) or wrecked:
		engine_force = 0.0
		brake = brake_power * 0.25
		steering = move_toward(steering, 0.0, delta * 2.5)
		steer_seen = roundi(steering / maxf(max_steer, 0.01) * 8.0)
		if not fly.is_empty():            # nobody flying it: the air still holds it up, or does not
			air_seen = Vector3.ZERO
			_fly(0.0, 0.0, 0.0)
		return
	engine_force = in_throttle * engine_power * float(Rules.get_value("base:vehicle_power", 1.0))
	brake = in_brake * brake_power
	steering = move_toward(steering, in_steer * max_steer, delta * 2.5)
	steer_seen = roundi(steering / maxf(max_steer, 0.01) * 8.0)
	if not fly.is_empty():
		# An aircraft's wheels are not driven: the propeller pulls it. Throttle back is the wheel brakes.
		engine_force = 0.0
		brake = maxf(in_brake, -in_throttle) * brake_power
		air_seen = Vector3(roundf(in_throttle * 4.0), roundf(in_pitch * 4.0), roundf(in_steer * 4.0))
		_fly(maxf(in_throttle, 0.0), in_pitch, in_steer)


## The air on an aircraft, every physics step (on the host, and on a guest for the one it is
## flying): the propeller's pull, the wing's lift, drag, and the turning that the controls
## and the tail do. A vehicle file's "flight" gives the numbers (all optional but the first three):
##   "flight": { "stall_speed": 25,     m/s: below this the wing cannot carry the weight
##               "top_speed": 60,       m/s: level, at full throttle
##               "thrust": 4000,        newtons at a standstill; it falls to 40% of that at top speed
##               "lift_level": 0.35, "lift_slope": 5.0, "lift_max": 1.5,
##                                      the wing: lift with the nose on the airflow, how fast it
##                                      grows per radian the nose is raised, and the most there
##                                      is (at stall_speed, lift_max just carries the weight;
##                                      raise the nose further and the wing stalls)
##               "trim": 0.01,          radians the nose rides above the airflow with hands off
##               "induced": 0.08, "side_drag": 6.0, "flat_drag": 24.0,
##               "pitch": [2.2, 10, 3.0], "roll": [3.5, 1.2, 3.0], "yaw": [0.6, 6, 2.5],
##                                      for each: how hard the control turns it (rad/s2), how
##                                      hard the tail (for roll, the wing) puts it straight,
##                                      and how much turning is damped
##               "center_of_mass": [0, 0.9, 0.1], "inertia": [2.0, 3.0, 1.5] }
## Controls: throttle (0..1), pitch (+1 pulls the nose up), roll (+1 rolls left, and steers
## the nose wheel left on the ground; the rudder follows it). With hands off it flies level
## at about twice its stall speed, levels its wings, and points into the air it moves through,
## so banking turns it. A wing that has come off lifts nothing and it rolls that way; with
## no propeller there is no pull.
func _fly(throttle: float, pitch: float, roll: float) -> void:
	var b := global_transform.basis.orthonormalized()
	var left := b.x
	var up := b.y
	var fwd := b.z
	var v := linear_velocity
	var speed := v.length()
	var vf := v.dot(fwd)
	var stall := float(fly.get("stall_speed", 25.0))
	var top := float(fly.get("top_speed", 60.0))
	var thrust := float(fly.get("thrust", 4000.0))
	var wing_l := not has_lost("wing_l")
	var wing_r := not has_lost("wing_r")
	var wings := (0.5 if wing_l else 0.0) + (0.5 if wing_r else 0.0)
	if throttle > 0.0 and not wrecked and not has_lost("propeller"):
		apply_central_force(fwd * throttle * thrust * float(Rules.get_value("base:vehicle_power", 1.0)) * clampf(1.0 - 0.6 * vf / top, 0.2, 1.0))
	# How the air meets it: from below the nose (aoa) and from its left (slip).
	var aoa := 0.0
	var slip := 0.0
	if speed > 2.0:
		aoa = atan2(-v.dot(up), vf)
		slip = asin(clampf(v.dot(left) / speed, -1.0, 1.0))
	var lift_level := float(fly.get("lift_level", 0.35))
	var lift_slope := float(fly.get("lift_slope", 5.0))
	var lift_max := float(fly.get("lift_max", 1.5))
	var stall_angle := (lift_max - lift_level) / lift_slope
	var stalled := aoa > stall_angle + 0.01
	var cl := lift_level + aoa * lift_slope
	if stalled:
		cl = maxf(lift_max - (aoa - stall_angle) * 6.0, 0.5)
	cl = clampf(cl, -0.8, lift_max)
	var q := maxf(vf, 0.0) * maxf(vf, 0.0) / (stall * stall)      # 1 at the stall speed
	var lift := mass * 9.8 * q * cl / lift_max * wings
	if speed > 0.5:
		var lift_dir := v.cross(left)                 # square to the way it is going, in the plane of its own up
		if lift_dir.length_squared() > 0.0001:
			apply_central_force(lift_dir.normalized() * lift)
		# Drag: its shape through the air, and what making lift costs. Then its side to the air.
		apply_central_force(-v / speed * (0.35 * thrust / (top * top) * speed * speed + absf(lift * cl) * float(fly.get("induced", 0.08))))
		apply_central_force(-left * v.dot(left) * speed * float(fly.get("side_drag", 6.0)))
		# Its flat underside to the air: nothing in flight, but it will not fall flat faster than about 20 m/s.
		apply_central_force(-up * v.dot(up) * absf(v.dot(up)) * float(fly.get("flat_drag", 24.0)) * wings)
	# Turning. The controls and the tail work in proportion to the speed of the air over them.
	# About its own axes a turn is: x nose down, y nose left, z left wing up.
	# (The speed of the air whichever way it comes: one that is falling flat still has a
	# tail, and the tail swings the nose down into the fall. That is how a stall ends.)
	var a := clampf(speed / stall, 0.0, 1.4)
	var w := b.inverse() * angular_velocity
	var p: Array = fly.get("pitch", [2.2, 10.0, 3.0])
	var r: Array = fly.get("roll", [3.5, 1.2, 3.0])
	var y: Array = fly.get("yaw", [0.6, 6.0, 2.5])
	var acc := Vector3.ZERO
	acc.x = -pitch * float(p[0]) * a + clampf(aoa - float(fly.get("trim", 0.01)), -1.2, 1.2) * float(p[1]) * a * a - w.x * float(p[2]) * a
	acc.y = roll * float(y[0]) * a + slip * float(y[1]) * a * a - w.y * float(y[2]) * a
	acc.z = -roll * float(r[0]) * a - w.z * float(r[2]) * a
	if absf(roll) < 0.05:
		acc.z -= left.y * float(r[1]) * a         # hands off: the wings come level
	if stalled:
		acc.x += 1.5 * a                          # the nose drops
	if not wing_l:
		acc.z -= 3.0 * a * a
	if not wing_r:
		acc.z += 3.0 * a * a
	apply_torque(b * (acc * inertia))
	flight = {"airspeed": vf, "aoa": aoa, "slip": slip, "lift": lift, "stalled": stalled}


## Has this part come off? (See `lost`.)
func has_lost(part_name: String) -> bool:
	return lost != "" and ("," + lost + ",").contains("," + part_name + ",")


## An aircraft's moving parts, as everyone sees them: the propeller turning with the
## throttle, the elevator, ailerons and rudder following the controls.
func _show_air(delta: float) -> void:
	var manned := (driver_id != 0 or autopilot) and not wrecked
	var seen := Vector3(in_throttle, in_pitch, in_steer) if (multiplayer.is_server() or predicting) else air_seen / 4.0
	if not manned:
		seen = Vector3.ZERO
	_prop_speed = move_toward(_prop_speed, (9.0 + 45.0 * maxf(seen.x, 0.0)) if manned else 0.0, delta * 20.0)
	_prop_angle = wrapf(_prop_angle + _prop_speed * delta, 0.0, TAU)
	if (_prop_speed > 22.0) != _blurred and is_instance_valid(_blur):
		_blurred = _prop_speed > 22.0
		_blur.visible = _blurred
		for blade in _blades:
			if is_instance_valid(blade[0]):
				blade[0].set_surface_override_material(blade[1], _blade_gone if _blurred else figure.roles["prop"])
	for part_name in _air_parts:
		var part = _air_parts[part_name][0]          # (not typed: a part that has come off must not be an error here)
		if not is_instance_valid(part):
			continue
		var rest: Transform3D = _air_parts[part_name][1]
		var turn := Basis()
		match part_name:
			"propeller":
				turn = Basis(Vector3.BACK, _prop_angle)
			"elevator":
				turn = Basis(Vector3.RIGHT, seen.y * 0.4)              # nose up: its trailing edge rises
			"aileron_l":
				turn = Basis(Vector3.RIGHT, seen.z * 0.35)             # rolling left: the left one rises, the right one falls
			"aileron_r":
				turn = Basis(Vector3.RIGHT, -seen.z * 0.35)
			"rudder":
				turn = Basis(Vector3.UP, -seen.z * 0.4)                # turning left: its trailing edge swings left
		part.transform = Transform3D(rest.basis * turn, rest.origin)


@rpc("any_peer", "call_local", "reliable")
func request_enter() -> void:
	if multiplayer.is_server() and driver_id == 0:
		if autopilot and bool(Rules.get_value("base:drivers_put_out", true)):
			put_out_driver(Net.sender())          # the game was driving: there is someone in the seat
		driver_id = Net.sender()
		Hooks.emit("vehicle_entered", {"vehicle": self, "driver": driver_id})


## The driver's horn, on or off. On a guest's machine it is heard at once and the host is told.
func honk(on: bool) -> void:
	if multiplayer.is_server():
		horn = on and not wrecked and (driver_id != 0 or autopilot)
		_horn_off = 0
	else:
		_horn_wish = [on, Time.get_ticks_msec() + 700]
		set_horn.rpc_id(1, on)


## Host: the game sounds the horn for a moment (traffic that is being held up).
func honk_for(seconds: float) -> void:
	if multiplayer.is_server() and not wrecked:
		horn = true
		_horn_off = Time.get_ticks_msec() + int(seconds * 1000.0)


@rpc("any_peer", "call_remote", "reliable")
func set_horn(on: bool) -> void:
	if multiplayer.is_server() and multiplayer.get_remote_sender_id() == driver_id and driver_id != 0:
		horn = on and not wrecked
		_horn_off = 0


## Whether the horn is sounding, as this machine hears it.
func horn_heard() -> bool:
	if not _horn_wish.is_empty():
		if Time.get_ticks_msec() < int(_horn_wish[1]):
			return bool(_horn_wish[0])
		_horn_wish = []
	return horn


@rpc("any_peer", "call_local", "reliable")
func request_exit() -> void:
	if multiplayer.is_server() and Net.sender() == driver_id:
		Hooks.emit("vehicle_exited", {"vehicle": self, "driver": driver_id})
		clear_driver()


## The driver's controls for this step. Call it every physics step while driving (the
## player does; a script driving for a player can). On the host it acts at once. On a
## guest it is numbered and sent to the host, and drives the guest's own copy meanwhile.
func drive(throttle: float, steer: float, braking: float, pitch: float = 0.0) -> void:
	if multiplayer.is_server():
		drive_input(throttle, steer, braking, 0, pitch)
		return
	_want = Vector3(clampf(throttle, -1.0, 1.0), clampf(steer, -1.0, 1.0), clampf(braking, 0.0, 1.0))
	_want_pitch = clampf(pitch, -1.0, 1.0)
	_want_fresh = true


@rpc("any_peer", "call_local", "unreliable_ordered")
func drive_input(throttle: float, steer: float, braking: float, seq: int = 0, pitch: float = 0.0) -> void:
	if multiplayer.is_server() and Net.sender() == driver_id:
		in_throttle = clampf(throttle, -1.0, 1.0)
		in_steer = clampf(steer, -1.0, 1.0)
		in_brake = clampf(braking, 0.0, 1.0)
		in_pitch = clampf(pitch, -1.0, 1.0)
		_in_seq = seq


## A guest's machine, every physics step: send the controls, and if this is the car its
## own player is driving, simulate it here and keep it agreeing with the host.
func _guest_step(delta: float) -> void:
	var now := Time.get_ticks_msec()
	var mine: bool = driver_id == multiplayer.get_unique_id() and driver_id != 0 and not wrecked
	if (mine and Net.predict) != predicting:
		_set_predicting(mine and Net.predict)
	if predicting:        # where the last step, driven by controls number _seq, left the car
		_history.append([_seq, position, quaternion, linear_velocity, angular_velocity])
		if _history.size() > 180:
			_history.pop_front()
		predict_stats["steps"] += 1
	if _want_fresh:
		_want_fresh = false
		if mine:
			_seq += 1
			_outbox.append([now + Net.lag * 500.0, [_want.x, _want.y, _want.z, _seq, _want_pitch]])
	while not _outbox.is_empty() and _outbox[0][0] <= now:
		var sent: Array = _outbox.pop_front()[1]
		rpc_id(1, "drive_input", sent[0], sent[1], sent[2], sent[3], sent[4])
	if not predicting:
		# Somebody else's car (or ours, the old way): the steering is what the host says it is.
		steering = move_toward(steering, steer_seen / 8.0 * max_steer, delta * 2.5)
		return
	# What the host says (believed late, when a slow network is being pretended).
	var nb: Node = get_node("NetBody")
	if _inbox.is_empty() or _inbox[-1][1][0] != net_tick:
		_inbox.append([now + Net.lag * 500.0, [net_tick, nb.net_pos, nb.net_rot.normalized(), net_vel, net_spin, net_seq]])
	while not _inbox.is_empty() and _inbox[0][0] <= now:
		_told = _inbox.pop_front()[1]
	if not _told.is_empty() and _told[0] != _seen_seq:
		_seen_seq = _told[0]
		_agree_with_host(_told)
	# Drive: the same sums the host does.
	in_throttle = _want.x
	in_steer = _want.y
	in_brake = _want.z
	engine_force = in_throttle * engine_power * float(Rules.get_value("base:vehicle_power", 1.0))
	brake = in_brake * brake_power
	steering = move_toward(steering, in_steer * max_steer, delta * 2.5)
	if not fly.is_empty():
		in_pitch = _want_pitch
		engine_force = 0.0
		brake = maxf(in_brake, -in_throttle) * brake_power
		_fly(maxf(in_throttle, 0.0), in_pitch, in_steer)
	_except_in -= 1
	if _except_in <= 0:
		_except_in = 15
		_step_aside()


## The host's car was at told[1] after its step told[0], which used controls number
## told[5]. Where was this one after the matching step? Put part of the difference right,
## here and in what is remembered.
func _agree_with_host(told: Array) -> void:
	predict_stats["replies"] += 1
	_lead.append(told[5] - told[0])
	if _lead.size() > 31:
		_lead.pop_front()
	if _lead.count(_gap) * 4 < _lead.size():      # the usual gap has changed (or this is the first reply): take the middle one
		var sorted := _lead.duplicate()
		sorted.sort()
		_gap = sorted[sorted.size() / 2]
		predict_stats["gaps"] = int(predict_stats.get("gaps", 0)) + 1
	var wanted: int = told[0] + _gap
	var at := -1
	for i in _history.size():
		if _history[i][0] == wanted:
			at = i
			break
	if at < 0:
		return
	predict_stats["matched"] += 1
	var then: Array = _history[at]
	var off: Vector3 = told[1] - then[1]
	var turn: Quaternion = (told[2] * then[2].inverse()).normalized()
	if turn.w < 0.0:
		turn = -turn
	var faster: Vector3 = told[3] - then[3]
	var spin: Vector3 = told[4] - then[4]
	var apart := off.length()
	predict_stats["last"] = apart
	predict_stats["sum"] += apart
	predict_stats["worst"] = maxf(predict_stats["worst"], apart)
	if apart < 0.02 and turn.get_angle() < 0.004 and faster.length() < 0.05:
		return
	var k := PULL
	if apart > SNAP or turn.get_angle() > 0.9:
		k = 1.0
		predict_stats["snaps"] += 1
	else:
		predict_stats["pulls"] += 1
	var part := Quaternion.IDENTITY.slerp(turn, k)
	# Through the physics engine's own state, never the node's: the node's speed is a copy
	# taken before the wheels pushed on the car this step, and writing that copy back
	# threw away every other step's suspension and engine (the car rode low and slow).
	var live := PhysicsServer3D.body_get_direct_state(get_rid())
	live.transform = Transform3D(Basis(part) * live.transform.basis, live.transform.origin + off * k)
	live.linear_velocity += faster * k
	live.angular_velocity += spin * k
	for i in range(at, _history.size()):
		var h: Array = _history[i]
		h[1] += off * k
		h[2] = (part * h[2]).normalized()
		h[3] += faster * k
		h[4] += spin * k


## Start or stop simulating this car on a guest's machine.
func _set_predicting(on: bool) -> void:
	predicting = on
	_history.clear()
	_inbox.clear()
	_lead.clear()
	_told = []
	_seen_seq = net_tick
	if on:
		freeze = false
		can_sleep = false
		linear_velocity = net_vel
		angular_velocity = net_spin
		_except_in = 0
	else:
		engine_force = 0.0
		brake = 0.0
		freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
		freeze = true
		for n in _excepted:
			if is_instance_valid(n):
				remove_collision_exception_with(n)
		_excepted.clear()


## On a guest every other body is a puppet of the host's and cannot be pushed, so the
## guest's own car would stop dead against a pedestrian or a crate that the host's car
## knocks flying. It drives through those instead: people, other players, light props.
func _step_aside() -> void:
	var scene := get_tree().current_scene
	var near: Array = get_tree().get_nodes_in_group("npcs") + scene.players.get_children()
	for p in get_tree().get_nodes_in_group("grabbable"):
		if p is RigidBody3D and p.mass < LIGHT:
			near.append(p)
	for n in near:
		if n is PhysicsBody3D and n != self and not _excepted.has(n) and n.global_position.distance_to(global_position) < 60.0:
			add_collision_exception_with(n)
			_excepted.append(n)
	if _excepted.size() > 300:
		_excepted = _excepted.filter(func(n): return is_instance_valid(n))


func clear_driver() -> void:
	driver_id = 0
	horn = false
	in_throttle = 0.0
	in_steer = 0.0
	in_brake = 0.0
	in_pitch = 0.0


static func _v3(a, fallback: Vector3) -> Vector3:
	if a is Array and a.size() >= 3:
		return Vector3(a[0], a[1], a[2])
	return fallback
