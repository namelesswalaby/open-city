extends Node
## Keeps a physics body in the same place on every screen.
## The host runs the real physics. Everyone else gets the position and glides to it.

var net_pos := Vector3.ZERO
var net_rot := Quaternion.IDENTITY
var body: RigidBody3D
var seen_pos := Vector3.ZERO  # guest: where the host last said it is (late by half of Net.lag when that is being tested)
var seen_rot := Quaternion.IDENTITY
var _seen := false
var _late: Array = []         # testing a slow network (Net.lag): [when to believe it (ms), position, rotation]

## Interest (docs/people.md Job 13, item 446): a person is sent to a guest only while near them. A person's
## body has two synchronizers: "Sync", the spawn one (every property's state when it is made, never sent
## after), always seen by everyone, so every machine still holds every person (the spawner's parity); and
## "Move", every property sent on change, seen by a guest only within NEAR_ON metres of them, and lost
## again only past NEAR_OFF (the gap, so someone walking on the line does not flicker). When a guest comes
## near again Godot sends it the whole state at once (a synchronizer shown to a peer again sends every
## watched property), and the guest puts the body straight where it is if it is more than SNAP metres
## off, rather than gliding through the walls between.
## Always sent, whatever the distance: someone carried, or aboard a train's car.
## Not drawn where not sent (item 471): a guest hides a person past NEAR_OFF of it (shown again within NEAR_ON,
## the host's own two lines and gap, worked out by the guest from its own player), since one not sent stands
## frozen where it was last sent, and a guest looking at a far player from a roof, a scope or the air saw the
## crowd round them stand still. Hidden, not stood in: the far crowd (core/far_crowd.gd) leaves the ground near
## every player to the real people, so the street round a far player is empty to this guest. Costs nothing sent.
const NEAR_ON := 155.0
const NEAR_OFF := 175.0
const SNAP := 3.0             # (no walk, and no body thrown by a blast, moves this far between two of the host's 30 a second)
const LOOK_EVERY := 0.5
static var filter_off := OS.get_cmdline_user_args().has("--netinterest-break=all")   # testing: everyone sent everywhere (NETINTEREST N1 must FAIL)
static var no_hide := OS.get_cmdline_user_args().has("--netinterest-break=draw")   # testing, the guest: far people drawn frozen (NETINTEREST N4 must FAIL)
static var no_snap := OS.get_cmdline_user_args().has("--netinterest-break=snap")   # testing, the guest: glided back, not put there (NETINTEREST N3 must FAIL)
static var locked := OS.get_cmdline_user_args().has("--npc-break=locked")   # testing, the guest: held upright as they were (tools/fall_cases.gd G4 must FAIL)
static var sweeps := OS.get_cmdline_user_args().has("--limp-break=sweep")   # testing, the guest: a loose body is swept to its new place (NETINTEREST N5 must FAIL)
var interest := false
var move: MultiplayerSynchronizer
var _near := {}               # host: peer id -> sent now
var _look_t := 0.0


## Add this to a body. `extra` lists more properties of the body to share, e.g. ".:driver_id".
## `near_only`: sent to a guest only while near them (a person; see "Interest" above).
func attach(b: RigidBody3D, extra: Array = [], near_only := false) -> void:
	body = b
	name = "NetBody"
	interest = near_only
	b.add_child(self)
	var props: Array = ["NetBody:net_pos", "NetBody:net_rot"] + extra
	var sync := MultiplayerSynchronizer.new()
	sync.name = "Sync"
	var cfg := SceneReplicationConfig.new()
	for p in props:
		var np := NodePath(p)
		cfg.add_property(np)
		cfg.property_set_spawn(np, true)
		# Only sends when the value changes, so sleeping objects cost nothing.
		cfg.property_set_replication_mode(np, SceneReplicationConfig.REPLICATION_MODE_NEVER if interest else SceneReplicationConfig.REPLICATION_MODE_ON_CHANGE)
	sync.replication_config = cfg
	sync.delta_interval = 1.0 / 30.0
	b.add_child(sync)
	if interest:
		move = MultiplayerSynchronizer.new()       # (rooted at this node: Godot keeps one synchronizer to a root, and the body's is "Sync")
		move.name = "Move"
		move.root_path = NodePath("..")
		var mcfg := SceneReplicationConfig.new()
		for p in props:
			var np := NodePath(("." + p.substr(7)) if p.begins_with("NetBody:") else ("." + p if p.begins_with(".:") else "../" + p))
			mcfg.add_property(np)
			mcfg.property_set_spawn(np, false)
			mcfg.property_set_replication_mode(np, SceneReplicationConfig.REPLICATION_MODE_ON_CHANGE)
		move.replication_config = mcfg
		move.delta_interval = 1.0 / 30.0
		move.public_visibility = false        # (each guest is let in by _look on the host, and caught up then)
		add_child(move)
		_look_t = (b.get_instance_id() % 20) * (LOOK_EVERY / 20.0)     # (staggered: not every person looks in the same frame)


