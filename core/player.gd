extends CharacterBody3D
## A player on foot. Each player controls their own character and tells everyone where it is.
## Also holds the grab tool and the enter/exit-car logic.
##
## How fast it walks, how high it jumps and what it can climb are data: movement/on_foot.json
## in a mod (see core/movement.gd).
## Climbing: jump at a wall and, if its top is in reach and there is room to stand, the
## player pulls up onto it; a low one is vaulted. Jump towards a higher wall and hold jump
## to catch its top on the way. Rule base:climbing. For scripts:
##     player.find_ledge()      what is there to climb: {} or {top, target, height, vault, ...}
##     player.try_climb()       climb it; false if there is nothing
##     player.stance            "" on foot, "climb" or "vault" while doing it (shared: every machine poses the body)
## Events: player_stance {id, stance} on every machine; player_climbed {id, height, vault} on the player's own.
##
## Crouching (the crouch key, C): lower, slower, steadier with a gun, and a smaller thing to
## hit. A fall faster than "flail" is the "fall" stance; a hard landing is "land" for a
## moment. Stamina is spent by running and swimming fast. All of it is data: "crouch",
## "fall" and "stamina" in movement/on_foot.json. Rules base:fall_harm, base:stamina.
##     player.stand_up()        up from a crouch; false if there is no room
##     player.stamina           0..1 (this machine's own player)      player.winded   spent: cannot run yet
## Events (the player's own machine): player_landed {id, speed}, player_winded {id, winded}.
## Harm from a fall is the host's: player_fell in core/combat.gd.
##
## The guard (right mouse, with empty hands or a weapon whose file has a "block"): the
## "block" stance. It takes the worst of blows from in front (the host's doing), slows
## you, and turns you to face the nearest person ahead, who is then where your blows go
## (lock-on: "guard" in movement/on_foot.json, rule base:lock_on). A hand weapon's blows
## are moves: a combination, a running blow, a blow at someone down (core/combat.gd).
##     player.guard(true / false)   guard up or down          player.locked   who it faces, or null
##     player.last_strike           the pose of the last blow this player was seen to throw
## Event (the player's own machine): player_locked_on {id, target}.
##
## Aiming down the sights (the same key, right mouse or a pad's left trigger, with a gun in
## hand, or anything whose file has "sights"): the camera comes in over the shoulder, the
## view narrows, the crosshair tightens, walking is slower (no running) and shots spread
## less. The numbers are the weapon's "sights", else "sights" in movement/on_foot.json (a
## plain zoom). The player's own machine decides it is aiming; `aiming` is shared, so the
## host spreads that player's shots the same way the guest's own picture of them does. A
## pad's trigger pressed part way comes part way in (the look only; the spread is aimed or
## not). Not in a vehicle, on a board, carrying something, dead, climbing or swimming.
##     player.aiming            aiming now (shared)         player.sight   0..1: how far in the look is (every machine)
##     player.sights_def()      the "sights" of what is in hand, or {} if it cannot be aimed
## Event: player_aiming {id, aiming} on every machine.
##
## Combat and free hands (the "hands" key, K as shipped; a pad steps to "free" with the weapon
## bumpers; rule base:hands_mode; numbers in "hands" in movement/on_foot.json; item 178). In
## combat the click fights as it always did, a weapon is drawn and bare fists are up. With the
## hands free the weapon is put away and the fists are down: the click picks up what the
## crosshair is on, or else is the use key (a door, a bed, a lever, a car: whatever listens for
## "use"), and never fights. A player starts free. Drawing a weapon (a number key, the bumpers,
## or `weapon` set by a script), raising the guard, or pulling a trigger by script brings combat;
## so does a blow or a shot from anybody, and a police chase, for the seconds the data says (the
## host's doing: core/combat.gd). The rule is in one place, not in each weapon: a mod's weapon
## needs nothing. The host keeps who is in which; a player's own machine shows its own choice at
## once ("own_wait") and then takes the host's word. In a car the click is the horn (or a tank's
## gun), whatever the mode.
##     player.armed()           in combat now (every machine)       player.set_hands(on)   own machine: ask for it
## Event: player_hands {id, armed} on the player's own machine when it asks.

const Prop := preload("res://core/prop.gd")
const Vehicle := preload("res://core/vehicle.gd")
const SelfDrive := preload("res://core/self_drive.gd")
const Look := preload("res://core/look.gd")
const Figure := preload("res://core/figure.gd")
const Footsteps := preload("res://core/footsteps.gd")
const Wardrobe := preload("res://core/wardrobe.gd")
const Limp := preload("res://core/limp.gd")
const Movement := preload("res://core/movement.gd")
const Skate := preload("res://core/skate.gd")
const Controls := preload("res://core/controls.gd")
const Ui := preload("res://core/ui.gd")
const Options := preload("res://core/options.gd")
const Rumble := preload("res://core/rumble.gd")
const Aboard := preload("res://core/aboard.gd")
const CineCam := preload("res://core/cine_cam.gd")
const Seats := preload("res://core/seats.gd")

const FIGURE := "base:person"      # which figure (a file in a mod's figures/ folder) players wear

const REACH := 8.0
const LOOK := 0.0025               # radians a screen pixel of mouse movement turns the view, times the options' mouse look speed

var peer_id := 1
var in_car := false            # shared with everyone
## How this body moves over the ground, on every machine (item 214): its own speed for the body a
## machine moves, and for anybody else's worked out from where the network puts it, smoothed. The
## host tells a walk into somebody (a nudge) from a run (knocked down) by it (core/npc.gd _bumped_by).
var foot_v := Vector3.ZERO
var _foot_last := Vector3.INF
var _meant_v := Vector3.ZERO
var _meant_frame := -10
var weapon := ""               # id of the weapon in hand, "" = bare hands (the grab tool). Shared.
var dead := false              # worked out on every machine from the health the host shares
var stance := ""               # "" on foot; "climb" or "vault" while pulling up onto something; "swim" or "dive" in water; "crouch"; "fall" coming down fast; "land" for a moment after a hard landing. Shared.
var breath := 1.0              # 1 = full lungs, 0 = none left. Each machine keeps its own player's (it is not shared).
var swims := 0                 # how many times this player has been seen to go into the water on this machine
var _swim := false             # this machine's own player is afloat
var _swim_v := Vector2.ZERO    # how fast it is swimming over the ground (it eases: water has some glide)
var _drown_wait := 0.0
var _prone := 0.0              # on land a downed body lies at ground level
var _lie := 0.0                # how far the body lies forward now, in radians (it eases into a swim and out)
var locked: Node3D             # who this machine's own player has their guard up at, or null
var aiming := false            # aiming down the sights (see the top of this file). Shared: the host spreads this player's shots by it.
var sight := 0.0               # 0..1: how far in the aim's look is now, eased (every machine, from `aiming`)
var _aim_key := false          # the aim key is held with something aimable in hand (this machine's own player)
var _aim_depth := 1.0          # how far in to go: 1 for the mouse, the pad trigger's pressure (0.35..1) for a pad
var _aim_shown := false        # (for the player_aiming event)
var _base_fov := 75.0          # the camera's field of view at the hip
var aim_test := -1.0           # tests: above 0 holds the aim key as if pressed (a pad's depth); 0 lets go; below 0 leaves it to the player
var last_strike := ""          # the pose of the last blow this player was seen to throw on this machine
var _guard_key := false        # the guard key is held
var _lock_mark: Node3D         # the mark over the one faced (this machine's own player only)
var stamina := 1.0             # 1 = fresh, 0 = spent. Each machine keeps its own player's (it is not shared).
var winded := false            # spent: no running until some of it is back ("again" in movement/on_foot.json)
var landings := 0              # how many hard landings this player has been seen to make on this machine
var _working := false          # running or swimming fast this step (what stamina is spent on)
var _rest := 0.0               # seconds still to wait before stamina starts coming back
var _land_for := 0.0           # seconds left bent double after a hard landing
var _duck := 0.0               # how far down the body is now, 0 standing .. 1 crouched (it eases)
var _eye := 1.6                # how high the camera's pivot sits above the feet now
var climbs := 0                # how many climbs and vaults this player has finished on this machine (its own)
var thrashes := 0              # how many times this player, down in the water, has heaved at it with the jump key and got nowhere (its own)
var bails_out := 0             # times this player bailed out of a fast vehicle, the use key held (item 297)
var knocked_downs := 0         # times the host knocked this player off their feet (knock_down; items 611, 612)
var crash_kicks := 0           # crashes that jolted this player's camera (item 611), and the last one's size in metres
var last_crash_kick := 0.0
var _crash_kick := 0.0
var _crash_kick_t := 0.0
static var crash_kick_break := OS.get_cmdline_user_args().has("--crashkick-break")
var _stance_shown := ""
var _climb: Dictionary = {}    # the climb under way: {from, top, target, height, vault, into, t, time}
# Made faults (tools/climb_cancel.gd): "keep" cancels no climb, "stay" cancels it where the body is.
static var climb_cancel_break := "keep" if OS.get_cmdline_user_args().has("--climbcancel-break=keep") else ("stay" if OS.get_cmdline_user_args().has("--climbcancel-break=stay") else "")
var _probe: CapsuleShape3D     # a body a little smaller than our own, for asking whether there is room

var is_local := false
var pitch := -0.2               # how far up (+) or down (-) this player is looking, in radians. Shared, so others see where a gun points.
# Item 291: where this player's camera is, which way it looks, and its lens (vertical field of view in
# degrees, width / height of the screen). Shared, so the host puts traffic on and takes it off only out
# of every player's sight (core/view_cone.gd). view_lens.x 0: not known yet (the old facing test).
var view_at := Vector3.ZERO
var view_dir := Vector3.ZERO
var view_lens := Vector2.ZERO
var first_person := false
var _cine: Node                   # the cinematic camera while riding (core/cine_cam.gd; item 323), made on the first press


func cine_on() -> bool:
	return _cine != null and _cine.on
var hold_dist := 3.0

var pivot: Node3D
var arm: SpringArm3D
const CAM_R := 0.22               # the camera arm's ball (item 715)
var shoulder_unchecked := false   # test only: today's arm, which does not look for walls
var cam: Camera3D
var mask_test := false        # a check's own covered face (tools/alive.gd): the look's pieces otherwise (item 298)
var idle_cam: Node = null      # core/idle_cam.gd: the view wanders when left alone (item 298)
var body_mesh: Node3D             # everything you see of the player hangs from this, at chest height
var _limp: Node                   # the ragdoll for when this player is dead (core/limp.gd)
var _trunk: AnimatableBody3D      # rides on the visible body; a limp body's limbs hang from it
var _fall := 1.0                  # 0 to 1: how far a dying body has tipped over
var figure: Node3D                # the modelled body (null if the model is missing: then a capsule stands in)
var _tint_mat: ShaderMaterial     # the part of the body that carries the player's own colour
var _lost_shown: Array = []       # the lost parts the body currently shows
var col: CollisionShape3D

var vehicle: Vehicle              # the vehicle this player is in, driving it or riding in it
var pending_vehicle: Vehicle
var _stale_hold := 0              # seats let go for that reason, for the check
var _over := 0.0                   # seconds we go on waiting for the host's answer to moving over to the empty wheel (_no_way_out)
var _stale_seat := 0.0             # how long the host has had us in a seat we are not in (item 724)
var pending_ride: Vehicle         # a passenger seat asked for and not yet given
var riding := -1                  # the passenger seat this player sits in (core/vehicle.gd "Passengers"), -1 at the wheel or on foot
var held: Prop
var _car_state_applied := false
var weld_first := ""
var auto_aim = null            # ...and aim a tank's gun: Vector2(turret to the left, gun up), radians from the hull
var auto_drive = null          # a script can drive for this player: Vector3(throttle, steer, brake); null = the keyboard
var self_drive: SelfDrive
var drive_profile := -1        # which of self-drive's ways of driving (mods/base/traffic/self_drive.json), -1 the file's default; kept between uses
var auto_hand := 0.0          # with auto_drive: the handbrake (0 to 1)
var car_look := 0.0            # how far the view is turned away from straight behind the car
var _look_idle := 0.0
var _main: Node
var _rumble_hp := -1.0             # (core/rumble.gd: what this machine's own player feels)
var _rumble_car: Node = null
var _rumble_car_hp := 0.0
var _rumble_v := Vector3.ZERO
var _rumble_rough := false
var _rumble_crash_at := 0
var _gun: Node3D                # the weapon the body holds: its model in the figure's hand
var _gun_view: Node3D           # the same weapon in front of the camera, for the first-person view (your own player only)
var _muzzle := Vector3.ZERO     # where shots leave the weapon, in its model's own space
var _pose := ""                 # the pose the weapon in hand asks for
var _strike := 0.0              # seconds left of a strike pose (a punch)
var strikes := 0                # blows this player has been seen to throw on this machine (odd ones with the right hand)
var _hands_view: Node3D         # two fists in front of the camera, for the first-person view (your own player only)
var _hands_conf: Dictionary = {}    # the "view_hands" they were made from
var _hands_rest := false        # the weapon in hand keeps them up between blows (fists); otherwise they come up only to strike
var fists_up := 0.0             # empty hands: seconds the fists stay up after a blow or a guard (the bare_hands weapon's "stays_up"); on every machine
var _hands_up := 0.0            # 0 out of sight below the view, 1 up where they rest
var _hand_t := -1.0             # seconds into the jab now showing; below 0 for none
var _hand_len := 0.3            # how long a jab takes in the view
var _hand_side := 1             # which fist is jabbing: 1 right, -1 left
var _view_at := Vector3.ZERO    # where the first-person gun rests, from the camera
var _view_rot := Vector3(0, PI, 0)      # ...and how it is turned there (models face +Z; the camera looks along -Z)
var _swing_conf: Dictionary = {}        # the weapon's "view_swing": what a blow does to it in that view
var _swing_t := -1.0            # seconds into the swing now showing in that view; below 0 for none
var _view_kick := 0.0           # 1 just after a shot, back to 0 in a moment
var _view_kick_by := 0.0        # how hard the last shot kicked
var _weapon_shown := ""
var _armed_shown := -1          # (whether combat was on when the weapon was last shown: -1 not yet)
var _own_armed := false         # this machine's own player: the mode it last asked for...
var _own_until := 0             # ...shown until then (ms), before the host's word is taken
var _click_use := false         # free hands: the click is holding the use key down
var click_horn := false         # in a car: the click holds the horn
var _trigger := false
var _winding := ""              # the weapon this machine's own player is winding up, the button held (core/combat.gd, "charge")
var _wind_idle := 0             # steps since that was last looked at (_wind_on): more than one, and the step went another way (a seat, a board, a climb, water)
var _wound_up := false          # the body shown is in the pose of winding one up
var _pad_fire := false          # the pad's fire trigger is down (read each frame; see _pad_step)
var _gun_click := false         # the left mouse button went down in a vehicle with a gun (fired in _tank_gun)
var _pad_aim := false           # the pad's left trigger is down
var _under := 0.0               # seconds spent under the ground (see _under_ground_check)
const LIFT_OLD_ARG := "--lines-break=lift"   # made fault: the lift as before the metro's L3, blind to a line's box (tools/lines.gd's "walk it" must FAIL)
static var LIFT_OLD := OS.get_cmdline_user_args().has(LIFT_OLD_ARG)
static var HELI_OLD := OS.get_cmdline_user_args().has("--helikeys-break")    # made fault: a helicopter's controls as before item 240 (an aeroplane's keys, no engine switch; tools/heli_keys.gd must FAIL)
static var HANDS_OLD := OS.get_cmdline_user_args().has("--hands-break")     # made fault: the click as before item 178, fighting whatever the mode (tools/hands.gd must FAIL)
var auto_move := false          # walking on by itself (the auto_move key); forward or back stops it
var auto_engine := true         # tests: a script's auto_drive asking a helicopter to climb starts its engine (false: it must press the engine key, tools/heli_keys.gd)
var _engine_asked := 0          # when the engine was last asked for that way (ms)
var _run_on := false            # running is switched on (only with the options' run toggle)
var _still := 0.0               # seconds with no push on the keys or stick (the run toggle drops after a moment)
var lifted := 0                 # times this player was found under the ground and put back on it
var _next_fire := 0.0
var _knock := Vector3.ZERO      # being thrown by something (a car); fades out
var _leave_held := 0.0          # seconds the use key has been held to get out in the air (item 212; 0: not holding)
var _leave_mark: Control        # the mark that fills meanwhile (_leave_mark_show)
var _leave_fast := false        # the use key pressed in a ground vehicle going fast (item 297): a tap stops first, held it bails out
var stop_to_leave := false      # tapped at speed: the brakes are on and we get out once it has slowed (throttle cancels it)
var _look_v := Vector2.ZERO     # the right stick's turn, a second, after its weight (controls "look" "weight", item 297)
var _held_for_ground := 0       # steps spent waiting for the ground here to be built (see _physics_process)
var _restand := -1              # steps since a teleport while ground a block scene builds may still come in over us (_restand_on_ground); -1: none
var restand_off := false        # the made fault (tools/village_ground.gd, --villageground-norestand): left under such ground, as before item 72
var _solid_in := 0              # physics frames until the body is solid again after leaving a car
var footsteps = Footsteps.new()      # this body's footsteps, on every machine from its own motion (core/footsteps.gd; pool P91)
var aboard := ""                # the walkable thing (a train's car) this player stands in, "" when none. Shared: core/aboard.gd
var aboard_at := Vector3.ZERO   # ...their feet in its own space. Shared
var aboard_yaw := 0.0           # ...their facing in its own space. Shared
var aboard_refused := 0         # the host: claims to be aboard it did not take (tests)
var _aboard_state := {}         # core/aboard.gd's own (the thing carried in, or the late queue drawn)
var seat := ""                  # its own machine: the seat sat on (core/seats.gd names it), "" standing. Sat on at once; the host's table says who keeps it
var _seat_t := 0.0              # seconds since sitting down (the body moves onto the seat over sit.time)
var _seat_from := Vector3.ZERO  # where the body stood when it sat (refused, it stands there again)
var _seat_hold := 0.0           # seconds a direction has been held while seated (getting up)
var _seat_prop: Node = null     # the loose thing sat on, whose collision with this body is off (every machine)
var _seat_turned := false       # the body is turned to its seat (every machine)
var _seat_drawn := ""           # the seat it was last drawn on (every machine; a death lets the body off it)
var _ride_v := Vector3.ZERO     # a moving thing's speed, kept after stepping off it (its own machine)
static var step_far_only := false      # (tools/step_over.gd --stepover-break=treads: a step up tried at the one distance, as it was)
var _off_floor := 0.0           # seconds since the feet were last on the ground (a step up is taken only just off it)
var stepped_up := 0.0           # metres stepped up onto things so far, all told (its own machine; read by tools/step_over.gd)
# On a board (core/skate.gd; DEVLOG Iteration 147). The board is a prop the host says we
# ride (its `rider`); the body is moved here, on this machine, as walking is.
var board: Node3D               # the board this machine's own player rides, or null
var pending_board: Node3D       # a board asked for and not yet given
var _board_asked := 0           # when it was asked for (ms)
var auto_ride = null            # a script can ride for this player: Vector3(push, steer, brake); null = the keys
var auto_ollie := false         # ...and pop one ollie (true for one step)
var auto_fast := false          # ...with the run key held
var _pop_buffer := 0.0          # jump pressed just before landing
var _air_turn := 0.0             # signed rotation of the deck during this jump
var _riding_board := false      # on a board (board may read null once the board is freed)
var skate_v := 0.0              # the speed along the nose (m/s; below 0 rolling tail first). Its own machine's.
var skate_stats := {"rides": 0, "ollies": 0, "landed": 0, "met": 0}      # for the tests
var _kick_t := 0.0              # seconds left of the kick under way
var _kick_wait := 0.0           # seconds before the next kick may begin
var _ollie_wait := 0.0          # seconds before the next ollie may pop
var _skate_n := Vector3.UP      # the ground's normal under the board, as last seen
var _skate_shown := false
var _grind: Dictionary = {}     # on an edge: {pts (the polyline, in the world), i (its piece), u (metres along it), dir}; {} when not
var _grind_wait := 0.0          # seconds before another edge may be caught (not the one just left)
var grind_balance := 0.0        # -1 to 1 on an edge (core/skate.gd balance_step); past either, a bail
var _bail_t := 0.0              # seconds since a bail began (its own machine)
var _bail_up := 0.0             # seconds spent getting up
var _bail_conf: Dictionary = {} # the bail's numbers, from the board, the blow or the fall
var _bail_tip := 0.0            # 0 to 1: how far a bailed body has tipped over (every machine, from the stance)
var _bail_limp := false
var _impact := 0.0
var _rise_time := 0.0
var _landing := 0.0
var _fall_y := 0.0
var _fall_speed := 0.0
var limp: bool:                 # down: true while bailed (the fight code asks whether someone is on the ground)
	get:
		return stance == "bail"


func setup(id: int) -> void:
	peer_id = id
	name = str(id)
	floor_snap_length = 0.35      # stay on the ground walking downhill instead of hopping
	floor_max_angle = deg_to_rad(50.0)

	col = CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.35
	capsule.height = 1.8
	col.shape = capsule
	col.position.y = 0.9
	add_child(col)

	body_mesh = Node3D.new()
	body_mesh.position.y = 0.9
	add_child(body_mesh)
	_build_body()
	# Something for the limbs to hang from when the body goes limp. It touches nothing.
	_trunk = AnimatableBody3D.new()
	_trunk.name = "Trunk"
	_trunk.sync_to_physics = false
	_trunk.collision_layer = 0
	_trunk.collision_mask = 0
	var dot := CollisionShape3D.new()
	var dot_shape := SphereShape3D.new()
	dot_shape.radius = 0.05
	dot.shape = dot_shape
	_trunk.add_child(dot)
	body_mesh.add_child(_trunk)
	_limp = Limp.new()
	add_child(_limp)
	_limp.setup(figure, _trunk)
	_limp.ignore = [self]

	var sync := MultiplayerSynchronizer.new()
	sync.name = "Sync"
	var cfg := SceneReplicationConfig.new()
	for p in [".:position", ".:rotation", ".:in_car", ".:weapon", ".:pitch", ".:stance", ".:aiming", ".:aboard", ".:aboard_at", ".:aboard_yaw", ".:view_at", ".:view_dir", ".:view_lens"]:
		var np := NodePath(p)
		cfg.add_property(np)
		cfg.property_set_spawn(np, true)
		cfg.property_set_replication_mode(np, SceneReplicationConfig.REPLICATION_MODE_ALWAYS)
	sync.replication_config = cfg
	add_child(sync)

	set_multiplayer_authority(id)


