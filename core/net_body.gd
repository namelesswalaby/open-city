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


## Add this to a body. `extra` lists more properties of the body to share, e.g. ".:driver_id".
func attach(b: RigidBody3D, extra: Array = []) -> void:
	body = b
	name = "NetBody"
	b.add_child(self)
	var sync := MultiplayerSynchronizer.new()
	sync.name = "Sync"
	var cfg := SceneReplicationConfig.new()
	for p in ["NetBody:net_pos", "NetBody:net_rot"] + extra:
		var np := NodePath(p)
		cfg.add_property(np)
		cfg.property_set_spawn(np, true)
		# Only sends when the value changes, so sleeping objects cost nothing.
		cfg.property_set_replication_mode(np, SceneReplicationConfig.REPLICATION_MODE_ON_CHANGE)
	sync.replication_config = cfg
	sync.delta_interval = 1.0 / 30.0
	b.add_child(sync)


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


func _physics_process(delta: float) -> void:
	if multiplayer.is_server():
		net_pos = body.position
		net_rot = body.quaternion
	else:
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
		var k := 1.0 - exp(-25.0 * delta)
		body.position = body.position.lerp(seen_pos, k)
		body.quaternion = body.quaternion.slerp(seen_rot.normalized(), k)
