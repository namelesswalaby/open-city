extends RigidBody3D
## A physics object built from a data file in a mod's props/ folder.
##
## Who moves it: the host, always. Everyone else sees a puppet of it that glides to where
## the host says it is (core/net_body.gd). The one exception is a thing this machine's own
## player is carrying as a guest: waiting for the host to move it would make it trail the
## view by the network's delay, so the guest moves its puppet itself with the same rule the
## host uses (pick_up, carry, let_go below), and still sends the host where it wants it.
## The host's copy is the real one: it is what everyone else sees, what hits things, and
## where the thing is left when it is let go: letting go says where it was wanted and how
## near it had come here, and the host carries its copy that far before it lets go too (its
## own can be behind: the calls of a whole carry come in one go to a host that has stood still
## for a moment, or over a line that did, see grab_end). If the host's copy ends up somewhere the
## guest's never was (something only the host can work out got in its way), the guest
## shows the host's until the two agree again.

const NetBody := preload("res://core/net_body.gd")
const Look := preload("res://core/look.gd")
const Skate := preload("res://core/skate.gd")
const AboardFn := preload("res://core/aboard.gd")

var def_id := ""
var holder := 0                    # peer id of whoever is carrying this, 0 = nobody (the host decides; shared with everyone)
var carried_here := false          # guest: this machine's player is carrying it and it is being moved here
var carry_stats := {"steps": 0, "host_knew_better": 0, "worst": 0.0, "refused": 0, "handed_back_after": 0}      # for the tests
const CARRY_PULL := 14.0           # how hard a carried thing is drawn to where it is wanted (speed per metre away)
const CARRY_TOP := 25.0            # its top speed while carried (m/s)
var _carry_to := Vector3.ZERO      # guest: where the player wants it
var _carry_since := 0              # guest: when it was picked up (ms)
var _let_go_at := 0                # guest: when it was let go (ms); until the host's copy catches up it stays put here
var _been: Array = []              # guest: where it has been in the last second and a half
var _aims: Array = []              # guest: where it has been wanted in the last second and a half
var _host_knows := false           # guest: the host's copy is somewhere this one never was; show the host's
var _off_for := 0.0
var _had_it := false               # guest: the host has said since the pick-up that we hold it
var _grab_n := 0                   # guest: which pick-up this is; the host's no says which one it answers
var _told_no := false              # guest: the host has said we may not have it (_grab_no)
const ANSWER_MS := 1000            # guest: the host's word of a carry (a drop, where it was left) is given this long to get here once it has said we hold it
const SILENT_MS := 5000            # guest: and a host that has said nothing yet is waited for this long: it answers every pick-up, one way or the other, so it is only standing still
static var give_up_soon := OS.get_cmdline_user_args().has("--carry-break=wait")   # testing, the guest: a silent host taken for a no after ANSWER_MS, as before
static var doubt_soon := OS.get_cmdline_user_args().has("--carry-break=doubt")   # testing, the guest: ...and a silent host's copy, not yet moved, taken for one that knows better, as before
var _outbox: Array = []            # testing a slow network (Net.lag): [when to send (ms), call, arguments]
var grab_target := Vector3.ZERO
var _ending: Array = []            # host: let go by a guest, but not yet where the guest had it: [freeze it?, how near it must come to grab_target (m), steps so far, steps in a row that got it no nearer, how near it was]
static var end_at_once := OS.get_cmdline_user_args().has("--carry-break=end")   # testing, the host: let go wherever its copy is, as before (the bot's carry check must FAIL with --stall-when=prop_grabbed:1700)
var break_speed := 0.0             # > 0 means it shatters when hit this fast
var _break_area: Area3D
var last_holder := 0             # who carried this most recently
var last_held_at := -100.0
var health := 0.0                  # > 0 means enough damage destroys it ("health" in its data file)
var ride: Dictionary = {}          # a board: its "ride" numbers (core/skate.gd), {} for any other prop
var rider := 0                     # peer id of whoever is riding this board, 0 = nobody (the host decides; shared with everyone)
var deck_top := 0.09               # a board: how far its deck stands above the ground (its file's deck.top)
var ride_half := 0.07              # a board: how far its middle is above the ground it stands on
var _ridden_shown := false
var _carrier: Node3D                # host: the hull this frozen prop sits in (item 680)
var _carrier_local := Transform3D.IDENTITY
static var break_pin := false       # tests: a frozen prop is not carried (tools/houseboat_prop.gd --houseboatprop-break must FAIL)
var board_stats := {"asked": 0, "refused": 0, "freed": 0}     # for the tests
# A board's look and sound, worked out on every machine from how it moves and its rider's
# stance (Iteration 147, part 7): nothing of it crosses the network.
var look_stats := {"wheels": 0, "trucks": 0, "spin": 0.0, "speed": 0.0, "lean": 0.0, "rolling": false, "pitch": 0.0, "lands": 0}      # for the tests
var _wheels: Array = []                # [node, its rest basis]
var _trucks: Array = []
var _look_at := Vector3.ZERO           # where it was last drawn
var _look_yaw := 0.0
var _look_v := 0.0                     # its speed along the nose, smoothed (m/s)
var _look_turn := 0.0                  # how fast it turns (rad/s), smoothed
var _lean := 0.0                       # radians it is rolled by the lean
var _rider_stance := ""
var _roll: AudioStreamPlayer3D
var _land: AudioStreamPlayer3D
var _grind: AudioStreamPlayer3D