func _ready() -> void:
	_main = get_tree().current_scene
	is_local = is_multiplayer_authority()
	if not is_local:
		_good_at = Transform3D(Basis.from_euler(rotation), position)
		get_node("Sync").synchronized.connect(_check_shared)
	if multiplayer.is_server() and not is_local:       # see core/vehicle.gd _ready
		for v in get_tree().get_nodes_in_group("vehicles"):
			v.add_collision_exception_with(self)
	if is_local:
		Hooks.on("vehicle_crash_heard", _crash_heard)     # (the camera's jolt, item 611)
	if not is_local or DisplayServer.get_name() == "headless":
		return
	make_view()


## Item 298: crouched, on foot, with the face covered (a piece of their look that steps.json "masked"
## names): steps softer and the police slower to see them. Upright, or in a vehicle, no difference.
func masked_sneak() -> bool:
	if stance != "crouch" or vehicle != null or dead:
		return false
	if mask_test:
		return true
	var looks = Net.shared.get("looks", {})
	return looks is Dictionary and Footsteps.covers_face(looks.get(int(str(name)), looks.get(str(name), {})))


## The local player's view: the pivot, the arm and the camera. Not made on a headless copy, where
## nothing is drawn; without it the player takes no input events (_unhandled_input: the mouse, its
## buttons, E, the number keys). A check that plays with made-up events headless calls it itself
## (tools/handplay.gd).
func make_view() -> void:
	if cam != null:
		return
	pivot = Node3D.new()
	pivot.position.y = 1.6
	add_child(pivot)
	arm = SpringArm3D.new()
	arm.spring_length = 3.5
	arm.position.x = 0.5
	var ball := SphereShape3D.new()       # item 715: a ray started inside a wall and the camera saw through it
	ball.radius = CAM_R
	arm.shape = ball
	arm.add_excluded_object(get_rid())
	pivot.add_child(arm)
	cam = Camera3D.new()
	cam.far = 2500.0        # the far view (core/far_view.gd) reaches right across the map
	_base_fov = cam.fov
	arm.add_child(cam)
	cam.make_current()
	pivot.rotation.x = pitch
	idle_cam = load("res://core/idle_cam.gd").new()      # the view wanders when left alone (item 298)
	idle_cam.player = self
	add_child(idle_cam)


## Which of slot_1 to slot_9 an event presses (0 to 8), or -1.
func _slot_of(event: InputEvent) -> int:
	if not (event is InputEventKey or event is InputEventJoypadButton):
		return -1
	for n in 9:
		var a := "slot_%d" % (n + 1)
		if InputMap.has_action(a) and event.is_action_pressed(a):
			return n
	return -1


func _stop_drive(reason: String) -> void:
	if self_drive == null:
		return
	self_drive.sample(_main, reason)
	self_drive = null
	if _main and not dead:
		_main.toast(reason)


func _toggle_drive() -> void:
	if self_drive != null:
		_stop_drive("Self-drive off")
		return
	if not is_local or dead or riding >= 0 or not SelfDrive.eligible(vehicle, peer_id) or stop_to_leave or auto_drive != null:
		return
	var assist := SelfDrive.new()
	assist.use_profile(drive_profile if drive_profile >= 0 else SelfDrive.default_profile())
	if not assist.start(_main.city, vehicle, _main.map_view.waypoint):
		_main.toast(assist.ended)
		return
	self_drive = assist
	if assist.target != null:
		_main.map_view._find_route()
	assist.releasing_throttle = Input.is_action_pressed("drive_fwd")
	auto_move = false
	var mode := ("Cruising" if assist.target == null else "Driving to waypoint") + ("  ·  " + assist.profile_name if assist.profile_name != "" else "")
	_main.toast(mode + ("  ·  recording" if assist.record(_main) else "  ·  log unavailable"))


## The next of self-drive's ways of driving, at once if it is driving, else for the next time.
func next_drive_profile() -> void:
	var count := SelfDrive.profiles().size()
	if count == 0:
		return
	drive_profile = posmod((drive_profile if drive_profile >= 0 else SelfDrive.default_profile()) + 1, count)
	if self_drive != null:
		self_drive.use_profile(drive_profile)
	var shown := SelfDrive.new()
	shown.use_profile(drive_profile)
	if _main:
		_main.toast("Self-drive: " + shown.profile_name)


func _unhandled_input(event: InputEvent) -> void:
	if not is_local or cam == null or Net.ui_open:
		return
	# The click that takes the mouse into the window is nothing else (core/net.gd, clicks_armed).
	if event is InputEventMouseButton and not Net.click_passes(event):
		get_viewport().set_input_as_handled()
		return
	if event is InputEventMouseMotion:
		Net.note_motion()
	# Item 323: any key but the view key and walking (getting up from a seat is walking) leaves the cinematic camera, and does what it does.
	# Item 362: nor driving or flying what one rides (Space climbs a helicopter): base:cinema_camera "keep_keys" (core/cine_cam.gd keeps).
	if cine_on() and event is InputEventKey and event.pressed and not event.is_echo() and not event.is_action("view") and not CineCam.keeps(event):
		_cine.stop()
	# Dead: a click, or jump (a pad's A), asks the host to come back (base:respawn_on_click).
	if dead and ((event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT) or event.is_action_pressed("jump") or event.is_action_pressed("fire")):
		ask_back()
		return
	if event is InputEventMouseMotion:
		# Grabbing the mouse can produce one huge fake movement; ignore the first moments.
		if Time.get_ticks_msec() < Net.look_from:
			return
		# screen_relative is in real screen pixels, so look speed does not change with window size.
		if vehicle != null or board != null:           # in a car (or on a board) the mouse looks around; the view drifts back behind
			car_look = wrapf(car_look - event.screen_relative.x * look_per_unit(), -PI, PI)
			_look_idle = 0.0
		else:
			rotate_y(-event.screen_relative.x * look_per_unit())
		pitch = clampf(pitch - event.screen_relative.y * look_per_unit(), -1.4, 1.2)
		pivot.rotation.x = pitch
	elif event is InputEventMouseButton:
		match event.button_index:
			MOUSE_BUTTON_LEFT:
				_primary(event.pressed)
			MOUSE_BUTTON_RIGHT:
				_aim_depth = 1.0
				_secondary(event.pressed)
			MOUSE_BUTTON_WHEEL_UP:
				hold_dist = minf(hold_dist + 0.4, 10.0)
			MOUSE_BUTTON_WHEEL_DOWN:
				hold_dist = maxf(hold_dist - 0.4, 1.5)
	elif held != null and not event.is_echo() and InputMap.has_action("hold_further") and (event.is_action_pressed("hold_further") or event.is_action_pressed("hold_nearer")):
		# A pad has no wheel: while a thing is held the d-pad's up and down push and pull it,
		# before they open the spawn menu or delete (tools/padmap.py, mods/base/controls/).
		hold_dist = clampf(hold_dist + (0.4 if event.is_action_pressed("hold_further") else -0.4), 1.5, 10.0)
		get_viewport().set_input_as_handled()
	elif _slot_of(event) >= 0:
		_select(_slot_of(event))      # slot_1 = hands, slot_2 and up = weapons (keys 1 to 9 as shipped)
	elif dead:
		return
	elif vehicle != null and InputMap.has_action("auto_move") and event.is_action_pressed("auto_move"):
		_toggle_drive()
	elif vehicle != null and riding < 0 and InputMap.has_action("drive_profile") and event.is_action_pressed("drive_profile"):
		next_drive_profile()
	elif auto_move and (event.is_action_pressed("move_fwd") or event.is_action_pressed("move_back")):
		auto_move = false               # (as an event too, so the quickest tap stops it)
	elif event.is_action_pressed("sprint") and Options.run_toggle and vehicle == null:
		_run_on = not _run_on
	elif InputMap.has_action("auto_move") and event.is_action_pressed("auto_move") and vehicle == null:
		auto_move = not auto_move
	elif InputMap.has_action("hands") and event.is_action_pressed("hands") and not event.is_echo() and vehicle == null:
		set_hands(not armed())          # (in a car it does nothing: the click there is the horn)
	elif (event.is_action_pressed("weapon_next") or event.is_action_pressed("weapon_prev")) and vehicle == null:
		_cycle(1 if event.is_action_pressed("weapon_next") else -1)      # (in a car the same buttons turn the radio dial)
	elif event.is_action_pressed("use"):
		_stop_drive("Self-drive off")
		if vehicle != null and vehicle.leave_hold() > 0.0:
			_leave_held = maxf(_leave_held, 0.001)      # in the air: held, not tapped, gets out (_leave_step); a press again while held does not start it over
		elif vehicle != null and _too_fast_to_step_out():
			_leave_fast = true                          # (item 297) a tap brakes and then gets out; held, a bail at speed (_leave_step)
			_leave_held = maxf(_leave_held, 0.001)
		elif stop_to_leave:
			stop_to_leave = false                       # a second tap while it brakes: changed our mind
		else:
			_use()
	elif InputMap.has_action("ride") and event.is_action_pressed("ride"):
		_ride()
	elif event.is_action_pressed("view"):
		# Item 323: riding (aboard, or a passenger), third person, first person, the cinematic camera (core/cine_cam.gd), and round.
		if cine_on():
			_cine.stop()
			first_person = false
		elif first_person and CineCam.can(self) and CineCam.allowed():
			if _cine == null:
				_cine = CineCam.new()
				add_child(_cine)
				_cine.setup(self, _main)
			_cine.start()
			return
		else:
			first_person = not first_person
		if vehicle != null:           # the seat view looks out level; the view from behind looks down a little
			pitch = -0.14 if first_person else -0.25
			car_look = 0.0
		_update_camera()
	# The build keys do nothing in a seat (item 212): X beside S aimed from the chase camera
	# through the aircraft and deleted it, Z undid the helicopter just spawned, and everyone in
	# it was on foot in the air.
	elif vehicle != null and not _build_in_seat() and (event.is_action_pressed("weld") or event.is_action_pressed("unweld") or event.is_action_pressed("undo") or event.is_action_pressed("remove")):
		return
	elif event.is_action_pressed("weld"):
		_weld_click()
	elif event.is_action_pressed("unweld"):
		var target := _aim()
		if target and target.collider is RigidBody3D:
			get_tree().current_scene.rpc_id(1, "request_unweld", target.collider.name)
			get_tree().current_scene.toast("Unwelded")
	elif event.is_action_pressed("undo"):
		get_tree().current_scene.rpc_id(1, "request_undo")
	elif event.is_action_pressed("remove"):
		var hit := _aim()
		if hit and (hit.collider is Prop or hit.collider is Vehicle):
			get_tree().current_scene.rpc_id(1, "request_remove", hit.collider.name)


