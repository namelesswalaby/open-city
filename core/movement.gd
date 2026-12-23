extends RefCounted
## How a player moves on foot, as data: the file on_foot.json in a mod's movement/ folder.
## A later mod's file is laid over an earlier one's, key by key, so a mod can change one
## number and leave the rest.
##     { "walk": 5.0, "sprint": 8.5,        metres a second
##       "jump": 5.0,                       the speed a jump leaves the ground at (5 is about 1.3 m high)
##       "step": {                          walking into something low (a kerb, a stair, a crate, rubble): stepped up onto, no jump
##         "height": 0.5,                   the highest top over the feet that is stepped onto (0: none; keep it under climb's "least")
##         "grace": 0.15 },                 seconds off the ground (just over an edge) in which a step is still taken
##       "climb": {                         pulling up onto a ledge, and vaulting a low wall (rule base:climbing)
##         "least": 0.55,                   a top lower than this above the feet is a step, not a climb
##         "vault": 1.25,                   up to this high it is a vault: quick, hands on top, legs over
##         "most": 2.4,                     the highest top that can be reached standing on the ground
##         "most_in_air": 1.9,              ...and above the feet while in the air (jump at a wall and catch the top)
##         "reach": 0.8,                    how far ahead a wall may be
##         "onto": 0.5,                     how far past the wall's face the climb ends, on a top wide enough to stand on
##         "over": 1.2,                     a top no wider than this is gone over instead: the climb ends beyond it
##         "vault_time": 0.42,              seconds a vault takes
##         "climb_time": 0.45, "climb_time_per_m": 0.3,     seconds a climb takes, and more for each metre up
##         "catch_falling": 7.0,            falling faster than this (m/s), a ledge is not caught
##         "poses": { "climb": "climb", "vault": "vault" } },      the figure's pose for each (see figures/)
##       "swim": {                          in water (rule base:swimming). Water is anywhere under the map's "water_level".
##         "deep": 1.2,                     water this deep over the feet floats you; shallower is waded
##         "float": 1.3,                    how far under the surface the feet ride when swimming on top
##         "under": 0.3,                    this much deeper than that and the head is under: breath runs down
##         "speed": 2.4, "fast": 3.8,       metres a second, and with the run key held
##         "rise": 2.2, "dive": 2.0,        up (the jump key) and down (the crouch key, C) under water
##         "drift_up": 0.6,                 left alone under water, you come up at this speed
##         "breath": 30.0,                  seconds a breath lasts
##         "breath_back": 3.0,              seconds at the surface to get it all back
##         "drown": 10.0,                   health lost each second once it has run out (the host takes it)
##         "wade": 0.55,                    the share of walking speed left when wading chest deep
##         "climb_out": 1.1,                how far above the surface a bank or jetty can be and still be climbed onto
##         "tilt": 1.25, "body_at": 1.3,    how far the body lies forward (radians), and how high its chest rides above the feet point
##         "splash": "sounds/splash.wav", "splash_gain_db": -6,     heard where someone goes in (a file in the same mod)
##         "dive_look": 0.35,               forward on the stick goes where the camera looks under water; from the surface, looking down more than this (radians) dives
##         "poses": { "swim": "swim", "dive": "dive" } },
##       "exit": {                          getting out of a ground vehicle that is moving (item 297)
##         "stop_above": 8.0,               faster than this (m/s), a tap of use brakes first and gets out once it has slowed (the throttle cancels)
##         "bail_hold": 0.4,                held this long (s) instead, you bail out at speed
##         "out_below": 1.5,                the speed (m/s) the brakes bring it down to before the tapped exit
##         "bail_keep": 0.5 },              the share of the vehicle's speed a bailing body is thrown on with
##       "crouch": {                        the crouch key (C) on land: down, and up again. Running or the jump key stands you up.
##         "speed": 2.0,                    metres a second, crouched
##         "height": 1.15,                  how tall the body is to bump into and to hit (standing it is 1.8)
##         "eye": 1.05, "muzzle": 0.95,     how high the camera and the shots sit above the feet (standing: 1.6 and 1.4)
##         "body_at": 0.52,                 how high the chest rides above the feet point (standing: 0.9)
##         "spread": 0.6,                   the share of a weapon's spread left: crouched is steadier
##         "pose": "crouch" },              the figure's pose for the legs; the arms go on with what they were doing
##       "fall": {                          coming down (rule base:fall_harm)
##         "flail": 6.0,                    falling faster than this (m/s) is the "fall" stance: the body shows it
##         "stagger": 7.5,                  landing faster than this bends you double for a moment (the "land" stance)
##         "stagger_time": 0.45,            ...for this long at "safe" speed, longer the harder the landing
##         "safe": 9.5, "dead": 23.0,       landing speeds (m/s): no harm up to the first (about 4.6 m of drop), and
##         "harm": 100,                     ..."harm" health at the second (about 27 m), in proportion between. The host takes it.
##         "thud": "sounds/land.wav", "thud_gain_db": -5,       heard where someone lands hard
##         "poses": { "fall": "fall" }, "land_pose": "crouch" },
##       "stamina": {                       running and swimming fast spend it (rule base:stamina)
##         "sprint": 14.0,                  seconds of running a full store lasts
##         "back": 7.0,                     seconds to get all of it back
##         "rest": 0.8,                     seconds after running before it starts coming back
##         "again": 0.25 },                 spent, there is no running until this much (0..1) is back
##       "guard": {                         the guard key (right mouse) with empty hands or a weapon that has a "block" (see weapons/)
##         "range": 9.0, "arc": 75,         it faces the nearest person within this many metres and degrees of straight ahead (rule base:lock_on)
##         "keep": 13.0,                    ...and stays on them until they are this far away, or down for good
##         "turn": 12.0,                    how quickly the body turns to them
##         "speed": 0.6,                    the share of walking speed left with the guard up
##         "marker": "#ffd866" },           the colour of the mark over the one faced
##       "sights": {                        aiming down the sights (the aim key, right mouse or a pad's left trigger, with a gun in
##                                          hand): what a weapon with no "sights" of its own gets, a plain zoom (weapons/README.md)
##         "zoom": 1.2,                     the view narrows by this much (the field of view is divided by it)
##         "speed": 0.7,                    the share of walking speed left while aiming (and no running)
##         "spread": 0.75,                  the share of the weapon's spread left (more accurate)
##         "time": 0.2,                     seconds to ease all the way in, and out again
##         "shoulder": [0.6, 2.2],          the camera over the shoulder: metres to the right, and behind (0.5 and 3.5 at the hip)
##         "cross": 0.8 },                  the crosshair's size, a share of its size at the hip
##       "aboard": {                        standing in a moving thing (a train's car, later a houseboat): core/aboard.gd
##         "carry": "delta",                "delta": your own machine moves you with the thing's own move each step;
##                                          "godot": Godot's following of a moving floor (measured worse: DEVLOG, Iteration of L6)
##         "moment": 0.1,                   seconds stood on it or in it before you count as aboard
##         "claim_reach": 3.0,              the host takes a claim only if its own last place for you is this near the thing's inside
##         "margin": 1.0,                   ...and each place in the thing's space within this of its inside (more than "leave")
##         "leave": 0.6,                    metres out of its inside before you are off it (more than a body's half-width and a floor's lip)
##         "ground_drag": 20.0 },           stepping off at speed you keep the speed in the air; on the ground it goes at this many m/s²
##       "hands": {                         combat or free hands (the "hands" key; rule base:hands_mode; core/combat.gd "Combat and free hands")
##         "start": "free",                 how a player starts: "free" (fists and guns put away) or "combat"
##         "hit": 20.0,                     seconds of combat forced by a blow or a shot from anybody (not a fall, a car or bleeding)
##         "chase": 30.0,                   seconds of combat forced while the police want you, counted again from the last moment they did
##         "own_wait": 1.5,                 seconds a player's own machine keeps its own choice before taking the host's word for it
##         "fists_up": 0.5 } }              in combat with bare hands, the fists are kept up (refreshed to this many seconds each step)
##
##     const Movement := preload("res://core/movement.gd")
##     Movement.conf()["climb"]["most"]