## Item 371 (docs/lessons/what_we_missed.md row 2: the old games named each object's draw distance in
## its file, and faded it in and out there). A thing is drawn only as far as its "seen_to" (metres),
## read where its block places it, else from its own file in mods/base/props/; none or 0: as far as
## the view. Past that it fades out over "seen_margin" metres (SEEN_FADE if not given) and is not drawn;
## coming back it fades in. Its body stays: only the drawing goes. Godot measures to the thing's box.
## seen_fault (--prop-seen-fault): none is kept, and tools/prop_seen.gd must FAIL.
const SEEN_FADE := 10.0
static var seen_fault := false
var seen_to := 0.0

func _seen(def: Dictionary, data: Dictionary) -> void:
	var to := float(data.get("seen_to", def.get("seen_to", 0.0)))
	if to <= 0.0 or seen_fault:
		return
	seen_to = to
	var margin := float(data.get("seen_margin", def.get("seen_margin", SEEN_FADE)))
	for g: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
		g.visibility_range_end = to
		g.visibility_range_end_margin = margin
		g.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF


func setup(def: Dictionary, data: Dictionary) -> void:
	def_id = def["id"]
	name = def_id.get_slice(":", 1)
	mass = float(def.get("mass", 10.0))
	# Without this a barrel or ball knocked over on flat ground rolls for ever.
	angular_damp = float(def.get("spin_damping", 0.6))

	var color := Color.from_string(str(data.get("color", def.get("color", "#888888"))), Color.GRAY)
	var material := Look.mat(color, {"rough": 0.9})

	var mesh: Mesh
	var shape: Shape3D
	var size := _v3(data.get("size", def.get("size")), Vector3.ONE)
	var radius := float(def.get("radius", 0.4))
	var height := float(def.get("height", 1.0))

	if def.has("model"):
		var model: Node3D = Mods.model(str(def["mod_dir"]).path_join(str(def["model"])))
		if model:
			add_child(model)
			Look.convert(model, {"paint": color} if data.has("color") or def.has("color") else {}, true)      # (shared: props are not recoloured after they are made)
			# A model stands on its own zero; a thing's position is its middle, like a plain
			# box's, so the model is hung with the middle of its bounds on the thing's middle.
			var box := _bounds(model)
			model.position = -box.get_center()
			var s := BoxShape3D.new()
			s.size = box.size
			var c := CollisionShape3D.new()
			c.shape = s
			add_child(c)
	if get_child_count() == 0:
		match str(def.get("shape", "box")):
			"cylinder":
				var m := CylinderMesh.new()
				m.bottom_radius = radius
				m.top_radius = float(def.get("top_radius", radius))
				m.height = height
				m.radial_segments = 12
				mesh = m
				var s := CylinderShape3D.new()
				s.radius = radius
				s.height = height
				shape = s
			"capsule":
				var m := CapsuleMesh.new()
				m.radius = radius
				m.height = height
				m.radial_segments = 10
				m.rings = 4
				mesh = m
				var s := CapsuleShape3D.new()
				s.radius = radius
				s.height = height
				shape = s
			"sphere":
				var m := SphereMesh.new()
				m.radius = radius
				m.height = radius * 2.0
				m.radial_segments = 12
				m.rings = 6
				mesh = m
				var s := SphereShape3D.new()
				s.radius = radius
				shape = s
			_:
				var m := BoxMesh.new()
				m.size = size
				mesh = m
				var s := BoxShape3D.new()
				s.size = size
				shape = s
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = material
		add_child(mi)
		var cs := CollisionShape3D.new()
		cs.shape = shape
		add_child(cs)

	_seen(def, data)
	if def.get("grind") is Array:       # edges a board grinds (core/skate.gd): polylines in the prop's own space, its middle at 0
		set_meta("grind", def["grind"])
		add_to_group("grinds")
	if def.get("fixed", false):         # a thing that never moves (a rail set in the ground)
		freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
		freeze = true
	health = float(def.get("health", 0.0))
	if def.get("grabbable", true):
		add_to_group("grabbable")
	ride = Skate.conf(def)
	if not ride.is_empty():
		add_to_group("rides")
		for part in def.get("wheels", []):
			var w := find_child(str(part), true, false) as Node3D
			if w:
				_wheels.append([w, w.basis])
		for part in def.get("trucks", []):
			var tr := find_child(str(part), true, false) as Node3D
			if tr:
				_trucks.append([tr, tr.basis])
		look_stats["wheels"] = _wheels.size()
		look_stats["trucks"] = _trucks.size()
		var sounds: Dictionary = def.get("sounds", {})
		var dir := str(def.get("mod_dir", ""))
		if sounds.has("roll"):
			_roll = _player(Mods.sound(dir.path_join(str(sounds["roll"]))), float(sounds.get("roll_gain_db", 0.0)))
			if _roll.stream is AudioStreamOggVorbis:
				(_roll.stream as AudioStreamOggVorbis).loop = true
			elif _roll.stream is AudioStreamWAV:
				(_roll.stream as AudioStreamWAV).loop_mode = AudioStreamWAV.LOOP_FORWARD
		var gs := str(ride["grind"].get("sound", ""))
		if gs != "":                       # the grind, from the board's "ride" > "grind" (a loop)
			_grind = _player(Mods.sound(dir.path_join(gs)), float(ride["grind"].get("sound_gain_db", 0.0)))
			if _grind.stream is AudioStreamOggVorbis:
				(_grind.stream as AudioStreamOggVorbis).loop = true
			elif _grind.stream is AudioStreamWAV:
				(_grind.stream as AudioStreamWAV).loop_mode = AudioStreamWAV.LOOP_FORWARD
		if sounds.has("land"):
			_land = _player(Mods.sound(dir.path_join(str(sounds["land"]))), float(sounds.get("land_gain_db", 0.0)))
		deck_top = float(def.get("deck", {}).get("top", deck_top))
		for c in get_children():
			if c is CollisionShape3D and c.shape is BoxShape3D:
				ride_half = c.shape.size.y * 0.5

	if def.has("breakable"):
		break_speed = float(def["breakable"])
		freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
		freeze = true
		var area := Area3D.new()
		var a_shape := BoxShape3D.new()
		a_shape.size = size + Vector3(0.2, 0.2, 1.4)
		var a_col := CollisionShape3D.new()
		a_col.shape = a_shape
		area.add_child(a_col)
		add_child(area)
		_break_area = area
	elif data.get("frozen", false):
		freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
		freeze = true
	elif data.get("asleep", false):
		sleeping = true

	transform = data.get("xform", Transform3D.IDENTITY)
	var nb := NetBody.new()
	nb.attach(self, _net_extras(), _net_interest())
	nb.prime()