func _physics_process(delta: float) -> void:
	if _winding != "":
		_wind_idle += 1
		if _wind_idle > 1:
			_wind_drop()
	if self_drive != null and (dead or not in_car or riding >= 0 or not SelfDrive.eligible(vehicle, peer_id) or self_drive.car != vehicle):
		_stop_drive("Self-drive ended")
	_foot_step(delta)
	if in_car != _car_state_applied:
		_car_state_applied = in_car
		preload("res://core/foley.gd").car(_main, self, in_car)      # the car's door, and its engine starting (card S01), on every machine
		body_mesh.visible = not in_car and not (is_local and first_person)      # (your own body is never drawn over your own eyes: it used to come back when you got out)
		# In a car the body touches nothing. It is switched off by layer, not by disabling the
		# shape, and switched back on a few frames after getting out: a body that jumps a long
		# way in one step while solid flings whatever it touches (it used to kick the car).
		if in_car:
			collision_layer = 0
			collision_mask = 0
			_solid_in = 0
		else:
			_solid_in = 3
	if _solid_in > 0:
		_solid_in -= 1
		if _solid_in == 0 and not in_car:
			collision_layer = 1
			collision_mask = 1
	if is_local and not in_car:
		_under_ground_check(delta)
		if _main != null and _main.get("city") != null:
			_main.city.pass_seabed(self)         # (item 354: through the seabed's slab in a sealed volume under it)
	if _main != null:
		footsteps.tick(self, _main, delta, in_car or dead or riding >= 0 or aboard != "" or on_board())
	if is_local and _main != null:
		_rumble_step(delta)
	if is_local:
		if aim_test >= 0.0:
			_aim_key = aim_test > 0.0
			_aim_depth = clampf(aim_test, 0.35, 1.0) if aim_test > 0.0 else _aim_depth
		aiming = _aim_key and can_aim()
		if vehicle != null or in_car or dead:
			_show_stopped(false)
	if aiming != _aim_shown:
		_aim_shown = aiming
		Hooks.emit("player_aiming", {"id": peer_id, "aiming": aiming})
	var cut: Array = Net.shared.get("lost", {}).get(peer_id, [])
	if cut != _lost_shown:
		show_lost(cut)
	if weapon != _weapon_shown and weapon != "" and is_local and not armed():
		set_hands(true)                  # a weapon taken out (by a key or a script) is drawn: combat
	var in_combat := armed()
	if weapon != _weapon_shown or int(in_combat) != _armed_shown:
		preload("res://core/foley.gd").hands(_main, self, _weapon_shown != "" and _armed_shown == 1, weapon != "" and in_combat, weapon != _weapon_shown)      # drawn or put away (card S01)
		_weapon_shown = weapon
		_armed_shown = int(in_combat)
		_show_weapon()
	if in_combat and weapon == "" and stance != "block" and not dead:
		fists_up = maxf(fists_up, float(Movement.conf()["hands"].get("fists_up", 0.5)))     # in combat bare fists stay up
	# A guest can read the drop from the heights it already receives.
	if not is_local and stance == "fall":
		_fall_speed = maxf(_fall_speed, (_fall_y - global_position.y) / delta) if _stance_shown == "fall" else 0.0
		_fall_y = global_position.y
	if stance != _stance_shown:
		var from_fall := _stance_shown == "fall"
		var was_wet: bool = _stance_shown == "swim" or _stance_shown == "dive"
		_stance_shown = stance
		var stance_conf: Dictionary = Movement.conf()
		if stance == "block" and weapon == "":
			raise_fists()
		if figure:
			var stance_poses: Dictionary = stance_conf["climb"].get("poses", {}).duplicate()
			stance_poses.merge(stance_conf["swim"].get("poses", {}))
			stance_poses.merge(stance_conf["fall"].get("poses", {}))
			stance_poses["sit"] = str(stance_conf.get("sit", {}).get("pose", "sit"))
			if on_board():
				var rb := ridden_board()
				var bp: Dictionary = (rb.ride if rb else Skate.DEFAULTS)["poses"]
				stance_poses.merge({"skate": bp.get("ride", ""), "skate_push": bp.get("push", ""), "skate_air": bp.get("air", ""), "skate_grind": bp.get("grind", "")})
			# Crouching, and a hard landing, are taken by the legs, under whatever the arms are doing.
			figure.under = str(stance_conf["crouch"].get("pose", "")) if stance == "crouch" else (str(stance_conf["fall"].get("land_pose", "")) if stance == "land" else "")
			figure.pose = str(guard_def().get("pose", _pose)) if stance == "block" else (str(stance_poses.get(stance, _pose)) if stance != "" else _pose)
			figure.flip = false
		_set_height(stance == "crouch" or stance == "bail")      # (a body down after a bail is not a pillar)
		# A bail: the limbs go limp, on every machine, from the stance alone (core/limp.gd); up again, they are pulled back.
		if (stance == "bail") != _bail_limp and _limp and not dead:
			_bail_limp = stance == "bail"
			if _bail_limp:
				if not is_local and from_fall:
					var landing: Dictionary = stance_conf["fall"].get("landing", {})
					_impact = clampf(_fall_speed / float(landing.get("full_speed", INF)), 0.0, 1.0)
				_landing = 0.0
				var recovery: Dictionary = stance_conf["fall"].get("landing", {})
				_rise_time = lerpf(float(recovery.get("rise", 0.3)), float(recovery.get("hard_rise", 0.3)), _impact)
				_limp.start({}, _impact)
			else:
				_limp.stop(0.35)
				_impact = 0.0
		if (stance == "swim" or stance == "dive") and not was_wet:
			swims += 1
			_splash()
		if stance == "land":
			landings += 1
			_thud()
		Hooks.emit("player_stance", {"id": peer_id, "stance": stance})
	if fists_up > 0.0 and weapon == "" and stance != "block":
		fists_up -= delta
		if fists_up <= 0.0:              # the fight has gone quiet: the fists come down
			_pose = ""
			_hands_rest = false
			if figure and _strike <= 0.0 and (stance == "" or stance == "crouch"):
				figure.pose = ""
				figure.flip = false
	if figure:
		figure.aim = pitch if _pose != "" and (stance == "" or stance == "crouch") and not dead else 0.0
		if _strike > 0.0:
			_strike -= delta
			if _strike <= 0.0 and (stance == "" or stance == "crouch" or stance == "block"):
				figure.pose = str(guard_def().get("pose", _pose)) if stance == "block" else _pose
				figure.flip = false
	var wind: Array = _main.combat.winding.get(peer_id, []) if _main and _main.get("combat") != null else []
	if figure and (stance == "" or stance == "crouch"):      # winding up a blow, or done with it
		if not wind.is_empty():
			var drawn := str(_main.combat.charge_def(str(wind[0])).get("pose", _pose))
			if figure.pose != drawn:         # (also after crouching or standing up, which set their own)
				_strike = 0.0
				figure.pose = drawn
			_wound_up = true
		elif _wound_up:
			_wound_up = false
			if _strike <= 0.0:
				figure.pose = _pose
	if is_instance_valid(_hands_view):
		_update_hands(delta)
	if is_instance_valid(_gun_view):
		_gun_view.visible = first_person and not in_car and not dead
		_view_kick = maxf(0.0, _view_kick - delta / 0.16)
		var back: float = _view_kick * _view_kick_by
		# A hand weapon's blow, in this view: out fast, back slower (as the fists do).
		var swing := 0.0
		if _swing_t >= 0.0:
			_swing_t += delta
			var su: float = _swing_t / maxf(0.05, float(_swing_conf.get("time", 0.3)))
			if su >= 1.0:
				_swing_t = -1.0
			else:
				swing = 1.0 - pow(1.0 - su / 0.35, 2.0) if su < 0.35 else 1.0 - smoothstep(0.5, 1.0, su)
		var swing_turn := Prop._v3(_swing_conf.get("turn", []), Vector3.ZERO) * (PI / 180.0)
		_gun_view.position = _view_at + Vector3(0, 0.012, 0.045) * back + Prop._v3(_swing_conf.get("move", []), Vector3.ZERO) * swing
		_gun_view.rotation = _view_rot + Vector3(-0.06 * back, 0, 0) + swing_turn * swing
		if not wind.is_empty():              # drawn back as it winds up, and shaking
			var full: float = _main.combat.charge_of(peer_id)
			var wv = _main.combat.charge_def(str(wind[0])).get("view")
			if wv is Dictionary:
				var shake := float(wv.get("shake", 0.0)) * full
				_gun_view.position += Prop._v3(wv.get("move", []), Vector3.ZERO) * sqrt(full) + Vector3(randf_range(-shake, shake), randf_range(-shake, shake), 0.0)
				_gun_view.rotation += Prop._v3(wv.get("turn", []), Vector3.ZERO) * (PI / 180.0) * sqrt(full)
	var combat = _main.get("combat") if _main else null
	var now_dead: bool = combat != null and combat.is_dead(peer_id)
	if now_dead != dead:
		dead = now_dead
		if dead:
			_cancel_climb()      # (before the limbs go limp: they start where the body is free to fall)
		if is_local:        # (into the log the watchdog keeps: a stall after a death says where it began, item 190)
			var city_now = _main.get("city")
			var here := global_position
			print("PLAYER %s at %s, the ground here %s" % ["died" if dead else "is back", str(here.snapped(Vector3.ONE * 0.1)), "built" if city_now != null and city_now.solid_at(here) else "not built yet"])
			if _main.get("watchdog") != null:
				_main.watchdog.doing = "the player %s at %s" % ["dying" if dead else "coming back", str(here.snapped(Vector3.ONE))]
		# Dying: the body tips over (below) with its limbs loose. Alive again: straight back up.
		_fall = 0.0 if dead else 1.0
		_lie = 0.0
		_prone = 0.0
		_duck = 0.0
		if not dead:
			body_mesh.rotation.x = 0.0
			body_mesh.position.y = 0.9
		else:
			_off_seat_dead()
		if _limp:
			if dead:
				_limp.start()
			else:
				_limp.stop(0.0)
		if dead and is_local:
			auto_move = false
			_run_on = false
		if not dead and is_local:
			Aboard.leave(self)       # alive again (the respawn's teleport may come after): aboard nothing (item 463). A body that dies in a car rides on in it.
			_trigger = false
			_release(false)
			if vehicle != null:
				_use(true)
	if dead and _fall < 1.0:
		_fall = minf(1.0, _fall + delta / 0.45)
		var tip := _fall * _fall                               # slowly at first, then all at once
		body_mesh.rotation.x = -PI * 0.5 * tip
		body_mesh.position.y = lerpf(0.9, 0.15 if figure else 0.35, tip)
	# In water the body lies forward, on every machine, from the stance.
	var swim_look: Dictionary = Movement.conf()["swim"]
	var swimming := stance == "swim" or stance == "dive"
	var lying: float = float(swim_look["tilt"]) if swimming and not dead else 0.0
	var prone := 1.0 if not swimming and not dead and downed_now() else 0.0
	# Crouched (or bent double by a landing) the body is lower, on every machine, from the stance.
	var low_look: Dictionary = Movement.conf()["crouch"]
	var down: float = 1.0 if (stance == "crouch" or stance == "land") and not dead else 0.0
	if not dead and (_lie != lying or _duck != down or _prone != prone):
		_lie = move_toward(_lie, lying, delta * 5.0)
		_duck = move_toward(_duck, down, delta * 7.0)
		_prone = move_toward(_prone, prone, delta / 0.3)
		var height := lerpf(0.9, float(swim_look["body_at"]), _lie / maxf(0.01, float(swim_look["tilt"])))
		body_mesh.rotation.x = lerpf(-_lie, -PI * 0.5, _prone)
		body_mesh.position.y = lerpf(lerpf(height, float(low_look["body_at"]), _duck), 0.15 if figure else 0.35, _prone)
	# On a board the body stands on the deck, turned across it, on every machine, from the stance.
	var skating := on_board() and not dead
	if skating != _skate_shown:
		_skate_shown = skating
		var sb := ridden_board()
		body_mesh.rotation.y = deg_to_rad(float((sb.ride if sb else Skate.DEFAULTS)["body_turn"])) if skating else 0.0
		body_mesh.position.y = 0.9 + ((sb.deck_top if sb else 0.09) if skating else 0.0)
	# Down after a bail: the body tips over as a dying one does, quicker.
	var tip_to := 1.0 if stance == "bail" and not dead else 0.0
	if _bail_tip != tip_to and not dead:
		var landing: Dictionary = Movement.conf()["fall"].get("landing", {})
		var duration := float(landing.get("tip", 0.3)) if tip_to > 0.0 else _rise_time
		_bail_tip = move_toward(_bail_tip, tip_to, delta / maxf(duration, delta))
		_landing += delta
		var fold := _impact * smoothstep(0.0, float(landing.get("give", 0.18)), _landing)
		var tip := _bail_tip * _bail_tip
		var lean := deg_to_rad(float(landing.get("lean", 0.0))) * fold
		body_mesh.rotation.x = -lerpf(lean, PI * 0.5, tip)
		var sink := float(landing.get("sink", 0.0)) * fold
		body_mesh.position.y = lerpf(0.9 - sink, 0.15 if figure else 0.35, tip)
	_bed_draw(delta)
	_seat_draw()
	if not is_local:
		if Aboard.drawing(self):
			Aboard.draw(self)
		return
	if in_car and aboard != "":
		aboard = ""
		_aboard_state.erase("body")
	# Put somewhere whose ground is not built yet (a respawn a long way off): wait for it
	# without falling. It is the next thing the city builds; a few frames, and never more
	# than two seconds whatever happens.
	if vehicle == null and not get_tree().current_scene.city.solid_at(global_position):
		if _held_for_ground < 120:
			if _held_for_ground == 0:        # (whoever moved us may not have told the city: do not wait for its next look round)
				get_tree().current_scene.city.refresh(false, false)
			_held_for_ground += 1
			velocity = Vector3.ZERO
			return
	else:
		_held_for_ground = 0
	if _restand >= 0 and vehicle == null and not restand_off:
		_restand_on_ground()
	_tire(delta)
	if pivot != null and vehicle == null:        # the camera comes down with the head
		var eye_to: float = float(low_look["eye"]) if stance == "crouch" and not dead else 1.6
		if _bed_t > 0.5:
			eye_to = 1.15                            # (lying on a bed: the camera eases down with the body, item 337)
		if not is_equal_approx(_eye, eye_to):
			_eye = move_toward(_eye, eye_to, delta * 4.0)
			pivot.position.y = _eye
	if weapon != "" and not bool(Rules.get_value("base:weapons", true)):
		weapon = ""

	# The host confirms we got the driver's seat by setting driver_id, a passenger seat by
	# putting us in `riders`.
	if vehicle == null and is_instance_valid(pending_ride) and pending_ride.seat_of(peer_id) >= 0:
		riding = pending_ride.seat_of(peer_id)
		pending_vehicle = pending_ride
		pending_ride = null
	if vehicle == null and is_instance_valid(pending_vehicle) and (pending_vehicle.driver_id == peer_id or riding >= 0):
		vehicle = pending_vehicle
		pending_vehicle = null
		_cancel_climb(false)
		in_car = true
		collision_layer = 0          # before the body is moved into the car, see above
		collision_mask = 0
		if arm:
			arm.add_excluded_object(vehicle.get_rid())
		car_look = 0.0
		rotation.y = _behind(vehicle)
		pitch = -0.14 if first_person else -0.25
		if pivot:
			pivot.rotation.x = pitch
		_update_camera()

	# The host's own record of us (item 724): while we are on foot, a seat it holds for us that we are
	# not now asking for is let go, looked for every half second (a grant that came after a teleport, a
	# request that was withdrawn, or one car's grant that came after we had asked for another). The
	# wheel of pending_vehicle and a seat in pending_ride are left for the grant to be taken up above.
	if vehicle == null:
		_stale_seat += delta
		if _stale_seat >= 0.5:
			_stale_seat = 0.0
			for v in get_tree().get_nodes_in_group("vehicles"):
				if v.driver_id == peer_id and v.driver_id != 0 and v != pending_vehicle:
					_stale_hold += 1
					v.rpc_id(1, "request_exit")
				elif v.seat_of(peer_id) >= 0 and v != pending_ride:
					_stale_hold += 1
					v.rpc_id(1, "request_leave_seat")
	else:
		_stale_seat = 0.0

	# The car has gone from under us (removed, undone): we are on foot where it was.
	# (A freed object counts as null in a comparison, so this cannot be left to the test below.)
	if in_car and not is_instance_valid(vehicle):
		vehicle = null
		in_car = false
		riding = -1
		_over = 0.0
		velocity = Vector3.ZERO
		_update_camera()
	if riding >= 0 and vehicle != null and is_instance_valid(vehicle):
		if vehicle.driver_id == peer_id:          # moved over to the wheel: ours whenever the host says so, however long it took
			riding = -1
			_over = 0.0
			_update_camera()
			if _main != null and _main.has_method("tell"):
				_main.tell("You move over to the wheel.")
		elif _over > 0.0:                         # no answer yet, or a refusal: still in the seat (half a second, once the host has us out of it)
			_over -= delta
			if vehicle.seat_of(peer_id) != riding:
				_over = minf(_over, 0.5)
	if vehicle != null:
		if not is_instance_valid(vehicle):
			vehicle = null
			in_car = false
			riding = -1
			_over = 0.0
			_update_camera()
		elif riding >= 0 and vehicle.seat_of(peer_id) != riding and _over <= 0.0:
			_use(true)                  # the host has taken us out of the seat
		elif riding < 0 and vehicle.driver_id != peer_id:
			_use(true)                  # the host has taken the wheel from us (item 724)
		else:
			global_position = vehicle.global_position + Vector3.UP * 0.6 if riding < 0 else vehicle.to_global(vehicle.seats[riding])
			velocity = Vector3.ZERO
			if stance != "":            # whatever the legs were doing, they are sitting now
				stance = ""
				_land_for = 0.0
			if _guard_key or locked != null:
				_guard_key = false
				_set_lock(null)
			# Sunk with it (an aircraft ditched, a car off the docks: P42): a drowned vehicle is no
			# air bubble. Under water the breath runs as a diver's; when it is gone, the body is
			# put out by its door, where the water does the rest (core/combat.gd request_drown).
			var under_swim: Dictionary = Movement.conf()["swim"]
			if vehicle.flooded and water_depth() > float(under_swim["float"]) + float(under_swim["under"]):
				breath = maxf(0.0, breath - delta / maxf(0.1, float(under_swim["breath"])))
				if breath <= 0.0:
					_use(true)
					return
			else:
				breath = minf(1.0, breath + delta / maxf(0.1, float(under_swim["breath_back"])))
			# Chase camera: sit behind the car and turn with it. Looking around wears off after a moment.
			_look_idle += delta
			if _look_idle > float(Controls.look.get("car_return_after", 3.0)) and vehicle.tank.is_empty():        # (a tank's gun points where you look: the view stays put)
				car_look = lerp_angle(car_look, 0.0, minf(1.0, delta * float(Controls.look.get("car_return_rate", 1.5))))
			rotation.y = lerp_angle(rotation.y, _behind(vehicle) + car_look, minf(1.0, delta * 5.0))
			_seat_view()
			if _leave_step(delta):      # the use key held long enough in the air: out
				return
			if riding >= 0:             # a passenger looks around and does not drive
				return
			var throttle := 0.0
			var steer := 0.0
			var braking := 0.0
			var pitch := 0.0
			var hand := 0.0
			var yaw := 0.0
			if not Net.ui_open:
				# Keys W and S, or the pad's triggers (core/controls.gd); the left stick steers.
				# Shaped by each stick and trigger's dead zone and curve (core/controls.gd, "sticks"): as far as it is pushed.
				var pad_in: Dictionary = Controls.driving()
				throttle = pad_in["throttle"]
				steer = pad_in["steer"]
				# Space, or the pad's A: the handbrake in a car or on a bike, the brakes in an aircraft or a tank.
				var space := 1.0 if Input.is_action_pressed("handbrake") else 0.0
				if not vehicle.has_handbrake():
					braking = space
				else:
					hand = space
				if HELI_OLD and vehicle.fly.has("rotor") and not vehicle.engine_on and Time.get_ticks_msec() - _engine_asked > 500:
					_engine_asked = Time.get_ticks_msec()
					vehicle.rpc_id(1, "request_engine", true)      # (the old way: the rotor turned whenever someone sat at the controls)
				if vehicle.fly.has("rotor") and not HELI_OLD:
					# A helicopter has its own keys (item 240): Space and Ctrl up and down, W and S
					# the nose, A and D the turn, the engine key its engine. Space is not a brake here.
					throttle = Controls.axis("heli_down", "heli_up", "trigger")
					pitch = Controls.axis("heli_nose_down", "heli_nose_up", "pitch")
					steer = Controls.axis("heli_right", "heli_left", "steer")
					yaw = Controls.axis("heli_yaw_right", "heli_yaw_left", "steer")      # (the nose alone: card Q5)
					braking = 0.0
					hand = 0.0
					if InputMap.has_action("engine") and Input.is_action_just_pressed("engine"):
						vehicle.rpc_id(1, "request_engine", not vehicle.engine_on)
				elif not vehicle.fly.is_empty():
					pitch = pad_in["pitch"]
				elif not vehicle.bike.is_empty():      # the wheelie key, or the stick pulled back (core/vehicle.gd _wheelie)
					pitch = maxf(Input.get_action_strength("wheelie"), pad_in["pitch"])
			if self_drive != null:
				if throttle <= 0.01:
					self_drive.releasing_throttle = false
				if stop_to_leave or _leave_held > 0 or auto_drive != null or absf(steer) + braking + hand > 0.01 \
						or (absf(throttle) > 0.01 and not self_drive.releasing_throttle):
					_stop_drive("Manual control")
				else:
					var controls := self_drive.step(delta, _main.map_view.waypoint)
					throttle = controls.x
					steer = controls.y
					braking = controls.z
					self_drive.sample(_main)
					if self_drive.ended == "Waypoint reached":
						_main.map_view.clear_waypoint(true)
					if self_drive.ended != "":
						_stop_drive(self_drive.ended)
			if stop_to_leave:            # tapped use at speed (item 297): the brakes, and out once it has slowed
				throttle = minf(throttle, 0.0)
				braking = 1.0
				if vehicle.has_handbrake():
					hand = 0.0
			if auto_drive is Vector3:
				throttle = auto_drive.x
				steer = auto_drive.y
				braking = auto_drive.z
			elif auto_drive is Vector4:       # (tests flying an aircraft: w is the pitch)
				throttle = auto_drive.x
				steer = auto_drive.y
				braking = auto_drive.z
				pitch = auto_drive.w
			if auto_drive != null:
				hand = auto_hand
				# A script flying a helicopter knows no engine key: asking it to climb starts the engine,
				# and so does any throttle once it is in the air (item 439: let down from 12 m with the
				# throttle back, it fell like a stone with the rotor still).
				if vehicle.fly.has("rotor") and not vehicle.engine_on and auto_engine and Time.get_ticks_msec() - _engine_asked > 500 \
						and (throttle > 0.0 or vehicle.leave_hold() > 0.0):
					_engine_asked = Time.get_ticks_msec()
					vehicle.rpc_id(1, "request_engine", true)
			vehicle.drive(throttle, steer, braking, pitch, hand, yaw)
			if not vehicle.tank.is_empty():
				_tank_gun()
			return

	# A board: the host has said yes (its `rider` is us), or taken it from under us.
	if board == null and is_instance_valid(pending_board):
		if pending_board.rider == peer_id:
			_begin_ride(pending_board)
		elif Time.get_ticks_msec() - _board_asked > 1500 + int(Net.lag * 1000.0):
			pending_board = null                 # the host said no
	if board != null or _riding_board:     # (a freed board reads as null: _riding_board remembers we were on one)
		if not is_instance_valid(board) or board.rider != peer_id or dead:
			_end_ride("")                        # on foot where we are (the host took it, it was removed, we died)
		else:
			_skate_step(delta)
			return
	if seat != "" or stance == "sit":
		_seat_step(delta)
		return
	if stance == "bail":
		if dead:
			stance = ""
		else:
			_bail_step(delta)
			return

	var moves: Dictionary = Movement.conf()
	if not _climb.is_empty():
		_climb_step(delta)
		return
	# Water: deep enough and you float and swim; your breath is your own machine's to keep.
	var swim: Dictionary = moves["swim"]
	var depth := water_depth()
	var afloat: bool = not dead and depth > float(swim["deep"]) - (0.15 if _swim else 0.0) and bool(Rules.get_value("base:swimming", true))
	if afloat != _swim:
		_swim = afloat
		_swim_v = Vector2(velocity.x, velocity.z) if afloat else Vector2.ZERO
		if not afloat and (stance == "swim" or stance == "dive"):
			stance = ""
	if _swim:
		_swim_step(delta, swim, depth)
		return
	breath = minf(1.0, breath + delta / maxf(0.1, float(swim["breath_back"])))
	if not is_on_floor():
		velocity += get_gravity() * delta
	var input := Vector2.ZERO
	var fall: Dictionary = moves["fall"]
	if dead and stance != "":
		stance = ""
		_land_for = 0.0
	if _land_for > 0.0:                     # a hard landing: bent double for a moment, going nowhere
		_land_for -= delta
		if _land_for <= 0.0 and stance == "land":
			stance = ""
	elif not Net.ui_open and not dead:
		input = _pushed(delta)
		# Jump: at something that can be climbed, climb it. In the air, holding jump catches a ledge.
		# Just after a menu closes, the button that closed it is not also a jump or a crouch
		# (a pad's B closes menus and crouches; Net.look_from is set when a menu closes).
		var fresh: bool = Time.get_ticks_msec() >= Net.look_from
		var pressed := fresh and Input.is_action_just_pressed("jump")
		var catching: bool = not is_on_floor() and Input.is_action_pressed("jump") and velocity.y > -float(moves["climb"]["catch_falling"])
		if downed_now():
			if pressed:
				_main.combat.try_stand.rpc_id(1)
			pressed = false
			catching = false
		if (pressed or catching) and try_climb():
			return
		if pressed and is_on_floor():
			if stance == "crouch":
				stand_up()                  # from a crouch the jump key stands you up
			else:
				velocity.y = float(moves["jump"])
		# Crouch: the key takes you down, and up again. Running stands you up as well.
		if is_on_floor() and stance == "crouch" and _run_held() and input != Vector2.ZERO:
			stand_up()
		elif fresh and is_on_floor() and not downed_now() and Input.is_action_just_pressed("crouch"):
			if stance == "crouch":
				stand_up()
			elif stance == "":
				stance = "crouch"
	# The guard: up while its key is held, feet on the ground. It faces whoever is nearest ahead.
	if _guard_key and is_on_floor() and (stance == "" or stance == "block") and not dead and held == null and not guard_def().is_empty():
		stance = "block"
		_lock_step(delta)
	elif stance == "block" or locked != null:
		if stance == "block":
			stance = ""
		_set_lock(null)
	# Coming down fast is a stance of its own: every machine shows it, and the host times the landing by it.
	if not is_on_floor() and velocity.y < -float(fall["flail"]) and (stance == "" or stance == "crouch"):
		stance = "fall"
	var dir := (global_basis * Vector3(input.x, 0, input.y)).normalized() * minf(1.0, input.length())     # a stick part way: slower
	var running: bool = _run_held() and not winded and stance != "crouch" and stance != "block" and not aiming
	var pace: float = float(moves["crouch"]["speed"]) if stance == "crouch" else float(moves["sprint"] if running else moves["walk"])
	if stance == "block":
		pace *= float(moves["guard"]["speed"])
	if aiming:                              # down the sights: slower, and no running (the weapon's "sights")
		pace *= float(sights_def().get("speed", 1.0))
	# Heavier than on Earth, legs carry less: at three times the weight, a little over half the pace.
	var speed := pace * float(Rules.get_value("base:player_speed", 1.0)) * clampf(sqrt(9.8 / maxf(float(Rules.get_value("base:gravity", 9.8)), 9.8)), 0.4, 1.0)
	_working = running and dir != Vector3.ZERO and is_on_floor()
	if figure:
		speed *= figure.speed_factor()      # a lost leg slows you down
	speed *= _body_pace(speed)
	if depth > 0.3:                         # wading: slower the deeper it gets
		speed *= lerpf(1.0, float(swim["wade"]), clampf((depth - 0.3) / maxf(0.1, float(swim["deep"]) - 0.3), 0.0, 1.0))
	velocity.x = dir.x * speed + _knock.x + _ride_v.x
	velocity.z = dir.z * speed + _knock.z + _ride_v.z
	if _ride_v.y != 0.0:
		velocity.y += _ride_v.y
		_ride_v.y = 0.0
	if _ride_v != Vector3.ZERO and is_on_floor():        # stepped off a moving thing: kept in the air, lost on the ground
		_ride_v = _ride_v.move_toward(Vector3.ZERO, float(Aboard.conf()["ground_drag"]) * delta)
	if _knock.y > 0.0:
		velocity.y = _knock.y
		_knock.y = 0.0
	_knock = _knock.move_toward(Vector3.ZERO, delta * 18.0)
	var coming_down: float = -velocity.y if not is_on_floor() else 0.0
	_off_floor = 0.0 if is_on_floor() else _off_floor + delta
	var snap := floor_snap_length
	if _step_up(delta) > 0.0:
		floor_snap_length = 0.0                 # (just lifted onto it: not pulled back down to the ground it came from)
	_meant_v = Vector3(velocity.x, 0.0, velocity.z)      # (the way it means to go, before a person in the way stops it: item 214)
	_meant_frame = Engine.get_physics_frames()
	Aboard.carry(self, delta)
	move_and_slide()
	floor_snap_length = snap
	Aboard.carry_after(self, delta)        # (a train's car: carried after the move, item 174)
	Aboard.look(self, delta)
	if is_on_floor() and (coming_down > 0.0 or stance == "fall"):
		_touch_down(coming_down, fall, depth)

	_look_stopped()
	if _winding != "":
		_wind_on()
	elif _trigger and weapon != "" and cam and not Net.ui_open and not dead:
		if not _wind_begin():
			_fire()
	if held != null:
		if not is_instance_valid(held):
			held = null
		elif is_local and _lets_go():
			_release(false)
		elif cam:
			held.carry(cam.global_position - cam.global_basis.z * (hold_dist + arm.get_hit_length()))


## foot_v for this step (item 214). A jump of more than 20 m/s is a teleport, not a run, and is left out.
func _foot_step(delta: float) -> void:
	var here := global_position
	if is_local:
		foot_v = _meant_v if Engine.get_physics_frames() - _meant_frame <= 1 else Vector3(velocity.x, 0.0, velocity.z)
	elif _foot_last != Vector3.INF and delta > 0.0:
		var v := Vector3(here.x - _foot_last.x, 0.0, here.z - _foot_last.z) / delta
		if v.length() < 20.0:
			foot_v = foot_v.lerp(v, 1.0 - exp(-delta * 8.0))
	_foot_last = here


## Stepping up onto something low (item 171; walaby, 2026-12-07: "Small objects on the ground
## block the player when the player should be able to step on or over them"): a kerb, a stair,
## a crate, a plank, rubble, a sill. Walking into a face too steep to walk up whose top is no
## higher over the feet than movement/on_foot.json's "step" "height", the body is lifted onto it
## without a jump; anything higher still stops it (and a jump climbs or vaults it, find_ledge).
## Asked before the step's move, on whichever machine moves this body (the host for its own, a
## guest for its own: the same code, so the guest's prediction steps as the host's body does):
## the way ahead is tried as the body is; if something stops it, the body is tried lifted, then
## a little on, then put down on what it would stand on. A person or a vehicle is not stood on.
## Returns how far it was lifted (0: not). The camera is let down by as much and eases back up.
func _step_up(delta: float) -> float:
	var step: float = float((Movement.conf().get("step", {}) as Dictionary).get("height", 0.0))
	if step <= 0.0 or velocity.y > 0.5 or _off_floor > float((Movement.conf().get("step", {}) as Dictionary).get("grace", 0.15)) or col == null or col.disabled:
		return 0.0
	var flat := Vector3(velocity.x, 0.0, velocity.z)
	if flat.length() < 0.2:
		return 0.0
	var motion := flat * delta
	var xf := global_transform
	var hit := KinematicCollision3D.new()
	if not test_move(xf, motion, hit, safe_margin, false, 4):
		return 0.0                                   # nothing in the way
	var met := false
	for i in hit.get_collision_count():
		if hit.get_normal(i).y < cos(floor_max_angle) and hit.get_position(i).y - xf.origin.y <= step + 0.02 and _steppable(hit.get_collider(i)):
			met = true
	if not met:
		return 0.0                                   # a slope (the walk goes up it), or a wall met high
	var lift := step
	var up := KinematicCollision3D.new()
	if test_move(xf, Vector3.UP * step, up, safe_margin):
		lift = up.get_travel().y                     # a ceiling over us
	if lift < 0.05:
		return 0.0
	var high := xf.translated(Vector3.UP * lift)
	var radius: float = (col.shape as CapsuleShape3D).radius if col.shape is CapsuleShape3D else 0.35
	var reach := flat.normalized() * maxf(motion.length(), radius + 0.05)       # (far enough on that the feet come down on its top, not its edge)
	var ahead := KinematicCollision3D.new()
	if test_move(high, reach, ahead, safe_margin):
		reach = motion
		if test_move(high, reach, ahead, safe_margin):
			return 0.0                               # still in the way lifted: a wall, not a step
	var rise := _step_down_onto(high, reach, lift, step)
	if rise == 0.0 and reach != motion and not step_far_only:
		# On a stair about as deep as the body is round, so far on is against the edge of the step after: too steep to
		# stand on, and the stair was a wall. Half as far on, the feet come down on the first step.
		rise = _step_down_onto(high, flat.normalized() * maxf(motion.length(), radius * 0.55), lift, step)
	if rise == 0.0:
		return 0.0
	global_position.y += rise + 0.02
	velocity.y = maxf(velocity.y, 0.0)
	_off_floor = 0.0
	stepped_up += rise
	if pivot != null:                                # the eyes follow over a moment, not in one jolt
		_eye -= rise
		pivot.position.y = _eye
	return rise


## How far up the feet come to stand, put down `reach` on from the lifted body `high` (0: nothing there to stand on).
func _step_down_onto(high: Transform3D, reach: Vector3, lift: float, step: float) -> float:
	var down := KinematicCollision3D.new()
	if not test_move(high.translated(reach), Vector3.DOWN * (lift + 0.05), down, safe_margin):
		return 0.0
	var rise: float = lift - down.get_travel().length()
	if rise < 0.02 or rise > step + 0.01 or down.get_normal().y < cos(floor_max_angle) or not _steppable(down.get_collider()):
		return 0.0
	return rise


## A thing the body may step up onto: not a person, not a vehicle.
func _steppable(thing: Object) -> bool:
	if thing == null or thing is CharacterBody3D:
		return false
	return not (thing is Node and ((thing as Node).is_in_group("vehicles") or (thing as Node).get("figure") != null))