const DEFAULTS := {
	"walk": 5.0, "sprint": 8.5, "jump": 5.0,
	"step": {"height": 0.5, "grace": 0.15},
	"climb": {"least": 0.55, "vault": 1.25, "most": 2.4, "most_in_air": 1.9, "reach": 0.8, "onto": 0.5, "over": 1.2,
		"vault_time": 0.42, "climb_time": 0.45, "climb_time_per_m": 0.3, "catch_falling": 7.0,
		"poses": {"climb": "climb", "vault": "vault"}},
	"swim": {"deep": 1.2, "float": 1.3, "under": 0.3, "speed": 2.4, "fast": 3.8, "rise": 2.2, "dive": 2.0, "drift_up": 0.6,
		"breath": 30.0, "breath_back": 3.0, "drown": 10.0, "wade": 0.55, "climb_out": 1.1, "tilt": 1.25, "body_at": 1.3,
		"splash": "sounds/splash.wav", "splash_gain_db": -6.0, "poses": {"swim": "swim", "dive": "dive"}, "dive_look": 0.35},
	"crouch": {"speed": 2.0, "height": 1.15, "eye": 1.05, "muzzle": 0.95, "body_at": 0.52, "spread": 0.6, "pose": "crouch"},
	"fall": {"flail": 6.0, "stagger": 7.5, "stagger_time": 0.45, "safe": 9.5, "dead": 23.0, "harm": 100.0,
		"thud": "sounds/land.wav", "thud_gain_db": -5.0, "poses": {"fall": "fall"}, "land_pose": "crouch"},
	"stamina": {"sprint": 14.0, "back": 7.0, "rest": 0.8, "again": 0.25},
	"guard": {"range": 9.0, "keep": 13.0, "arc": 75.0, "turn": 12.0, "speed": 0.6, "marker": "#ffd866"},
	"sights": {"zoom": 1.2, "speed": 0.7, "spread": 0.75, "time": 0.2, "shoulder": [0.6, 2.2], "cross": 0.8},
	"exit": {"stop_above": 8.0, "bail_hold": 0.4, "out_below": 1.5, "bail_keep": 0.5},
	"crash_kick": {"from": 4.0, "top": 20.0, "most": 0.22, "time": 0.4, "near": 10.0, "near_share": 0.5},
	"knocked_down": {"car_from": 9.0, "keep": 0.6, "lift": 2.5, "slide": 6.0, "down": 2.0, "up": 0.8},
	"aboard": {"carry": "delta", "moment": 0.1, "claim_reach": 3.0, "margin": 1.0, "leave": 0.6, "ground_drag": 20.0},
	"hands": {"start": "free", "hit": 20.0, "chase": 30.0, "own_wait": 1.5, "fists_up": 0.5},
	"grapple": {"range": 48.0, "min_length": 1.6, "hold_to_zip": 0.2, "zip_speed": 22.0, "zip_accel": 65.0, "zip_lift": 2.2,
		"slack_speed": 10.0, "swing_thrust": 14.0, "swing_keep": 0.996, "taut_pull": 14.0, "release_up": 4.6,
		"release_forward": 2.8, "break_distance": 95.0,
		"yank": {"mass_limit": 300.0, "push": 2600.0, "speed": 15.0, "vehicle_push": 18000.0, "vehicle_speed": 10.5, "lift": 0.32, "npc_damage": 5.0},
		"tether": {"reel_speed": 7.5, "min_length": 1.4, "stiffness": 5500.0, "damping": 520.0, "max_force": 38000.0,
			"npc_topple_force": 450.0, "max_per_player": 6, "max_total": 16, "break_distance": 110.0},
		"look": {"color": "#2b2f36", "tether_color": "#3d444f", "preview_color": "#e0a63a", "hook_color": "#737c88", "radius": 0.018},
		"sounds": {"fire": "sounds/grapple_fire.wav", "hit": "sounds/grapple_hit.wav", "winch": "sounds/grapple_winch.wav",
			"release": "sounds/grapple_release.wav", "miss": "sounds/grapple_miss.wav", "gain_db": -6.0},
		"poses": {"grapple": "aim", "swing": "fall"}}}

static var _conf: Dictionary = {}


static func conf() -> Dictionary:
	if _conf.is_empty():
		_conf = DEFAULTS.duplicate(true)
		var found: Dictionary = Mods.data("movement")
		for id in found:
			if str(id).get_slice(":", 1) == "on_foot":
				_lay(_conf, found[id])
				_conf["_dir"] = Mods.dir_of(str(id).get_slice(":", 0))      # where its sounds are looked for
	return _conf


## Forget what was read (after the mods change).
static func reload() -> void:
	_conf = {}


static func _lay(under: Dictionary, over: Dictionary) -> void:
	for key in over:
		if under.get(key) is Dictionary and over[key] is Dictionary:
			_lay(under[key], over[key])
		else:
			under[key] = over[key]