func _physics_process(delta: float) -> void:
	if not ride.is_empty():
		_board_step()
	if _carrier != null and multiplayer.is_server() and not break_pin:
		_carry_pinned()
	# Breakable things shatter when anything nearby is moving fast enough, checked
	# every frame so an object that was already resting beside them still counts.
	if _break_area != null and multiplayer.is_server() and _break_area.has_overlapping_bodies():
		for other in _break_area.get_overlapping_bodies():
			_on_touched(other)
	if not _ending.is_empty() and _ended():
		_let_it_go(_ending[0])
	if holder != 0 and multiplayer.is_server():
		linear_velocity = ((grab_target - global_position) * CARRY_PULL).limit_length(CARRY_TOP)
		angular_velocity *= 0.8
	if not multiplayer.is_server():
		_guest_step(delta)


func _on_touched(other: Node) -> void:
	if not multiplayer.is_server() or other == self:
		return
	# Only speed straight into the pane counts, so things falling or sliding past do not break it.
	if other is RigidBody3D and absf(other.linear_velocity.dot(global_basis.z)) >= break_speed:
		Hooks.emit("prop_broken", {"entity": self, "cause": other, "by": who(other)})
		queue_free()


## Something hurt this (a bullet, a punch, a script). Host only. Breakable things break at
## once; things with "health" break when it runs out; everything else just gets shoved.
func hurt(amount: float, by: int, _info: Dictionary) -> void:
	if break_speed <= 0.0 and health <= 0.0:
		return
	health -= amount
	if break_speed > 0.0 or health <= 0.0:
		Hooks.emit("prop_broken", {"entity": self, "cause": null, "by": by})
		queue_free()