## What is ahead to climb, if anything: {} or
## {top (height of the top), target (where the feet end up), height (above the feet now),
##  vault (a low one, taken quickly), thin (a fence or wall that is gone over, not stood on),
##  into (the way into the wall), face (where the wall was met)}.
## Looks for a wall within reach the way the player faces, the top of it within reach of
## the hands, and room for a body on top (or beyond, for a thin fence).
func find_ledge() -> Dictionary:
	if in_car or dead or not is_inside_tree() or not bool(Rules.get_value("base:climbing", true)):
		return {}
	var c: Dictionary = Movement.conf()["climb"]
	var space := get_world_3d().direct_space_state
	var feet := global_position
	var ahead := -global_basis.z
	ahead.y = 0.0
	ahead = ahead.normalized()
	# A wall: the nearest upright face ahead, looked for at five heights.
	var wall: Dictionary = {}
	for h in [0.35, 0.9, 1.4, 1.9, 2.4]:
		var from: Vector3 = feet + Vector3.UP * h
		var q := PhysicsRayQueryParameters3D.create(from, from + ahead * float(c["reach"]))
		q.exclude = [get_rid()]
		var hit: Dictionary = space.intersect_ray(q)
		if hit.is_empty() or absf(hit["normal"].y) > (0.7 if _swim else 0.4):     # (from the water any face too steep to wade up is a bank to climb: P70, the Sump's lip at 65 degrees)
			continue
		if wall.is_empty() or hit["position"].distance_squared_to(from) < wall["d2"]:
			wall = hit
			wall["d2"] = hit["position"].distance_squared_to(from)
	if wall.is_empty():
		return {}
	var on = wall["collider"]
	if on is CharacterBody3D or (on is Node and on.get("figure") != null and not on.is_in_group("vehicles")):
		return {}                    # a person is not a wall
	if on is RigidBody3D and on.linear_velocity.length() > 1.0:
		return {}                    # nor is anything on the move
	var into := -Vector3(wall["normal"].x, 0.0, wall["normal"].z).normalized()
	var face: Vector3 = wall["position"]
	# Its top: straight down from as high as the hands reach, just inside the face.
	var most := float(c["most"] if is_on_floor() else c["most_in_air"])
	if _swim:                            # from the water: a bank or a jetty this far above the surface
		most = float(Movement.conf()["swim"]["float"]) + float(Movement.conf()["swim"]["climb_out"])
	var top: Dictionary = {}
	for inset in ([0.08, 0.3, 0.55, 0.8, 1.1] if _swim else [0.08]):     # (from the water a shore's lip may slope before its top levels: P70)
		var above: Vector3 = Vector3(face.x, feet.y + most + 0.25, face.z) + into * float(inset)
		var down := PhysicsRayQueryParameters3D.create(above, Vector3(above.x, feet.y + float(c["least"]), above.z))
		down.exclude = [get_rid()]
		top = space.intersect_ray(down)
		if not top.is_empty() and top["normal"].y >= 0.7:
			face += into * (float(inset) - 0.08)                   # (the lip's top is the face from here on)
			break
	if top.is_empty() or top["normal"].y < 0.7 or top["position"].y > feet.y + most:
		return {}
	var height: float = top["position"].y - feet.y
	# How far the top goes on. A thin one (a fence, a wall) is gone over: the climb ends
	# clear of its far side, in the air, and the player drops down there.
	var onto := float(c["onto"])
	var thin := false
	var d := 0.23
	while d <= float(c["over"]):
		var at := Vector3(face.x, top["position"].y + 0.3, face.z) + into * d
		var probe := PhysicsRayQueryParameters3D.create(at, at + Vector3.DOWN * 0.55)
		probe.exclude = [get_rid()]
		if space.intersect_ray(probe).is_empty():
			thin = true
			onto = d + 0.42
			break
		d += 0.15
	# Room: for the body to rise where it stands, and to be where the climb ends.
	var target := Vector3(face.x, top["position"].y + 0.05, face.z) + into * onto
	if not thin:                         # a top that rises on (a sloped bank, P70): the climb ends on it, where it is walkable
		var rise := PhysicsRayQueryParameters3D.create(target + Vector3.UP * 0.6, target + Vector3.DOWN * 0.1)
		rise.exclude = [get_rid()]
		var on_top: Dictionary = space.intersect_ray(rise)
		if not on_top.is_empty() and on_top["normal"].y >= 0.7 and on_top["position"].y > target.y - 0.05:
			var ny: float = on_top["normal"].y
			target.y = on_top["position"].y + 0.05 + 0.3 * sqrt(maxf(0.0, 1.0 - ny * ny)) / ny     # (clear of the slope across the body's width; it drops the rest)
	if not _room_at(Vector3(feet.x, top["position"].y + 0.05, feet.z)) or not _room_at(target):
		return {}
	return {"top": top["position"].y, "target": target, "height": height, "vault": height <= float(c["vault"]), "thin": thin, "into": into, "face": face}


## True if a body would fit standing with its feet at this point.
func _room_at(feet: Vector3) -> bool:
	if _probe == null:
		_probe = CapsuleShape3D.new()
		_probe.radius = 0.28
		_probe.height = 1.66
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = _probe
	q.transform = Transform3D(Basis(), feet + Vector3.UP * 0.93)
	q.exclude = [get_rid()]
	q.collision_mask = collision_mask if collision_mask != 0 else 1
	return get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()


## Climb what is ahead (see find_ledge). False if there is nothing to climb, a climb is under way or the
## player is downed.
func try_climb() -> bool:
	if not _climb.is_empty() or downed_now():
		return false
	var ledge := find_ledge()
	if ledge.is_empty():
		return false
	var c: Dictionary = Movement.conf()["climb"]
	_climb = ledge
	_climb["from"] = global_position
	_climb["t"] = 0.0
	_climb["time"] = float(c["vault_time"]) if ledge["vault"] else float(c["climb_time"]) + float(c["climb_time_per_m"]) * float(ledge["height"])
	stance = "vault" if ledge["vault"] else "climb"
	velocity = Vector3.ZERO
	_trigger = false
	_release(false)
	return true


## One step of the climb under way: up the face, then onto the top. The body is carried
## there (nothing pushes it about on the way); it is its own again at the end.
func _climb_step(delta: float) -> void:
	if dead or in_car or downed_now():
		_cancel_climb(not in_car)
		if _climb.is_empty():
			return
	_climb["t"] += delta
	var u := clampf(float(_climb["t"]) / maxf(0.05, float(_climb["time"])), 0.0, 1.0)
	var from: Vector3 = _climb["from"]
	var target: Vector3 = _climb["target"]
	var up := smoothstep(0.0, 0.62, u)                 # most of the way: getting the feet level with the top
	var over := smoothstep(0.5, 1.0, u)                # then forward onto it
	global_position = Vector3(lerpf(from.x, target.x, over), lerpf(from.y, target.y, up), lerpf(from.z, target.z, over))
	velocity = Vector3.ZERO
	if u >= 1.0:
		var done := _climb
		_climb = {}
		stance = ""
		climbs += 1
		if done["vault"]:
			_knock = done["into"] * 3.0                # a vault keeps going for a moment
		Hooks.emit("player_climbed", {"id": peer_id, "height": done["height"], "vault": done["vault"]})


## The climb or vault under way is off (knocked down, staggered, downed, killed, moved or seated).
## `back`: the body goes back out over where it began, at the height it has reached, and falls from
## there; the climb's own path goes through the wall and over its top. If something has come into that
## space, it goes where it began. Not `back`: whoever cancels puts the body somewhere themselves.
func _cancel_climb(back := true) -> void:
	if _climb.is_empty() or climb_cancel_break == "keep":
		return
	if back and climb_cancel_break != "stay":
		var from: Vector3 = _climb["from"]
		var here := Vector3(from.x, global_position.y, from.z)
		global_position = here if _room_at(here) else from
	_climb = {}
	if stance == "climb" or stance == "vault":
		stance = ""


## How deep the water is over this player's feet (negative: that far above it, or dry land).
## Water is a matter of place (item 354, city.water_over()): under a body's surface where the ground
## is below it, never in a sealed volume (a tunnel, a station, a basement); -INF out of all water.
func water_depth() -> float:
	var city = _main.get("city") if _main else null
	if aboard != "":                 # in a hull that keeps the water out (a houseboat's cabin floor is under the waterline: H10)
		var hull := Aboard.find(get_tree(), aboard)
		if hull != null and hull.get("flooded") != true:      # (a train's car has no "flooded")
			return -INF
	return float(city.water_depth_at(global_position)) if city != null else -INF


## One step of swimming (this machine's own player). At the surface the body settles with
## its feet "float" under it and Space at a bank climbs out; the crouch key dives; under
## water Space comes up, and left alone you drift up. With the head under, breath runs
## down; without any, this machine tells the host twice a second and the host takes health
## (combat.request_drown). No shooting and nothing carried while swimming.
func _swim_step(delta: float, swim: Dictionary, depth: float) -> void:
	var float_at := float(swim["float"])
	var under: bool = depth > float_at + float(swim["under"])
	var input := Vector2.ZERO
	var up_down := 0.0
	var fast := false
	if not Net.ui_open:
		input = _pushed(delta)
		up_down = (1.0 if Input.is_action_pressed("jump") else 0.0) - (1.0 if Input.is_action_pressed("crouch") and Time.get_ticks_msec() >= Net.look_from else 0.0)      # (B closes menus too)
		fast = _run_held() and not winded
		if Input.is_action_just_pressed("jump") and downed_now() and Time.get_ticks_msec() >= Net.look_from:
			_main.combat.try_stand.rpc_id(1)       # (as on land: down, the jump key asks to come round)
			if not under:
				thrashes += 1
				_splash()                          # (and at the bank it is a heave that gets nowhere: seen and heard)
		elif Input.is_action_just_pressed("jump") and not under and try_climb():
			return
	var drag := 30.0 if velocity.y < -3.0 else 12.0          # falling in, the water stops you quickly
	var vy_was := velocity.y
	if up_down < 0.0:
		velocity.y = move_toward(velocity.y, -float(swim["dive"]), delta * drag)
	elif under:
		velocity.y = move_toward(velocity.y, float(swim["rise"]) if up_down > 0.0 else float(swim["drift_up"]), delta * drag)
	else:
		velocity.y = move_toward(velocity.y, clampf((depth - float_at) * 4.0, -2.0, 2.0), delta * drag)
	var dir := (global_basis * Vector3(input.x, 0, input.y)).normalized() * minf(1.0, input.length())     # a stick part way: slower
	_working = fast and dir != Vector3.ZERO
	var speed := float(swim["fast"] if fast else swim["speed"]) * float(Rules.get_value("base:player_speed", 1.0))
	if figure:
		speed *= figure.speed_factor()
	speed *= _body_pace(speed)
	# Forward on the stick goes where the camera looks (item 297): under water up or down with it, and
	# from the surface, looking down past swim "dive_look", forward dives. The up and down keys still win.
	var fwd := maxf(0.0, -input.y)
	if fwd > 0.0 and up_down == 0.0 and (under or -pitch > float(swim["dive_look"])):
		var want_y := sin(pitch) * speed * fwd
		if under or want_y < 0.0:
			velocity.y = move_toward(vy_was, want_y, delta * drag)      # (instead of the float or the drift, not against it)
			var flat := lerpf(1.0, cos(pitch), fwd / maxf(input.length(), 0.001))
			dir = Vector3(dir.x * flat, 0.0, dir.z * flat)
	_swim_v = _swim_v.move_toward(Vector2(dir.x, dir.z) * speed, delta * 9.0)
	velocity.x = _swim_v.x + _knock.x
	velocity.z = _swim_v.y + _knock.z
	if _knock.y > 0.0:
		velocity.y = _knock.y
		_knock.y = 0.0
	_knock = _knock.move_toward(Vector3.ZERO, delta * 18.0)
	if not under and up_down >= 0.0:         # (a stair or a sill under the water stops the feet, which ride deeper than a body begins to wade at: up it like a walker)
		_off_floor = 0.0
		_step_up(delta)
	move_and_slide()
	stance = "dive" if under else "swim"
	_trigger = false
	if held != null:
		_release(false)
	if under:
		breath = maxf(0.0, breath - delta / maxf(0.1, float(swim["breath"])))
		_drown_wait -= delta
		if breath <= 0.0 and _drown_wait <= 0.0:
			_drown_wait = 0.5
			var combat = _main.get("combat") if _main else null
			if combat != null:
				combat.request_drown.rpc_id(1)
	else:
		breath = minf(1.0, breath + delta / maxf(0.1, float(swim["breath_back"])))


## Guard up or down: what the right mouse button does with nothing carried. It only goes
## up with empty hands or a weapon whose file has a "block".
func guard(on: bool) -> void:
	_guard_key = on and held == null and vehicle == null and not dead and not guard_def().is_empty()


## The "block" of what this player has in hand (of bare hands, with nothing): {} if it cannot block.
func guard_def() -> Dictionary:
	var combat = _main.get("combat") if _main else null
	if combat == null:
		return {}
	var found = combat.weapons.get(weapon if weapon != "" else combat.bare, {}).get("block")
	return found if found is Dictionary else {}


## Where a blow at the one the guard faces should go.
func lock_point() -> Vector3:
	if locked == null or not is_instance_valid(locked):
		return global_position - global_basis.z * 2.0 + Vector3.UP
	if locked.get("peer_id") != null:          # a player: their feet are their zero
		return locked.global_position + Vector3.UP * (0.6 if locked.stance == "crouch" else 1.05)
	return locked.global_position              # anyone else: their middle, standing or lying


## With the guard up: keep facing the one it is up at, or find someone (rule base:lock_on).
func _lock_step(delta: float) -> void:
	var g: Dictionary = Movement.conf()["guard"]
	if not bool(Rules.get_value("base:lock_on", true)):
		_set_lock(null)
		return
	if not _can_face(locked, float(g["keep"])):
		_set_lock(_find_foe(g))
	if locked == null:
		return
	var to: Vector3 = locked.global_position - global_position
	if Vector2(to.x, to.z).length() > 0.2:
		rotation.y = lerp_angle(rotation.y, atan2(-to.x, -to.z), minf(1.0, delta * float(g["turn"])))
	if is_instance_valid(_lock_mark):
		var up := 2.15 if locked.get("peer_id") != null else (0.7 if locked.get("limp") == true else 1.3)
		_lock_mark.global_position = locked.global_position + Vector3.UP * up
		_lock_mark.rotation.y += delta * 3.0


## The nearest person ahead to put the guard up at: near counts, and so does how far off straight ahead.
func _find_foe(g: Dictionary) -> Node3D:
	var best: Node3D = null
	var best_score := INF
	var ahead := -global_basis.z
	var pool: Array = get_tree().get_nodes_in_group("npcs")
	if _main and _main.get("players") != null:
		pool += _main.players.get_children()
	for n in pool:
		if n == self or not (n is Node3D) or not _can_face(n, float(g["range"])):
			continue
		var to: Vector3 = n.global_position - global_position
		to.y = 0.0
		var off := rad_to_deg(ahead.angle_to(to)) if to.length() > 0.3 else 0.0
		if off > float(g["arc"]):
			continue
		var score := to.length() * (1.0 + off / maxf(1.0, float(g["arc"])))
		if score < best_score:
			best = n
			best_score = score
	return best


func _can_face(n, reach: float) -> bool:
	return n != null and is_instance_valid(n) and n is Node3D and n.is_inside_tree() and n.get("dead") != true and n.get("in_car") != true \
		and n.global_position.distance_to(global_position) <= reach and absf(n.global_position.y - global_position.y) < 3.0


func _set_lock(n: Node3D) -> void:
	if n != null and is_instance_valid(locked) and n == locked:
		return
	if n == null and locked == null and not is_instance_valid(_lock_mark):      # (a freed node counts as null here)
		locked = null
		return
	locked = n
	if n == null:
		if is_instance_valid(_lock_mark):
			_lock_mark.queue_free()
		_lock_mark = null
	elif not is_instance_valid(_lock_mark) and _main != null and DisplayServer.get_name() != "headless":
		var mark := MeshInstance3D.new()
		var shape := PrismMesh.new()
		shape.size = Vector3(0.22, 0.22, 0.08)
		mark.mesh = shape
		mark.rotation.x = PI              # point down at the head
		mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mark.material_override = Look.mat(Color.from_string(str(Movement.conf()["guard"].get("marker", "#ffd866")), Color.YELLOW), {"unshaded": true, "snap": false})
		_main.add_child(mark)
		_lock_mark = mark
	Hooks.emit("player_locked_on", {"id": peer_id, "target": n})


## Up from a crouch, if there is room to stand. False if something overhead is in the way.
func stand_up() -> bool:
	if stance != "crouch":
		return true
	if not _room_at(global_position):
		return false
	stance = ""
	return true


## The body to bump into and to hit: shorter crouched. (Every machine, from the stance.)
func _set_height(low: bool) -> void:
	var capsule: CapsuleShape3D = col.shape
	var tall: float = float(Movement.conf()["crouch"]["height"]) if low else 1.8
	if not is_equal_approx(capsule.height, tall):
		capsule.height = tall
		col.position.y = tall * 0.5


## How high above the feet this player's shots leave from, and the share of a weapon's
## spread that is left: crouched, both are less. (The host and a guest's own machine ask.)
func shot_height() -> float:
	return float(Movement.conf()["crouch"]["muzzle"]) if stance == "crouch" else 1.4


func steadiness() -> float:
	var steady: float = float(Movement.conf()["crouch"]["spread"]) if stance == "crouch" else 1.0
	if aiming:              # down the sights: the share of the spread its "sights" leave (aimed or not, so both machines agree)
		steady *= clampf(float(sights_def().get("spread", 1.0)), 0.0, 1.0)
	return steady


## The "sights" of what is in hand: the weapon's own laid over the plain zoom in
## movement/on_foot.json. {} if it cannot be aimed (empty hands, or a hand weapon with no
## "sights": the same key is its guard).
func sights_def() -> Dictionary:
	var combat = _main.get("combat") if _main else null
	if combat == null or weapon == "":
		return {}
	var def: Dictionary = combat.weapons.get(weapon, {})
	var own = def.get("sights")
	if def.is_empty() or (not (own is Dictionary) and str(def.get("kind", "hitscan")) == "melee"):
		return {}
	var out: Dictionary = Movement.conf()["sights"].duplicate()
	if own is Dictionary:
		out.merge(own, true)
	return out


## Whether this player can aim down the sights now (see the top of this file).
func can_aim() -> bool:
	return vehicle == null and not in_car and board == null and not on_board() and held == null and not dead \
		and (stance == "" or stance == "crouch" or stance == "land") and not sights_def().is_empty() and armed()


## The aim's look, every frame: `sight` eases towards how far in it should be, and on this
## machine's own player the camera comes over the shoulder, the view narrows and the
## crosshair tightens by it.
func _sight_step(delta: float) -> void:
	var sd: Dictionary = sights_def()
	var to: float = (_aim_depth if is_local else 1.0) if aiming else 0.0
	sight = move_toward(sight, to, delta / maxf(0.02, float(sd.get("time", 0.2))))
	if not is_local or cam == null:
		return
	var s := smoothstep(0.0, 1.0, sight)
	var zoom: float = maxf(1.0, float(sd.get("zoom", 1.0))) if not sd.is_empty() else 1.0
	cam.fov = _base_fov / lerpf(1.0, zoom, s)
	if vehicle == null and not first_person and arm != null:
		var at: Array = sd["shoulder"] if sd.get("shoulder") is Array and sd["shoulder"].size() >= 2 else [0.5, 3.5]
		arm.spring_length = lerpf(3.5, float(at[1]), s)
		_set_shoulder(lerpf(0.5, float(at[0]), s))
	var cross = _main.get("crosshair") if _main else null
	if cross is Control:
		var size: float = lerpf(1.0, float(sd.get("cross", 1.0)), s)
		cross.pivot_offset = cross.size * 0.5
		cross.scale = Vector2(size, size)
		cross.modulate = Color(1, 1, 1).lerp(Color(1.0, 0.85, 0.55), s)


## Stamina: running and swimming fast spend it; anything else brings it back after a short
## rest. Spent, there is no running until "again" of it is back. (Rule base:stamina.)
func _tire(delta: float) -> void:
	var st: Dictionary = Movement.conf()["stamina"]
	if not bool(Rules.get_value("base:stamina", true)):
		stamina = 1.0
		if winded:
			winded = false
			Hooks.emit("player_winded", {"id": peer_id, "winded": false})
	elif _working:
		stamina = maxf(0.0, stamina - delta / maxf(0.1, float(st["sprint"])))
		_rest = float(st["rest"])
		if stamina <= 0.0 and not winded:
			winded = true
			Hooks.emit("player_winded", {"id": peer_id, "winded": true})
	else:
		_rest -= delta
		if _rest <= 0.0:
			stamina = minf(1.0, stamina + delta / maxf(0.1, float(st["back"])))
		if winded and stamina >= float(st["again"]):
			winded = false
			Hooks.emit("player_winded", {"id": peer_id, "winded": false})
	_working = false


## The feet have met the ground at `v` metres a second. A hard landing bends you double
## for a moment: the "land" stance, which every machine shows and hears. Any harm is the
## host's to take (core/combat.gd), from how fast it saw the body coming down.
func _touch_down(v: float, fall: Dictionary, depth: float) -> void:
	if v >= float(fall["stagger"]) and depth < 0.6 and bool(Rules.get_value("base:fall_harm", true)):
		if not dead and v >= float(fall["tumble"]):
			var tumbled: Dictionary = fall["tumbled"]
			# Slide on without bouncing. The host would count another fall if we went up again.
			_go_down(Vector3(velocity.x, 0.0, velocity.z) * float(tumbled["keep"]), tumbled)
			var landing: Dictionary = fall.get("landing", {})
			_impact = clampf(v / float(landing.get("full_speed", INF)), 0.0, 1.0)
			_thud()       # the sound normally comes with the "land" stance
		else:
			stance = "land"
			_land_for = float(fall["stagger_time"]) * clampf(v / maxf(0.1, float(fall["safe"])), 0.7, 2.0)
		Hooks.emit("player_landed", {"id": peer_id, "speed": v})
	elif stance == "fall":
		stance = ""


## Someone has landed hard here: the sound of it. (Every machine does its own, from the stance.)
func _thud() -> void:
	if _main == null or not is_inside_tree() or DisplayServer.get_name() == "headless":
		return
	var conf: Dictionary = Movement.conf()
	var file := str(conf["fall"].get("thud", ""))
	var stream: AudioStream = Mods.sound(str(conf.get("_dir", "")).path_join(file)) if file != "" else null
	if stream == null:
		return
	var voice := AudioStreamPlayer3D.new()
	voice.stream = stream
	voice.volume_db = float(conf["fall"].get("thud_gain_db", -5.0))
	voice.bus = "Foley"
	voice.unit_size = 4.0
	voice.max_distance = 50.0
	_main.add_child(voice)
	voice.global_position = global_position
	voice.finished.connect(voice.queue_free)
	voice.play()