## Call after the body's starting position is set.
func prime() -> void:
	net_pos = body.position
	net_rot = body.quaternion
	seen_pos = net_pos
	seen_rot = net_rot


func _ready() -> void:
	if not multiplayer.is_server():
		body.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
		body.freeze = true
		# Turned as the host says: a person is locked upright until they fall, and the host lets go of that lock, but
		# nothing told the guest. The physics put them back upright each step, so a guest saw everybody who was down,
		# the dead too, leaning at 30 degrees with their limbs hanging (item 687b-2).
		if not locked:
			body.axis_lock_angular_x = false
			body.axis_lock_angular_z = false


func _sent_to(peer: int) -> bool:
	return peer == 1 or bool(_near.get(peer, false))


func _always_sent() -> bool:
	if filter_off:
		return true
	var h = body.get("holder")
	if h is int and h != 0:
		return true
	var a = body.get("aboard")
	return a is String and a != ""


## Host: is each guest near enough to be sent this person? Changes are made at once.
func _look() -> void:
	var main: Node = get_tree().current_scene
	var players: Node = main.get("players") if main != null else null
	var always := _always_sent()
	var peers := multiplayer.get_peers()
	for peer in _near.keys():
		if not peers.has(peer):
			_near.erase(peer)
	for peer in peers:
		var first := not _near.has(peer)
		var was := bool(_near.get(peer, true))
		var want := true
		if not always and players != null:
			var p: Node3D = players.get_node_or_null(str(peer))
			if p != null:
				var v = p.get("vehicle")
				var at: Vector3 = v.global_position if v is Node3D and is_instance_valid(v) else p.global_position
				want = at.distance_to(body.global_position) <= (NEAR_OFF if was else NEAR_ON)
		if want != was or first:
			_near[peer] = want
			move.set_visibility_for(peer, want)      # (shown again, Godot sends it every watched property as it is now: what changed meanwhile is not lost)


## Guest: draw this person only while the host is sending it (see "Interest" above).
func _hide_far() -> void:
	var main: Node = get_tree().current_scene
	var me: Node3D = main.call("local_player") if main != null and main.has_method("local_player") else null
	var shown := true
	if me != null and not _always_sent():
		var v = me.get("vehicle")
		var at: Vector3 = v.global_position if v is Node3D and is_instance_valid(v) else me.global_position
		shown = at.distance_to(body.global_position) <= (NEAR_OFF if body.visible else NEAR_ON)
	if shown != body.visible:
		body.visible = shown


func _physics_process(delta: float) -> void:
	if multiplayer.is_server():
		net_pos = body.position
		net_rot = body.quaternion
		if interest:
			_look_t -= delta
			if _look_t <= 0.0:
				_look_t += LOOK_EVERY
				_look()
	else:
		if interest and not no_hide:
			_look_t -= delta
			if _look_t <= 0.0:
				_look_t += LOOK_EVERY
				_hide_far()
		if body.get("predicting") == true:       # a guest's own car: simulated here, corrected in core/vehicle.gd
			return
		var ridden = body.get("rider")
		if ridden is int and ridden != 0 and not Net.board_glides:       # a board under someone's feet: put there by core/prop.gd on every machine
			_late.clear()                    # (set free, it glides on from where it is, not from where it was before the ride)
			seen_pos = body.position
			seen_rot = body.quaternion
			return
		if Net.lag > 0.0:
			var now := Time.get_ticks_msec()
			_late.append([now + Net.lag * 500.0, net_pos, net_rot])
			while _late.size() > 1 and _late[1][0] <= now:
				_late.pop_front()
			if _late[0][0] <= now:
				seen_pos = _late[0][1]
				seen_rot = _late[0][2]
				_seen = true
			if not _seen:
				return
		else:
			seen_pos = net_pos
			seen_rot = net_rot
		if body.get("carried_here") == true:     # a thing this guest's player is carrying: moved here, see core/prop.gd
			return
		if body.get("aboard") is String and body.get("aboard") != "":     # someone in a train's car: drawn in its space (core/npc.gd, the metro's L8)
			return
		if interest and not no_snap and body.position.distance_to(seen_pos) > SNAP:      # come near again after a walk not sent: put there, not glided through walls
			var before := body.global_transform
			# (held still while it is put there: a kinematic body is moved by sweeping, and in that one step the joints
			# of a loose body's limbs felt hundreds of metres a second and flung them)
			var mode: RigidBody3D.FreezeMode = body.freeze_mode if body is RigidBody3D else RigidBody3D.FREEZE_MODE_KINEMATIC
			if body is RigidBody3D and not sweeps:
				body.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
			body.position = seen_pos
			body.quaternion = seen_rot.normalized()
			body.force_update_transform()
			if body is RigidBody3D:
				body.freeze_mode = mode
			var limbs := body.get_node_or_null("Limp")
			if limbs != null:
				limbs.call("follow_snap", before)
			return
		var k := 1.0 - exp(-25.0 * delta)
		body.position = body.position.lerp(seen_pos, k)
		body.quaternion = body.quaternion.slerp(seen_rot.normalized(), k)