# --- The grab tool. Players ask; the host decides. ---

## The local player picks this up, moves it and lets it go with these three. They ask
## the host (the calls further down) and, on a guest, start moving the thing here at once.
## Can empty hands pick this up just now? (Someone on their feet cannot be: see core/npc.gd.)
func can_pick_up() -> bool:
	return true


func pick_up() -> void:
	_grab_n += 1
	_ask("grab_begin", [_grab_n])
	if multiplayer.is_server() or not Net.predict or not is_in_group("grabbable"):
		return
	carried_here = true
	_carry_to = position
	_carry_since = Time.get_ticks_msec()
	_let_go_at = 0
	_host_knows = false
	_had_it = false
	_told_no = false
	_off_for = 0.0
	_been = [position]
	_aims = [position]


## Where the player wants it now. Call every physics step while carrying.
func carry(target: Vector3) -> void:
	_ask("grab_move", [target])
	_carry_to = target


func let_go(freeze_it: bool) -> void:
	if carried_here:
		_ask("grab_end", [freeze_it, _carry_to, position.distance_to(_carry_to)])
	else:
		_ask("grab_end", [freeze_it])
	if carried_here:
		_let_go_at = Time.get_ticks_msec()


func _ask(what: String, with: Array) -> void:
	if Net.lag > 0.0 and not multiplayer.is_server():
		_outbox.append([Time.get_ticks_msec() + Net.lag * 500.0, what, with])
	else:
		callv("rpc_id", [1, what] + with)


## Guest, every physics step: send what is due, and move the thing if it is carried here.
func _guest_step(delta: float) -> void:
	var now := Time.get_ticks_msec()
	while not _outbox.is_empty() and now >= float(_outbox[0][0]):
		var due: Array = _outbox.pop_front()
		callv("rpc_id", [1, due[1]] + due[2])
	if not carried_here:
		return
	var net: Node = get_node("NetBody")
	var seen: Vector3 = net.seen_pos
	var held: bool = holder == multiplayer.get_unique_id()
	_had_it = _had_it or held
	var patience := (ANSWER_MS if _had_it or give_up_soon else SILENT_MS) + int(Net.lag * 1000.0)
	if _told_no or (_let_go_at == 0 and not held and now - _carry_since > patience):
		carry_stats["refused"] += 1            # the host never agreed that we hold it
		carried_here = false
		return
	if _let_go_at != 0 and (position.distance_to(seen) < 0.25 or now - _let_go_at > patience):
		carry_stats["handed_back_after"] = now - _let_go_at
		carried_here = false                   # the host's copy has caught up: it is a puppet again
		return
	carry_stats["steps"] += 1
	var k := 1.0 - exp(-25.0 * delta)
	_aims.append(_carry_to)
	if _aims.size() > 90:
		_aims.pop_front()
	if _host_knows:
		position = position.lerp(seen, k)
		if _nearest(seen, _aims) < 0.5:        # the host's copy is back where it has been wanted
			_host_knows = false
			_off_for = 0.0
			_been = [position]
	else:
		var step := ((_carry_to - position) * CARRY_PULL).limit_length(CARRY_TOP) * delta
		var hit := move_and_collide(step)
		if hit:
			move_and_collide(hit.get_remainder().slide(hit.get_normal()))
		_been.append(position)
		if _been.size() > 90:
			_been.pop_front()
		# The host's copy does what this one did a moment ago, so it should be somewhere this one has been.
		var off := _nearest(seen, _been)
		carry_stats["worst"] = maxf(float(carry_stats["worst"]), off)
		# (Once it has said that we hold it: a copy nobody has moved yet, on a host that has stood still since
		# before the pick-up, knows nothing, and the thing leapt out of the guest's hands back to it.)
		_off_for = _off_for + delta if off > 0.6 and (_had_it or doubt_soon) else 0.0
		if _off_for > 0.4:
			_host_knows = true
			carry_stats["host_knew_better"] += 1
	quaternion = quaternion.slerp(net.seen_rot.normalized(), k)