## Someone has gone into the water here: the sound of it, and spray. (Every machine does
## its own, from the stance it is told.)
func _splash() -> void:
	var city = _main.get("city") if _main else null
	if city == null or not is_inside_tree() or water_depth() < 0.0:
		return
	var at := Vector3(global_position.x, float(city.water_at(global_position.x, global_position.z)), global_position.z)
	if _main.get("water_view") != null:
		_main.water_view.ring(at)
	if DisplayServer.get_name() == "headless":
		return
	var conf: Dictionary = Movement.conf()
	var file := str(conf["swim"].get("splash", ""))
	var stream: AudioStream = Mods.sound(str(conf.get("_dir", "")).path_join(file)) if file != "" else null
	if stream != null:
		var voice := AudioStreamPlayer3D.new()
		voice.stream = stream
		voice.volume_db = float(conf["swim"].get("splash_gain_db", -6.0))
		voice.bus = "Foley"
		voice.unit_size = 5.0
		voice.max_distance = 70.0
		_main.add_child(voice)
		voice.global_position = at
		voice.finished.connect(voice.queue_free)
		voice.play()
	var spray := splash_spray()
	_main.add_child(spray)
	spray.global_position = at
	spray.emitting = true
	get_tree().create_timer(1.6).timeout.connect(spray.queue_free)


## The drops a splash throws up, not yet in the tree (tools/fx_look.gd sets them off on their own).
static func splash_spray() -> CPUParticles3D:
	var spray := CPUParticles3D.new()
	spray.one_shot = true
	spray.explosiveness = 0.9
	spray.amount = 28
	spray.lifetime = 0.7
	spray.direction = Vector3.UP
	spray.spread = 40.0
	spray.initial_velocity_min = 2.0
	spray.initial_velocity_max = 4.5
	spray.gravity = Vector3(0, -9.8, 0)
	var drop := SphereMesh.new()
	drop.radius = 0.05
	drop.height = 0.1
	drop.radial_segments = 4
	drop.rings = 2
	spray.mesh = drop
	spray.material_override = Look.mat(Color(0.85, 0.93, 1.0, 0.85), {"rough": 0.2, "snap": false})      # (lit: drawn unshaded it glowed in the dark, pool P85)
	return spray


## The facing that looks the same way a vehicle points (its front is +Z).
func _behind(v: Node3D) -> float:
	var f: Vector3 = v.global_basis.z
	return atan2(-f.x, -f.z)


## In a tank: the gun is pointed at whatever is in the middle of the view, and the gun
## button fires it. The host turns the turret (core/vehicle.gd aim_input, request_fire).
func _tank_gun() -> void:
	var aimed := Vector2.ZERO
	if auto_aim is Vector2:
		aimed = auto_aim
	elif cam != null:
		var from: Vector3 = cam.global_position
		var dir: Vector3 = -cam.global_basis.z
		var q := PhysicsRayQueryParameters3D.create(from, from + dir * 600.0)
		q.exclude = [get_rid(), vehicle.get_rid()]
		var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(q)
		var l: Vector3 = vehicle.gun_pivot().affine_inverse() * (hit.get("position", q.to) as Vector3)
		aimed = Vector2(atan2(l.x, l.z), atan2(l.y, Vector2(l.x, l.z).length()))
	vehicle.rpc_id(1, "aim_input", aimed.x, aimed.y)
	# The gun is "gun" (the pad's right bumper) or the left mouse button, never "fire": on a
	# pad that is the right trigger, which in every vehicle is the throttle (drive_fwd).
	var shoot := _gun_click
	_gun_click = false
	if not Net.ui_open and InputMap.has_action("gun") and Input.is_action_just_pressed("gun"):
		shoot = true
	if shoot and not Net.ui_open:
		vehicle.rpc_id(1, "request_fire")
		Rumble.play(str(vehicle.tank.get("rumble", "big_gun")))


## The view from the driver's seat (V while driving): the camera is where the driver
## model's eyes are, and leans and tips with the car. The mouse looks round from there,
## and the view comes back to the road ahead when the mouse is left alone, as it does
## from behind the car.
func _seat_view() -> void:
	if pivot == null or vehicle == null or not first_person or not is_instance_valid(vehicle):
		return
	var look := Basis(Vector3.UP, PI + clampf(car_look, -2.5, 2.5)) * Basis(Vector3.RIGHT, pitch)
	pivot.global_transform = Transform3D(vehicle.global_basis.orthonormalized() * look, vehicle.to_global(vehicle.eye_point() if riding < 0 else vehicle.rider_eye(riding)))


func _process(delta: float) -> void:
	if not is_local and Aboard.drawing(self):
		Aboard.draw(self)
	if not is_local and stance == "sit":
		_seat_draw()
	if is_local and cam != null:
		_pad_step(delta)
		_crash_kick_step(delta)
	_sight_step(delta)
	_seat_view()         # (every frame as well as every physics step, so the mouse is felt at once)
	if is_local:
		_share_view()


## Item 291: what this player's screen shows, for core/view_cone.gd on the host.
func _share_view() -> void:
	var c := get_viewport().get_camera_3d()
	if c == null:
		return
	var size := get_viewport().get_visible_rect().size
	view_at = c.global_position
	view_dir = -c.global_basis.z
	view_lens = Vector2(c.fov, size.x / maxf(1.0, size.y))


## Which way the keys or the left stick push, with walking on by itself added: auto_move
## holds forward until forward or back is pressed; sideways still steers.
func _pushed(delta: float) -> Vector2:
	var v := Controls.move_vector()          # (round dead zone and curve: core/controls.gd, "sticks")
	if auto_move:
		if absf(v.y) > 0.5:
			auto_move = false
		else:
			v = Vector2(v.x, -1.0).limit_length(1.0)
	# The run switch drops once you have stood still for a moment.
	if v == Vector2.ZERO:
		_still += delta
		if _still > 0.3:
			_run_on = false
	else:
		_still = 0.0
	return v


## Is the player asking to run? The key held, or (the options' run toggle) switched on.
func _run_held() -> bool:
	return _run_on if Options.run_toggle else Input.is_action_pressed("sprint")


## The left mouse button, or the pad's right trigger: fire, punch, or pick up and let go.
func _primary(pressed: bool) -> void:
	if board != null or on_board():
		# Free hands stay on the board. The ordinary action still goes
		# through the same server checks as it does on foot.
		var item: Dictionary = _main.combat.weapons.get(weapon, {})
		_trigger = pressed and not dead and not downed_now() and not item.is_empty() and item.get("kind", "") != "melee"
		return
	if vehicle != null:        # (only the mouse comes here in a vehicle: the pad's trigger drives)
		_gun_click = pressed and riding < 0 and not dead and not vehicle.tank.is_empty()
		click_horn = pressed and riding < 0 and not dead and vehicle.tank.is_empty()      # (the horn: core/car_sound.gd)
		_trigger = false
		return
	if not armed() and not HANDS_OLD:      # free hands: pick up what the crosshair is on, or else it is the use key
		_trigger = false
		if pressed:
			if not _try_grab() and not dead:
				_press_use(true)
		else:
			_release(false)
			_press_use(false)
		return
	if weapon != "":           # a weapon in hand: the button is the trigger
		_trigger = pressed and vehicle == null and not dead
		if pressed and _trigger and not Net.ui_open:
			_wind_begin()            # (at once: a click shorter than a step is still a blow)
	elif pressed:
		# Empty hands pick up what the crosshair is on, or punch; with the fists up (a fight
		# going on) they punch whatever is there.
		if fists_up > 0.0 or not _try_grab():
			_punch()
	else:
		_release(false)


## The right mouse button, or the pad's left trigger: freeze what is carried, or guard.
func _secondary(pressed: bool) -> void:
	if board != null or on_board():  # nor guard
		_aim_key = false
		return
	if not sights_def().is_empty() and (held == null or not pressed):     # a gun in hand: the key aims down the sights
		_aim_key = pressed
		return
	_aim_key = false
	if pressed and held != null:
		_release(true)
	else:
		if pressed and not armed():
			set_hands(true)      # raising the guard brings the fists up: combat
		guard(pressed)       # nothing carried: the guard is up while the button is held


## Step through hands and the weapons (the pad's bumpers; the number keys pick one directly).
## With the rule base:hands_mode on, "free hands" is a step of its own, just before bare hands:
## a pad has no button to spare for the hands key.
func _cycle(step: int) -> void:
	var order: Array = _main.combat.order
	var free_step: bool = _main.combat.hands_on()
	var base := 1 if free_step else 0
	var count := order.size() + 1 + base
	var at: int = 0 if free_step and not armed() else base + (0 if weapon == "" else order.find(weapon) + 1)
	for i in count:
		at = posmod(at + step, count)
		if free_step and at == 0:
			set_hands(false)
			return
		var slot := at - base
		_select(slot)
		if (slot == 0 and weapon == "") or (slot > 0 and weapon == order[slot - 1]):
			if not armed():
				set_hands(true)
			return


## Is this player in combat (the click fights, a weapon drawn, bare fists up)? Every machine: the
## player's own shows what it asked for at once; otherwise the host's word (core/combat.gd).
func armed() -> bool:
	var combat = _main.get("combat") if _main else null
	if combat == null or not combat.hands_on():
		return true
	if is_local and Time.get_ticks_msec() < _own_until:
		return _own_armed
	return combat.armed_of(peer_id)


## This machine's own player asks for combat (true) or free hands (false): shown at once, the host told.
func set_hands(on: bool) -> void:
	if not is_local or _main == null or _main.get("combat") == null or not _main.combat.hands_on():
		return
	_own_armed = on
	_own_until = Time.get_ticks_msec() + int(float(Movement.conf()["hands"].get("own_wait", 1.5)) * 1000.0)
	if not on:
		_trigger = false
		_aim_key = false
		if stance == "block":
			guard(false)
	_main.combat.request_hands.rpc_id(1, on)
	Hooks.emit("player_hands", {"id": peer_id, "armed": on})


## Free hands: the click stands in for the use key, down and up (so a held use, taking a home, works too).
func _press_use(down: bool) -> void:
	if down == _click_use or not InputMap.has_action("use"):
		return
	_click_use = down
	var ev := InputEventAction.new()
	ev.action = "use"
	ev.pressed = down
	ev.strength = 1.0 if down else 0.0
	Input.parse_input_event(ev)


## What a pad does every frame: the right stick looks, the triggers are read as buttons.
## (A trigger is an axis, so it is read here rather than as events, which come many a second.)
## In a car the triggers are the pedals instead (drive_fwd and drive_back).
func _pad_step(delta: float) -> void:
	var open: bool = Net.ui_open
	var fire: bool = not open and vehicle == null and InputMap.has_action("fire") and Input.is_action_pressed("fire")
	var aim: bool = not open and vehicle == null and InputMap.has_action("aim") and Input.is_action_pressed("aim")
	if fire != _pad_fire:
		_pad_fire = fire
		if not dead or not fire:
			_primary(fire)
	if aim != _pad_aim:
		_pad_aim = aim
		if not dead or not aim:
			_secondary(aim)
	if aim:                 # how hard the trigger is pressed sets how far in the aim goes
		_aim_depth = clampf(Input.get_action_strength("aim"), 0.35, 1.0)
	if open:
		return
	var turn := Controls.look_step(delta, Options.pad_look, Options.pad_dead)
	# A little weight (controls "look" "weight", seconds): the swing builds and settles rather than starting
	# and stopping dead. The same in every camera mode, since this is the one place the stick turns any view.
	var weight := float(Controls.look.get("weight", 0.0))
	if weight > 0.0 and delta > 0.0:
		_look_v = _look_v.lerp(turn / delta, 1.0 - exp(-delta / weight))
		if turn == Vector2.ZERO and _look_v.length() < 0.01:
			_look_v = Vector2.ZERO
		turn = _look_v * delta
	if turn == Vector2.ZERO:
		return
	if Options.pad_invert:
		turn.y = -turn.y
	if vehicle != null or board != null:
		car_look = wrapf(car_look - turn.x, -PI, PI)
		_look_idle = 0.0
	else:
		rotate_y(-turn.x)
	pitch = clampf(pitch - turn.y, -1.4, 1.2)
	pivot.rotation.x = pitch


## The camera arm's side offset, cut short so the arm never starts inside a wall: a ray from the
## pivot out to the shoulder stops it where the camera's own ball first touches a wall, so a wall at
## any angle stays CAM_R clear (run 2: a ray pulled back CAM_R left a 45-degree wall only 0.16 m off).
func _set_shoulder(want: float) -> void:
	arm.position.x = want
	if want <= 0.0 or pivot == null or not is_inside_tree() or shoulder_unchecked:
		return
	var q := PhysicsShapeQueryParameters3D.new()
	var ball := SphereShape3D.new()
	ball.radius = CAM_R
	q.shape = ball
	q.transform = Transform3D(Basis.IDENTITY, pivot.global_position)
	q.motion = pivot.global_basis.x * want
	q.collision_mask = 1
	q.exclude = [get_rid()]
	var safe := get_world_3d().direct_space_state.cast_motion(q)
	if safe[0] < 1.0:
		arm.position.x = want * safe[0]


func _update_camera() -> void:
	if arm == null:
		return
	if vehicle != null and first_person:
		arm.spring_length = 0.0
		arm.position.x = 0.0
		_seat_view()
		body_mesh.visible = false
		return
	pivot.transform = Transform3D(Basis(Vector3.RIGHT, pitch), Vector3(0, _eye, 0))      # (the seat view moves it)
	if vehicle != null:
		arm.spring_length = float(vehicle.chase) if "chase" in vehicle else 7.0
		arm.position.x = 0.0
	else:
		arm.spring_length = 0.0 if first_person else 3.5
		_set_shoulder(0.0 if first_person else 0.5)
	body_mesh.visible = not in_car and not first_person


## What the crosshair is pointing at, or an empty result.
func _aim() -> Dictionary:
	if cam == null:
		return {}
	var from := cam.global_position
	var to := from - cam.global_basis.z * (REACH + arm.get_hit_length())
	var q := PhysicsRayQueryParameters3D.create(from, to)
	q.exclude = [get_rid()]
	return get_world_3d().direct_space_state.intersect_ray(q)


## Pick up the loose thing the crosshair is on. False if there is nothing there to pick up.
func _try_grab() -> bool:
	if vehicle != null or board != null or held != null or dead:
		return false
	var hit := _aim()
	if hit and hit.collider is Prop and hit.collider.is_in_group("grabbable") and hit.collider.can_pick_up():
		held = hit.collider
		hold_dist = clampf(cam.global_position.distance_to(hit.position) - arm.get_hit_length(), 1.5, 10.0)
		held.pick_up()
		return true
	return false


## Empty hands and nothing to pick up: a punch. What a punch is comes from the weapon
## file marked "bare_hands" (base:fists), so a mod can change it.
func _punch() -> void:
	if vehicle != null or board != null or held != null or dead or _main == null:
		return
	var bare: String = _main.combat.bare
	if bare != "":
		_fire(bare)


## A thing carried in the mouse's hand is put down when a menu opens over the game, or the
## window loses the focus: the button's let-go goes to the menu or the system, not here, and
## the thing stayed in the hands with the button up (item 231, a playtester with a bed: "I
## can't get rid of this one"). A pad's trigger is read every frame and lets go by itself.
## `-- --putdown-break` keeps it in the hands, as before (tools/first_hints.gd must FAIL).
static var putdown_old := OS.get_cmdline_user_args().has("--putdown-break")
var _focus_lost := false
func _lets_go() -> bool:
	if putdown_old or _pad_fire:
		return false
	var lost := _focus_lost
	_focus_lost = false
	return lost or Net.ui_open


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		_focus_lost = held != null
		if _winding != "":
			_wind_drop()                   # (the button may be let go where this window does not hear it)


func _release(freeze_it: bool) -> void:
	if held != null and is_instance_valid(held):
		held.let_go(freeze_it)
	held = null


## Tests only: the build keys work in a seat again (the old way: tools/airseat.gd, --airseat-break=keys).
static var build_in_seat := false
func _build_in_seat() -> bool:
	return build_in_seat


## In the air the use key is held to get out (core/vehicle.gd leave_hold): count while it is
## down, show the mark filling, and get out when it is full. Let go early, or come down to the
## ground, and it starts again. True when it has put us out.
func _leave_step(delta: float) -> bool:
	if stop_to_leave and _leave_held <= 0.0:
		var ex: Dictionary = Movement.conf()["exit"]
		if Controls.driving()["push"] > 0.0 or (auto_drive is Vector3 and auto_drive.x > 0.0):
			stop_to_leave = false                       # the throttle cancels it: nothing locks you in
		elif vehicle.linear_velocity.length() <= float(ex["out_below"]):
			stop_to_leave = false
			_use()
			return vehicle == null                      # (no room to: _no_way_out)
	if _leave_held <= 0.0:
		return false
	if _leave_fast:
		var ex2: Dictionary = Movement.conf()["exit"]
		if not (InputMap.has_action("use") and Input.is_action_pressed("use")) or Net.ui_open:
			_leave_fast = false                         # let go early: a tap, so the car stops first
			_leave_held = 0.0
			_leave_mark_show(-1.0)
			stop_to_leave = true
			return false
		_leave_held += delta
		if _leave_held < float(ex2["bail_hold"]):
			_leave_mark_show(_leave_held / float(ex2["bail_hold"]))
			return false
		_leave_fast = false
		_leave_held = 0.0
		_leave_mark_show(-1.0)
		var carried: Vector3 = vehicle.linear_velocity * float(ex2["bail_keep"])
		print("PLAYER bails out at %.1f m/s, the use key held %.2f s" % [vehicle.linear_velocity.length(), float(ex2["bail_hold"])])
		_use()
		if vehicle != null:
			return false                                # (no room to: core/player.gd _no_way_out)
		_ride_v = Vector3(carried.x, 0.0, carried.z)    # thrown on with some of the car's speed, lost on the ground
		bails_out += 1
		return true
	var hold: float = vehicle.leave_hold()
	if Net.ui_open or not (InputMap.has_action("use") and Input.is_action_pressed("use")) or hold <= 0.0:
		_leave_held = 0.0
		_leave_mark_show(-1.0)
		return false
	_leave_held += delta
	if _leave_held < hold:
		_leave_mark_show(_leave_held / hold)
		return false
	_leave_held = 0.0
	_leave_mark_show(-1.0)
	_use()
	if vehicle != null:
		return false
	print("PLAYER gets out in the air, the use key held %.1f s" % hold)
	return true


## A ground vehicle going faster than movement "exit" "stop_above": a tap of use stops it first (item 297).
func _too_fast_to_step_out() -> bool:
	if vehicle == null or not vehicle.fly.is_empty() or not is_instance_valid(vehicle):
		return false
	return vehicle.linear_velocity.length() > float(Movement.conf()["exit"]["stop_above"])


## The mark that fills while the use key is held in the air; hidden for a share under 0.
func _leave_mark_show(share: float) -> void:
	if _leave_mark == null:
		if share < 0.0 or _main == null or _main.get("frame") == null:
			return
		_leave_mark = Ui.place(Ui.panel(14, 6), Ui.MID, Ui.MID)
		_leave_mark.name = "LeaveMark"
		var box := VBoxContainer.new()
		_leave_mark.add_child(box)
		box.add_child(Ui.label(Controls.say_keys("Hold <use> to jump out")))
		var bar := Ui.Bar.new()
		bar.name = "Bar"
		bar.custom_minimum_size = Vector2(220, 10)
		box.add_child(bar)
		_main.frame.add_child(_leave_mark)
	_leave_mark.visible = share >= 0.0
	if share >= 0.0:
		_leave_mark.find_child("Bar", true, false).value = share


## `must`: not our own doing (the host has the seat back or puts us elsewhere, a blow, a drowning): out we go.
func _use(must := false) -> void:
	_stop_drive("Self-drive off")
	_leave_held = 0.0
	_leave_fast = false
	stop_to_leave = false
	if _leave_mark != null:
		_leave_mark.visible = false
	if vehicle != null:
		var side := 1.0
		if riding >= 0:
			side = -1.0 if vehicle.seats[riding].x < 0.0 else 1.0      # out of the door beside the seat
		var spot := exit_spot(vehicle, side, must or vehicle.wrecked or vehicle.flooded, must)      # (one that will not drive again cannot be driven clear)
		if spot == Vector3.INF:
			_no_way_out()
			return
		if riding >= 0:
			vehicle.rpc_id(1, "request_leave_seat")
		else:
			vehicle.rpc_id(1, "request_exit")
		if arm:
			arm.remove_excluded_object(vehicle.get_rid())
		global_position = spot
		vehicle = null
		riding = -1
		_over = 0.0
		in_car = false
		click_horn = false
		_update_camera()
		return
	if board != null:
		dismount()
		return
	if seat != "":
		unseat()
		return
	if _main != null and _main.get("offers") != null:
		_main.offers.press(self, "use")      # one offer at a time: core/offers.gd chooses, and does that one


## What the use key would do here, on foot (core/offers.gd chooses: docs/objects.md, section 6).
## ["car" | "board" | "seat" | "talk" | a mod's verb | "", the thing].
func use_pick() -> Array:
	if _main == null or _main.get("offers") == null:
		return ["", null]
	var w: Dictionary = _main.offers.look(self)
	return ["", null] if w.is_empty() else [str(w["verb"]), w["thing"]]


## How far one screen pixel of mouse movement turns the view, in radians.
static func look_per_unit() -> float:
	return LOOK * (1.0 if OS.get_cmdline_user_args().has("--options-break=mouse") else Options.mouse_look)      # (made fault: the slider does nothing)


# --- Sitting (core/seats.gd; docs/objects.md, section 5) ---

## Can this player sit down now: on foot, hands free of a carried thing, alive, standing on something.
func can_sit() -> bool:
	return vehicle == null and board == null and not on_board() and not dead and held == null and weapon == "" and seat == "" and (stance == "" or stance == "crouch") and _climb.is_empty() and not _swim and is_on_floor()


## Sit on a seat (its name, core/seats.gd): at once on this machine, and ask the host.
func sit(name: String) -> bool:
	if not can_sit() or _main.get("seats") == null or _main.seats.place(name) == null:
		return false
	if stance == "crouch":
		_set_height(false)
	seat = name
	_seat_from = global_position
	var car: Node3D = _main.seats.carrier(name)
	if car != null:
		_seat_from = car.global_transform.affine_inverse() * global_position     # (item 205: in the car's space, which moves)
	_seat_t = 0.0
	_seat_hold = 0.0
	velocity = Vector3.ZERO
	_knock = Vector3.ZERO
	auto_move = false
	stance = "sit"
	if multiplayer.is_server():
		_main.seats.request_sit(name)
	else:
		_main.seats.request_sit.rpc_id(1, name)
	Hooks.emit("player_sat", {"id": peer_id, "seat": name})
	return true