func _nearest(to: Vector3, among: Array) -> float:
	var best := INF
	for p: Vector3 in among:
		best = minf(best, to.distance_squared_to(p))
	return sqrt(best)


@rpc("any_peer", "call_local", "reliable")
func grab_begin(n: int = 0) -> void:
	if not multiplayer.is_server():
		return
	if (holder != 0 and _ending.is_empty()) or not is_in_group("grabbable"):
		if holder != Net.sender():
			_say_no(n)
		return
	if rider != 0:                        # a ridden board is not taken from under its rider
		board_stats["refused"] += 1
		_say_no(n)
		return
	var scene_now := get_tree().current_scene
	if scene_now != null and scene_now.get("seats") != null and scene_now.seats.sat_on(self):
		scene_now.seats.grabs_refused += 1   # nor a seat from under its sitter (docs/objects.md, section 5)
		_say_no(n)
		return
	var by := _body_of(Net.sender())
	if not Net.hole("grab") and Net.sender() != multiplayer.get_unique_id() and (by == null or by.global_position.distance_to(global_position) > GRAB_REACH):
		_say_no(n)
		return                                # (from across the map: the crosshair reaches 8 m)
	if not _ending.is_empty():
		_let_it_go(_ending[0])            # (taken again before the last carry was quite over)
	holder = Net.sender()
	Hooks.emit("prop_grabbed", {"entity": self, "by": holder})
	grab_target = global_position
	freeze = false
	sleeping = false


## Host: every pick-up is answered. A yes is `holder`, which everyone is told; a no is said to the
## one who asked. (A guest used to take a second without a yes for a no, and a host that stood
## still for that second had the thing leap back out of the guest's hands, then into them again.)
func _say_no(n: int) -> void:
	if Net.sender() != 1 and Net.sender() in multiplayer.get_peers():
		_grab_no.rpc_id(Net.sender(), n)


@rpc("authority", "call_remote", "reliable")
func _grab_no(n: int) -> void:
	if carried_here and (n == _grab_n or Net.hole("stale")):      # (a late no to an earlier pick-up is not about this one)
		_told_no = true


## How far from the holder's body the host takes a grab and a carried thing (its picture of the
## guest is a little behind the guest's own, and the two-copy test's bot reaches about 45 m), and
## the body itself (null if there is none). What it stops is the grab from across the map.
const GRAB_REACH := 100.0

func _body_of(peer: int) -> Node3D:
	var main := get_tree().current_scene
	return main.players.get_node_or_null(str(peer)) as Node3D if main != null and main.get("players") != null else null


@rpc("any_peer", "call_local", "unreliable_ordered")
func grab_move(target: Vector3) -> void:
	if multiplayer.is_server() and Net.sender() == holder and _ending.is_empty():      # (a move that comes after the letting go, on its other channel, is an old one)
		if Net.hole("grab"):
			grab_target = target
			return
		var by := _body_of(holder)
		if not Net.finite(target) or by == null:
			return                            # (a NaN target is a NaN speed, and a NaN body in the physics)
		var off := target - by.global_position
		if not is_finite(off.length()):
			return                            # (a huge one, 1e30: its length overflows, and limit_length then put the target on the holder's own body, item 409)
		grab_target = by.global_position + off.limit_length(GRAB_REACH)


## `to` and `left`, from a guest that moved it on its own machine: where it was wanted at the
## last, and how far from there it was. The moves are the kind of message that may be lost or
## come after this one, and a host that stood still for the length of a carry gets the grab, the
## moves and this in one go, with no step between them to move the thing in: let go at once it
## stayed where it was picked up, while the guest had it three metres off. So the host's copy
## goes on to where the guest's was, for a second at most, and stops where something is in its way.
@rpc("any_peer", "call_local", "reliable")
func grab_end(freeze_it: bool, to: Vector3 = Vector3.INF, left: float = INF) -> void:
	if not multiplayer.is_server() or Net.sender() != holder or not _ending.is_empty():
		return
	if not end_at_once and is_finite(left) and Net.finite(to):
		grab_move(to)                        # (held to the same reach as any move)
		_ending = [freeze_it, maxf(left, 0.0) + END_NEAR, 0, 0, INF]
		if not _ended():
			return
	_let_it_go(freeze_it)


const END_NEAR := 0.05             # m: the host's copy is where the guest's was, near enough
const END_STEPS := 60              # and it goes on for no longer than this
const END_STUCK := 10              # nor after this many steps that brought it no nearer (something is in its way)

## Host, once a step: has a thing its guest let go of come as near as the guest's had?
func _ended() -> bool:
	var off := global_position.distance_to(grab_target)
	_ending[2] += 1
	_ending[3] = 0 if off < float(_ending[4]) - 0.001 else int(_ending[3]) + 1
	_ending[4] = minf(off, float(_ending[4]))
	return off <= float(_ending[1]) or int(_ending[2]) > END_STEPS or int(_ending[3]) >= END_STUCK


func _let_it_go(freeze_it: bool) -> void:
	last_holder = holder
	last_held_at = Time.get_ticks_msec() / 1000.0
	Hooks.emit("prop_released", {"entity": self, "by": holder, "frozen": freeze_it})
	drop()
	if freeze_it:
		freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
		freeze = true
		_pin_to_hull()


## Host: a prop frozen inside a walkable hull (the houseboat's deck) is kept in the hull's space,
## so it sails with it (item 680). Frozen anywhere else it stays where it is.
func _pin_to_hull() -> void:
	_carrier = null
	for b in get_tree().get_nodes_in_group("walkable"):
		if is_instance_valid(b) and b != self and AboardFn.reach(b, global_position) < 0.3:
			_carrier = b
			_carrier_local = b.global_transform.affine_inverse() * global_transform
			return


func _carry_pinned() -> void:
	if not is_instance_valid(_carrier) or not freeze or holder != 0 or rider != 0:
		_carrier = null
		return
	global_transform = _carrier.global_transform * _carrier_local


func drop() -> void:
	holder = 0
	_ending = []
	linear_velocity = linear_velocity.limit_length(12.0)


# --- A board (a prop with "ride"). Players ask; the host decides who is on it. ---

## Whose player node rides this, or null.
func rider_node() -> Node3D:
	if rider == 0:
		return null
	var main := get_tree().current_scene
	var players: Node = main.get("players") if main else null
	return players.get_node_or_null(str(rider)) as Node3D if players else null


## Every machine, every physics step: a ridden board is not moved by the network at all. It
## is frozen, touches nothing, and is put under its rider's feet from the rider's own node
## here (Iteration 147, part 2: left to glide to the host's word, it would trail a guest's
## feet by the network's delay; core/net_body.gd leaves a ridden board alone).
func _board_step() -> void:
	var ridden := rider != 0
	if ridden != _ridden_shown:
		_ridden_shown = ridden
		if ridden:
			freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
			freeze = true
			collision_layer = 0
			collision_mask = 0
		else:
			collision_layer = 1
			collision_mask = 1
			if multiplayer.is_server():
				freeze = false
				sleeping = false
	if ridden and multiplayer.is_server() and not bool(Rules.get_value("base:skating", true)):
		take_rider_off()                        # the rule went off: a board is only a prop
		return
	if ridden:
		var who := rider_node()
		if who != null and who.has_method("board_pose"):
			_under_rider(who)
		elif who == null and multiplayer.is_server():
			_free_board(Vector3.ZERO, "gone")       # the rider has left the game: set free where it was


## Put a ridden board under its rider's feet. Called in the physics step and again in each
## drawn frame: another machine's rider is moved when its word arrives, which may be after
## this board's physics step, and a board drawn a step behind trails the feet by that step.
func _under_rider(who: Node3D) -> void:
	if not (Net.board_glides and not multiplayer.is_server()):      # (the fault G1 catches: left to NetBody)
		var pose: Transform3D = who.board_pose()
		pose.basis = pose.basis * Basis(Vector3.BACK, _lean)       # (rolled about its own nose by the lean)
		global_transform = pose


func _process(delta: float) -> void:
	if ride.is_empty():
		return
	if rider != 0 and _ridden_shown:
		var who := rider_node()
		if who != null and who.has_method("board_pose"):
			_under_rider(who)
	_board_look(delta)