## Get up. `find_room`: stand in front of the seat, or wherever there is room by it (else where the
## body stood when it sat: refused). `tell`: tell the host (not when it is the host that said no).
func unseat(find_room := true, tell := true) -> void:
	if seat == "" and stance != "sit":
		return
	var was := seat
	seat = ""
	if stance == "sit":
		stance = ""
	if tell and was != "":
		if multiplayer.is_server():
			_main.seats.request_stand()
		else:
			_main.seats.request_stand.rpc_id(1)
	if was != "" and _main.get("seats") != null:
		var car: Node3D = _main.seats.carrier(was)
		var back: Vector3 = car.global_transform * _seat_from if car != null else (global_position if was.begins_with("t:") else _seat_from)
		global_position = _main.seats.stand_spot(was, self) if find_room else back
	velocity = Vector3.ZERO
	_seat_undraw()
	Hooks.emit("player_stood", {"id": peer_id, "seat": was})


## Seated, on this player's own machine: the body stays on the seat; use, jump or a direction held
## gets up; the seat gone, or the host giving it to someone else, stands us up.
func _seat_step(delta: float) -> void:
	if dead or seat == "":
		seat = ""
		if stance == "sit":
			stance = ""
		_seat_undraw()
		return
	var to = _main.seats.body_at(seat)
	var keeper := Seats.sitter(seat)
	if to == null:
		unseat(true)
		return
	if keeper > 0 and keeper != peer_id:     # (a person on it, -1, is stood up by the host when it gives us the seat)
		unseat(false, false)                # someone else was first
		return
	if weapon != "":
		unseat(true)                        # drawing a weapon stands you up first
		return
	var c := Seats.conf()
	_seat_t += delta
	var car: Node3D = _main.seats.carrier(seat)
	if car != null:
		# Item 205: a seat carried by a train's car. Sitting down is eased in the car's space (from where
		# we stood in it), and we stay aboard it all the while: the shared aboard place follows the
		# seat, and getting up we are carried on from there with the car's speed kept.
		var st: Dictionary = _aboard_state
		if st.get("body") != car:
			st["body"] = car
			st["prev"] = car.global_transform
			st.erase("v_seen")
		st["v"] = (car.global_position - (st["prev"] as Transform3D).origin) / maxf(delta, 0.0001)
		st["prev"] = car.global_transform
		var from_w: Vector3 = car.global_transform * _seat_from
		global_position = from_w.lerp(to, minf(1.0, _seat_t / maxf(0.01, float(c["time"]))))
		aboard = String(car.name)
		aboard_at = car.global_transform.affine_inverse() * global_position
		aboard_yaw = rotation.y - Aboard.yaw_of(car.global_basis)
	else:
		global_position = _seat_from.lerp(to, minf(1.0, _seat_t / maxf(0.01, float(c["time"]))))
	velocity = Vector3.ZERO
	if not Net.ui_open and Time.get_ticks_msec() >= Net.look_from:
		if Input.is_action_just_pressed("jump"):
			unseat(true)
			return
		var push := _pushed(delta)
		_seat_hold = _seat_hold + delta if push.length() > 0.3 else 0.0
		if _seat_hold >= float(c["hold"]):
			unseat(true)


## Every machine: a player in bed (core/home_bed.gd bed_pose) is drawn lying on it: the body eases
## from standing to flat on the bed over LIE_TIME, and back up beside it when the host lets it go
## (item 337; walaby, 2026-12-08: "when prompted to lie down character just stands there"). Only what
## is seen moves: the body itself stays standing at the bed, so getting up is where it lay down.
var _bed_t := 0.0                  # 0 standing, 1 lying on the bed (eased)
var _bed_xf := Transform3D()       # the last lying place it was given (kept while it gets up)

func _bed_draw(delta: float) -> void:
	if body_mesh == null or _main == null or _main.get("home_bed") == null:
		return
	var pose = null if dead or vehicle != null else _main.home_bed.bed_pose(peer_id)
	if pose != null:
		_bed_xf = pose
	var lie_time: float = _main.home_bed.LIE_TIME
	var to := 1.0 if pose != null else 0.0
	if is_equal_approx(_bed_t, to):
		return
	_bed_t = move_toward(_bed_t, to, delta / maxf(0.05, lie_time))
	var e := smoothstep(0.0, 1.0, _bed_t)
	var stand: Transform3D = (body_mesh.get_parent() as Node3D).global_transform * Transform3D(Basis(), Vector3(0, 0.9, 0))
	if _bed_t <= 0.0:
		body_mesh.transform = Transform3D(Basis(), Vector3(0, 0.9, 0))
		return
	var xf: Transform3D = stand.interpolate_with(_bed_xf, e)
	xf.origin += Vector3.UP * 0.35 * sin(e * PI)        # (up over the bed's edge, not through it)
	body_mesh.global_transform = xf


## Health by body part and being downed (item 319; core/body_health.gd): the share of their pace a
## hurt leg, pain and blood loss leave them, and downed a crawl at most. Every machine, from what the
## host shares, so a guest's own body is predicted the same.
func _body_pace(speed: float) -> float:
	if _main == null or _main.get("combat") == null:
		return 1.0
	var f: float = _main.combat.move_cap_of(peer_id)
	if downed_now() and speed > 0.0:
		f = minf(f, float(_main.combat.BodyHealth.part("downed").get("crawl", 0.35)) / speed)
	return f


## Is this player down from pain just now (item 319)? Every machine.
func downed_now() -> bool:
	return _main != null and _main.get("combat") != null and _main.combat.is_downed(peer_id)


## Is this body drawn lying (on this machine)? For the checks: its up within 30 degrees of level.
func lying_shown() -> bool:
	return body_mesh != null and _bed_t >= 0.99 and absf(body_mesh.global_basis.y.normalized().y) < 0.5


## Every machine: a sitter's body faces the way its seat looks (the view turns freely over it), its
## collision with a loose seat is off, and the others' bodies are drawn at their seat's place.
func _seat_draw() -> void:
	var on := seat if is_local else (Seats.seat_of(peer_id) if stance == "sit" else "")
	if on == "" or dead or _main == null or _main.get("seats") == null:
		if _seat_turned:
			_seat_undraw()
		return
	var xf = _main.seats.place(on)
	if xf == null:
		return
	var x := xf as Transform3D
	if not is_local:
		global_position = x.origin - Vector3.UP * float(Seats.conf()["drop"])
	var look := -x.basis.z
	if body_mesh:
		body_mesh.rotation.y = wrapf(atan2(-look.x, -look.z) - rotation.y, -PI, PI)
	_seat_turned = true
	_seat_drawn = on
	var thing: Node = _main.seats._thing(on)
	if thing != _seat_prop:
		if is_instance_valid(_seat_prop) and _seat_prop is PhysicsBody3D:
			remove_collision_exception_with(_seat_prop)
		_seat_prop = thing
		if thing is PhysicsBody3D:
			add_collision_exception_with(thing)


## Every machine, as this player dies: someone seated is let off the seat before the limbs go limp.
## A seated body's feet are under the seat's top (by "drop"), so a ragdoll started there would start
## inside the seat's thing and the ground; it starts where getting up would stand them (room found by
## the seat, clear of every solid) and falls from there (docs/objects.md, section 5, "Shot").
func _off_seat_dead() -> void:
	var on := seat if is_local else (_seat_drawn if _seat_turned else "")
	if on == "" or _main == null or _main.get("seats") == null or _main.seats.breaks.has("ragdoll"):
		return
	global_position = _main.seats.stand_spot(on, self)
	velocity = Vector3.ZERO
	if is_local:
		seat = ""
		if stance == "sit":
			stance = ""
	_seat_undraw()
	Hooks.emit("player_stood", {"id": peer_id, "seat": on, "dead": true})


func _seat_undraw() -> void:
	_seat_turned = false
	if body_mesh and not on_board():
		body_mesh.rotation.y = 0.0
	if is_instance_valid(_seat_prop) and _seat_prop is PhysicsBody3D:
		remove_collision_exception_with(_seat_prop)
	_seat_prop = null


# --- On a board (core/skate.gd; DEVLOG Iteration 147, "skateboarding: the design") ---

## Is this player on a board (from the stance, so true on every machine)?
func on_board() -> bool:
	return stance.begins_with("skate")


## The board this player rides, on any machine (the prop whose `rider` is this player), or null.
func ridden_board() -> Node3D:
	if is_instance_valid(board):
		return board
	for b in get_tree().get_nodes_in_group("rides"):
		if b.rider == peer_id:
			return b
	return null


## Ask the host to ride this board. False if it cannot even be asked for.
func mount(b: Node3D) -> bool:
	if b == null or not b.is_in_group("rides") or vehicle != null or dead or board != null or not is_on_floor() or held != null:
		return false
	pending_board = b
	_board_asked = Time.get_ticks_msec()
	b._ask("request_ride", [])
	return true


## Off the board: on foot at once, the speed there was fading as a shove does.
func dismount() -> void:
	if board == null:
		return
	if absf(skate_v) > float(board.ride["bail"]["step_off"]):
		_skate_bail("stepped_off")      # too fast to step off: that is a bail too
		velocity = -global_basis.z * skate_v if velocity.length() < 0.1 else velocity
		return
	_end_ride("off")


func _begin_ride(b: Node3D) -> void:
	_cancel_climb(false)
	board = b
	_riding_board = true
	pending_board = null
	_trigger = false                 # mounting never carries over a held button
	_pop_buffer = 0.0
	_air_turn = 0.0
	guard(false)
	# The nose is whichever end of the board is nearer the way the player faces; the speed
	# the player had along that line is kept (run at a board, press the key, roll away).
	var face := -global_basis.z
	var bz: Vector3 = b.global_basis.z
	var along := Vector3(bz.x, 0.0, bz.z)
	along = face if along.length() < 0.1 else along.normalized()
	if along.dot(face) < 0.0:
		along = -along
	skate_v = maxf(0.0, Vector3(velocity.x, 0.0, velocity.z).dot(along))
	global_position = Vector3(b.global_position.x, b.global_position.y - b.ride_half, b.global_position.z)
	rotation.y = atan2(-along.x, -along.z)
	velocity = along * skate_v
	_kick_t = 0.0
	_kick_wait = 0.0
	_ollie_wait = 0.0
	_knock = Vector3.ZERO
	auto_move = false
	if stance == "crouch" or stance == "block":
		_set_height(false)
	_set_lock(null)
	stance = "skate"
	skate_stats["rides"] += 1
	car_look = 0.0
	Hooks.emit("player_mounted", {"id": peer_id, "prop": b})


## On foot again. `kind` is "off" (the use key), or "" when the board went from under us.
func _end_ride(kind: String) -> void:
	var b := board
	board = null
	_riding_board = false
	_grind = {}
	if kind != "" and is_instance_valid(b):
		b._ask("request_off", [kind])
	_knock = Vector3(velocity.x, 0.0, velocity.z)
	skate_v = 0.0
	if on_board():
		stance = ""
	rotation.y += car_look           # the view stays where it was looking
	car_look = 0.0
	if pivot:
		pivot.rotation.y = 0.0
	Hooks.emit("player_dismounted", {"id": peer_id, "prop": b, "bail": false})


## Where the board under this player sits: its nose the way the body faces, tilted to the
## ground. On every machine (the board itself calls it, core/prop.gd).
func board_pose() -> Transform3D:
	var n := _skate_n
	if not is_local:                 # the others have no floor of their own: one ray down from the feet
		var q := PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 0.4, global_position + Vector3.DOWN * 1.0)
		q.exclude = [get_rid()]
		var hit := get_world_3d().direct_space_state.intersect_ray(q)
		n = hit["normal"] if hit else Vector3.UP
		if n.y < 0.3:                # a ray that starts inside a rail or a wall reports its side: not a floor, so the board is laid flat
			n = Vector3.UP         # (else the nose lies along the normal, the board's basis is zero and Jolt and NetBody's quaternion fail)
	var nose := -global_basis.z
	var t := (nose - n * nose.dot(n)).normalized()
	var x := n.cross(t).normalized()
	var rb := ridden_board()
	var half: float = rb.ride_half if rb else 0.07
	return Transform3D(Basis(x, n, t), global_position + n * half)


## One physics step on a board, this machine's own player. The sums are core/skate.gd's.
func _skate_step(delta: float) -> void:
	var c: Dictionary = board.ride
	var push := 0.0
	var steer := 0.0
	var brake := 0.0
	var fast := false
	var pop := false
	if not Net.ui_open:
		var pad_in: Dictionary = Controls.driving()
		push = pad_in["push"]
		brake = pad_in["brake"]
		steer = pad_in["steer"]
		fast = _run_held()
		pop = Time.get_ticks_msec() >= Net.look_from and Input.is_action_just_pressed("jump")
		if auto_move:
			push = 1.0
	if auto_ride is Vector3:
		push = auto_ride.x
		steer = auto_ride.y
		brake = auto_ride.z
		fast = auto_fast
	if auto_ollie:
		pop = true
		auto_ollie = false
	_look_stopped()
	if _trigger and weapon != "" and cam and not Net.ui_open and not dead and not downed_now():
		_fire()
	if Net.ui_open or downed_now():
		_trigger = false
		_pop_buffer = 0.0
		pop = false
	_pop_buffer = maxf(0.0, _pop_buffer - delta)
	if pop:
		_pop_buffer = float(c["ollie"].get("buffer", 0.0))
	# The view: looked around with the mouse, swinging back behind after a moment (as in a car).
	_look_idle += delta
	if _look_idle > float(Controls.look.get("car_return_after", 3.0)) and not _trigger:
		car_look = lerp_angle(car_look, 0.0, minf(1.0, delta * float(Controls.look.get("car_return_rate", 1.5))))
	if pivot:
		pivot.rotation.y = car_look
	var g := get_gravity().length()
	_ollie_wait -= delta
	_kick_wait -= delta
	_grind_wait -= delta
	if not _grind.is_empty():
		_pop_buffer = 0.0
		_grind_step(c, delta, steer, pop, g)
		return
	var grounded := is_on_floor()
	if grounded:
		_skate_n = get_floor_normal()
		rotation.y += steer * Skate.turn_rate(c, skate_v) * delta
		var nose := -global_basis.z
		var t := (nose - _skate_n * nose.dot(_skate_n)).normalized()
		if push > 0.5 and _kick_t <= 0.0 and _kick_wait <= 0.0:
			_kick_t = float(c["push"]["time"])
			_kick_wait = float(c["push"]["every"])
		var kick := 0.0
		if _kick_t > 0.0:
			_kick_t -= delta
			kick = Skate.kick_accel(c, skate_v, fast and not winded, delta)
			_working = fast and not winded and kick > 0.0 and skate_v > float(c["push"]["top"]) - 0.5      # pushing past a run's pace spends stamina
		skate_v = Skate.step(c, skate_v, t.y, g, delta, kick, brake > 0.5)
		velocity = t * skate_v
		_air_turn = 0.0
		if (pop or _pop_buffer > 0.0) and _ollie_wait <= 0.0:
			_pop_buffer = 0.0
			velocity.y = float(c["ollie"]["speed"])
			_ollie_wait = float(c["ollie"]["again"])
			skate_stats["ollies"] += 1
		stance = "skate_push" if _kick_t > 0.0 else "skate"
	else:
		velocity += get_gravity() * delta
		stance = "skate_air"
		if _grind_wait <= 0.0:
			var near := Skate.edges_near(get_tree(), global_position, 2.0)
			if not near.is_empty():
				var e := Skate.catch_edge(c, near, global_position, global_position + velocity * delta, velocity)
				if not e.is_empty():
					_grind_begin(c, e)
					return
	var before := velocity
	var was_at := global_position
	move_and_slide()
	if not grounded and not is_on_floor():
		# Normal steering trims the landing. Sprint and steer commits to a spin.
		var spin := float(c["turn"].get("spin", c["turn"]["air"])) if fast else float(c["turn"]["air"])
		var change := steer * spin * delta
		rotation.y += change
		_air_turn += change
	if _skate_meet(c, before, was_at):
		return
	if not grounded and is_on_floor():
		_skate_land(c, before)


## The way along the edge it is grinding, in the direction of travel (a unit vector).
func _grind_tangent() -> Vector3:
	var pts: PackedVector3Array = _grind["pts"]
	var i: int = _grind["i"]
	return (pts[i + 1] - pts[i]).normalized() * float(_grind["dir"])


## Caught an edge (core/skate.gd catch_edge): the board on it, the nose along it, the speed
## that lay along it kept, and the balance tipped from the start by grind.balance.start, the
## way the rider came on from (more for a sharper way on).
func _grind_begin(c: Dictionary, e: Dictionary) -> void:
	_grind = {"pts": e["pts"], "i": e["i"], "u": e["u"], "dir": e["dir"]}
	var t := _grind_tangent()
	var flat := Vector3(velocity.x, 0.0, velocity.z)
	var across := t.cross(Vector3.UP).normalized().dot(flat.normalized()) if flat.length() > 0.01 else 0.0
	var start := float(c["grind"]["balance"]["start"])
	grind_balance = (start + absf(across) * 0.5) * (1.0 if across >= 0.0 else -1.0)
	skate_v = maxf(0.0, flat.dot(Vector3(t.x, 0.0, t.z).normalized()))
	global_position = e["at"]
	rotation.y = atan2(-t.x, -t.z)
	velocity = t * skate_v
	_skate_n = Vector3.UP
	stance = "skate_grind"
	skate_stats["grinds"] = int(skate_stats.get("grinds", 0)) + 1
	skate_stats["grind_m"] = 0.0
	skate_stats["last_grind_end"] = ""
	Hooks.emit("player_grind", {"id": peer_id, "at": e["at"]})


## One physics step on an edge: the speed (friction and slope), the balance (the lean keys
## against the tip), then along the polyline. Off the end, or the jump key: off with a pop.
## Too slow: off the side. The balance gone, or a bend sharper than grind.bend: a bail.
func _grind_step(c: Dictionary, delta: float, steer: float, pop: bool, g: float) -> void:
	var gr: Dictionary = c["grind"]
	var pts: PackedVector3Array = _grind["pts"]
	var t := _grind_tangent()
	skate_v = Skate.grind_speed(c, skate_v, t.y, g, delta)
	grind_balance = Skate.balance_step(c, grind_balance, steer, delta)
	if absf(grind_balance) >= 1.0:
		_grind_bail("balance")
		return
	if pop and _ollie_wait <= 0.0:
		_grind_leave(c, "pop")
		return
	if skate_v < float(gr["min"]):
		_grind_leave(c, "slow")
		return
	var go := skate_v * delta
	skate_stats["grind_m"] = float(skate_stats.get("grind_m", 0.0)) + go
	var i: int = _grind["i"]
	var u: float = _grind["u"]
	var dir: int = _grind["dir"]
	while true:
		var seg := pts[i].distance_to(pts[i + 1])
		var room := seg - u if dir > 0 else u
		if go <= room:
			u += dir * go
			break
		go -= room
		var ni := i + dir
		if ni < 0 or ni >= pts.size() - 1:
			global_position = pts[i + 1] if dir > 0 else pts[i]
			_grind_leave(c, "end")
			return
		var nt := (pts[ni + 1] - pts[ni]).normalized() * dir
		var bend := rad_to_deg(Vector2(t.x, t.z).angle_to(Vector2(nt.x, nt.z)))
		if absf(bend) > float(gr["bend"]):
			global_position = pts[i + 1] if dir > 0 else pts[i]
			skate_stats["bend"] = absf(bend)
			_grind_bail("bend")
			return
		grind_balance += bend / float(gr["bend"]) * float(gr["balance"]["bend_kick"])
		i = ni
		u = 0.0 if dir > 0 else pts[ni].distance_to(pts[ni + 1])
		t = nt
	_grind["i"] = i
	_grind["u"] = u
	global_position = pts[i] + (pts[i + 1] - pts[i]).normalized() * u
	rotation.y = atan2(-t.x, -t.z)
	velocity = t * skate_v
	stance = "skate_grind"


## Off the edge, still riding: "end" and "pop" with a pop (grind.pop up), "slow" dropped off
## the side it leans to. The landing is the ordinary one (_skate_land).
func _grind_leave(c: Dictionary, kind: String) -> void:
	var t := _grind_tangent()
	_grind = {}
	_grind_wait = 0.3
	skate_stats["last_grind_end"] = kind
	velocity = t * skate_v
	if kind == "slow":
		velocity += global_basis.x * (1.0 if grind_balance >= 0.0 else -1.0) * 0.4      # (off the side, the nose still near enough the way it goes to land)
	else:
		velocity.y = maxf(velocity.y, 0.0) + float(c["grind"]["pop"])
		_ollie_wait = float(c["ollie"]["again"])
	global_position += Vector3.UP * 0.02
	grind_balance = 0.0
	stance = "skate_air"


## Off the edge and off the board: thrown the way the balance went.
func _grind_bail(kind: String) -> void:
	var t := _grind_tangent()
	var side := global_basis.x * (1.0 if grind_balance >= 0.0 else -1.0)
	_grind = {}
	_grind_wait = 0.3
	skate_stats["last_grind_end"] = kind
	var keep := skate_v
	_skate_bail(kind)
	velocity = t * keep + side * 1.5
	grind_balance = 0.0


## After a step: what the board ran into. A wall (steeper than the body's 50 degrees), or a
## kerb's leaning face met going up it (a 27 mm wheel does not roll up what a walking body's
## round foot does: it is met as an upright face). Straight into it at bail.hit or more: a
## bail. Slower: turned to run along it with the speed it had along it; met square on, stopped.
## True if it was a bail.
func _skate_meet(c: Dictionary, before: Vector3, was_at: Vector3) -> bool:
	var flat := Vector3(before.x, 0.0, before.z)
	for i in get_slide_collision_count():
		var k := get_slide_collision(i)
		var nrm := k.get_normal()
		var hit: Object = k.get_collider()
		var lean := Vector3(nrm.x, 0.0, nrm.z)
		var kerb: bool = hit is Node and (hit as Node).has_meta("kerbs") and lean.length() > Skate.KERB_LEAN and nrm.y >= cos(floor_max_angle)
		var wall: bool = nrm.y < cos(floor_max_angle) and lean.length() > 0.01
		if not (kerb or wall):
			continue
		var face := lean.normalized()
		var into := -flat.dot(face)
		if into <= 0.05:
			continue                     # (rolling down off a kerb, or brushing past)
		skate_stats["met"] += 1
		if Skate.meets(c, into) == "bail":
			_skate_bail("kerb" if kerb else "hit")
			return true
		var along := flat + face * into
		if kerb:                         # never up onto the pavement: back where it was, off the face
			global_position = was_at + face * 0.01
		if along.length() < 0.3:
			skate_v = 0.0
			velocity = Vector3.ZERO
		else:
			var dir := along.normalized() * (1.0 if skate_v >= 0.0 else -1.0)
			rotation.y = atan2(-dir.x, -dir.z)
			skate_v = along.length() * signf(skate_v if skate_v != 0.0 else 1.0)
			velocity = Vector3(along.x, velocity.y, along.z)
		flat = Vector3(velocity.x, 0.0, velocity.z)
	return false


## Thrown off the board. The rider's own machine finds it (it owns the body), goes limp from
## the stance on every machine, and tells the host, which sets the board free and takes the
## harm from the speed it has seen. `kind` is for the event and the tests; nothing is decided by it.
func _skate_bail(kind: String) -> void:
	var b := board
	board = null
	_riding_board = false
	_grind = {}
	_bail_conf = b.ride["bail"] if is_instance_valid(b) else {}
	skate_stats["bails"] = int(skate_stats.get("bails", 0)) + 1
	skate_stats["last_bail"] = kind
	if is_instance_valid(b):
		b._ask("request_off", [kind])
	_bail_t = 0.0
	_bail_up = 0.0
	skate_v = 0.0
	stance = "bail"
	rotation.y += car_look
	car_look = 0.0
	if pivot:
		pivot.rotation.y = 0.0
	Hooks.emit("player_dismounted", {"id": peer_id, "prop": b, "bail": true, "kind": kind})


## Down after a bail: the body slides, falls, stops against what it meets; the keys only look
## around. After bail.down seconds and once it has all but stopped, it gets up.
func _bail_step(delta: float) -> void:
	var b: Dictionary = _bail_conf if not _bail_conf.is_empty() else Skate.DEFAULTS["bail"]
	_bail_t += delta
	var flat := Vector3(velocity.x, 0.0, velocity.z)
	if is_on_floor():
		flat = flat.move_toward(Vector3.ZERO, float(b["slide"]) * delta)
		velocity.x = flat.x
		velocity.z = flat.z
	else:
		velocity += get_gravity() * delta
	move_and_slide()
	if _bail_t >= float(b["down"]) and flat.length() < 0.5 and is_on_floor():
		_bail_up += delta
		velocity.x = 0.0
		velocity.z = 0.0
		if _bail_up >= float(b["up"]):
			stance = ""
			if not _room_at(global_position):
				stance = "crouch"


## The wheels have come down. Within the landing angle and slow enough: it rides on, with the
## part of the speed that lies along the nose.
func _skate_land(c: Dictionary, before: Vector3) -> void:
	var flat := Vector2(before.x, before.z)
	var nose := -global_basis.z
	var nf := Vector2(nose.x, nose.z).normalized()
	var angle := 0.0
	if flat.length() > 0.3:
		angle = rad_to_deg(flat.normalized().angle_to(nf))
		angle = minf(absf(angle), 180.0 - absf(angle))      # (tail first is a landing too)
	if Skate.lands(c, angle, -before.y):
		var backwards := flat.dot(nf) < 0.0
		var align := clampf(float(c["land"].get("assist", 0.0)), 0.0, 1.0)
		if flat.length() > 0.3 and align > 0.0:
			var along := -flat if backwards else flat
			rotation.y = lerp_angle(rotation.y, atan2(-along.x, -along.y), align)
			nf = Vector2(-global_basis.z.x, -global_basis.z.z).normalized()
		skate_v = flat.dot(nf)
		var halves := roundi(absf(_air_turn) / PI)
		if halves > 0 and absf(absf(_air_turn) - halves * PI) < deg_to_rad(32):
			skate_stats["spins"] = int(skate_stats.get("spins", 0)) + 1
			_main.toast("Landed %d°" % (halves * 180))
		_air_turn = 0.0
		skate_stats["landed"] += 1
		stance = "skate"
	else:
		_skate_bail("fall" if -before.y > float(c["land"]["fall"]) else "landing")


## B: a passenger seat in the nearest vehicle that has one free, whoever is driving.
func _ride() -> void:
	if vehicle != null or dead:
		return
	var best: Vehicle = null
	var best_d := 4.0
	for v in get_tree().get_nodes_in_group("vehicles"):
		var d: float = v.reach_from(global_position)
		if d < best_d and v.riders.has(0) and v.driver_id != peer_id and not v.wrecked:
			best = v
			best_d = d
	if best:
		_get_in(best, true)


## Ask the host for the wheel, or a passenger seat. (We are in when it says so: see
## _physics_process.)
func _get_in(v: Vehicle, as_passenger: bool) -> void:
	_release(false)
	auto_move = false
	_run_on = false
	_stale_seat = 0.0              # the half second before a seat not asked for is let go starts again
	if as_passenger:
		pending_ride = v
		v.rpc_id(1, "request_ride", -1)
	else:
		pending_vehicle = v
		v.rpc_id(1, "request_enter")