## Every machine, every drawn frame: the wheels spin at the speed over their radius, the
## trucks turn and the deck rolls with the lean, the roll is heard while it rolls under a
## rider, and the landing once when a rider comes down.
func _board_look(delta: float) -> void:
	if delta <= 0.0:
		return
	var nose := global_basis.z
	var moved := global_position - _look_at
	var v := moved.dot(nose) / delta if moved.length() < 5.0 else 0.0      # (a jump is not a speed)
	var yaw := atan2(nose.x, nose.z)
	var turn := wrapf(yaw - _look_yaw, -PI, PI) / delta if moved.length() < 5.0 else 0.0
	_look_at = global_position
	_look_yaw = yaw
	var k := 1.0 - exp(-12.0 * delta)
	_look_v = lerpf(_look_v, v, k)
	_look_turn = lerpf(_look_turn, turn, k)
	look_stats["speed"] = _look_v
	var r := float(Mods.defs.get(def_id, {}).get("wheel_radius", 0.027)) if def_id != "" else 0.027
	var spin := v * delta / maxf(r, 0.005)
	look_stats["spin"] = float(look_stats["spin"]) + spin
	for w in _wheels:
		if is_instance_valid(w[0]):
			w[0].basis = (w[1] as Basis) * Basis(Vector3.RIGHT, fmod(float(look_stats["spin"]), TAU))
	# The lean: how hard it is turning against what the wheels hold (turn.grip), at most turn.lean.
	var who := rider_node()
	var riding_it := who != null and rider != 0
	var grip := float(ride["turn"]["grip"])
	var want := 0.0
	if riding_it:
		want = clampf(_look_v * _look_turn / grip, -1.0, 1.0) * deg_to_rad(float(ride["turn"]["lean"]))
	_lean = lerpf(_lean, want, k)
	look_stats["lean"] = _lean
	for i in _trucks.size():
		var tr: Array = _trucks[i]
		if is_instance_valid(tr[0]):
			tr[0].basis = (tr[1] as Basis) * Basis(Vector3.UP, _lean * 0.5 * (1.0 if i == 0 else -1.0))
	# The sound, from the rider's stance (shared) and the speed seen here.
	var stance: String = str(who.get("stance")) if riding_it else ""
	var rolling := riding_it and (stance == "skate" or stance == "skate_push") and absf(_look_v) > 0.2
	look_stats["rolling"] = rolling
	if _roll != null and _roll.stream != null:
		var rs := float(Mods.defs.get(def_id, {}).get("sounds", {}).get("roll_speed", 4.0)) if def_id != "" else 4.0
		var f := absf(_look_v) / rs
		_roll.pitch_scale = clampf(f, 0.5, 2.0)
		_roll.volume_db = float(_roll.get_meta("gain_db", 0.0)) + linear_to_db(clampf(f, 0.001, 1.0))
		look_stats["pitch"] = _roll.pitch_scale
		if rolling and not _roll.playing:
			_roll.play()
		elif not rolling and _roll.playing:
			_roll.stop()
	var grinding := riding_it and stance == "skate_grind"
	look_stats["grinding"] = grinding
	if _grind != null and _grind.stream != null:
		_grind.pitch_scale = clampf(absf(_look_v) / 4.0, 0.7, 1.5)
		if grinding and not _grind.playing:
			_grind.play()
		elif not grinding and _grind.playing:
			_grind.stop()
	if _rider_stance == "skate_air" and (stance == "skate" or stance == "skate_push"):
		look_stats["lands"] = int(look_stats["lands"]) + 1
		if _land != null and _land.stream != null:
			_land.play()
	_rider_stance = stance
	if not riding_it and absf(_lean) < 0.001:
		_lean = 0.0


func _player(stream: AudioStream, gain_db: float) -> AudioStreamPlayer3D:
	var pl := AudioStreamPlayer3D.new()
	pl.stream = stream
	pl.volume_db = gain_db
	pl.set_meta("gain_db", gain_db)
	pl.unit_size = 4.0
	# A board's roll, grind and landing are foley: the options menu's "Footsteps" level reaches them.
	pl.bus = "Foley"
	add_child(pl)
	return pl


## A player asks to ride this. The host says yes when nobody rides or holds it, it is not
## frozen in place, the asker is alive, on foot, on no other board and within reach (and a
## little more: a guest's body is a little late here), and the rule is on. Two asking at
## once: the first heard.
@rpc("any_peer", "call_local", "reliable")
func request_ride() -> void:
	if not multiplayer.is_server():
		return
	board_stats["asked"] += 1
	var who_id := Net.sender()
	var main := get_tree().current_scene
	var p: Node3D = main.players.get_node_or_null(str(who_id)) as Node3D if main and main.get("players") else null
	var combat = main.get("combat") if main else null
	var ok: bool = not ride.is_empty() and rider == 0 and holder == 0 and bool(Rules.get_value("base:skating", true)) and p != null
	ok = ok and not p.in_car and not (combat != null and combat.is_dead(who_id)) and not freeze
	ok = ok and p.global_position.distance_to(global_position) <= float(ride["reach"]) + 1.5 and not _ridden_by(who_id)
	if not ok:
		board_stats["refused"] += 1
		return
	rider = who_id
	_board_step()
	Hooks.emit("board_taken", {"entity": self, "by": who_id})