## A body under the ground cannot get out by itself: the ground only stops things from
## above. Half a second more than a metre under it, with the ground itself (not a floor
## or a roof) straight overhead, puts this player back on top.
func _under_ground_check(delta: float) -> void:
	var city = _main.get("city") if _main else null
	if city == null or not city.is_loaded(city.cell_of(global_position)):
		_under = 0.0
		return
	var top: float = city.surface(global_position.x, global_position.z)
	if global_position.y > top - 1.0 or aboard != "":
		_under = 0.0                  # (aboard: where the car is, which may be a cut under the land's surface: P33 found a rider lifted off a train in the cut before a portal)
		return
	if not LIFT_OLD and city.sealed_at(global_position):
		_under = 0.0                  # in a line's box (the metro, M1) or a sealed volume (item 354, core/dry.gd): under the land, and meant to be
		return
	_under += delta
	if _under < 0.5:
		return
	_under = 0.0
	var q := PhysicsRayQueryParameters3D.create(Vector3(global_position.x, top + 0.5, global_position.z), global_position + Vector3.UP * 1.0)
	q.exclude = [get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty() or not (hit.collider is Node and (hit.collider as Node).name == "Ground"):
		return
	global_position = Vector3(global_position.x, top + 0.3, global_position.z)
	velocity = Vector3.ZERO
	lifted += 1
	Hooks.emit("player_lifted", {"id": peer_id})


## Where someone getting out of a vehicle is put: out of a door of its own ("entrances"), else beside it,
## measured flat along the ground (a car on its side has its "left" pointing down), first on the side asked for
## (1: the vehicle's left, where its driver sits; -1: its right), then the other; then close along its sides,
## ahead, behind and on top. The first with nothing between and room for a body, the vehicle itself counted: 3.2 m ahead of an 11 m
## bus's middle is inside the bus, and its solid killed whoever was put there. So how far out is taken from the
## solid shapes it has. Never under the ground there. Vector3.INF: there is no room anywhere round it; with
## `must` (the host has taken the seat, a blow, a drowning) it is then the nearest room further off.
func exit_spot(v: Node3D, first_side: float = 1.0, must := false, at_last := false) -> Vector3:
	var b: Basis = v.global_basis
	var side := Vector3(b.x.x, 0, b.x.z) * signf(first_side)
	var ahead := Vector3(b.z.x, 0, b.z.z)
	var box := _solid_box(v)
	var clear := 0.4                  # a body's half width and a little
	var offs: Array = []
	var entrances: Array = v.get("entrances") if v.get("entrances") is Array else []
	if side.length() > 0.3 and not entrances.is_empty():     # a vehicle with entrances: out of one, our own side's first
		var ours: Array = []
		var theirs: Array = []
		for at: Vector3 in entrances:
			(ours if signf(at.x) == signf(first_side) else theirs).append(v.to_global(at) - v.global_position)
		offs.append_array(ours + theirs)
	if side.length() > 0.3:
		var wide := maxf(-box.position.x, box.end.x) + clear
		var fore := ahead.normalized() * 1.5 if ahead.length() > 0.3 else Vector3.ZERO
		for along: Vector3 in [Vector3.ZERO, -fore, fore]:      # (a step back or on: a wing or a post may be just there)
			offs.append(side.normalized() * 1.9 + along)
			offs.append(-side.normalized() * 1.9 + along)
		offs.append(side.normalized() * wide)
		offs.append(-side.normalized() * wide)
	if ahead.length() > 0.3:
		for out: Vector2 in [Vector2(3.2, 3.2), Vector2(box.end.z + clear, -box.position.z + clear)]:
			offs.append(ahead.normalized() * out.x)
			offs.append(-ahead.normalized() * out.y)
	if side.length() <= 0.3:          # on its side: the flat sideways is along the roof and the floor
		var across := Vector3.UP.cross(ahead).normalized() if ahead.length() > 0.1 else Vector3.RIGHT
		offs.append(across * 2.4)
		offs.append(-across * 2.4)
	var tall: float = (Transform3D(b, Vector3.ZERO) * box).end.y
	offs.append(Vector3.UP * maxf(2.6, tall))
	offs.append(Vector3.UP * tall)
	var near := offs.size()
	if must:
		for out in range(2, 16):
			for turn in 8:
				offs.append(Vector3(out, 0.0, 0.0).rotated(Vector3.UP, turn * PI * 0.25))
		for up in range(1, 31):           # (nothing free all round: over whatever is over it, never inside it)
			offs.append(Vector3.UP * (tall + up))
	var city = _main.get("city") if _main else null
	var space := get_world_3d().direct_space_state if is_inside_tree() else null
	var body := CapsuleShape3D.new()
	body.radius = 0.35
	body.height = 1.7
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = body
	query.exclude = [get_rid()]
	# With `must`, further off too, on this side of any wall first; past one only where there is no room at all on this side.
	var looks := range(offs.size())
	if must:
		looks.append_array(range(near, offs.size()))
	for i in looks.size():
		var k: int = looks[i]
		var p: Vector3 = v.global_position + offs[k]
		if city != null:
			p.y = maxf(p.y, float(city.stand_on(p)) + 0.05)     # (a line's box's floor in a tunnel, not the street over it: M1)
		if space == null:
			return p + Vector3.UP * 0.4
		if i < offs.size():               # not through a wall or a ceiling it stands at
			var way := PhysicsRayQueryParameters3D.create(v.global_position + Vector3.UP * 0.95, p + Vector3.UP * 0.95, 0xFFFFFFFF, [get_rid(), v.get_rid()])
			if not space.intersect_ray(way).is_empty():
				continue
		for up: float in [0.0, 0.35, 0.7]:      # (a floor that is not the map's own, a bridge's or a car park's, a little over the vehicle's zero)
			query.transform = Transform3D(Basis(), p + Vector3.UP * (0.95 + up))
			if space.intersect_shape(query, 1).is_empty():
				return p + Vector3.UP * (0.2 + up)
	return v.global_position + Vector3.UP * (tall + 0.05) if at_last else Vector3.INF      # (onto the roof, whatever is there: only for somebody who cannot keep the seat)


## Everything of a vehicle that can be bumped into, as one box in its own space, from the shapes it has.
func _solid_box(v: Node3D) -> AABB:
	var all := AABB()
	for c in v.get_children():
		if c is CollisionShape3D and c.shape != null and not c.disabled:
			var one: AABB = c.transform * c.shape.get_debug_mesh().get_aabb()
			all = one if not all.has_volume() else all.merge(one)
	return all


## Asked to get out with no room for a body anywhere round the vehicle: still in the seat, and told so, with a
## thump against the door. A passenger with nobody at the wheel moves over to it, and can drive clear.
func _no_way_out() -> void:
	stop_to_leave = false
	_thud()
	var over: bool = riding >= 0 and not vehicle.wrecked and not vehicle.flooded and vehicle.driver_id == 0 and not vehicle.autopilot \
			and (vehicle.home_place == "" or vehicle._home_wheel(peer_id))
	if over:
		_over = 5.0
		vehicle.rpc_id(1, "request_move_over")
	if _main != null and _main.has_method("tell"):
		_main.tell("No room to get out")


## Number keys: 0 is bare hands, 1 and up are the weapons in slot order.
func _select(slot: int) -> void:
	var combat = _main.combat
	var pick := ""
	if slot > 0:
		if slot - 1 >= combat.order.size() or not bool(Rules.get_value("base:weapons", true)):
			return
		if figure and not figure.can_hold():
			return
		pick = combat.order[slot - 1]
		if not armed():
			set_hands(true)       # taking a weapon out draws it, the one already chosen too
	if pick == weapon:
		return
	_release(false)
	_trigger = false
	weapon = pick
	if sights_def().is_empty():
		_aim_key = false      # (to a hand weapon or empty hands: the key is the guard again, pressed afresh)


## What a shot along the crosshair is aimed at (core/combat.gd aim_along: the ray's hit, with "at").
func _aim_shot(def: Dictionary) -> Dictionary:
	# Start level with the player, so nothing between the camera and the player gets in the way.
	var start := cam.global_position - cam.global_basis.z * arm.get_hit_length()
	return _main.combat.aim_along(def, start, -cam.global_basis.z, [get_rid()])


## The crosshair says when the shot will not get there (Emmett, 2026-12-23, card Q11). The view is beside the
## body and higher, and the shot leaves the body: so a wall's end or a low wall close by can stop a shot at
## something the crosshair is clear on. Every step with a gun in hand, the line the shot will take is tried,
## from where it leaves (combat._fire_here, combat.fire) to what the crosshair is on; stopped short of it
## within hud/crosshair.json's "blocked" "within" metres of the body, the crosshair is drawn as that file says.
## Looks only: the shot goes where it always went.
var shot_stopped := false               # the mark is up (this machine's own player)
var stopped_off := false                # tests: the line is not tried (tools/pistol_aim.gd --pistolaim-break=nocast)

func _look_stopped() -> void:
	_show_stopped(_would_stop())


func _show_stopped(on: bool) -> void:
	if on == shot_stopped:
		return
	shot_stopped = on
	var cross = _main.get("crosshair") if _main else null
	if cross is Control:
		cross.queue_redraw()


func _would_stop() -> bool:
	if stopped_off or not is_local or weapon == "" or cam == null or dead or _main == null or not armed():
		return false
	var def: Dictionary = _main.combat.weapons.get(weapon, {})
	var kind := str(def.get("kind", "hitscan"))
	if def.is_empty() or kind == "melee" or (figure and not figure.can_hold()):
		return false
	var said: Dictionary = _main.crosshair_look().get("blocked", {})
	var aimed := _aim_shot(def)
	var from := global_position + Vector3.UP * shot_height()
	var to: Vector3 = aimed["at"]
	if kind == "launcher":                # (its shell sets off up its arc: the first of that)
		to = from + _main.combat._launch_way(def, from, to) * minf(from.distance_to(to), float(said.get("within", 2.25)))
	var met: Dictionary = _main.combat.ray(def, from, to, [get_rid()])
	if not met.has("position") or from.distance_to(met.position) > float(said.get("within", 2.25)):
		return false
	if met.collider == aimed.get("collider") and not (met.collider is StaticBody3D):
		return false                     # (the very person, or car, the crosshair is on: hit a little nearer)
	return (met.position as Vector3).distance_to(aimed["at"]) > float(said.get("short", 0.3))


## Fire at whatever the crosshair is on. The host decides what is hit; this machine
## shows the shot without waiting for it (see combat.pull_trigger).
## What this machine's own player feels through the pad (core/rumble.gd): being hurt, a
## vehicle damage (or a mod's road feedback), and the wanted level
## on a light bar. Shots are felt where they are fired (_fire, _tank_gun).
func _rumble_step(delta: float) -> void:
	var stars := int(Net.shared.get("heat", {}).get(peer_id, 0))
	var hp: float = _main.combat.health_of(peer_id) if _main.get("combat") != null else 0.0
	if _rumble_hp >= 0.0 and hp < _rumble_hp - 0.5 and not dead:
		var full := float(Controls.rumble.get("hit", {}).get("full", 40.0))
		Rumble.play("hit", clampf((_rumble_hp - hp) / maxf(full, 1.0), 0.25, 1.0))
	_rumble_hp = hp
	if in_car and vehicle != null and is_instance_valid(vehicle) and vehicle is RigidBody3D:
		# Health is authoritative on both seats. Network corrections, takeoff and
		# wheel slip can all change velocity without the vehicle taking damage.
		var damage_full := float(Controls.rumble.get("vehicle_damage_fraction", 0.0))
		if damage_full > 0.0:
			var current := float(vehicle.health)
			if vehicle == _rumble_car and current < _rumble_car_hp and Time.get_ticks_msec() >= _rumble_crash_at:
				var lost := (_rumble_car_hp - current) / maxf(1.0, float(vehicle.full_health) * damage_full)
				Rumble.play("crash", minf(1.0, lost))
				_rumble_crash_at = Time.get_ticks_msec() + 300
			_rumble_car = vehicle
			_rumble_car_hp = current
			Rumble.step(delta, stars)
			return
		var v: Vector3 = vehicle.linear_velocity
		if _rumble_car == vehicle and delta > 0.0:
			var amount := Rumble.crash_amount((_rumble_v - v).length() / delta)
			if amount > 0.0 and Time.get_ticks_msec() >= _rumble_crash_at:
				Rumble.play("crash", amount)
				_rumble_crash_at = Time.get_ticks_msec() + 300      # (one crash is one jolt, not one a step)
		_rumble_car = vehicle
		_rumble_v = v
		var rough := false
		var slip := false
		for w in vehicle.get_children():
			if w is VehicleWheel3D and w.is_in_contact():
				var on: Node = w.get_contact_body()
				rough = rough or (on != null and on.has_meta("kerbs"))
				slip = slip or (w.get_skidinfo() < 0.5 and v.length() > 3.0)
		if rough and not _rumble_rough:
			Rumble.play("kerb", clampf(v.length() / 15.0, 0.3, 1.0))
		_rumble_rough = rough
		if vehicle.get("driver_id") != 0 and not vehicle.get("wrecked"):
			Rumble.hum(v.length(), rough, slip)
	else:
		_rumble_car = null
		_rumble_rough = false
	Rumble.step(delta, stars)


## A weapon that is wound up (core/combat.gd, "charge"): the button held begins it. False for any other.
func _wind_begin() -> bool:
	if _winding != "" or _main.combat.charge_def(weapon).is_empty():
		return _winding != ""
	if Time.get_ticks_msec() / 1000.0 >= _next_fire:      # (too soon after the last: it begins as soon as it may, if the button is still down)
		_winding = weapon
		_wind_idle = 0
		_main.combat.wind_up(weapon)
	return true


## The button still down: it builds. Let go: the blow. Anything else that stops a blow lets it go with none.
func _wind_on() -> void:
	_wind_idle = 0
	if weapon != _winding or Net.ui_open or dead or downed_now() or vehicle != null or not armed() or cam == null:
		_wind_drop()
	elif not _trigger:
		_winding = ""
		_fire()
	elif _main.combat.wind_lost(peer_id):
		_wind_drop()


func _wind_drop() -> void:
	_winding = ""
	_trigger = false
	_main.combat.wind_up("")


func _fire(with: String = "") -> void:
	if with == "":
		with = weapon
	var def: Dictionary = _main.combat.weapons.get(with, {})
	var now := Time.get_ticks_msec() / 1000.0
	if def.is_empty() or now < _next_fire:
		return
	_next_fire = now + 1.0 / maxf(0.1, float(def.get("rate", 2.0)))
	if not def.get("auto", false):
		_trigger = false             # one shot per click
	var aim: Vector3
	var lying := false
	if locked != null and is_instance_valid(locked) and str(def.get("kind", "hitscan")) == "melee":
		aim = lock_point()               # the guard is up at someone: the blow goes to them
		lying = locked.get("limp") == true
	else:
		var hit := _aim_shot(def)
		aim = hit["at"]
		lying = hit.has("collider") and hit.collider.get("limp") == true
	var wound: float = _main.combat.charge_of(peer_id, with)
	var move: String = _main.combat.pull_trigger(with, aim, lying)
	Rumble.play(str(def.get("rumble", "punch" if str(def.get("kind", "hitscan")) == "melee" else "shot")))      # (a weapon file may name its own: core/rumble.gd)
	var wait := float(_main.combat.move_of(def, move).get("wait", 0.0))
	if wound > 0.0:
		wait = _main.combat.charged_wait(def, wound)
	if wait > 0.0:                       # a heavy move: longer before the next
		_next_fire = now + wait


var _keep_old_parts := OS.get_cmdline_user_args().has("--oldparts-break")      # made fault: the old body's pieces stay (tools/old_parts.gd must FAIL)
## The visible body: the modelled figure, or a stand-in if its model is missing.
## Called again to put back parts that were lost (after a respawn).
func _build_body() -> void:
	var glowing := _tint_mat != null and Look.is_glowing(_tint_mat)
	var glow_color := Look.glow_color(_tint_mat) if _tint_mat else Color.WHITE
	if _limp:
		_limp.stop(0.0)
	if figure:
		if not _keep_old_parts:
			figure.clear_loose()       # one body a player: what the old one shed goes with it, on every machine
		figure.queue_free()
		body_mesh.remove_child(figure)
	var own_color := Color.from_hsv(fmod(float(peer_id) * 0.61803, 1.0), 0.65, 0.9)
	var colors := {"shirt": own_color}
	var chosen: Dictionary = Wardrobe.look_of(peer_id)      # the look the host took for this player (player homes H5)
	colors.merge(Wardrobe.colours_of(chosen), true)
	own_color = colors["shirt"]
	figure = Figure.new()
	if figure.build(FIGURE, colors, {"pick": peer_id, "look": chosen.get("pieces", {})}):
		figure.position.y = -0.9
		figure.rotation.y = PI          # models face +Z; a player's front is -Z
		body_mesh.add_child(figure)
		_tint_mat = figure.roles.get("shirt")
	else:
		figure.free()
		figure = null
		_build_stand_in(own_color)
	if glowing:
		set_glow(true, glow_color)
	if _limp:
		_limp.figure = figure
	_lost_shown = []
	if _weapon_shown != "":
		_show_weapon()              # the new body picks up what the old one held


## Make the body match the list of parts this player has lost (the host decides the list).
func show_lost(cut: Array) -> void:
	if figure == null:
		return
	if not figure.set_lost(cut):       # something is back: start from a whole body
		_build_body()
		figure.set_lost(cut, true)
	_lost_shown = cut.duplicate()
	if is_local and weapon != "" and not figure.can_hold():
		_trigger = false
		weapon = ""


## The body used when the figure's model cannot be found: a capsule with a head and a visor.
func _build_stand_in(own_color: Color) -> void:
	var shape := MeshInstance3D.new()
	var cm := CapsuleMesh.new()
	cm.radius = 0.35
	cm.height = 1.8
	cm.radial_segments = 10
	cm.rings = 4
	shape.mesh = cm
	_tint_mat = Look.mat(own_color)
	shape.material_override = _tint_mat
	body_mesh.add_child(shape)
	var head := MeshInstance3D.new()
	var hm := SphereMesh.new()
	hm.radius = 0.24
	hm.height = 0.48
	hm.radial_segments = 10
	hm.rings = 5
	head.mesh = hm
	head.position.y = 0.86
	head.material_override = Look.mat(Color(0.85, 0.66, 0.5))
	body_mesh.add_child(head)
	var visor := MeshInstance3D.new()
	var vm := BoxMesh.new()
	vm.size = Vector3(0.36, 0.1, 0.14)
	visor.mesh = vm
	visor.position = Vector3(0, 0.9, -0.2)
	visor.material_override = Look.mat(Color(0.08, 0.08, 0.1))
	body_mesh.add_child(visor)


## Make the player's own colour glow or stop glowing (game modes use this to mark someone).
func set_glow(on: bool, color: Color = Color.WHITE, power: float = 2.0) -> void:
	if _tint_mat and Look.is_glowing(_tint_mat) != on:
		Look.glow(_tint_mat, on, color, power)
		if figure and figure.human:
			figure.human.glow(on, color, power)


## Show the weapon in hand, on every machine. A weapon file names its model:
##     "model": "models/pistol.glb"   a file in the same mod. Its zero is where the hand grips it,
##                                    its front (the muzzle) points along +Z, up is +Y.
##     "muzzle": [0, 0.078, 0.17]     where shots leave it, from that zero
##     "pose": "aim"                  the pose the body takes while holding it (a name from the figure's "poses")
##     "kick": 1.0                    how hard it kicks when fired (1 is the pistol; 0 for none)
##     "strike_pose": "punch"         a pose taken for a moment each time it is used (fists)
##     "strike_time": 0.16            how long it is held (the body eases in and out of it either side)
##     "strike_hands": "both"         each use is with the other hand in turn: every second one takes the pose mirrored
##     "view_hands": { "rest": [0.17, -0.2, -0.45], "strike": [0.04, -0.09, -0.75], "away": [0.24, -0.55, -0.3],
##                     "fist": [0.1, 0.1, 0.12], "arm": [0.085, 0.085, 0.34], "time": 0.3 }
##                                    two bare fists in the first-person view, in the player's own skin colour:
##                                    where the right one rests, how far it jabs, where it waits out of sight
##                                    (the left one is the mirror of each), the size of a fist and a forearm,
##                                    and how long a jab takes. With this weapon in hand they stay up; when it
##                                    is used with nothing in hand (bare_hands) one comes up, jabs and goes.
##     "view": [0.2, -0.19, -0.42]    where it sits in front of the camera in the first-person view
##     "view_turn": [-65, 0, -10]     how it is turned there, in degrees (none: pointing ahead, as a gun)
##     "view_swing": { "turn": [70, 0, 20], "move": [-0.1, 0.05, -0.2], "time": 0.3 }
##                                    what a blow does to it in that view: turned and moved by this much, and back
##     "held_turn": [40, 0, 0]        the model follows the arm that holds it (a bat, a knife) instead of staying
##                                    level: it is fixed in the hand, turned by these degrees from square to the
##                                    forearm (90 about X is in line with the forearm, pointing past the hand)
## A weapon with no model (or a missing file) is shown as a plain box of its "size" and "color".
func _show_weapon() -> void:
	if is_instance_valid(_gun):
		if figure and is_same(figure.held, _gun):
			figure.hold(null)
		elif _gun.get_parent() == body_mesh:
			_gun.queue_free()
		# (otherwise it went with an arm that came off: it lies where the arm lies)
	_gun = null
	if is_instance_valid(_gun_view):
		_gun_view.queue_free()
	_gun_view = null
	var combat = _main.get("combat") if _main else null
	var in_combat := armed()
	var def: Dictionary = combat.weapons.get(weapon, {}) if combat and in_combat else {}      # (free hands: put away)
	var shown: bool = def.has("size") or def.has("model")
	_pose = str(def.get("pose", "aim" if shown else ""))      # (bare fists have a pose and nothing to show)
	_strike = 0.0
	fists_up = 0.0
	if figure:
		figure.pose = _pose
		figure.flip = false
	_hands_rest = def.has("view_hands")
	if _hands_rest:
		_make_hands(def["view_hands"])
	if in_combat and weapon == "" and not dead and combat:
		raise_fists()          # combat with bare hands: the fists are up (kept up in _physics_process)
	if not shown:
		return
	_gun = _weapon_model(def)
	var follow: Variant = null
	if def.has("held_turn"):
		follow = Basis.from_euler(Prop._v3(def["held_turn"], Vector3.ZERO) * (PI / 180.0))
	_swing_conf = def.get("view_swing", {}) if def.get("view_swing") is Dictionary else {}
	_swing_t = -1.0
	if not (figure and figure.hold(_gun, follow)):
		# No modelled body (or no hand): it floats at the right side, pointing ahead.
		_gun.position = Vector3(0.42, 0.28, -0.3)
		_gun.rotation.y = PI
		body_mesh.add_child(_gun)
	if is_local and cam:
		_gun_view = _weapon_model(def)
		_view_at = Prop._v3(def.get("view", []), Vector3(0.2, -0.19, -0.42))
		_view_rot = Vector3(0, PI, 0) + Prop._v3(def.get("view_turn", []), Vector3.ZERO) * (PI / 180.0)       # models face +Z; the camera looks along -Z
		_gun_view.position = _view_at
		_gun_view.rotation = _view_rot
		for mi in _gun_view.find_children("*", "GeometryInstance3D", true, false):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_gun_view.visible = first_person and not in_car and not dead
		cam.add_child(_gun_view)


## A weapon's model, ready to show: the file it names, or a box of its size if there is none.
func _weapon_model(def: Dictionary) -> Node3D:
	var model: Node3D = null
	if def.has("model"):
		model = Mods.model(Mods.model_path(str(def.get("mod_dir", "")), str(def["model"])))       # (a mod weapon may borrow another mod's: core/combat.gd file_of)
		if model:
			Look.convert(model, {}, true)        # every gun of a kind shares its materials
			_muzzle = Prop._v3(def.get("muzzle", []), Vector3(0, 0.08, 0.3))
	if model == null:
		var size := Prop._v3(def.get("size", []), Vector3(0.08, 0.14, 0.3))
		model = Node3D.new()
		var box := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = size
		box.mesh = bm
		box.material_override = Look.mat(def.get("color", "#2a2a2e"), {"rough": 0.6})
		box.position = Vector3(0, size.y * 0.25, size.z * 0.5 - 0.06)
		model.add_child(box)
		_muzzle = Vector3(0, size.y * 0.25, size.z - 0.06)
	model.name = "Held"
	model.set_meta("hands", def.get("hands", {}))
	return model


## This player's weapon was just used (every machine is told, for looks only): a gun
## kicks up and back by the weapon's "kick" (1 is a pistol), and a weapon with a
## "strike_pose" (fists: a punch) takes that pose for a moment.
## `move_name`: which of a hand weapon's moves it was (core/combat.gd): its pose, hand and time.
func kicked(def: Dictionary, move_name: String = "") -> void:
	var amount := float(def.get("kick", 1.0 if def.has("model") else 0.0))
	if figure and amount > 0.0:
		figure.kick(amount)
	if def.has("strike_pose"):
		strikes += 1
		var move: Dictionary = _main.combat.move_of(def, move_name) if _main and move_name != "" else {}
		var other_hand: bool = str(def.get("strike_hands", "")) == "both" and strikes % 2 == 0
		if move_name.begins_with("c") or move.has("flip"):       # a step of a combination says which hand itself
			other_hand = bool(move.get("flip", false))
		last_strike = str(move.get("pose", def["strike_pose"]))
		if figure:
			figure.pose = last_strike
			figure.flip = other_hand
			_strike = float(move.get("time", def.get("strike_time", 0.16)))
		if def.has("view_hands") and last_strike == str(def["strike_pose"]):
			_make_hands(def["view_hands"])
			if is_instance_valid(_hands_view):
				_hand_t = 0.0
				_hand_side = -1 if other_hand else 1
		if not _swing_conf.is_empty():
			_swing_t = 0.0
	_view_kick = 1.0
	_view_kick_by = amount


## Empty hands, after a blow or with the guard up: the fists come up for the bare_hands
## weapon's "stays_up" seconds (its "pose", and both fists in the first-person view), so
## that "Hands" is the one melee choice and there is no separate "Fists" to pick.
func raise_fists() -> void:
	var combat = _main.get("combat") if _main else null
	var def: Dictionary = combat.weapons.get(combat.bare, {}) if combat else {}
	var stays := float(def.get("stays_up", 0.0))
	if stays <= 0.0:
		return
	fists_up = stays
	_pose = str(def.get("pose", ""))
	_hands_rest = def.has("view_hands")
	if _hands_rest:
		_make_hands(def["view_hands"])
	if figure and _strike <= 0.0 and (stance == "" or stance == "crouch"):
		figure.pose = _pose


## The two fists of the first-person view, made once from a weapon's "view_hands" (see
## _show_weapon). Only for this machine's own player.
func _make_hands(conf: Dictionary) -> void:
	if not is_local or cam == null or (is_instance_valid(_hands_view) and conf == _hands_conf):
		return
	if is_instance_valid(_hands_view):
		_hands_view.queue_free()
	_hands_conf = conf
	_hand_len = maxf(0.05, float(conf.get("time", 0.3)))
	_hands_view = Node3D.new()
	_hands_view.name = "HandsView"
	var skin = figure.roles.get("skin") if figure else null
	var mat: Material = skin if skin != null else Look.mat("#c8a184")
	var fist_size := Prop._v3(conf.get("fist", []), Vector3(0.1, 0.1, 0.12))
	var arm_size := Prop._v3(conf.get("arm", []), Vector3(0.085, 0.085, 0.34))
	for side in [1, -1]:
		var arm := Node3D.new()
		arm.name = "Right" if side == 1 else "Left"
		for piece in [[fist_size, 0.0], [arm_size, fist_size.z * 0.5 + arm_size.z * 0.5]]:     # the forearm runs back from the fist along +Z
			var mi := MeshInstance3D.new()
			var bm := BoxMesh.new()
			bm.size = piece[0]
			mi.mesh = bm
			mi.material_override = mat
			mi.position.z = piece[1]
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			arm.add_child(mi)
		_hands_view.add_child(arm)
	_hands_view.visible = false
	_hands_up = 0.0
	cam.add_child(_hands_view)


## Where the fists of the first-person view are this frame: up at rest while the weapon in
## hand keeps them there, one of them out and back for each blow, out of sight otherwise.
func _update_hands(delta: float) -> void:
	var striking := _hand_t >= 0.0
	if striking:
		_hand_t += delta
		if _hand_t >= _hand_len:
			_hand_t = -1.0
			striking = false
	_hands_up = move_toward(_hands_up, 1.0 if _hands_rest or striking else 0.0, delta / (0.1 if _hands_rest or striking else 0.18))
	var can: bool = first_person and not in_car and not dead and vehicle == null and (figure == null or figure.can_hold())
	_hands_view.visible = can and _hands_up > 0.0
	if not _hands_view.visible:
		return
	var rest := Prop._v3(_hands_conf.get("rest", []), Vector3(0.17, -0.2, -0.45))
	var away := Prop._v3(_hands_conf.get("away", []), Vector3(0.24, -0.55, -0.3))
	var strike := Prop._v3(_hands_conf.get("strike", []), Vector3(0.04, -0.09, -0.75))
	var up := smoothstep(0.0, 1.0, _hands_up)
	for side in [1, -1]:
		var arm: Node3D = _hands_view.get_child(0 if side == 1 else 1)
		var at := away.lerp(rest, up)
		var out := 0.0                 # how far into the jab this fist is: out fast, back slower
		if striking and side == _hand_side:
			var u := _hand_t / _hand_len
			out = 1.0 - pow(1.0 - u / 0.3, 2.0) if u < 0.3 else 1.0 - smoothstep(0.42, 1.0, u)
			at = at.lerp(strike, out)
		arm.position = Vector3(at.x * side, at.y, at.z)
		# The forearm runs from the fist back to an elbow below and outside it; it straightens as the fist goes out.
		var to_elbow := Vector3(0.38 * side, -0.55, 0.75).lerp(Vector3(0.12 * side, -0.2, 1.0), out).normalized()
		arm.basis = Basis.looking_at(-to_elbow, Vector3.UP)


## Test helper: where each fist of the first-person view is on the screen, and whether it
## shows: [{shown, at (screen pixels of the canvas), ahead (metres in front of the camera)}], right then left.
func hands_seen() -> Array:
	var out: Array = []
	if not is_instance_valid(_hands_view) or cam == null:
		return out
	for arm in _hands_view.get_children():
		out.append({"shown": arm.is_visible_in_tree(), "at": cam.unproject_position(arm.global_position),
			"ahead": -(cam.global_transform.affine_inverse() * arm.global_position).z})
	return out


## Where shots leave the weapon in hand, in the world, as this machine shows it: the
## muzzle of the gun in front of the camera in the first-person view, otherwise of the one
## in the hand. With nothing to show, chest height.
func muzzle() -> Vector3:
	if is_instance_valid(_gun_view) and _gun_view.is_inside_tree() and _gun_view.is_visible_in_tree():
		return _gun_view.global_transform * _muzzle
	if is_instance_valid(_gun) and _gun.is_inside_tree() and _gun.is_visible_in_tree():
		return _gun.global_transform * _muzzle
	return global_position + Vector3.UP * shot_height()


## Where a newly spawned thing should appear: at the crosshair, or a few metres ahead.
func spawn_transform() -> Transform3D:
	var at := global_position - global_basis.z * 4.0 + Vector3.UP * 1.5
	var hit := _aim()
	if hit:
		at = hit.position + Vector3.UP * 1.0
	return Transform3D(Basis(Vector3.UP, rotation.y), at)


## F once on the first object, F again on the second: they become one.
func _weld_click() -> void:
	var scene := get_tree().current_scene
	var hit := _aim()
	if not (hit and hit.collider is RigidBody3D and hit.collider.get_parent().name == "Entities"):
		weld_first = ""
		scene.toast(Controls.say_keys("Weld: aim at an object and press <weld>"))
		return
	if weld_first == "" or weld_first == hit.collider.name:
		weld_first = hit.collider.name
		scene.toast(Controls.say_keys("Weld: now aim at the second object and press <weld>"))
	else:
		scene.rpc_id(1, "request_weld", weld_first, hit.collider.name)
		weld_first = ""
		scene.toast("Welded")


## Dead, and the respawn time is up: ask the host to come back. The host does nothing
## until the time is up, and nothing at all with base:respawn_on_click off.
func ask_back() -> void:
	if dead and _main and _main.get("combat"):
		_main.combat.ask_back.rpc_id(1)


## Another player's body, as their game shares it (the Sync above), is their game's word: on
## every other machine each share is checked as it lands, before anything reads it. A place that
## is NaN, infinite or past any map's edge stays where it last was; a word too long for what it
## names is dropped. (tools/troll.gd, "body"; a NaN place in the physics breaks it for everyone.)
var _good_at := Transform3D()
var shared_refused := 0          # shares put right (tests)

func _check_shared() -> void:
	if Net.hole("body"):
		return
	var bad := false
	if Net.finite(position, 1.0e5) and Net.finite(rotation, 1.0e3):
		_good_at = Transform3D(Basis.from_euler(rotation), position)
	else:
		position = _good_at.origin
		rotation = _good_at.basis.get_euler()
		bad = true
	if not Net.finite(pitch, 10.0):
		pitch = 0.0
		bad = true
	if not Net.finite(aboard_at, 1.0e4) or not Net.finite(aboard_yaw, 1.0e3):
		aboard_at = Vector3.ZERO
		aboard_yaw = 0.0
		bad = true
	for key in ["weapon", "stance", "aboard"]:
		if str(get(key)).length() > 128:
			set(key, "")
			bad = true
	if bad:
		shared_refused += 1


## The host throws this player (hit by a car, an explosion a mod adds).
@rpc("any_peer", "call_local", "reliable")
func shove(v: Vector3) -> void:
	# Not while in a vehicle: driving never spends a throw, so it was kept, and thrown them
	# on getting out, or on coming back from dying in it (walaby, 2026-12-06, the army).
	if Net.sender() == 1 and is_local and vehicle == null:
		_cancel_climb()
		if seat != "":
			unseat(true)                # thrown off a seat: from where there is room by it (core/seats.gd)
		_knock = v


## The host knocks this player off their feet (items 611, 612): out of a vehicle first if in one (thrown off a
## bike), then down as after a skateboard bail, thrown on at `v`, and up again by themselves (movement
## "knocked_down": slide, down, up). Event player_knocked_down {id, v} on their own machine.
@rpc("any_peer", "call_local", "reliable")
func knock_down(v: Vector3) -> void:
	if Net.sender() != 1 or not is_local or dead:
		return
	_cancel_climb()
	if vehicle != null:
		_use(true)
	if seat != "":
		unseat(true)
	if is_instance_valid(board):
		_skate_bail("knocked")
	_go_down(v, Movement.conf()["knocked_down"])
	knocked_downs += 1
	Hooks.emit("player_knocked_down", {"id": peer_id, "v": v})


## A blow or a hard landing: both leave the body to slide and get up in _bail_step.
func _go_down(v: Vector3, conf: Dictionary) -> void:
	_impact = 0.0
	_bail_conf = conf
	_bail_t = 0.0
	_bail_up = 0.0
	_knock = Vector3.ZERO
	_ride_v = Vector3.ZERO
	velocity = v
	stance = "bail"


## The camera's jolt for a crash heard (item 611; movement "crash_kick"): the car this player is in, or one
## near, scaled by how hard (m/s). Shaken through the camera's offsets, so nothing else that places it is
## fought. Made fault --crashkick-break.
func _crash_heard(info: Dictionary) -> void:
	if not is_local or dead or crash_kick_break:
		return
	var car = info.get("vehicle")
	if not (car is Node3D) or not is_instance_valid(car):
		return
	var k: Dictionary = Movement.conf()["crash_kick"]
	var share := 1.0 if car == vehicle else (float(k["near_share"]) if (car as Node3D).global_position.distance_to(global_position) <= float(k["near"]) else 0.0)
	var hard := clampf((float(info.get("strength", 0.0)) - float(k["from"])) / maxf(0.1, float(k["top"]) - float(k["from"])), 0.0, 1.0)
	var amp := float(k["most"]) * hard * share
	if amp <= 0.0:
		return
	_crash_kick = maxf(_crash_kick * (_crash_kick_t / maxf(0.01, float(k["time"]))), amp)
	_crash_kick_t = float(k["time"])
	crash_kicks += 1
	last_crash_kick = amp


func _crash_kick_step(delta: float) -> void:
	if cam == null or (_crash_kick_t <= 0.0 and cam.h_offset == 0.0 and cam.v_offset == 0.0):
		return
	_crash_kick_t = maxf(0.0, _crash_kick_t - delta)
	var a := _crash_kick * _crash_kick_t / maxf(0.01, float(Movement.conf()["crash_kick"]["time"]))
	cam.h_offset = randf_range(-a, a)
	cam.v_offset = randf_range(-a, a) * 0.7


## The host moves this player somewhere (caught by police, respawn, mode rules).
@rpc("any_peer", "call_local", "reliable")
func teleport(to: Vector3) -> void:
	if Net.sender() != 1 or not is_local:
		return
	_cancel_climb(false)
	if vehicle != null:
		_use(true)
	# A seat asked for and not yet given must not be given after the jump (item 724): withdraw both
	# requests (the host drops the seat if it already granted it) and forget them.
	if is_instance_valid(pending_vehicle):
		pending_vehicle.rpc_id(1, "request_exit")
	if is_instance_valid(pending_ride):
		pending_ride.rpc_id(1, "request_leave_seat")
	pending_vehicle = null
	pending_ride = null
	_stale_seat = 0.0
	if seat != "":
		unseat(false)
	_release(false)
	Aboard.leave(self)              # off any train they rode: aboard nothing, at a standing speed (item 463)
	global_position = to
	velocity = Vector3.ZERO
	_knock = Vector3.ZERO           # what threw them stays where they were
	_swim_v = Vector2.ZERO
	_held_for_ground = 0
	_restand = 0
	var scene_now := get_tree().current_scene
	if scene_now.get("play_info") != null:
		scene_now.play_info.note_teleport()     # item 661: the F3 line forgets the old place
	scene_now.city.note_teleport(self)     # item 436: the jump is not a speed (the disc stays round the new place)
	if scene_now.get("watchdog") != null:
		scene_now.watchdog.doing = "the player put at %s by the host" % str(to.snapped(Vector3.ONE))
	get_tree().current_scene.city.refresh(false, false)    # the blocks round here go to the front of the queue (we wait for our own: see _physics_process)


## After a teleport (item 72; walaby, 2026-12-07: "there's a lot of ground around the mill that
## isn't solid"). The host puts a teleported player on the city's land (city.height), which
## does not know the ground a block scene builds over it: the mill falls' banks stand 2 to 5 m
## over the river's trough they cover. Asked from far off, the square is not built yet, so
## the player came down on the trough, under the banks, where their ground is neither drawn
## (seen from below) nor solid. So until every square that could carry such ground over this
## point is built (two round, as the banks reach 125 m), each step: the topmost solid in the
## "ground" group over the feet (core/blocks/banks.gd puts its body there) stands us on it.
## Not in a metro line's box, whose land is meant to be overhead.
func _restand_on_ground() -> void:
	var city = get_tree().current_scene.city
	_restand += 1
	var k0: Vector2i = city.cell_of(global_position)
	var built := true
	for dx in range(-2, 3):
		for dz in range(-2, 3):
			var k := k0 + Vector2i(dx, dz)
			if city.in_map(k) and not city.is_loaded(k):
				built = false
	if not city.sealed_at(global_position):
		var space := get_world_3d().direct_space_state
		var skip: Array[RID] = [get_rid()]
		for i in 12:
			var q := PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 40.0, global_position + Vector3.UP * 0.3, collision_mask if collision_mask != 0 else 1, skip)
			var hit := space.intersect_ray(q)
			if hit.is_empty():
				break
			var c = hit["collider"]
			if c is Node and (c as Node).is_in_group("ground") and (hit["normal"] as Vector3).y > 0.3:
				global_position.y = (hit["position"] as Vector3).y + 0.05
				velocity = Vector3.ZERO
				break
			skip.append(hit["rid"])
	if built or _restand > 900:      # (the ground here is all made; or fifteen seconds, whatever happens)
		_restand = -1