## Is this player already on some board?
func _ridden_by(id: int) -> bool:
	for b in get_tree().get_nodes_in_group("rides"):
		if b != self and b.rider == id:
			return true
	return false


## The rider is off (`kind`: "off", or a bail's kind). The host sets the board free where the
## rider's feet were, with the speed the host itself has seen that player move at.
@rpc("any_peer", "call_local", "reliable")
func request_off(kind: String) -> void:
	if not multiplayer.is_server() or Net.sender() != rider:
		return
	var who := rider_node()
	var seen := Vector3.ZERO
	var id := rider
	var speed := 0.0
	var combat = get_tree().current_scene.get("combat")
	if who != null:
		speed = (combat.speed_seen(rider) if kind == "off" else combat.speed_peak(rider)) if combat != null else 0.0
		seen = -who.global_basis.z * speed
	var fly := seen * float(ride["bail"]["board_keeps"])
	if kind == "hit" or kind == "kerb":
		fly = -fly * 0.4 + Vector3.UP * 1.5      # what stopped the rider stopped the board: it kicks back and up off it
	_free_board(seen if kind == "off" else fly, kind)
	if kind == "off":
		return
	# A bail: the harm is the host's, from the speed it has seen that player move at, never a number sent.
	var harm := Skate.harm(ride, speed) * float(Rules.get_value("base:damage", 1.0))
	if not bool(Rules.get_value("base:fall_harm", true)):
		harm = 0.0
	board_stats["bail_speed"] = speed
	board_stats["bail_harm"] = harm
	if harm > 0.0 and combat != null:
		combat._hurt_player(id, harm, 0, {"fall": true, "bail": kind})
	Hooks.emit("player_bailed", {"id": id, "speed": speed, "harm": harm, "kind": kind})


## Host: nobody rides this now. It is solid again and flies on with `vel`.
func _free_board(vel: Vector3, kind: String) -> void:
	var was := rider
	var who := rider_node()
	rider = 0
	board_stats["freed"] += 1
	_board_step()
	if who is PhysicsBody3D:              # it does not touch its rider for the first moment
		add_collision_exception_with(who)
		get_tree().create_timer(0.3).timeout.connect(func():
			if is_instance_valid(who) and is_instance_valid(self):
				remove_collision_exception_with(who))
	linear_velocity = vel
	if kind != "off" and kind != "gone" and kind != "taken":
		angular_velocity = global_basis.x * float(ride["bail"]["board_spin"])
	Hooks.emit("board_freed", {"entity": self, "by": was, "kind": kind})


## Host: put whoever rides this on foot (the board taken away, the rule off).
func take_rider_off() -> void:
	if multiplayer.is_server() and rider != 0:
		_free_board(Vector3.ZERO, "taken")


# --- helpers ---

static func _v3(a, fallback: Vector3) -> Vector3:
	if a is Vector3:
		return a
	if a is Array and a.size() >= 3:
		return Vector3(a[0], a[1], a[2])
	return fallback


## Loads a .glb/.gltf straight from the mod folder, no editor needed.
## Sent to a guest only while near them (core/net_body.gd, "Interest")? A person is; a thing is not.
func _net_interest() -> bool:
	return false


## More properties of this object to keep the same on every screen (see core/net_body.gd).
func _net_extras() -> Array:
	return [".:holder", ".:rider"]


static func _bounds(root: Node3D) -> AABB:
	var box := AABB()
	var first := true
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		var b: AABB = mi.transform * mi.get_aabb()
		box = b if first else box.merge(b)
		first = false
	if first:
		box = AABB(Vector3(-0.5, -0.5, -0.5), Vector3.ONE)
	return box


## Which player is responsible for what this object is doing right now:
## whoever holds it, or threw it in the last few seconds. 0 = nobody.
func culprit() -> int:
	if holder != 0:
		return holder
	if Time.get_ticks_msec() / 1000.0 - last_held_at < 4.0:
		return last_holder
	return 0


## Which player is responsible for a body: its driver, or whoever threw it.
static func who(body: Node) -> int:
	if body == null:
		return 0
	var driver = body.get("driver_id")
	if driver:
		return int(driver)
	if body.has_method("culprit"):
		return body.culprit()
	return 0
