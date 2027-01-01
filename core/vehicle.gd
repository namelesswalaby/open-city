extends VehicleBody3D
## A drivable vehicle built from a data file in a mod's vehicles/ folder.
## The front of the vehicle points along +Z.
##
## Someone at the wheel. A vehicle file can say who is seen driving it:
##     "driver": { "model": "models/driver.glb", "seat": [0.38, 0.95, 0.33],
##                 "looks": "base:pedestrian", "colors": { "shirt": "#27324d" } }
##   model    a model in the same mod ("models/driver.glb"), or in another, its id first
##            ("base:models/driver.glb", the base game's): a driver from the waist up, its zero at the seat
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
## A body (its figure's model) may have a part "steering_wheel" of its own: it shows while
## nobody drives and is hidden while a driver model with a "wheel" sits there (item 281).
##
## Passengers. Every vehicle has room for players who ride and do not drive:
##     "passengers": { "seats": [[-0.38, 0.95, 0.12], [0.38, 0.95, -0.7]],
##                     "model": "models/driver.glb", "eye": [0, 0.42, 0.1] }
##   seats    each seat's point, as the driver's "seat" (+X is the vehicle's left). Not
##            given: one seat, beside the driver (the driver's seat mirrored), or behind
##            them on a vehicle whose driver sits in the middle (a motorcycle, a jet)
##   model    who is seen in a seat: the driver's model if not given, its steering wheel
##            (and the hands on it) left out. A vehicle with no driver model shows nobody
##   eye      where a passenger's eyes are, from the seat point (the driver's "eye" if not
##            given)
## `riders` is shared with everyone: one number a seat, the player in it or 0. Players
## ask the host for a seat (request_ride) and to leave it (request_leave_seat); E takes
## a seat in a vehicle a player is driving, B a seat in any vehicle (core/player.gd).
## A rider goes where the vehicle goes, burns with it, and is reached, as the driver is,
## by a shot through its bodywork. Events: vehicle_boarded / vehicle_left {vehicle, rider, seat}.
##
## Entrances (optional), for a vehicle too big to reach from its middle (an airliner):
##     "entrances": [[1.9, 0, 8.0], [-1.9, 0, 8.0]]
## each a point on the ground outside a door, in the vehicle's own space (+X its left). E
## and B reach a vehicle within 4 m of its middle or of any entrance (reach_from), and a player
## getting out is put at the door on their own side first (core/player.gd exit_spot).
##     "drive_doors": [2]
## (optional) which entrances (counted from 0) the wheel is taken from. With it, the others are
## for riding only: the use key there offers a passenger seat ("Ride"), not the wheel (a bus's
## passenger doors, item 230; core/offers.gd). Without it every entrance does both, as before.
##
## Fire. A vehicle that runs out of health catches fire, and a few seconds later it bursts
## (core/combat.gd explode) and is a burnt-out wreck. "burn" in the vehicle's file changes
## how; every part of it is optional, and "burn": false means it never burns:
##     "burn": { "time": 6,            seconds alight before it bursts
##               "blast": { "radius": 8, "damage": 600, "push": 14000, "throw": 14 },
##                                      the burst: as a weapon's "blast", on top of the launcher's
##                                      and of every car's ("blast" in rules/vehicle_fire.json,
##                                      which says what a burst does to people near it)
##               "inside": 1000,        harm to whoever is still at the wheel when it bursts
##               "hop": 4.5,            m/s it is thrown up by its own burst
##               "at_once": 30,         a crash that changes its speed by this many m/s or more
##                                      bursts it there and then, with no seconds alight (an
##                                      aircraft flown into a building); none: never at once
##               "strip": [0.5, 1.3],   each panel takes between these shares of what it can
##                                      stand: over 1 it comes off, under it stays on, crumpled
##               "scare": 16,           people within about this many metres run when it catches
##               "roof": 5,             seconds on its roof before it catches fire (item 606; none: the
##                                      rules/vehicle_fire.json "roof_secs"; 0: never)
##               "sound": "sounds/fire.wav", "gain_db": -3, "reach": 9 }      the fire, a loop
## `fire` is shared with everyone: 0 not alight, 1 burning, 2 burnt out. Water puts it out
## (douse()). The rule "Cars burn" (base:vehicle_fire) off: a wreck just dies, as before.
## Event: vehicle_exploded {vehicle, by}.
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
## The host uses them in order, one number to a step (_next_controls): a host that stood still
## for a sixth of a second takes only a few steps for it (project.godot, max_physics_steps_per_frame)
## and finds the controls of the rest waiting; it once used the last and threw the others away, so its car had
## driven that much less than the guest's, which was then dragged back half a metre and more.
## They reach it in bunches (two in one step, none in the next), so the guest
## does not trust any one reply's pairing: it takes the usual gap between the two counts
## over the last half second, and compares the host's car after its step T with its own
## car after its step T + that gap. It moves itself part of the way to agree (all the
## way, at once, if they are far apart). Nothing the guest says about where the car is
## ever reaches the host: only the controls do.
## Things the host's car shoves aside (people, light props) the guest's copy drives
## through; the host's answer then slows it as much as the shove really did.
## Net.predict = false switches this off (the old way), for comparing.
##
## A livery (item 278): a company's mark worn on the body. A vehicle file can say how it looks:
##     "livery": { "brand": "megacorp", "traffic_share": 0.3, "paint": "#f2f1ec",
##                 "model": "models/megacorp_mark.glb",
##                 "at": [ {"pos": [1.0, 1.25, -0.55], "face": "left", "size": 1.0}, ... ] }
##   brand    a brand of brands/ (core/brands.gd): the mark's roles "mark_disc", "mark_ring",
##            "mark_letter" take that brand's colours "disc", "ring", "letter", so a mod that
##            recolours the brand recolours every van wearing it
##   model    the mark, a model in this mod or another ("base:models/..."): its face towards +Z, its
##            middle 0.5 of its size up from its zero (art/megacorp.py's megacorp_mark, 1 m across).
##            Or "texture": a picture in the mod ("textures/x.png"), drawn on a square, for a decal.
##   at       where each mark sits, in the vehicle's own space (+X its left): "pos" the mark's middle,
##            "face" which way it looks (left, right, front, back, up), "size" how wide, m
##   paint    the body's colour when the livery is worn (else the colour it was given)
##   traffic_share  how many of traffic's vehicles of this kind wear it (0 to 1; 0 if not given)
## Wearing it is the spawn's: its data "livery": the brand's id (traffic rolls the share,
## mods/base/scripts/ambient.gd livery_roll). The data travels with the spawn, so every machine
## draws the same vehicle the same way.

const Clock := preload("res://core/made_clock.gd")
const NetBody := preload("res://core/net_body.gd")
const Look := preload("res://core/look.gd")
const Daylight := preload("res://core/daylight.gd")
const HumanRig := preload("res://core/human_rig.gd")
const Figure := preload("res://core/figure.gd")
const Movement := preload("res://core/movement.gd")
const CarSound := preload("res://core/car_sound.gd")
const Controls := preload("res://core/controls.gd")
const Buoyancy := preload("res://core/buoyancy.gd")
const Weather := preload("res://core/weather.gd")
const CarLights := preload("res://core/car_lights.gd")
const FarCar := preload("res://core/far_car.gd")
const Brands := preload("res://core/brands.gd")

var def_id := ""
var driver_id := 0                 # peer id of the driver, 0 = empty. Shared with everyone.
var riders := PackedInt32Array()   # one per passenger seat: the player sitting in it, 0 = empty. Shared with everyone.
var entrances: Array = []          # where a player gets in and out, in the vehicle's own space (see "Entrances" above)
var drive_doors: Array = []        # "drive_doors": the entrances the wheel is taken from; the rest are for riding ([]: every one does both)
var enter_reach := 0.0              # "enter_reach": got into only within this of an entrance (0: anywhere near it, 4 m). A home on a hull (H10) has a bed and a chest inside
var far_id := ""                    # item 291: the far stand-in car this one was handed over from (core/far_crowd.gd "twins"); the same on every machine
var home_place := ""                # a home that moves (H10): the place id whose home this hull carries (core/home.gd attach); "" for any other vehicle
var seats: Array = []              # where each passenger seat is, in the vehicle's own space (see "Passengers" above)
var _rider_def: Dictionary = {}
var _rider_shown: Array = []       # the figures seen in the seats, one per seat (null: nobody)
var _rider_for := PackedInt32Array()   # who each was made for
var driverless := false            # nobody at the wheel when the game drives: a Megacorp robot vehicle (item 321; the spawn's or the vehicle's "driverless"). Every machine, from the spawn.
var autopilot := false             # the game is driving (traffic, police, tests), not a player. Set by the host, shared with everyone.
var seat_left := false             # the game's driver has got out on foot (police): it may stay on autopilot for its siren and lamps, with nobody shown at the wheel or thrown from it. Set by the host, shared.
var lights_on := false            # headlights and tail lights. Set by the host, shared with everyone.
## A vehicle that runs a service (a bus: mods/base/scripts/buses.gd). Its file's "service" says
## where people stand inside it ("inside": two corners in its own space; the vehicle is then
## "walkable", core/aboard.gd, so the people riding are drawn in its space on every machine) and
## its "panels" (boxes seen and not bumped into: windows, and with "door": true the doors, which
## are not drawn while `doors_open`).
var doors_open := false:          # Set by the host, shared with everyone.
	set(v):
		doors_open = v
		for p in _door_panels:
			if is_instance_valid(p):
				p.visible = not v
var _door_panels: Array = []      # (and a figure's "doors": the parts of the model hidden while open)
# Lit inside at night (item 182, the bus): the vehicle file's "cabin_lights" = {"roles": {role:
# colour}, "glow_power": how bright they glow (2 if left out), "light": {"pos", "color", "energy", "range"}}: those roles of the model glow, and one
# light inside is on, while lights_on. "signs": boards the spawn's "sign" text is written on (a bus's
# route name, from its route file), [{"pos": [x, y, z], "turn": degrees, "size": metres a letter}].
var _cabin_mats: Array = []
var _cabin_light: OmniLight3D = null
var sign_boards: Array = []       # tests: the Label3D on each board
# The weather on a car (Ada's design, Iteration 287, Part 7; WS8). Worked out on every machine from
# the weather's record, the roof over it and how fast it moves; nothing sent (W1).
var wipers := 0                   # 0 off, 1 slow, 2 fast: the record's, while somebody (or the game) drives it
var spray := 0.0                  # 0 to 1: wet x open x its speed's share (core/weather.gd spray_for): the PC draws it off the back wheels; the tyres' hiss plays by it
var open := 1.0                   # W10: 1 in the open, 0 under a roof or under the land (looked at four times a second while driven)
var _wx_look := 0.0
const WheelSurface := preload("res://core/footsteps.gd")
static var _puff_falloff: GradientTexture2D
var _road_fx := false
var _trail_wait := 0.0
var _trail_from := Vector3.INF
var _tail_vapour: CPUParticles3D
var _tyre_dust := {}
var _wx_from := Vector3.INF       # where it was at the last look (its speed is worked out from that, so a guest's glided copy has one too)
var _wiper_parts = null           # the model's "wiper_l" and "wiper_r", with their rest basis: found the first time the wipers go
var wrecked := false              # out of health: will not drive again. Shared with everyone.
var marks := ""                   # damage that shows on parts still on the car: "bonnet:2,door_fl:g,windscreen:c" (a dent's stage, glass gone, glass cracked). Set by the host, shared with everyone.
var fire := 0                     # 0 not alight, 1 burning (it will burst), 2 burnt out. Set by the host, shared with everyone.
var burn: Dictionary = {}         # "burn" from the vehicle's file (see the top of this file)
var burns := true                 # "burn": false in the file = it never catches fire
var hose: Dictionary = {}         # "hose" from the file (a fire engine, item 616): with the siren on it puts out a vehicle alight ahead ({reach, half_angle})
static var hose_break := OS.get_cmdline_user_args().has("--hose-break")      # made fault (item 616): the hose puts nothing out
var fire_stats := {"lit": 0, "bursts": 0, "doused": 0}      # tests: what this machine has shown of it (lit, bursts) and the host has done (doused)
var _burn_left := 0.0             # host: seconds until it bursts
var _fire_by := 0                 # host: who wrecked it, and so who its burst is blamed on
var _fire_shown := 0
var _fire_node: Node3D
var smoke := 0                    # 0 none, 1 a wisp from under the bonnet, 2 thick and dark: how near it is to wrecked. Set by the host, shared.
var full_health := 300.0
var _marks_shown := ""
var _smoke_shown := 0
var _smoke_node: CPUParticles3D
var siren := false                # the siren is going (a vehicle whose file has a "siren" sound). Set by the host, shared with everyone.
var siren_file := ""              # "siren": "sounds/siren_wail.wav" in the vehicle's file ("siren_gain_db", "siren_reach" too)
var siren_second := ""            # "siren_second": "sounds/siren_yelp.wav": the second tone, which the horn switches to (item 298)
var searchlight: Dictionary = {}  # "searchlight": {"pos", "range", "angle", "energy", "ahead", "turn"} in the file: a beam that lights where it is pointed, at night (item 298)
var searchlight_on := true        # the driver switches it (the siren's key, in a vehicle with no siren). Shared.
var searchlight_at := Vector3.ZERO  # where it points, worked out by the host: the followed thing, or the ground ahead. Shared.
var searchlight_follow: Node3D = null  # host only: what it follows (a police unit's target); null: the ground ahead
var searchlight_aimed := false     # host only: whoever flies it writes searchlight_at itself (item 697: the police helicopter's camera, mods/base/scripts/police.gd)
var _spot: SpotLight3D = null
var siren_tone := 0               # 0 the first tone, 1 the second: a press of the horn while the siren goes swaps them, and it stays. Shared.
var _lamps: Array = []            # the roof lights ("lights" in the file): they flash in turn while the siren is going, or the beacons are
var beacons := false              # the roof lights flash with no siren needed: a police unit chasing or at a scene (T8c). Set by the host, shared with everyone.
var _beacon_light: OmniLight3D = null   # the flashing lights' glow on the street, at night only ("beacon_reach" in the file, metres; 0: none)
var _beacon_reach := 9.0
static var beacons_always := OS.get_cmdline_user_args().has("--beacons-always")   # the break for tools/hours.gd --hours=shift: every roof light flashing
var flooded := false              # went into water deeper than its "wade": the engine is dead for good. Shared with everyone.
var wade := 0.9                   # metres of water over its floor that drown the engine ("wade" in the vehicle's file)
var sink: Dictionary = {}         # how it goes down in deep water ("sink" in the vehicle's file, P70): {"first": the share of its weight the water holds up as it goes in, "lift": the share once it has filled, "float": seconds to fill}; none = it drops like a stone
var _wet_for := 0.0               # host: seconds it has been in water over 0.3 m
var _flood_shown := false
var radio := "?"                  # the station its radio is on: a station id, "" = off, "?" = never switched on. Set by the host, shared with everyone (core/radio.gd).
var has_radio := true             # "radio": false in the vehicle's file = it has none
var radio_gain_db := 0.0          # "radio_gain_db": the radio's trim inside this vehicle, dB (item 267)
var radio_duck_db := 0.0          # "radio_duck_db": how far the radio is ducked under the engine at full load, dB (scaled by the load; 0 = none)
var health := 300.0                # Set by the host, shared with everyone (the driving HUD shows it: core/drive_hud.gd).
var _wet := -INF                  # host: metres of water over the floor, as last measured
var shot_through := 0.35          # share of a shot's damage that reaches the driver ("shot_through")
var doors: Dictionary = {}         # a round through the bodywork goes on into whoever sits on its line ("doors"; see core/combat.gd, _through_door)
var body_size := Vector3(1.8, 0.7, 4.2)

var engine_power := 3000.0
var brake_power := 40.0
var max_steer := 0.5

var in_throttle := 0.0
var in_steer := 0.0
var stick_speed := 0.0            # how fast in_steer has been moving (travel a second; a key's jump does not count): the wheels follow it (core/controls.gd, "steering")
var _last_steer := 0.0
var _steer_own: Dictionary = {}    # the vehicle file's "steering", over the controls file's (core/controls.gd, item 628)
const AI_STEERING := {"rate": 2.5, "rate_max": 9.0, "centre": 1.0}     # the game's own drivers: the steering before item 628
var in_brake := 0.0
## S or the left trigger is one pedal, "brake, reverse" (item 475): while the car rolls forward faster
## than BACK_BITE it is the brakes, all of brake_power as far as it is pressed, and the engine is let
## off (Godot's wheel brakes only while its engine_force is 0); slower, it is reverse. W rolling
## backward is the brakes the same way. Before, it was only the engine pushing backward, about a
## third of the brakes: a sedan from 72 km/h took some 70 m to stop. False: that old way (a test's fault).
var back_brakes := true
const BACK_BITE := 1.0            # m/s along the car: under it the pedal is the engine again
var in_hand := 0.0                # the handbrake: 0 off, 1 pulled (locks the back wheels and lets them slide)
## The handbrake, from the vehicle file's "handbrake" (false = it has none; aircraft and tanks have none):
##   "handbrake": { "force": 30,     brake on each back wheel while it is pulled (enough to lock them)
##                  "grip": 0.35,    share of the back tyres' grip left while it is pulled: the tail slides
##                  "release": 1.6 } how fast that grip comes back once it is let go, in shares a
##                                   second, so a slide carries on a moment after the button is up
##                  "drift": {...} } the drift (item 226; false: none, the tail just swings). Once the
##                                   handbrake has the tail out, the wheel turned against the slide
##                                   (counter-steer) holds it there and the car slides on round the
##                                   corner, its path turning after its nose; more counter-steer
##                                   brings the tail back in; none, or the wheel kept into the turn,
##                                   and it spins as before. It goes on after the handbrake is let
##                                   go, until the tail is back in line, so the slide is caught
##                                   with counter-steer and throttle:
##     "from": 10       degrees the tail is out (the body off its path) when a drift begins; it
##                      ends at half this
##     "angle": 60      degrees the tail is held out at with a touch of counter-steer; full
##                      counter-steer holds it at none (in between, in between)
##     "settle": 3      how hard the tail is brought to that angle (1/s: shares of the gap a second)
##     "catch": 8       the most the counter-steer can change how fast the body turns (rad/s, per
##                      second): a small number is a heavy tail, slow to catch
##     "carry": 0.8     how fast the path turns after the nose at full counter-steer (rad/s); the
##                      speed is kept, so the car drifts round instead of scrubbing to a stop
##     "throttle": 0.6  share of the handbrake's brake on the back wheels that full throttle eases
##                      off while it drifts, so they turn and push and the drift carries on
##     "scrub": 3       the most speed a drift held with counter-steer loses (m/s, per second):
##                      the tyres sliding sideways would stop it in a second and a half
##     "assist": 0    optional share of counter-steer supplied on a powered slide.
##                    Let the wheel centre to catch the tail, or keep steering to deepen it.
##     "lost": 100      degrees out past which it is a spin and nothing catches it
##     "min_speed": 4   m/s under which there is no drift (a slide at walking pace just stops)
var handbrake := {}
var drifting := false             # host, and a guest's own car: a drift is on (see "drift" above); for tests and the HUD
var _drift_path := Vector3.ZERO   # the path's direction (and speed) a step ago (how fast it is turning)
var hand_seen := 0.0              # how far the back wheels' grip is let go now (0 none, 1 all the handbrake gives)
var _rear: Array = []             # the back wheels
## The weather's grip (Ada's design, Iteration 287, Part 7, rules W5, W6, W10; WS4). How wet the
## open ground is (the weather record's "wet", 0 to 1) times whether this car is under the sky
## (Weather.open_at: 0 in the metro's box or under a deck), asked four times a second while
## somebody drives it, on the host and on a guest for the car it drives. The wet's share,
## 1 - (1 - wet_grip) x wet x open, is on all four tyres every physics step (_grip_share), and it is
## also the most of the brake the tyres can hold: Godot's wheels only let grip cut the brake past
## grip x the wheel's load, which no car's brake comes near, so the brake is cut here (a light
## brake is the same in the wet; a full one stops a sedan about two fifths further). Clear is
## today's car exactly (W6): wet 0 is a share of 1.
##   "wet_grip": 0.72   a vehicle file's own share on a road wet through (else weather/states.json's)
var wet_grip := 0.72
var wet_open := 0.0               # wet x open where it is now (0 dry or under a roof, 1 wet through under the sky)
var _body_mid_y := 0.6             # centre of the chassis collision box above the vehicle origin
var _wet_in := 0                  # physics steps to the next asking
## Tests only (tools/weathers_grip.gd, --weathers-break=host): a guest's own car feels no wet,
## so it brakes and corners as on a dry road while the host's copy slides.
static var wet_on_guest := true
var in_pitch := 0.0               # aircraft: +1 pulls the nose up, -1 pushes it down
var in_yaw := 0.0                 # a helicopter: +1 turns the nose left, -1 right, and nothing else (see _hover)
static var yaw_sent := true       # tests only (tools/heli_keys.gd --helikeys-break=yaw): off, the yaw never reaches the host
var chase := 7.0                  # how far behind it the driver's camera sits ("chase_distance"; a wide aircraft wants more)

# An aircraft is a vehicle whose file has "flight" (see _fly). Everything else here is the same
# for it: wheels, a driver, damage, sound, who moves it.
var bike: Dictionary = {}         # "bike" from the vehicle's file (see _balance); empty for something with more than two wheels
var _fork: Node3D                 # a bike's forks and handlebars (the model's "fork" part): they turn with the steering
var _fork_rest := Basis()
var _down := false                # a bike with nobody on it has been knocked over: it lies there until someone gets on
var wheelie := 0.0                # a bike: radians its front wheel is lifted now (0 on both wheels; see _wheelie)
var _wheelie_on := false          # a bike: the front is up and the rider is holding it there
var _wheelie_base := 0.0          # a bike: the nose's angle when the front came up (the slope it was on)
var looped := 0                   # a bike: the driver it went over backwards with (0: it has not); let go until someone else gets on
var _bike_steer := 0.0            # a bike: the steering asked for, eased in and out over "lean_time" (see _steer_want)
var _bike_steer_v := 0.0          # (how fast that is changing)
var _base := 2.6                  # metres between the axles
var tank: Dictionary = {}         # "tank" from the vehicle's file (see _tracks and fire_gun); empty for anything else
var armour: Dictionary = {}       # "armour": {"shot": 0, "blast": 0.4, "crash": 0.1}: the share of each kind of harm that gets through
var aim := Vector2.ZERO           # host: where the driver wants the gun: turret to the left, gun up, in radians from the hull
var turret_at := Vector2.ZERO     # where the turret and gun are. Set by the host, shared with everyone.
var shots := 0                    # how many times the gun has fired. Set by the host, shared with everyone (each machine shows the flash).
var last_shot: Dictionary = {}    # host, for tests: {"from", "at", "hit"}
var _shots_shown := 0
var _turn := 0.0                  # a tracked vehicle: how fast its tracks are turning it, radians a second
var _reload := 0.0                # host: seconds until the gun can fire again
var _turret: Node3D
var _turret_rest := Basis()
var _gun: Node3D
var _gun_rest := Basis()
var boat: Dictionary = {}         # "boat" from the vehicle's file, filled in (core/buoyancy.gd); empty for anything that is not one
var afloat_stats: Dictionary = {} # a boat: the last step's water sums (Buoyancy.step), for the sound, the wake and the tests
var holed := 0.0                  # a boat out of health: seconds it has been taking water (it sinks over "sink_time")
var buoyancy_off := false         # tests: the water lifts nothing (tools/boat.gd breaks it with this; it must sink)
var _wake: CPUParticles3D         # a boat's wake, at the stern
var _wake_at := Vector3.ZERO      # where the boat was last frame (a copy that only glides has no speed of its own)
var fly: Dictionary = {}          # "flight" from the vehicle's file; empty for something that does not fly
var air_seen := Vector3.ZERO      # aircraft: the throttle, pitch and roll in use, in quarters. Set by the host, shared with everyone (so all see the propeller and the flaps move)
var flight := {"airspeed": 0.0, "aoa": 0.0, "slip": 0.0, "lift": 0.0, "stalled": false}      # aircraft: the last step's sums, for the HUD and the tests
var _want_pitch := 0.0            # guest: the pitch asked for
var _want_hand := 0.0             # guest: the handbrake asked for
var _want_yaw := 0.0              # guest: the helicopter's yaw asked for
var _air_parts: Dictionary = {}   # aircraft: part name -> [the part, how it sits at rest]
var rotor_spin := 0.0             # a helicopter's rotor: 0 stopped, 1 at flying speed (this machine's own sum)
var engine_on := false            # a helicopter's engine (item 240): the pilot's engine key starts and stops it; off when the pilot leaves. Set by the host, shared.
var _prop_speed := 0.0
var _prop_angle := 0.0
var _blades: Array = []           # aircraft: [mesh, surface] of each propeller blade
var _blur: MeshInstance3D         # ...and the disc shown in their place while it turns fast
var _blade_gone: Material
var _blurred := false

var figure: Node3D                # the modelled body in parts, if the data file names one ("figure": "base:sedan")
var lost := ""                    # parts that have come off, comma separated. Set by the host, shared with everyone.
var tyres := 1.0                  # share of its tyres' grip left (item 481: a spike strip at the perimeter, mods/base/scripts/perimeter.gd). Set by the host, shared with everyone.
var crash_from := 3.5             # a knock that changes the speed by more than this (m/s) along the touch's normal, from the side (a wall, a car, a post), does damage
var crash_damage := 12.0          # damage per m/s over that
## "land_from": a landing, a touch of anything (wheels or body) that stops a fall, hurts only
## when the car was falling faster than this as it touched, m/s (5.5: a fall of about 1.6 m; a kerb, a
## step, a 1.5 m drop and the hop off a kerb taken at 30 m/s cost nothing, as the bar has it; item
## 176). "land_damage": per m/s over it (1.5 times crash_damage: a 4 m fall, about 7 to 8 m/s as
## measured, costs a saloon a fifth of its health and the army truck 3%).
## The road under the body is not a side: a touch whose normal is mostly up or down counts only as
## a landing, never the change of speed along the road.
## Before item 176 any touch was measured whole and in any direction, against crash_from: a car
## that braked or was pushed along while its body brushed the road was hurt by its own driving.
var land_from := 5.5
var land_damage := 18.0
## "body_chamfer": [height, length] of the slope cut under the body box's front and back ends
## (m), so that a kerb's face lifts the body over instead of stopping it as a wall would: a saloon
## at 30 m/s up a 0.15 m kerb or over a speed bump took 342 harm, a wreck (item 176). Default
## [the lesser of 0.2 and 45% of the body's height, 0.8]; [0, 0] keeps the square box; a boat has none.
var _touch_normals: Array = []     # host: the normals of what touched the body while a blow is measured
var _land_run := 0                 # host: steps on the ground since the fall was gathered, with it not yet stopped
var _air_low := 0.0                # host: the speed downwards (m/s, negative) in the last steps touching nothing, until the fall is stopped
var _land_speed := 0.0             # host: the landing in the blow now measured: the fastest it fell (m/s)
static var _any_contact_old = null # true with --crash-any-contact: the measure before item 176 (read once)
const LAND_CHECK := 1.0            # m/s upwards in one step: a fall checked by a touch, a landing (a car rolling on down a slope does not)
## A parked car at rest is put to sleep (item 398): its springs keep it shivering just over the physics
## engine's own sleep threshold, so it never slept, and 38 parked cars were 38 bodies stepped for nothing at
## walaby's 0.546 standing place (tools/still.gd). Anything that moves touches it and wakes it; a driver wakes it.
const REST_STEPS := 30              # steps standing still before it is put to sleep
const REST_SPEED := 0.08            # under this (m/s, and rad/s turning) it is standing still
var _rest := 0
var rest_off := OS.get_cmdline_user_args().has("--still-break=cars")      # (the break: parked cars never put to sleep, tools/still.gd's ST1 must FAIL)
const LAND_RUN := 15               # steps on the ground with a fall not stopped (driving on down a slope) before it is let go
## "crash_roll": a hard knock from the side trips the car over its far wheels, as a real car's
## tyres dig in and roll it (the knock itself lands on the body's boxes, about as high as the
## centre of mass, and leans it only 20 to 40 degrees: Iteration 200). {"from": m/s of sideways
## change of speed below which nothing happens, "spin": rad/s of roll for each m/s over it,
## "hop": m/s upwards for each m/s over it, "most": the most roll it is given, rad/s}. Without
## it (the tank, aircraft, bikes) a knock only shoves. walaby, 16:50: "the way the vehicles rolled
## was kinda funny, and as long as you land on your wheels it adds humor to the game".
var crash_roll: Dictionary = {}
var last_trip := 0.0              # the sideways change of speed of the last knock that tripped it (m/s), for the tests
var last_knock := 0.0             # the sideways change of speed of the last knock (m/s), for the tests
var last_blow: Dictionary = {}    # the last measured touch split as _blow split it: {ground, side (m/s), normals}, for the tests

var _lost_shown := ""
var _wear: Dictionary = {}        # damage taken per part (host only)
var _wheels: Dictionary = {}      # part name -> its VehicleWheel3D
var _steered: Array = []          # the wheels that steer
var _kerb_turn := 0.0             # radians a kerb has turned the steered wheels by (_kerb_kick)
var _kerb_given := 0.0            # ...of which this much is in `steering` now
var _last_vel := Vector3.ZERO
var _last_spin := Vector3.ZERO      # with _last_vel, before a breakable trunk pushes the bonnet up
var stats_rammed := 0             # wooden fences this car has driven through (host; the tests read it)
var _older_vel := Vector3.ZERO     # the speed two steps ago (kept for mods; the crash measure uses _vel_ring)
var _vel_ring: Array = []          # host: the speed at each of the last LOOK_BACK steps, oldest first, since the last blow measured
static var _late_touch_old = null  # true with --crash-late-old (read once)
const LOOK_BACK := 12             # steps a touch can be reported late and its blow still found: up to 8 were seen (pool P67: Godot reports a new touch only when one of max_contacts_reported is free, so a car already touching the floor with its body hears of the wall late)
var _touch_from = null            # host: the speed before the touch now being measured (null: none)
var _touch_peak := Vector3.ZERO    # the largest change of speed from that, so far
var _touch_steps := 0              # steps it has been measured: TOUCH_STEPS, long enough for a 40 m/s car to be pushed out of another, short enough that scraping along a wall under power is not one long blow
const TOUCH_STEPS := 6
var _bumped := 0                  # physics frames since something touched the body
var _bumped_by := 0
var _age := 0
const SETTLE_STEPS := 60           # a car just put down is not hurt by landing: 30 was too few once a late touch was measured from LOOK_BACK steps (a saloon set down from 0.6 m took 2.2, pool P67)
var _beam: SpotLight3D
var far_car: RefCounted = null     # core/far_car.gd: a standing car past 60 m is one plain mesh (item 799); null for what it is not made for
var lights_look: Node3D = null     # core/car_lights.gd: brake lights, headlight cones, wet paint (Windows 124)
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
var _cabin: HumanRig
var _head_part: Node3D
var _arms: Array = []             # one per arm the model has: see _show_driver
var arm_spare := 9.0              # tests: the least reach an arm has had to spare, m (below 0: a hand it could not get to)
var _mod_dir := ""
var livery := ""                  # the brand whose livery this one wears ("": none); the same on every machine
var livery_marks: Array = []      # the marks drawn, one Node3D each (tools/livery.gd reads them)
static var livery_off := false    # tests only: --livery-break=draw (a livery asked for is not drawn)
var _pick := 0                    # a number that is the same for this vehicle on every machine

# --- a guest driving (see "Who moves it" above) ---
const KERB_LEAN := 0.2            # a wheel's ground leaning more than this (the sideways part of its normal) is a kerb's face
const KERB_KICK := 4.0            # radians a second a kerb's face turns a steered wheel by, for each unit of its lean
const KERB_FADE := 1.5            # radians a second the turn fades by once no wheel is on a kerb
const PULL := 0.2                 # share of a disagreement with the host put right on each of its replies
const SNAP := 3.0                 # metres apart at which the guest's car simply jumps to where the host has it
const LIGHT := 250.0              # props lighter than this (kg) a guest's own car drives through; the host's car shoves them
var net_seq := 0                  # host: the number of the driver's controls that the step behind the shared position used. Shared.
var net_tick := 0                 # host: how many steps it has run with a guest driving, at that same moment. Shared.
var net_vel := Vector3.ZERO       # host: speed and spin at that moment. Shared, and only filled in while a guest drives.
var net_spin := Vector3.ZERO
var _speed_held := 0               # host, testing only (--lag-break=speed): physics steps for which the two above are left as they were
var predicting := false           # this machine is a guest and its own player is driving this
var predict_stats := {"steps": 0, "replies": 0, "matched": 0, "pulls": 0, "snaps": 0, "worst": 0.0, "last": 0.0, "sum": 0.0}
var _want := Vector3.ZERO         # guest: the controls asked for (throttle, steer, brake)
var _want_fresh := false
var _seq := 0                     # guest: number of the last controls sent
var _in_seq := 0                  # host: number of the last controls taken up (_next_controls)
var _waiting: Array = []          # host: the guest driver's controls not yet used, oldest first: [number, throttle, steer, brake, pitch, hand, yaw]
var _waiting_of := 0              # host: whose they are
var _waited_least := 0            # host: the fewest left waiting after a step, of the last LOOK_WAIT steps
var _wait_look := 0
var _held_steps := 0              # host: steps run on the last controls because the next had not come
const WAIT_MOST := 15             # controls kept waiting at most (a quarter of a second behind the guest); past that the oldest go
const LOOK_WAIT := 20             # steps: if more than one was left waiting all that while, one is passed over, so the host catches up a step at a time
static var latest_only := OS.get_cmdline_user_args().has("--drive-break=latest")   # testing, the host: the newest controls used and the rest thrown away, as before (the bot's own-car check must FAIL with --stall-when=radio_tuned:250:1200:3)
var _used_seq := 0                # host: the number the last physics step used
var _lead: Array = []             # guest: the last replies' (controls number - host step count)
var _gap := 0                     # guest: the usual value of that
var _ahead := 0                   # guest: replies in a row that the usual gap pairs with a step not run yet
const AHEAD_MOST := 4
static var slow_gap := OS.get_cmdline_user_args().has("--drive-break=gap")   # testing, the guest: the gap left to the count, as before (the bot's own-car check must FAIL with --stall-every=600:110)
var _history: Array = []          # guest: [number, position, rotation, speed, spin] after each step
var _seen_seq := -1
var _outbox: Array = []           # testing a slow network: [when to send (ms), controls]
var _inbox: Array = []            # ...and [when to believe it (ms), the host's reply]
var _told: Array = []
var _excepted: Array = []         # bodies the guest's car is not stopped by while it is predicted
var _except_in := 0


## Fading (item 64: traffic popping in and out of view on the motorway). A traffic car is put
## on the road see-through and comes in over "fade_in" seconds (its spawn data, so every
## machine fades it alike), and one taken away while a player can see it goes out over the
## seconds fade_away() is given before the host frees it. 0 is drawn whole, 1 is not drawn.
var fade := 0.0
var _fade_rate := 0.0             # change in `fade` each second while fading (minus: coming in)


func _fade_step(delta: float) -> void:
	fade = clampf(fade + _fade_rate * delta, 0.0, 1.0)
	for g: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
		g.transparency = fade
	if fade <= 0.0 and _fade_rate < 0.0:
		_fade_rate = 0.0
	elif fade >= 1.0 and _fade_rate > 0.0:
		_fade_rate = 0.0
		if multiplayer.is_server():
			queue_free()


## The host takes this car away by fading it out over `secs`, on every machine, then frees it.
@rpc("authority", "call_local", "reliable")
func fade_away(secs: float) -> void:
	_fade_rate = 1.0 / maxf(0.05, secs)


func setup(def: Dictionary, data: Dictionary) -> void:
	def_id = def["id"]
	name = def_id.get_slice(":", 1)
	home_place = str(data.get("home_place", "")) if def.has("home") else ""
	if home_place != "":                 # (the same name on every machine, so core/aboard.gd finds it by name)
		name = "Hull_" + home_place.validate_node_name()
		var homes = (Engine.get_main_loop() as SceneTree).current_scene.get("homes")
		if homes != null:
			homes.attach.call_deferred(home_place, self)
	enter_reach = float(def.get("enter_reach", 0.0))
	add_to_group("vehicles")
	far_id = str(data.get("far_id", ""))
	if float(data.get("fade_in", 0.0)) > 0.0:
		fade = 1.0
		_fade_rate = -1.0 / float(data["fade_in"])
	has_radio = bool(def.get("radio", true))
	radio_gain_db = float(def.get("radio_gain_db", 0.0))
	radio_duck_db = minf(0.0, float(def.get("radio_duck_db", 0.0)))
	if not has_radio:
		radio = ""
	mass = float(def.get("mass", 1100.0))
	engine_power = float(def.get("engine_force", 3000.0))
	brake_power = float(def.get("brake", 40.0))
	wet_grip = clampf(float(def.get("wet_grip", Weather.wet_grip())), 0.05, 1.0)
	if not (def.get("handbrake") is bool and not def["handbrake"]):
		handbrake = {"force": 25.0, "grip": 0.45, "release": 1.6, "drift": {}}
		if def.get("handbrake") is Dictionary:
			handbrake.merge(def["handbrake"], true)
		if handbrake["drift"] is Dictionary:
			var drift_def: Dictionary = {"from": 10.0, "angle": 60.0, "settle": 3.0, "catch": 8.0, "carry": 0.8,
				"scrub": 3.0, "throttle": 0.6, "lost": 100.0, "min_speed": 4.0}
			drift_def.merge(handbrake["drift"], true)
			handbrake["drift"] = drift_def
		else:
			handbrake["drift"] = {}
	max_steer = float(def.get("max_steer", 0.5))
	_steer_own = def["steering"] if def.get("steering") is Dictionary else {}
	health = float(def.get("health", 300.0))
	full_health = health
	wade = float(def.get("wade", 0.9))
	sink = def.get("sink", {}) if def.get("sink") is Dictionary else {}
	siren_file = str(def.get("siren", ""))
	siren_second = str(def.get("siren_second", ""))
	searchlight = def["searchlight"] if def.get("searchlight") is Dictionary else {}
	_beacon_reach = float(def.get("beacon_reach", 9.0))
	shot_through = float(def.get("shot_through", 0.35))
	doors = def["doors"] if def.get("doors") is Dictionary else {}
	burns = not (def.get("burn") is bool and not def["burn"])
	burn = def["burn"] if def.get("burn") is Dictionary else {}
	hose = def["hose"] if def.get("hose") is Dictionary else {}
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	# "center_of_mass": where its weight sits, [x, y, z] from the body's zero (the wheel mounts
	# are 0.45 above it, the road about 0.05 below). Godot's tyres push sideways at about the
	# zero's height (VehicleWheel3D's roll_influence scales the contact's height, measured from
	# the body's zero, not from its centre of mass), so every metre the centre of mass sits
	# above the zero is a lever every corner leans on: at 0.3 a sedan rolled over at full lock
	# at 13 m/s and a pickup leant 25 degrees in a lane change; at 0.15 they lean 1 to 3 degrees
	# (tools/roll.gd, item 54). A side hit acts on the body's boxes, not the tyres, and is not
	# damped by this.
	center_of_mass = _v3(def.get("center_of_mass"), Vector3(0, 0.15, 0))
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

	tank = def.get("tank", {})
	armour = def.get("armour", {})
	bike = def.get("bike", {})
	if not bike.is_empty():
		center_of_mass = Vector3(0, 0.45, 0)
		inertia = _v3(bike.get("inertia"), Vector3(0.35, 0.35, 0.12)) * mass      # given, because _balance's sums count on it
	crash_from = float(def.get("crash_from", 3.5))
	crash_damage = float(def.get("crash_damage", 12.0))
	land_from = float(def.get("land_from", 5.5))
	land_damage = float(def.get("land_damage", crash_damage * 1.5))
	crash_roll = def["crash_roll"] if def.get("crash_roll") is Dictionary else {}
	sound_set = str(def.get("sounds", ""))
	_road_fx = DisplayServer.get_name() != "headless" and bool(def.get("road_fx", sound_set == "base:car" and tank.is_empty()))
	sound_pitch = float(def.get("sound_pitch", 1.0))
	chase = float(def.get("chase_distance", 7.0))
	horn_pitch = float(def.get("horn_pitch", 1.0))
	_driver_def = def.get("driver", {})
	dodge_wide = float(def.get("dodge_wide", -1.0))
	_rider_def = def.get("passengers", {}) if def.get("passengers") is Dictionary else {}
	seats = []
	for at in _rider_def.get("seats", []):
		if at is Array and at.size() >= 3:
			seats.append(_v3(at, Vector3.ZERO))
	if seats.is_empty():                # one beside the driver, or behind a driver in the middle
		var by_driver := _v3(_driver_def.get("seat"), Vector3(0.38, 0.95, 0.3))
		if absf(by_driver.x) > 0.12:
			seats.append(Vector3(-by_driver.x, by_driver.y, by_driver.z))
		else:
			seats.append(by_driver + Vector3(0, 0.06, -0.6))
	entrances = []
	var entry_list: Array = def["entrances"] if def.get("entrances") is Array else []
	for at in entry_list:
		if at is Array and at.size() >= 3:
			entrances.append(_v3(at, Vector3.ZERO))
	drive_doors = []
	for i in (def["drive_doors"] if def.get("drive_doors") is Array else []):
		drive_doors.append(int(i))
	riders.resize(seats.size())
	riders.fill(0)
	_rider_for.resize(seats.size())
	_rider_for.fill(-1)
	_rider_shown.resize(seats.size())
	_mod_dir = str(def.get("mod_dir", ""))
	var made_at: Vector3 = data.get("xform", Transform3D.IDENTITY).origin
	_pick = absi(int(made_at.x * 7.0 + made_at.z * 13.0))
	var color := Color.from_string(str(data.get("color", def.get("color", "#a02c2c"))), Color.RED)
	var liv: Dictionary = def.get("livery", {}) if def.get("livery") is Dictionary else {}
	if not liv.is_empty() and not livery_off and str(data.get("livery", "")) != "" and str(data["livery"]) == str(liv.get("brand", "")):
		livery = str(data["livery"])
		color = Color.from_string(str(liv.get("paint", "")), color)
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
		for part_name in figure.def.get("doors", []):
			if figure.parts.has(part_name):
				_door_panels.append(figure.parts[part_name])
	else:
		figure.free()
		figure = null
	if livery != "":
		_wear_livery(liv)
	Clock.lap("model")
	# "body_at": how high the underside of the body box is (0.25, a car's sill). An aircraft's
	# belly is higher than that, and a box that long and that low stops it lifting its nose.
	var body_at := float(def.get("body_at", 0.25))
	if def.get("boat") is Dictionary:      # a boat: a hull on the water, no wheels (core/buoyancy.gd)
		boat = Buoyancy.conf(def["boat"], body_size, body_at)
		if boat.has("hull_friction"):
			physics_material_override = PhysicsMaterial.new()
			physics_material_override.friction = float(boat["hull_friction"])
		linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE      # (the water's drag is Buoyancy.step's; the engine's own would be a second, unasked-for brake)
		linear_damp = 0.0
		angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
		angular_damp = 0.0
	_body_mid_y = body_at + body_size.y * 0.5
	_add_box(body_size, Vector3(0, _body_mid_y, 0), color, true, figure == null, _chamfer(def), not def.get("boat") is Dictionary)
	# "cabin_at": how far forward of the middle the cabin sits (a pickup's is well forward).
	_add_box(cabin_size, Vector3(0, body_at + body_size.y + cabin_size.y * 0.5, float(def.get("cabin_at", -0.2))), roof_color if def.has("roof_color") or def.has("cabin_color") else color.darkened(0.45), true, figure == null)
	# "solid": more boxes to bump into, for shapes two boxes cannot make (the walls of a load bed):
	# [{"size": [x, y, z], "pos": [x, y, z]}], measured like the model, front towards +Z. With "round": true
	# it is a bar with round sides and ends, lying along z, as thick as it is wide: what a helicopter stands on.
	for extra in def.get("solid", []):
		if extra.get("round", false):
			_add_bar(_v3(extra.get("size"), Vector3.ONE * 0.2), _v3(extra.get("pos"), Vector3.ZERO))
			continue
		_add_box(_v3(extra.get("size"), Vector3.ONE * 0.2), _v3(extra.get("pos"), Vector3.ZERO), color, true, figure == null)
	for pn in def.get("panels", []):      # (seen, not bumped into: windows, doors; see doors_open)
		if not pn is Dictionary:
			continue
		var panel := MeshInstance3D.new()
		var panel_mesh := BoxMesh.new()
		panel_mesh.size = _v3(pn.get("size"), Vector3.ONE * 0.2)
		panel.mesh = panel_mesh
		panel.position = _v3(pn.get("pos"), Vector3.ZERO)
		panel.material_override = Look.mat(pn.get("color", "#203040"), {"rough": 0.3})
		add_child(panel)
		if pn.get("door", false):
			_door_panels.append(panel)
	var cabin = def.get("cabin_lights")
	if cabin is Dictionary:
		var roles = cabin.get("roles", {})
		if figure and roles is Dictionary:
			for role in roles:
				if figure.roles.has(role):
					Look.glow(figure.roles[role], lights_on, Color.from_string(str(roles[role]), Color.WHITE), float(cabin.get("glow_power", 2.0)))
					_cabin_mats.append(figure.roles[role])
		var cl = cabin.get("light")
		if cl is Dictionary:
			_cabin_light = OmniLight3D.new()
			_cabin_light.position = _v3(cl.get("pos"), Vector3(0, 2.2, 0))
			_cabin_light.light_color = Color.from_string(str(cl.get("color", "#ffe8c0")), Color.WHITE)
			_cabin_light.light_energy = float(cl.get("energy", 1.0))
			_cabin_light.omni_range = float(cl.get("range", 5.0))
			_cabin_light.shadow_enabled = false
			_cabin_light.distance_fade_enabled = true      # (as the headlights' beam: only the near ones cost)
			_cabin_light.distance_fade_begin = 60.0
			_cabin_light.distance_fade_length = 20.0
			_cabin_light.visible = lights_on
			add_child(_cabin_light)
	driverless = bool(data.get("driverless", def.get("driverless", false)))
	var sign_text := str(data.get("sign", def.get("sign_text", "")))
	for sb in def.get("signs", []):
		if not sb is Dictionary or sign_text == "":
			continue
		var label := Label3D.new()
		label.text = sign_text.to_upper()
		label.position = _v3(sb.get("pos"), Vector3.ZERO)
		label.rotation.y = deg_to_rad(float(sb.get("turn", 0.0)))
		label.pixel_size = float(sb.get("size", 0.15)) / 32.0
		label.font_size = 32
		label.outline_size = 0
		label.modulate = Color.from_string(str(sb.get("color", "#ffb52e")), Color.ORANGE)
		label.shaded = false
		label.double_sided = false
		label.width = float(sb.get("width", 1.8)) / label.pixel_size
		label.autowrap_mode = TextServer.AUTOWRAP_OFF
		label.visibility_range_end = 90.0
		add_child(label)
		sign_boards.append(label)
	var service = def.get("service")
	if service is Dictionary and service.get("inside") is Array and (service["inside"] as Array).size() == 2:
		var lo := _v3(service["inside"][0], Vector3(-0.9, 0.4, -4.0))
		var hi := _v3(service["inside"][1], Vector3(0.9, 2.5, 4.0))
		set_meta("inside", AABB(lo, hi - lo))
		add_to_group("walkable")
	for l in def.get("lights", []):
		var lamp := MeshInstance3D.new()
		var lamp_mesh := BoxMesh.new()
		lamp_mesh.size = _v3(l.get("size"), Vector3(0.3, 0.1, 0.2))
		lamp.mesh = lamp_mesh
		lamp.position = _v3(l.get("pos"), Vector3(0, 1.6, 0))
		lamp.material_override = Look.mat(l.get("color", "#ffffff"), {"glow": l.get("color", "#ffffff")})
		lamp.set_meta("colour", Color.from_string(str(l.get("color", "#ffffff")), Color.WHITE))
		add_child(lamp)
		_lamps.append(lamp)

	Clock.lap("solid boxes, panels, signs")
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
		_beam.rotation = Vector3(deg_to_rad(-9.0), PI, 0)       # a spot light shines along -Z; turn it to face forward, dipped onto the road
		_beam.spot_range = float(def.get("headlight_range", 30.0))
		_beam.spot_angle = 38.0
		_beam.spot_attenuation = 0.6      # (the look of the night, Windows: a pool on the road ahead, not a glow by the bumper)
		_beam.spot_angle_attenuation = 0.7
		_beam.light_energy = 6.0
		_beam.distance_fade_enabled = true     # cars far off light nothing: a lit city of traffic costs only the near ones
		_beam.distance_fade_begin = 70.0
		_beam.distance_fade_length = 20.0
		_beam.light_color = Color(1.0, 0.95, 0.82)
		_beam.visible = false
		add_child(_beam)
		# Brake lights, the beams' cones in the air, the wet paint (the PC's look: core/car_lights.gd, Windows 124).
		Clock.lap("headlights")
		lights_look = CarLights.new()
		lights_look.setup(self, _lamp_mats, y, x, body_size.z * 0.5)
		add_child(lights_look)

	Clock.lap("brake lights and beams")
	var radius := float(def.get("wheel_radius", 0.34))
	var half_track := float(def.get("track", 1.5)) * 0.5
	var half_base := float(def.get("wheel_base", 2.6)) * 0.5
	# For a shape that is not a car's (an aircraft's three wheels): "front_track" (0 = both
	# front wheels in one place, a nose wheel), "front_z" and "rear_z" (how far ahead of the
	# middle each axle is), "wheel_y" (the height of the wheels' mounts), "front_wheel_radius".
	var front_half_track := float(def.get("front_track", half_track * 2.0)) * 0.5
	var front_z := float(def.get("front_z", half_base))
	var rear_z := float(def.get("rear_z", -half_base))
	_base = front_z - rear_z
	for side in ([] if not boat.is_empty() else [-1.0, 1.0]):     # (a boat has none)
		for end in [-1.0, 1.0]:
			var w := VehicleWheel3D.new()
			w.position = Vector3(side * (front_half_track if end > 0.0 else half_track), float(def.get("wheel_y", 0.45)), front_z if end > 0.0 else rear_z)
			w.wheel_radius = float(def.get("front_wheel_radius", radius)) if end > 0.0 else radius
			w.wheel_rest_length = 0.15
			w.suspension_travel = 0.2
			w.suspension_stiffness = float(def.get("suspension_stiffness", 45.0))
			if def.has("suspension_max_force"):      # newtons one wheel's spring can push with (the engine's own limit is 6,000: four of those carry 2.4 t, and anything heavier sits on its belly)
				w.suspension_max_force = float(def["suspension_max_force"])
			w.damping_compression = 3.5
			w.damping_relaxation = 4.2
			w.wheel_friction_slip = float(def.get("grip", 2.6))
			w.set_meta("grip", w.wheel_friction_slip)
			if end < 0.0:
				_rear.append(w)
			w.use_as_steering = end > 0.0
			if end > 0.0:
				_steered.append(w)
			# Engine force is per driven wheel. Four-wheelers set it for both axles.
			w.use_as_traction = end < 0.0 or bool(def.get("all_wheel_drive", false))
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

	Clock.lap("wheels")
	if figure and not tank.is_empty():
		_turret = figure.parts.get("turret")
		_gun = figure.parts.get("gun")
		if _turret:
			_turret_rest = _turret.basis
		if _gun:
			_gun_rest = _gun.basis
	if figure and figure.parts.has("fork"):
		_fork = figure.parts["fork"]
		_fork_rest = _fork.basis
	# a car whose file says "far_plain" (items 799, NAM-93) is one plain mesh past 60 m while it stands or the game drives it unlit
	# (headless draws nothing, so only tools/far_car.gd, --farcar, makes them there)
	if figure and bool(def.get("far_plain", false)) and fly.is_empty() and boat.is_empty() and tank.is_empty() and not _wheels.is_empty() and (DisplayServer.get_name() != "headless" or OS.get_cmdline_user_args().has("--farcar") or OS.get_cmdline_user_args().has("--farcar-make")) and not OS.get_cmdline_user_args().has("--farcar-off"):
		far_car = FarCar.new(self)
	if figure and not fly.is_empty():
		for part_name in ["propeller", "elevator", "rudder", "aileron_l", "aileron_r", "rotor", "tail_rotor"]:
			if figure.parts.has(part_name):
				_air_parts[part_name] = [figure.parts[part_name], figure.parts[part_name].transform]
		# A propeller turning fast is a blur, not two blades: the blades (the model's "prop"
		# role) are swapped for a faint disc while it is. The disc goes where the propeller goes.
		var spinner := "propeller" if _air_parts.has("propeller") else "rotor"
		if _air_parts.has(spinner) and figure.roles.has("prop"):
			var hub: Node3D = _air_parts[spinner][0]
			var reach := 0.3
			for mi: MeshInstance3D in hub.find_children("*", "MeshInstance3D", true, false) + ([hub] if hub is MeshInstance3D else []):
				for i in mi.mesh.get_surface_count() if mi.mesh else 0:
					if mi.get_surface_override_material(i) == figure.roles["prop"]:
						_blades.append([mi, i])
						var box: AABB = mi.mesh.get_aabb()
						reach = maxf(reach, maxf(maxf(absf(box.position.x), absf(box.end.x)), maxf(absf(box.position.y), absf(box.end.y))))
						if spinner == "rotor":
							reach = maxf(reach, maxf(absf(box.position.z), absf(box.end.z)))
			if not _blades.is_empty():
				_blur = MeshInstance3D.new()
				_blur.name = "PropellerBlur"
				var disc := CylinderMesh.new()
				disc.top_radius = reach
				disc.bottom_radius = reach
				disc.height = 0.012
				disc.radial_segments = 32
				disc.rings = 0
				_blur.mesh = disc
				if spinner == "propeller":
					_blur.rotation.x = PI * 0.5        # the disc faces along the aircraft (a rotor's lies flat, as the mesh is made)
				_blur.material_override = _blur_mat(spinner == "rotor", reach)
				_blur.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				_blur.visible = false
				hub.add_child(_blur)
				_blade_gone = Look.mat(Color(0, 0, 0, 0))

	transform = data.get("xform", Transform3D.IDENTITY)
	var nb := NetBody.new()
	var shared: Array = [".:driver_id", ".:riders", ".:autopilot", ".:seat_left", ".:lights_on", ".:wrecked", ".:flooded", ".:siren", ".:siren_tone", ".:searchlight_on", ".:searchlight_at", ".:beacons", ".:marks", ".:smoke", ".:health", ".:fire", ".:lost", ".:tyres", ".:radio", ".:steer_seen", ".:horn", ".:net_seq", ".:net_tick", ".:net_vel", ".:net_spin"]
	if not fly.is_empty() or not boat.is_empty():
		shared.append(".:air_seen")
	if fly.has("rotor"):
		shared.append(".:engine_on")
	if def.get("service") is Dictionary:
		shared.append(".:doors_open")
	if not tank.is_empty():
		shared.append(".:turret_at")
		shared.append(".:shots")
	nb.attach(self, shared)
	nb.prime()


## Draw the livery's marks (see "A livery" above), in its brand's colours.
func _wear_livery(liv: Dictionary) -> void:
	var colors: Dictionary = {}
	var brand_colors: Dictionary = Brands.brand(livery).get("colors", {})
	for key in brand_colors:
		colors["mark_" + str(key)] = Color.from_string(str(brand_colors[key]), Color.GRAY)
	var faces := {"left": Vector3.RIGHT, "right": Vector3.LEFT, "front": Vector3.BACK, "back": Vector3.FORWARD, "up": Vector3.UP}
	var picture: Texture2D = null
	if liv.get("texture") is String:
		var img := Image.load_from_file(Mods.model_path(_mod_dir, str(liv["texture"])))
		if img != null and not img.is_empty():
			picture = ImageTexture.create_from_image(img)
	for spot in liv.get("at", []):
		if not (spot is Dictionary):
			continue
		var mark: Node3D = null
		if picture != null:
			var quad := MeshInstance3D.new()
			var q := QuadMesh.new()
			q.size = Vector2.ONE
			q.center_offset = Vector3(0, 0.5, 0.01)
			quad.mesh = q
			var m := StandardMaterial3D.new()
			m.albedo_texture = picture
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			quad.material_override = m
			mark = quad
		elif liv.get("model") is String:
			mark = Mods.model(Mods.model_path(_mod_dir, str(liv["model"])))
			if mark != null:
				Look.convert(mark, colors, true)
		if mark == null:
			continue
		var n: Vector3 = faces.get(str(spot.get("face", "left")), Vector3.RIGHT)
		var size := float(spot.get("size", 1.0))
		var holder := Node3D.new()
		holder.name = "Livery%d" % livery_marks.size()
		var up := Vector3.FORWARD if absf(n.y) > 0.9 else Vector3.UP
		holder.transform = Transform3D(Basis.looking_at(-n, up).scaled(Vector3.ONE * size), _v3(spot.get("pos"), Vector3.ZERO))
		mark.position = Vector3(0, -0.5, 0)
		holder.add_child(mark)
		add_child(holder)
		livery_marks.append(holder)


func _ready() -> void:
	Clock.lap("into the world")
	# The guest passenger's chase camera follows the seat in player._physics_process.
	# Apply the remote vehicle pose first, like the train under a rider's feet.
	# NetBody skips the local driver's predicted body.
	if not multiplayer.is_server() and not seats.is_empty():
		get_node("NetBody").process_physics_priority = -100
	# Swept, not stepped: a motorcycle at 20 m/s moves 0.33 m a step and went through a 0.22 m
	# lamp post as if it were not there (pool P67, tools/crash_classes.gd P3). --vehicle-no-ccd: as before.
	continuous_cd = not OS.get_cmdline_user_args().has("--vehicle-no-ccd")
	# On the host, other players' bodies arrive a moment late over the network. Cars ignore
	# them physically; being hit is handled in core/combat.gd, which throws the player clear.
	if multiplayer.is_server():
		for p in get_tree().current_scene.players.get_children():
			if not p.is_multiplayer_authority():
				add_collision_exception_with(p)
		contact_monitor = true          # so a crash can be told from hard braking
		max_contacts_reported = 4 if OS.get_cmdline_user_args().has("--crash-any-contact") else 16     # (16 since item 176: room for a wall's touch beside the road's under a grounded body, so its normal is seen)
		body_entered.connect(_on_touched)
	if lost != "":                      # arrived already missing something
		_show_lost(true)


func _on_touched(other: Node) -> void:
	# A wooden fence (core/street_piece.gd) breaks under a car going fast enough, and the
	# car goes on through with most of the speed it had the step before.
	if other.has_method("rammed") and other.rammed(_last_vel, driver_id):
		var keep := 1.0 - float(Mods.data("street").get(other.thing_id, {}).get("breaks", {}).get("slows", 0.2))
		linear_velocity = _last_vel * keep
		_last_vel = linear_velocity
		_vel_ring.clear()               # (a wall behind the fence is measured from the speed it kept)
		stats_rammed += 1
		return
	# A sat-on loose thing (held still for its sitters) comes loose at its loose_at (core/seats.gd).
	var main_here := get_tree().current_scene
	if main_here != null and main_here.get("seats") != null and main_here.seats.car_touched(self, other, _last_vel):
		_last_vel = linear_velocity
		_vel_ring.clear()
		return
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
		_beam.light_energy = 3.0 * lamps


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
	if _fade_rate != 0.0:
		_fade_step(_delta)
	if lost != _lost_shown:
		_show_lost(false)
	if lights_on != _lights_shown:
		_lights_shown = lights_on
		for m in _lamp_mats:
			Look.glow(m, lights_on)
		for m in _cabin_mats:
			Look.glow(m, lights_on)
		if _cabin_light:
			_cabin_light.visible = lights_on
		if _beam:
			_beam.visible = lights_on
	var at_wheel := driver_id if driver_id != 0 else (0 if autopilot and not seat_left else -1)
	if at_wheel != _driver_for:
		_show_driver(at_wheel)
	if riders != _rider_for:
		_show_riders()
	var mine := seat_of(multiplayer.get_unique_id()) if multiplayer.has_multiplayer_peer() else -1
	if mine >= 0 and is_instance_valid(_rider_shown[mine]):      # your own figure is not drawn over your own eyes
		var me: Node = get_tree().current_scene.players.get_node_or_null(str(multiplayer.get_unique_id()))
		_rider_shown[mine].visible = not _looking_from_seat(me)
	if is_instance_valid(_driver):
		if _driver_for > 0:
			# The player driving, looking out through their own eyes, does not see their own
			# head (or, if the model is all one piece, any of themselves).
			var player: Node = get_tree().current_scene.players.get_node_or_null(str(_driver_for))
			var from_seat := _looking_from_seat(player)
			if _head_part:
				if _cabin and _head_part.visible == from_seat:
					_cabin.surface.set_instance_shader_parameter("hide_head", from_seat)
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
	_weather_look(_delta)
	if not _air_parts.is_empty():
		_show_air(_delta)
	if not boat.is_empty():
		_show_wake(_delta)
	if is_instance_valid(_fork):
		_fork.basis = _fork_rest * Basis(Vector3.UP, steering)
	if not tank.is_empty():
		_pose_gun()
		if shots != _shots_shown:
			if shots > _shots_shown and _age > 2:
				_show_shot()
			_shots_shown = shots
	var flashing := flashing()
	if not _lamps.is_empty() and (flashing or not _lamps[0].visible or not _lamps[-1].visible):
		var beat := int(Time.get_ticks_msec() / 220)
		for i in _lamps.size():
			_lamps[i].visible = not flashing or (beat + i) % 2 == 0
	_show_beacon(flashing)
	if not searchlight.is_empty():
		_show_searchlight(_delta)
	if marks != _marks_shown:
		_show_marks(_age < 30 and not multiplayer.is_server())
	if smoke != _smoke_shown:
		_show_smoke()
	if flooded and not _flood_shown:
		_flood_shown = true
		if driver_id != 0 and driver_id == multiplayer.get_unique_id():
			get_tree().current_scene.toast("The engine is flooded. Get out and swim (E)")
	if fire != _fire_shown:
		_show_fire()
	if far_car:
		var plain := driver_id == 0 and not lights_on and riders.count(0) == riders.size()
		far_car.step(_delta, plain and not autopilot, health < full_health or marks != "" or lost != "" or wrecked or fire != 0 or smoke != 0,
			plain and autopilot and not siren and not flooded)
	if wrecked and fire != 1 and not _wreck_shown:      # (while it burns it still has its paint)
		_wreck_shown = true
		for m in _body_mats:              # burnt out (a painted car's roof and bare trim too: Look.burn, item 833)
			Look.burn(m)
		if is_instance_valid(_smoke_node):
			_smoke_node.queue_free()
		_add_smoke()


# Cinematic view follows the seat view in the camera cycle and preserves
# first_person for the return trip, and photo mode is opened over it (card Q9). Only hide a
# body at its own eyes. (--boathead-break=hide: whichever camera looks, as before Windows 418.)
static var head_break := OS.get_cmdline_user_args().has("--boathead-break=hide")
func _looking_from_seat(player: Node) -> bool:
	if player == null or player.get("is_local") != true or player.get("first_person") != true:
		return false
	var photo = get_tree().current_scene.get("photo")
	return head_break or not (player.cine_on() or (photo != null and photo.active))


## Put the right person at the wheel, or nobody. who: a player's id, 0 for the game
## driving, -1 for nobody.
func _show_driver(who: int) -> void:
	var colors: Dictionary = {}
	var choices := {}
	if who > 0:
		# A player: the colours of that player's own body. (It may not have arrived on this
		# machine yet: then try again next frame.)
		var player: Node = get_tree().current_scene.players.get_node_or_null(str(who))
		if player == null:
			return
		colors = _colors_of(player)
		if player.figure:
			choices = player.figure.look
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
	_cabin = null
	if is_instance_valid(_driver):
		_driver.queue_free()
	_driver = null
	var parked: Node3D = figure.parts.get("steering_wheel") if figure else null     # the body's own wheel, seen while nobody drives (item 281)
	if parked:
		parked.visible = true
	if who < 0 or not _driver_def.has("model") or (who == 0 and driverless):
		return                    # (driverless: the game drives an empty cab, item 321)
	_driver = Mods.model(Mods.model_path(_mod_dir, str(_driver_def["model"])))
	if _driver == null:
		return
	_driver.name = "Driver"
	var roles := Look.convert(_driver, colors, true)
	_cabin = _cabin_body(_driver, str(_driver_def["model"]), roles, choices)
	for mi in _driver.find_children("*", "GeometryInstance3D", true, false):
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = 140.0        # further off than this a driver is a few dots behind glass
	_driver.position = _v3(_driver_def.get("seat"), Vector3(0.38, 0.95, 0.3))
	add_child(_driver)
	# The parts the game moves, if the model has them.
	_wheel_part = _driver.get_node_or_null("wheel")
	if parked and _wheel_part:
		parked.visible = false        # (the driver brings one that turns)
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


# Custom cabin models retain their authored shape and steering parts.
func _cabin_body(model: Node3D, path: String, roles: Dictionary, choices: Dictionary) -> HumanRig:
	if DisplayServer.get_name() == "headless":
		return null
	var base := Mods.dir_of("base")
	if not Mods.model_path(_mod_dir, path) in [base.path_join("models/driver.glb"), base.path_join("models/driver_truck.glb")]:
		return null
	var rig := HumanRig.new()
	if rig.cabin(model, roles, choices):
		return rig
	rig.free()
	return null


## A player's own colours, for their figure in a seat.
func _colors_of(player: Node) -> Dictionary:
	var colors: Dictionary = {}
	var theirs: Node3D = player.get("figure")
	if theirs != null:
		for role in theirs.roles:
			colors[role] = Look.color_of(theirs.roles[role])
	return colors


## Put the players in the passenger seats where they are seen, in their own colours, and
## nobody in an empty seat. (The one riding, looking out through their own eyes, does
## not see their own head: see _process for the driver; a rider's model hides whole.)
func _show_riders() -> void:
	var main: Node = get_tree().current_scene
	for i in seats.size():
		var who: int = riders[i] if i < riders.size() else 0
		if i < _rider_for.size() and who == _rider_for[i]:
			continue
		var player: Node = main.players.get_node_or_null(str(who)) if who > 0 else null
		if who > 0 and player == null:
			continue                        # not arrived on this machine yet: next frame
		if is_instance_valid(_rider_shown[i]):
			_rider_shown[i].queue_free()
		_rider_shown[i] = null
		_rider_for[i] = who
		var model_path := str(_rider_def.get("model", _driver_def.get("model", "")))
		if who <= 0 or model_path == "":
			continue
		var fig: Node3D = Mods.model(Mods.model_path(_mod_dir, model_path))
		if fig == null:
			continue
		fig.name = "Rider%d" % i
		var wheel: Node = fig.get_node_or_null("wheel")
		if wheel:                           # a passenger has no steering wheel, nor hands on one
			wheel.free()
		var roles := Look.convert(fig, _colors_of(player), true)
		_cabin_body(fig, model_path, roles, player.figure.look if player.figure else {})
		for mi in fig.find_children("*", "GeometryInstance3D", true, false):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = 140.0
		fig.position = seats[i]
		fig.visible = not _looking_from_seat(player)
		add_child(fig)
		_rider_shown[i] = fig


## The seat a player rides in, or -1.
func seat_of(peer: int) -> int:
	return riders.find(peer) if peer > 0 else -1


## Where a passenger's eyes are, in the vehicle's own space.
func rider_eye(seat: int) -> Vector3:
	var at: Vector3 = seats[clampi(seat, 0, seats.size() - 1)]
	return at + _v3(_rider_def.get("eye", _driver_def.get("eye")), Vector3(0.0, 0.42, 0.1))


## For tests: who is seen in each passenger seat on this machine (a player's id, 0 for
## nobody), and whether a figure is there.
func riders_seen() -> Array:
	var out: Array = []
	for i in seats.size():
		out.append({"who": _rider_for[i] if is_instance_valid(_rider_shown[i]) else 0, "figure": is_instance_valid(_rider_shown[i]), "at": seats[i]})
	return out


## Someone is taking this vehicle from the driver the game shows at its wheel: that
## driver lands on the road beside their door, the same person in the same colours, goes
## down, gets up and runs. Host only. Returns the person, or null if the vehicle file
## names nobody ("driver" with "looks": a character in npcs/). Mods hear of it as the
## hook "driver_put_out" {vehicle, driver, by}.
func put_out_driver(by: int = 0) -> Node:
	var main: Node = get_tree().current_scene
	var looks := str(_driver_def.get("looks", ""))
	if not multiplayer.is_server() or driverless or seat_left or not Mods.defs.has(looks):
		return null
	# Beside the driver's door if there is room; else the other side; else further back.
	var seat := _v3(_driver_def.get("seat"), Vector3(0.38, 0.95, 0.3))
	var side := 1.0 if seat.x >= 0.0 else -1.0
	var out_by: float = body_size.x * 0.5 + 0.75
	# Then behind the car and before it. (Item 433: with all of these taken the driver used to be put at
	# the driver's door all the same, inside whatever stood there, and the physics shot them out of it.)
	var spots: Array = [Vector3(side * out_by, 0, seat.z), Vector3(-side * out_by, 0, seat.z), Vector3(side * out_by, 0, seat.z - 1.6), Vector3(-side * out_by, 0, seat.z - 1.6),
		Vector3(0, 0, -body_size.z * 0.5 - 0.75), Vector3(0, 0, body_size.z * 0.5 + 0.75)]
	var query := PhysicsShapeQueryParameters3D.new()
	var ball := SphereShape3D.new()
	ball.radius = 0.4
	query.shape = ball
	query.exclude = [get_rid()] + main.players.get_children().map(func(p): return p.get_rid())     # (whoever is getting in is about to be inside)
	var at := Vector3.ZERO
	var chosen = null
	for spot: Vector3 in spots:
		var flat: Vector3 = global_transform * spot
		at = main.ground(Vector3(flat.x, 0.95, flat.z))
		query.transform = Transform3D(Basis(), at + Vector3.UP * 0.25)
		if get_world_3d().direct_space_state.intersect_shape(query, 1).is_empty():
			chosen = spot
			break
	if chosen == null:          # boxed in all round: out through the roof, onto it, and down from there
		chosen = Vector3(side * 0.01, 0, seat.z)
		var over: Vector3 = global_transform * Vector3(0, 0, seat.z)
		var ray := PhysicsRayQueryParameters3D.create(over + Vector3.UP * 6.0, over)
		ray.exclude = main.players.get_children().map(func(p): return p.get_rid())     # (not the car: its roof is what is wanted)
		var roof: Dictionary = get_world_3d().direct_space_state.intersect_ray(ray)
		at = (roof["position"] if not roof.is_empty() else over + Vector3.UP * 2.0) + Vector3.UP * 0.95
	var away: Vector3 = (global_basis.x * signf(chosen.x)) * Vector3(1, 0, 1)
	if absf(chosen.x) < 0.5:
		away = global_basis.z * signf(chosen.z) * Vector3(1, 0, 1) if absf(chosen.z) > 0.5 else global_basis.x * side
	away = away.normalized() if away.length() > 0.01 else Vector3.RIGHT
	var data := {"id": looks, "xform": Transform3D(Basis(Vector3.UP, atan2(away.x, away.z)), at), "pick": _pick, "transient": true}
	if not _driver_def.get("colors", {}).is_empty():
		data["colors"] = _driver_def["colors"]
	var person: Node = main.spawn_entity(data)
	if person == null:
		return null
	if person.has_method("thrown"):
		person.spared_by = self              # (this car rolling on is not a car driving over them)
		person.thrown(global_position, away * 2.4 + Vector3.UP * 1.2 + linear_velocity * Vector3(1, 0, 1) * 0.5)
	Hooks.emit("driver_put_out", {"vehicle": self, "driver": person, "by": by})
	return person


## Which way a wheel is steered, in radians (more than 0: left), whatever it has rolled.
func _heading_of(w: Node3D) -> float:
	return atan2(-w.basis.x.z, w.basis.x.x)


## A steered wheel rolling on a kerb's leaning face (core/ways.gd, a body that says "kerbs")
## is turned by it, towards the way the face leans, back to the road: what a kerb does to a
## tyre's wall. The turn builds while a wheel stays on the face and fades once none is, so a
## car that crosses a kerb fast is hardly turned, and one rolling slowly into it is turned
## away. On top of whatever the driver steers; the host and the driving guest both do it.
func _kerb_kick(delta: float) -> void:
	var push := 0.0
	for w: VehicleWheel3D in _steered:
		if not w.is_in_contact():
			continue
		var on: Node = w.get_contact_body()
		if on == null or not on.has_meta("kerbs"):
			continue
		var n := w.get_contact_normal()
		var lean := n - Vector3.UP * n.dot(Vector3.UP)
		if lean.length() > KERB_LEAN:
			push += lean.dot(global_basis.x)           # (+x is the car's left; a steering above 0 turns left)
	if push != 0.0:
		_kerb_turn = clampf(_kerb_turn + push / _steered.size() * KERB_KICK * delta, -max_steer, max_steer)
	else:
		_kerb_turn = move_toward(_kerb_turn, 0.0, KERB_FADE * delta)
	steering += _kerb_turn
	_kerb_given = _kerb_turn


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
	if _cabin:
		_cabin.steer(_wheel_part)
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
	if info.get("burn", false) and float(info.get("ignite", 0.0)) > 0.0:
		_flame_on(float(info["ignite"]), by)
	if not armour.is_empty():
		amount *= float(armour.get("blast" if info.get("blast", false) else ("crash" if info.get("crash", false) else "shot"), 1.0))
		if amount <= 0.0:
			return
	if figure and (info.has("at") or info.has("part")):
		var can_sever: bool = bool(Rules.get_value("base:vehicle_damage", true)) and bool(info.get("sever", true))
		var r: Dictionary = figure.hit_part(str(info["part"]), amount, _wear, can_sever) if info.has("part") else figure.hit(info["at"], amount, _wear, can_sever)
		amount = r["amount"]
		if r["severed"] != "":
			lost = r["severed"] if lost == "" else lost + "," + r["severed"]
			_show_lost(false)          # at once, so the next hit finds it gone
			_part_gone(r["severed"])
			Hooks.emit("vehicle_part_lost", {"vehicle": self, "part": r["severed"], "by": by})
		_mark_damage()
	if wrecked:
		return
	health -= amount
	smoke = 2 if health < full_health * 0.25 else (1 if health < full_health * 0.5 else 0)
	if health <= 0.0:
		if burns and _wet <= 0.3 and bool(Rules.get_value("base:vehicle_fire", true)):
			fire = 1
			_burn_left = float(burn.get("time", 6.0))
			_fire_by = by
			_warn()
		wrecked = true
		Hooks.emit("vehicle_wrecked", {"vehicle": self, "by": by})


## Host only (item 641): a flame held on a vehicle sets it alight. Each pulse that lands within half a
## second of the last adds the time between them; "ignite" seconds of that (the weapon's file) and the
## vehicle is alight as a wreck is. A pause longer than that starts the count again. Made fault --flame-break.
static var flame_break := OS.get_cmdline_user_args().has("--flame-break")
var _flame_for := 0.0
var _flame_last := 0
func _flame_on(secs: float, by: int) -> void:
	if fire != 0 or not burns or flame_break or not boat.is_empty() or _wet > 0.3 or not bool(Rules.get_value("base:vehicle_fire", true)):
		return
	var now := Time.get_ticks_msec()
	var gap := float(now - _flame_last) / 1000.0
	_flame_for = _flame_for + gap if _flame_last > 0 and gap <= 0.5 else 0.0
	_flame_last = now
	if _flame_for < secs:
		return
	_flame_for = 0.0
	fire = 1
	_burn_left = float(burn.get("time", 6.0))
	_fire_by = by
	if not wrecked:
		wrecked = true
		Hooks.emit("vehicle_wrecked", {"vehicle": self, "by": by})
	_warn()
	Hooks.emit("vehicle_flamed", {"vehicle": self, "by": by})


## Host only: it is alight. People who run from danger run ("scare"); everyone else who is
## within reach of the burst to come moves off too (core/npc.gd back_off).
func _warn() -> void:
	get_tree().call_group("npcs", "hear_shot", global_position, float(burn.get("scare", 16.0)))
	get_tree().call_group("npcs", "back_off", global_position, float(burn.get("blast", {}).get("radius", 8.0)) + 3.0)


## Host only (item 606): a vehicle left on its roof catches fire. Upside down (its up below ROOF_UP)
## for "roof" seconds ("burn" in its file, else rules/vehicle_fire.json's "roof_secs"; 0: never) with
## the rule "Cars burn" on, it is wrecked and alight, as a car run out of health is, and bursts in
## its turn. Not a boat, an aircraft, a frozen one, nor one under water. Made fault --roof-break.
const ROOF_UP := -0.3
var _roof_for := 0.0
static var roof_break := OS.get_cmdline_user_args().has("--roof-break")
func _roof_step(delta: float) -> void:
	if fire != 0 or not burns or freeze or not boat.is_empty() or not fly.is_empty() or roof_break or global_basis.y.y >= ROOF_UP or _wet > 0.3:
		_roof_for = 0.0
		return
	_roof_for += delta
	var secs := float(burn.get("roof", Mods.rules.get("base:vehicle_fire", {}).get("roof_secs", 5.0)))
	if secs <= 0.0 or _roof_for < secs or not bool(Rules.get_value("base:vehicle_fire", true)):
		return
	_roof_for = 0.0
	if wrecked:                       # (a wreck that has not burned yet: alight now)
		fire = 1
		_burn_left = float(burn.get("time", 6.0))
		_warn()
	else:
		hurt(health + 1.0, driver_id, {"roof": true})
	Hooks.emit("vehicle_roof_fire", {"vehicle": self})


## Host only (item 611): a crash past "throw_from" m/s ("bike" in the file) throws the rider of a two-wheeler
## off, on with movement "knocked_down" "keep" of the speed it had before the blow and "lift" m/s up; they
## lie down as after a skateboard bail and get up (core/player.gd knock_down). Made fault --bikethrow-break.
static var bike_throw_break := OS.get_cmdline_user_args().has("--bikethrow-break")
func _throw_rider(dv: Vector3) -> void:
	var main := get_tree().current_scene
	var rider: Node = main.players.get_node_or_null(str(driver_id)) if main != null and main.get("players") != null else null
	if rider == null or not rider.has_method("knock_down"):
		return
	var k: Dictionary = Movement.conf()["knocked_down"]
	var before := linear_velocity - dv
	var v := Vector3(before.x, 0.0, before.z) * float(k["keep"]) + Vector3.UP * float(k["lift"])
	rider.knock_down.rpc_id(driver_id, v)
	Hooks.emit("rider_thrown", {"vehicle": self, "id": driver_id, "speed": dv.length()})


## Host only (item 616): a fire engine with its siren on puts out every vehicle alight whose middle is within
## the hose's "reach" metres of its front and "half_angle" degrees of straight ahead, with a clear
## path for the water. Four times a second.
func _hose_step() -> void:
	var fwd := global_basis.z.normalized()
	var front := global_transform * Vector3(0.0, _body_mid_y, body_size.z * 0.5)
	var reach := float(hose.get("reach", 8.0))
	var half := deg_to_rad(float(hose.get("half_angle", 30.0)))
	var space := get_world_3d().direct_space_state
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v == self or v.get("fire") != 1:
			continue
		var target: Vector3 = v.global_transform * Vector3(0.0, v._body_mid_y, 0.0)
		var to := target - front
		var distance := to.length()
		if distance > reach or (distance >= 0.5 and fwd.angle_to(to) > half):
			continue
		var ray := PhysicsRayQueryParameters3D.create(front, target)
		ray.exclude = [get_rid()]
		ray.hit_from_inside = true
		var hit := space.intersect_ray(ray)
		if not hit.is_empty() and hit.collider != v:
			continue
		v.douse()
		Hooks.emit("vehicle_hosed", {"vehicle": v, "by": self})


## Host only: put the fire out (water does it). It does not burst; it is a burnt-out wreck.
func douse() -> void:
	if multiplayer.is_server() and fire == 1:
		fire = 2
		fire_stats["doused"] += 1


## Host only: the fire reaches the tank. Whoever is still inside takes the worst of it,
## panels and glass go, the car is thrown up, and everything near is hurt and thrown as by
## any burst (the car beside it may catch fire in its turn).
func _burst() -> void:
	fire = 2
	var main: Node = get_tree().current_scene
	var combat = main.get("combat")
	if combat == null:
		return
	if driver_id != 0:
		combat.damage(main.players.get_node_or_null(str(driver_id)), float(burn.get("inside", 1000.0)), _fire_by, {"blast": true})
	for rider in riders:
		if rider > 0:
			combat.damage(main.players.get_node_or_null(str(rider)), float(burn.get("inside", 1000.0)), _fire_by, {"blast": true})
	if figure and bool(Rules.get_value("base:vehicle_damage", true)):
		var strip: Array = burn.get("strip", [0.5, 1.3])
		var specs: Dictionary = figure.def.get("parts", {})
		for part_name in specs.keys():
			var stands := float(specs[part_name].get("health", 0.0))
			if stands <= 0.0 or not figure.parts.has(part_name) or _wheels.has(part_name):
				continue
			var share := 1.0 if figure.is_glass(part_name) else randf_range(float(strip[0]), float(strip[1]))
			hurt(maxf(0.0, stands * share - float(_wear.get(part_name, 0.0))) + 0.01, _fire_by, {"part": part_name})
	var blast: Dictionary = {"radius": 8.0, "damage": 600.0, "push": 14000.0, "throw": 14.0}
	var every = Mods.rules.get("base:vehicle_fire", {}).get("blast")       # every car's burst (rules/vehicle_fire.json), under this one's own
	if every is Dictionary:
		blast.merge(every, true)
	blast.merge(burn.get("blast", {}), true)
	blast["skip"] = self
	sleeping = false
	apply_central_impulse(Vector3.UP * mass * float(burn.get("hop", 4.5)))
	apply_torque_impulse(global_basis * Vector3(randf_range(-0.6, 0.6), 0.0, randf_range(-1.0, 1.0)) * mass)
	Hooks.emit("vehicle_exploded", {"vehicle": self, "by": _fire_by})
	combat.explode(global_transform * Vector3(0, 0.25 + body_size.y * 0.5, 0), blast, _fire_by)


## Host only: work out what shows on the parts still on the car from the harm each has
## taken. A panel is dented at a third of what it can stand and crumpled at two thirds
## (a part with no "health", the body shell, at "dents_at" in the figure file: [60, 160]).
## Glass in a panel (a door's pane) goes at "glass_at" (20); a part that is all glass is
## cracked at a third and bursts when it comes off.
func _mark_damage() -> void:
	var out: Array = []
	var specs: Dictionary = figure.def.get("parts", {})
	var shell: Array = figure.def.get("dents_at", [60.0, 160.0])
	for part_name in _wear:
		if not figure.parts.has(part_name):
			continue
		var wear := float(_wear[part_name])
		var spec: Dictionary = specs.get(part_name, {})
		var stands := float(spec.get("health", 0.0))
		if figure.is_glass(part_name):
			if wear >= stands * 0.33:
				out.append(part_name + ":c")
			continue
		var stage := 0
		if stands > 0.0:
			stage = 2 if wear >= stands * 0.66 else (1 if wear >= stands * 0.33 else 0)
		elif shell.size() >= 2:
			stage = 2 if wear >= float(shell[1]) else (1 if wear >= float(shell[0]) else 0)
		if stage > 0:
			out.append("%s:%d" % [part_name, stage])
		if wear >= float(spec.get("glass_at", 20.0)) and not figure.glass_of(part_name).is_empty() or figure.paneless.has(part_name):
			out.append(part_name + ":g")
	out.sort()
	marks = ",".join(out)


## Every machine: make the car look as `marks` says. Quiet = no flying glass (it happened before we were here).
func _show_marks(quiet: bool) -> void:
	_marks_shown = marks
	if figure == null:
		return
	for entry in marks.split(",", false):
		var part_name := entry.get_slice(":", 0)
		match entry.get_slice(":", 1):
			"g":
				figure.break_glass(part_name, quiet)
			"c":
				figure.crack(part_name)
			var stage:
				figure.set_dent(part_name, int(stage))


## Every machine: flames while it burns, and nothing of them once it is burnt out.
func _show_fire() -> void:
	if fire == 1 and _fire_shown != 1:
		fire_stats["lit"] += 1
	elif fire == 2 and _fire_shown == 1:
		fire_stats["bursts"] += 1        # (or it was doused: the host's "doused" says which)
	_fire_shown = fire
	if is_instance_valid(_fire_node):
		_fire_node.queue_free()
	_fire_node = null
	if fire != 1 or DisplayServer.get_name() == "headless":
		return
	if is_instance_valid(_smoke_node):
		_smoke_node.queue_free()
	_fire_node = Node3D.new()
	_fire_node.position = Vector3(0, 0.25 + body_size.y, body_size.z * 0.28)        # over the engine
	add_child(_fire_node)
	var flames := CPUParticles3D.new()
	flames.amount = 34
	flames.lifetime = 0.7
	flames.local_coords = false
	var lick := SphereMesh.new()
	lick.radius = 0.22
	lick.height = 0.6
	lick.radial_segments = 5
	lick.rings = 2
	var hot := StandardMaterial3D.new()
	hot.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	hot.vertex_color_use_as_albedo = true
	lick.material = hot
	flames.mesh = lick
	flames.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	flames.emission_box_extents = Vector3(body_size.x * 0.36, 0.1, body_size.z * 0.2)
	flames.direction = Vector3.UP
	flames.spread = 14.0
	flames.gravity = Vector3(0, 3.0, 0)
	flames.initial_velocity_min = 1.2
	flames.initial_velocity_max = 2.6
	flames.scale_amount_min = 0.7
	flames.scale_amount_max = 1.5
	var shrink := Curve.new()
	shrink.add_point(Vector2(0.0, 1.0))
	shrink.add_point(Vector2(1.0, 0.15))
	flames.scale_amount_curve = shrink
	var heat := Gradient.new()
	heat.set_color(0, Color(1.0, 0.92, 0.5))
	heat.set_color(1, Color(0.75, 0.12, 0.03))
	heat.add_point(0.4, Color(1.0, 0.55, 0.12))
	flames.color_ramp = heat
	flames.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_fire_node.add_child(flames)
	var soot := _add_smoke(3)
	if soot:
		soot.reparent(_fire_node)
		soot.position = Vector3(0, 0.5, 0)
	var glow := OmniLight3D.new()
	glow.position = Vector3(0, 0.6, 0)
	glow.omni_range = 9.0
	glow.light_color = Color(1.0, 0.6, 0.25)
	glow.light_energy = 2.5
	_fire_node.add_child(glow)
	var flicker := glow.create_tween().set_loops()
	flicker.tween_property(glow, "light_energy", 3.4, 0.09)
	flicker.tween_property(glow, "light_energy", 1.9, 0.13)
	flicker.tween_property(glow, "light_energy", 2.9, 0.07)
	var file := str(burn.get("sound", "sounds/fire.wav"))
	var found: AudioStream = Mods.sound(_mod_dir.path_join(file))
	if found == null:                   # (a mod's vehicle that brings no fire of its own burns with the base game's)
		found = Mods.sound(Mods.dir_of("base").path_join(file))
	var stream: AudioStream = CarSound._looped(found)
	if stream:
		var voice := AudioStreamPlayer3D.new()
		voice.stream = stream
		voice.bus = "Explosions"
		voice.unit_size = float(burn.get("reach", 9.0))
		voice.volume_db = float(burn.get("gain_db", -3.0))
		voice.max_distance = 150.0
		_fire_node.add_child(voice)
		voice.play(randf() * stream.get_length())


func _show_smoke() -> void:
	_smoke_shown = smoke
	if is_instance_valid(_smoke_node):
		_smoke_node.queue_free()
	_smoke_node = null
	if smoke > 0 and not wrecked and fire == 0:
		_smoke_node = _add_smoke(smoke)


## Host only: what losing a part does to the driving.
func _part_gone(part_name: String) -> void:
	var w: VehicleWheel3D = _wheels.get(part_name)
	if w:                               # running on the bare hub: no drive, no grip, that corner sags
		w.use_as_traction = false
		w.wheel_friction_slip = 0.5
		w.set_meta("grip", 0.5)
		w.set_meta("bare", true)        # (a bare hub stays 0.5, wet or dry: _grip_share)
		w.wheel_rest_length = 0.02
		w.wheel_radius = maxf(0.14, w.wheel_radius * 0.5)


## Host only: a hard knock from the side, on the ground, rolls it over its far wheels ("crash_roll").
func _trip(dv: Vector3) -> void:
	var across: float = (global_basis.inverse() * dv).x
	if OS.get_cmdline_user_args().has("--roll-break=own"):      # made fault (tools/roll.gd): its own stop counts as a knock across it
		across = dv.length()
	last_knock = absf(across)
	if crash_roll.is_empty() or absf(across) <= float(crash_roll.get("from", 6.5)) or global_basis.y.y < 0.7:
		return
	var touching := false
	for w in _rear + _steered:
		touching = touching or w.is_in_contact()
	if not touching:
		return
	var over := absf(across) - float(crash_roll.get("from", 6.5))
	last_trip = absf(across)
	# The top goes the way it was shoved: a turn about the forward axis (+Z), of sign opposite to
	# the shove along the car's own x.
	var per := maxf(0.01, float(crash_roll.get("spin", 1.8)))
	over = minf(over, float(crash_roll.get("most", 8.0)) / per)      # the hop is capped with the spin
	angular_velocity += global_basis.z * (-signf(across)) * over * per
	linear_velocity += Vector3.UP * over * float(crash_roll.get("hop", 0.9))


## Host only (item 176): a measured touch split by what it touched. Each normal noted while it was
## measured is the ground's (mostly up or down: the road, a kerb under the body's sloped ends, the
## wheels coming down) or a side's (a wall, a car, a post). From the ground only the change of speed
## straight up or down counts, against land_from; from a side, the change along that side's normal,
## against crash_from. So braking, steering or being shoved along while the body brushes the road
## costs nothing, and a wall costs what it always did. No normal seen (the touch was over before it
## was listed): the change is split the same way, up-and-down against horizontal.
func _blow(dv: Vector3, normals: Array, landed: float = 0.0) -> void:
	var ground := 0.0
	var side := Vector3.ZERO
	if normals.is_empty():
		ground = absf(dv.y)
		side = Vector3(dv.x, 0.0, dv.z)
	for n: Vector3 in normals:
		if n.length_squared() < 0.01:
			continue
		n = n.normalized()
		if absf(n.y) < 0.6:
			var along := dv.dot(n)
			if absf(along) > side.length():
				side = n * along
	var saw_ground := normals.is_empty()
	for n: Vector3 in normals:
		saw_ground = saw_ground or absf(n.normalized().y) >= 0.6
	if saw_ground:                     # (a landing: the fastest it fell while touching nothing)
		ground = maxf(ground, landed)
	last_blow = {"ground": ground, "side": side.length(), "normals": normals.size()}
	if side.length() > crash_from:
		_crash(side)
		_trip(side)
	if ground > land_from:
		_crash(Vector3(0.0, ground, 0.0), land_from, land_damage, true)


func _note_normals() -> void:
	var st := PhysicsServer3D.body_get_direct_state(get_rid())
	if st == null:
		return
	for i in st.get_contact_count():          # (each different normal once: the road's many touches filled a list of 48 before a wall's came, and the wall was lost)
		var n := st.get_contact_local_normal(i)
		var known := false
		for m: Vector3 in _touch_normals:
			known = known or m.dot(n) > 0.995
		if not known and _touch_normals.size() < 32:
			_touch_normals.append(n)


## Host only: a knock hard enough to change the speed sharply damages whatever part took it.
func _crash(dv: Vector3, from: float = -1.0, per: float = -1.0, ground: bool = false) -> void:
	var damage := (dv.length() - (crash_from if from < 0.0 else from)) * (crash_damage if per < 0.0 else per)
	if damage <= 0.0:
		return
	# The push came from the side opposite to the change in speed: hit a wall nose first and
	# the car is shoved backwards, so the damage is at the nose.
	var local: Vector3 = global_basis.inverse() * (-dv.normalized())
	var half := body_size * 0.5
	var reach: float = minf(half.x / maxf(0.001, absf(local.x)), half.z / maxf(0.001, absf(local.z)))
	var at: Vector3 = global_transform * (Vector3(local.x, 0, local.z) * reach + Vector3(0, 0.45, 0))
	var side := ("front" if local.z > 0.0 else "back") if absf(local.z) * half.x > absf(local.x) * half.z else ("left" if local.x > 0.0 else "right")
	if ground:                     # a landing: the end it came down on, nose or tail, or else the body as a whole
		var pitch: float = global_basis.z.y
		side = "front" if pitch < -0.25 else ("back" if pitch > 0.25 else "")
		at = global_transform * Vector3(0, 0.3, 0)
	damage *= float(Rules.get_value("base:damage", 1.0))
	Hooks.emit("vehicle_crashed", {"vehicle": self, "speed": dv.length(), "damage": damage, "side": side, "by": _bumped_by})
	if not bike.is_empty() and not ground and driver_id > 0 and not bike_throw_break and dv.length() >= float(bike.get("throw_from", 9.0)):
		_throw_rider(dv)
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
	# Hard enough, and a vehicle whose file says so bursts on the spot ("at_once" under "burn").
	if fire == 1 and burn.has("at_once") and dv.length() >= float(burn["at_once"]):
		_burn_left = 0.0


# World-space puffs stay behind the car. Only create emitters on first use.
func _road_puffs(dust: bool) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.emitting = false
	p.local_coords = false
	p.amount = 10 if dust else 6
	p.lifetime = 0.78 if dust else 0.58
	p.direction = Vector3(0, 0.75, -1) if dust else Vector3(0, 0.12, -1)
	p.gravity = Vector3(0, -1.3 if dust else 0.65, 0)
	p.spread = 36.0 if dust else 14.0
	p.initial_velocity_min = 1.1 if dust else 0.45
	p.initial_velocity_max = 2.8 if dust else 1.05
	if _puff_falloff == null:
		_puff_falloff = GradientTexture2D.new()
		_puff_falloff.gradient = Gradient.new()
		_puff_falloff.gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0)])
		_puff_falloff.fill = GradientTexture2D.FILL_RADIAL
		_puff_falloff.fill_from = Vector2(0.5, 0.5)
		_puff_falloff.fill_to = Vector2(1, 0.5)
	var puff := QuadMesh.new()
	puff.size = Vector2.ONE * (1.3 if dust else 0.48)
	var mat := Look.fading_smoke(p, Color(0.64, 0.49, 0.32, 0.42) if dust else Color(0.83, 0.85, 0.87, 0.23))
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	mat.billboard_keep_scale = true
	mat.albedo_texture = _puff_falloff
	puff.material = mat
	p.mesh = puff
	add_child(p)
	return p


func _road_trails(delta: float) -> void:
	if driver_id == 0 and not autopilot and not _trail_from.is_finite():
		return
	_trail_wait -= delta
	if _trail_wait > 0.0:
		return
	var elapsed := 0.10 - _trail_wait
	_trail_wait = 0.10
	var camera := get_viewport().get_camera_3d()
	var nearby := camera != null and camera.global_position.distance_squared_to(global_position) < 60.0 * 60.0
	var running := nearby and (driver_id != 0 or autopilot) and not wrecked and not flooded and is_visible_in_tree()
	# Displacement also works for guest copies that only interpolate.
	var speed := global_position.distance_to(_trail_from) / elapsed if _trail_from.is_finite() else 0.0
	_trail_from = global_position if running else Vector3.INF
	var exhaust := running and speed < 12.0 and fire == 0
	if exhaust and _tail_vapour == null:
		_tail_vapour = _road_puffs(false)
		_tail_vapour.position = Vector3(-body_size.x * 0.33, 0.38, -body_size.z * 0.5 - 0.04)
	if _tail_vapour != null:
		_tail_vapour.emitting = exhaust
	if not running or speed < 4.0 or speed > 100.0 or spray > 0.1:
		for p: CPUParticles3D in _tyre_dust.values():
			p.emitting = false
		return
	var scene := get_tree().current_scene
	for wheel: VehicleWheel3D in _rear:
		var p: CPUParticles3D = _tyre_dust.get(wheel)
		var feet := wheel.global_position - Vector3.UP * wheel.wheel_radius
		var loose := false
		if (freeze or wheel.is_in_contact()) and scene != null:
			var material := WheelSurface.surface_at(scene, get_world_3d().direct_space_state, feet, self)
			loose = material in ["grass", "gravel"]
		if loose and p == null:
			p = _road_puffs(true)
			_tyre_dust[wheel] = p
		if p != null:
			p.emitting = loose
			if loose:
				p.global_position = feet + Vector3.UP * 0.08
				p.scale_amount_max = clampf(speed / 14.0, 0.45, 1.6)
				p.scale_amount_min = p.scale_amount_max * 0.6


## Smoke from under the bonnet. how: 3 a burnt-out wreck (as before), 2 thick and dark, 1 a grey wisp.
func _add_smoke(how: int = 3) -> CPUParticles3D:
	if DisplayServer.get_name() == "headless":
		return null
	var puffs := smoke_puffs(how)
	add_child(puffs)
	return puffs


## Where a vehicle asked for at `xform` can stand without starting inside something (item 229).
## The spawn menu puts it 1 m above the point the aim hits (core/player.gd spawn_transform); aimed
## at a wall, half the car began inside the wall, and the physics threw it out nose first: it stood
## on its nose (a playtester's clip, 2026-12-07). The car's boxes (body and cabin, from its file)
## are tried where asked, then stepped back towards `toward` (the asker) half a metre at a time,
## up to `reach` metres. A place passes when the boxes touch nothing, the ground under all four
## corners is level to half a metre and no higher than the point aimed at (and is ground, not another
## car's roof), and nothing stands
## between the car and that ground. Returns the first that passes, set down just over the ground,
## or `xform` unchanged when none does (the old behaviour).
static func clear_spot(space: PhysicsDirectSpaceState3D, def: Dictionary, xform: Transform3D, toward: Vector3, reach := 12.0, fault := false) -> Transform3D:
	var spot = find_spot(space, def, xform, toward, reach, fault)
	return xform if spot == null else spot


## The same, but null when no spot is clear (item 716): the caller refuses with a toast and moves
## nothing. A ground vehicle's whole length stays clear of `toward` (the asker: a 5.9 m Borg 220 was
## stepped back to 1 m from them, round them). An aircraft was never tried at all: its whole sweep is
## kept clear, of the walls and of the asker, as its own file gives it (air_reach): body, cabin, every
## "solid" box (the tail boom) and the rotor's disc ("rotor": "radius", "hub"), 4.5 m of blade on the
## helicopters (Codex 873: a 2.7 m guess passed a 9 m rotor).
## Where no step has level ground at the aimed height (a hill, open air, a mod or a check asking lower
## than the menu's 1 m), the first step clear of the walls and of the asker, with nothing in the way of
## its fall (falls_clear), is the answer, as asked: item 716 refused those too, and no car could be had
## on a 10-degree hill.
## A boat people can walk on is ground for a bike (anything whose file says "bike"), and for nothing bigger:
## see _loose. People and props never come through here: they are put where they are asked for.
static func find_spot(space: PhysicsDirectSpaceState3D, def: Dictionary, xform: Transform3D, toward: Vector3, reach := 12.0, fault := false):
	if fault or def.get("boat") is Dictionary:
		return xform
	var body := _v3(def.get("body"), Vector3(1.8, 0.7, 4.2))
	var cabin := _v3(def.get("cabin"), Vector3(1.6, 0.6, 2.0))
	var body_at := float(def.get("body_at", 0.25))
	var flies: bool = not def.get("flight", {}).is_empty()
	var small: bool = def.get("bike") is Dictionary and not (def["bike"] as Dictionary).is_empty()     # (a mod's file may say null)
	var box := BoxShape3D.new()
	var near := body.z * 0.5 + 0.8                   # the nearest the middle may be to the asker
	var sweep := AABB()
	var hung := AABB()                               # an aircraft's skids or engines, under its sweep
	var feet := BoxShape3D.new()
	if flies:
		sweep = air_reach(def).grow(0.3)
		near = 0.0                                   # (the asker is kept out of the sweep itself, below)
		box.size = sweep.size
		hung = low_reach(def)
		feet.size = hung.size
	else:
		box.size = Vector3(maxf(body.x, cabin.x) + 0.2, body.y + cabin.y, body.z + 0.2)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.collision_mask = 0xFFFFFFFF
	var back := Vector3(toward.x - xform.origin.x, 0.0, toward.z - xform.origin.z)
	var room := back.length()
	back = back / room if room > 0.01 else -xform.basis.z
	var aimed := xform.origin.y - 1.0      # the height of the point the aim hit
	var clear = null                       # the first step with a clear fall, whatever the slope and height of its ground
	for step in int(minf(reach, maxf(room - near, 0.0)) / 0.5) + 1:
		var at: Vector3 = xform.origin + back * (step * 0.5)
		if Vector2(at.x - toward.x, at.z - toward.z).length() < near - 0.01:
			return clear                                # stepping nearer only gets worse
		if flies:
			var mine: Vector3 = xform.basis.inverse() * (toward - at)     # the asker, in the aircraft's own frame
			if absf(mine.x - sweep.get_center().x) < sweep.size.x * 0.5 + 0.8 and absf(mine.z - sweep.get_center().z) < sweep.size.z * 0.5 + 0.8:
				return null                             # the blades would come down on them; nearer is worse
			q.transform = Transform3D(xform.basis, at + xform.basis * sweep.get_center())
		else:
			q.transform = Transform3D(xform.basis, at + xform.basis * Vector3(0, body_at + box.size.y * 0.5, 0))
		if not space.intersect_shape(q, 1).is_empty():
			continue
		if flies:
			if hung.has_volume() and not OS.get_cmdline_user_args().has("--spawn-break=skids"):     # (made fault: what hangs under the body is not looked at)
				q.shape = feet
				q.transform = Transform3D(xform.basis, at + xform.basis * hung.get_center())
				var stands := space.intersect_shape(q, 1)
				q.shape = box
				if not stands.is_empty():
					continue
			# Nor let down on a rail lower than that, a person, a car or an edge: the fall a car's place is judged by
			# (a boat's deck stays ground for it). Made fault: what it comes down on is not looked at.
			if not OS.get_cmdline_user_args().has("--spawn-break=onrail") and not falls_clear(space, comes_down(def), body_at, Transform3D(xform.basis, at), true):
				continue
			if OS.get_cmdline_user_args().has("--spawn-break=short"):    # made fault (tools/spawn_spot.gd): the aircraft's step falls 3 m short, back into the wall
				at -= back * 3.0
			return Transform3D(xform.basis, at)
		if clear == null and not OS.get_cmdline_user_args().has("--spawn-break=level") \
				and (OS.get_cmdline_user_args().has("--spawn-break=drop") or falls_clear(space, box.size, body_at, Transform3D(xform.basis, at), small)):     # made faults (tools/spawn_spot.gd): only level ground will do; what is underneath is not looked at
			clear = Transform3D(xform.basis, at)
		# Clear is not enough: 1 m over a low wall or a crash barrier the boxes touch nothing, and
		# the car came down astride it and fell off nose first. Under all four corners, ground
		# within 4 m and level to half a metre; it is set down just over the highest.
		var low := INF
		var high := -INF
		var sum := 0.0
		for c in [Vector3(-1, 0, -1), Vector3(1, 0, -1), Vector3(-1, 0, 1), Vector3(1, 0, 1)]:
			var top: Vector3 = at + xform.basis * Vector3(c.x * body.x * 0.5, 0.3, c.z * body.z * 0.5)
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(top, top + Vector3.DOWN * 4.3))
			if hit.is_empty() or (_loose(hit["collider"], small) and not OS.get_cmdline_user_args().has("--spawn-break=roof")):     # (a car's roof is level, and is not ground; made fault: it is)
				high = INF
				break
			low = minf(low, hit["position"].y)
			high = maxf(high, hit["position"].y)
			sum += hit["position"].y
		if high - low > 0.5 or high > aimed + 0.3:      # (never on top of the thing aimed at: set on a wall, it slid off nose first)
			continue
		if not _middle_agrees(space, at + Vector3.UP * 0.3, 4.3, sum * 0.25):
			continue
		# And nothing between the boxes and that ground (a railing too thin for the corners' rays).
		var gap := BoxShape3D.new()
		var drop := at.y + body_at - high - 0.15
		if drop > 0.05:
			gap.size = Vector3(box.size.x, drop, box.size.z)
			q.shape = gap
			q.transform = Transform3D(xform.basis, Vector3(at.x, high + 0.1 + drop * 0.5, at.z))
			var under := space.intersect_shape(q, 1)
			q.shape = box
			if not under.is_empty():
				continue
		return Transform3D(xform.basis, Vector3(at.x, minf(at.y, high + 0.6), at.z))
	return clear


## Asked for within NEAR m of the asker (the menu asks 4 m ahead when the aim hits nothing) and find_spot
## has no answer: the nearest clear ground round them, straight ahead first, then to either side, last
## behind. A helicopter asked for 4 m ahead had its blades over the asker, so it was refused in an empty
## street, and a car was for one lamp post. Each place is find_spot's own verdict on it, the ground there
## within 1.5 m of the asker's, and nothing between them and it that is higher than they step over (`step`,
## movement/on_foot.json): never beyond a wall, high or low. Null when none is.
const NEAR := 12.0
static func find_near(space: PhysicsDirectSpaceState3D, def: Dictionary, xform: Transform3D, toward: Vector3, step := 0.5):
	var ahead := Vector3(xform.origin.x - toward.x, 0.0, xform.origin.z - toward.z)
	if ahead.length() > NEAR or OS.get_cmdline_user_args().has("--spawn-break=near"):     # (made fault: refused at once, as before)
		return null
	ahead = ahead.normalized() if ahead.length() > 0.01 else -xform.basis.z
	var flies: bool = not def.get("flight", {}).is_empty()
	var body := _v3(def.get("body"), Vector3(1.8, 0.7, 4.2))
	var small: bool = def.get("bike") is Dictionary and not (def["bike"] as Dictionary).is_empty()      # (a walkable boat's deck is ground for a bike: _loose)
	var sweep := air_reach(def).grow(0.3)
	var own: Array[RID] = []                         # the asker's own body, and what they sit in
	for up in [0.3, 1.0]:
		var here := PhysicsPointQueryParameters3D.new()
		here.position = toward + Vector3.UP * up
		for h in space.intersect_point(here, 4):
			own.append(h["rid"])
	var feet := toward                               # (somebody in a seat is half a metre up: measured from there, a wall 0.62 m high was passed over)
	var ground := space.intersect_ray(PhysicsRayQueryParameters3D.create(toward + Vector3.UP * 0.3, toward + Vector3.DOWN * 1.5, 0xFFFFFFFF, own))
	if not ground.is_empty() and not OS.get_cmdline_user_args().has("--spawn-break=seat"):     # (made fault: measured from the seat)
		feet = ground["position"]
	for turn in [0, 30, -30, 60, -60, 90, -90, 120, -120, 150, -150, 180]:
		var way := ahead.rotated(Vector3.UP, deg_to_rad(turn))
		var off := body.z * 0.5 + 0.8                # the nearest its middle may be: find_spot's own margins
		if flies:                                    # (the first of its sides to be clear of the asker)
			var mine := xform.basis.inverse() * way
			off = INF
			for a in [0, 2]:
				if absf(mine[a]) > 0.01:
					off = minf(off, (sweep.size[a] * 0.5 + 0.8 - signf(mine[a]) * sweep.get_center()[a]) / absf(mine[a]))
		for out in 5:
			var at := toward + way * (off + 0.05 + out)
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * 1.5, at + Vector3.DOWN * 1.5))
			if hit.is_empty() or _loose(hit["collider"], small):
				continue
			at.y = hit["position"].y + 1.0
			if not _way_clear(space, feet, hit["position"], step, own):
				break                                    # (a wall that way: further out is behind it)
			var there := Transform3D(xform.basis, at)
			var spot = find_spot(space, def, there, toward, 0.0)
			if spot != null:
				return spot
	return null


## Is there nothing between someone standing at `from` and the ground at `to` that they could not step over?
## A thin upright sheet along the way, from just over their step to 1.3 m up, meets a wall of any height,
## and a rail (one ray 1.2 m up passed over a wall 1 m high). It leans with the ground.
static func _way_clear(space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3, step: float, own: Array[RID]) -> bool:
	if OS.get_cmdline_user_args().has("--spawn-break=through"):     # (made fault: a wall between is not looked for)
		return true
	if OS.get_cmdline_user_args().has("--spawn-break=ray"):         # (made fault: the one ray, as Iteration 1049 had it)
		return space.intersect_ray(PhysicsRayQueryParameters3D.create(from + Vector3.UP * 1.2, to + Vector3.UP * 1.2)).is_empty()
	var way := to - from
	if way.length() < 0.1:
		return true
	var sheet := BoxShape3D.new()
	var least := minf(step + 0.05, 1.2)
	sheet.size = Vector3(0.1, 1.3 - least, way.length())
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = sheet
	q.transform = Transform3D(Basis.looking_at(way, Vector3.UP), (from + to) * 0.5 + Vector3.UP * (least + 1.3) * 0.5)
	q.collision_mask = 0xFFFFFFFF
	q.exclude = own
	return space.intersect_shape(q, 1).is_empty()


## Not ground to set a vehicle down on: a person, a car (one held still for the network is a car all the
## same), anything the physics moves about. A prop frozen in place is ground: a stage of planks somebody
## built is somewhere to stand a car. For something `small` (a bike) the hull of a boat people can walk on
## is ground as well (Emmett, 2026-12-23): in the group "walkable" and with a "boat" of its own, so not a
## bus, which is walked in and has a roof.
static func _loose(what: Object, small := false) -> bool:
	if small and what is VehicleBody3D and what.is_in_group("walkable") and what.get("boat") is Dictionary and not what.boat.is_empty() \
			and not OS.get_cmdline_user_args().has("--bikeboat-break"):     # (made fault, tools/bike_boat.gd: no hull is ground)
		return false
	if what is CharacterBody3D or what is VehicleBody3D:
		return true
	return what is RigidBody3D and (not what.freeze or what.is_in_group("npcs") or OS.get_cmdline_user_args().has("--spawn-break=frozen"))     # (made fault, tools/spawn_spot.gd: a frozen prop is loose too)


## Does the ground under the middle agree with the four corners' mean height? A barrier's top under both
## front corners, the ground rising to the back ones, reads as a slope, and the car came down nose on the
## barrier (item 229's fault): the ground under the middle is then lower by half the barrier's height.
static func _middle_agrees(space: PhysicsDirectSpaceState3D, from: Vector3, reach: float, mean: float) -> bool:
	if OS.get_cmdline_user_args().has("--spawn-break=middle"):     # made fault (tools/spawn_spot.gd): only the corners are asked
		return true
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * reach))
	return not hit.is_empty() and absf(hit["position"].y - mean) <= 0.2


## Would a box of `size` (a vehicle's whole length and width, its sill `body_at` over `at`) come down on
## the ground and on nothing else? The ground is read under its four corners and its middle, however far
## down: one plane to a quarter of a metre and no steeper than 30 degrees, a person or a loose thing is not ground, and
## nothing stands more than 0.2 m out of it anywhere under the box, up to the sill (a rail, a parked car,
## someone). Nothing at all below, under the middle as under the corners, is clear too.
static func falls_clear(space: PhysicsDirectSpaceState3D, size: Vector3, body_at: float, at: Transform3D, small := false) -> bool:
	var half := Vector2(size.x * 0.5, size.z * 0.5)
	var ground: Array = []
	var missed := 0
	for c in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
		var top: Vector3 = at * Vector3(c.x * half.x, body_at + 0.05, c.y * half.y)
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(top, top + Vector3.DOWN * 200.0))
		if hit.is_empty():
			missed += 1
			continue
		if _loose(hit["collider"], small):
			return false
		ground.append(hit["position"])
	if missed == 4:                                # no ground under any corner: still nothing under the middle (a post, a narrow wall, someone on one)
		if OS.get_cmdline_user_args().has("--spawn-break=post"):     # made fault (tools/spawn_spot.gd)
			return true
		var shaft := ConvexPolygonShape3D.new()
		var ends := PackedVector3Array()
		for c in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
			var top: Vector3 = at * Vector3(c.x * half.x, body_at + 0.05, c.y * half.y)
			ends.append(top)
			ends.append(top + Vector3.DOWN * 200.0)
		shaft.points = ends
		var below := PhysicsShapeQueryParameters3D.new()
		below.shape = shaft
		below.collision_mask = 0xFFFFFFFF
		return space.intersect_shape(below, 1).is_empty()
	if missed > 0:
		return false                               # (over an edge it would fall off nose first)
	if absf(ground[0].y + ground[3].y - ground[1].y - ground[2].y) > 0.5:
		return false
	var up: Vector3 = (ground[1] + ground[3] - ground[0] - ground[2]).cross(ground[2] + ground[3] - ground[0] - ground[1]).normalized()
	if absf(up.y) < cos(deg_to_rad(30.0)):
		return false
	if not _middle_agrees(space, at * Vector3(0, body_at + 0.05, 0), 200.0, (ground[0].y + ground[1].y + ground[2].y + ground[3].y) * 0.25):
		return false
	var fall := ConvexPolygonShape3D.new()             # from just over that ground up to the sill
	var points := PackedVector3Array()
	var sill := at.origin.y + body_at
	for g: Vector3 in ground:
		points.append(g + Vector3.UP * 0.2)
		points.append(Vector3(g.x, maxf(sill, g.y + 0.25), g.z))
	fall.points = points
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = fall
	q.collision_mask = 0xFFFFFFFF
	return space.intersect_shape(q, 1).is_empty()


## What hangs lower than an aircraft's body, in its own frame: every "solid" box of its file that begins
## under body_at (a helicopter's skids, an airliner's engines), as one box. Without volume when none does.
## air_reach leaves it out, so that its wide box clears the ground.
static func low_reach(def: Dictionary) -> AABB:
	var out := AABB()
	for sb in def.get("solid", []):
		if sb is Dictionary:
			var sz := _v3(sb.get("size"), Vector3.ZERO)
			var one := AABB(_v3(sb.get("pos"), Vector3.ZERO) - sz * 0.5, sz)
			if one.position.y < float(def.get("body_at", 0.25)):
				out = out.merge(one) if out.has_volume() else one
	return out


## What comes down on the ground under a vehicle, seen from above: its body, and as wide and long as what
## hangs beside it (low_reach).
static func comes_down(def: Dictionary) -> Vector3:
	var out := _v3(def.get("body"), Vector3(1.8, 0.7, 4.2))
	var hung := low_reach(def)
	if hung.has_volume() and not OS.get_cmdline_user_args().has("--spawn-break=skids"):
		out.x = maxf(out.x, 2.0 * maxf(-hung.position.x, hung.end.x))
		out.z = maxf(out.z, 2.0 * maxf(-hung.position.z, hung.end.z))
	return out


## Everything an aircraft sweeps, in its own frame, from its file (item 716): the body and cabin from
## body_at up, every "solid" box, and the rotor's disc ("flight" "rotor" "radius" about its "hub").
## The bottom is never below body_at, so the box clears the ground it is set over.
static func air_reach(def: Dictionary) -> AABB:
	var body := _v3(def.get("body"), Vector3(1.8, 0.7, 4.2))
	var cabin := _v3(def.get("cabin"), Vector3(1.6, 0.6, 2.0))
	var body_at := float(def.get("body_at", 0.25))
	var r := AABB(Vector3(-body.x * 0.5, body_at, -body.z * 0.5), Vector3(body.x, body.y + cabin.y, body.z))
	for sb in def.get("solid", []):
		if sb is Dictionary:
			var sz := _v3(sb.get("size"), Vector3.ZERO)
			r = r.merge(AABB(_v3(sb.get("pos"), Vector3.ZERO) - sz * 0.5, sz))
	var rotor = def.get("flight", {}).get("rotor")
	if rotor is Dictionary and rotor.has("radius"):
		var rad := float(rotor["radius"])
		var hub := _v3(rotor.get("hub"), Vector3(0, body_at + body.y + cabin.y, 0))
		r = r.merge(AABB(hub - Vector3(rad, 0.05, rad), Vector3(rad * 2.0, 0.1, rad * 2.0)))
	var bottom := maxf(r.position.y, body_at)
	r.size.y = r.end.y - bottom
	r.position.y = bottom
	return r


## The puffs themselves, not yet in the tree (tools/fx_look.gd checks them headless).
static func smoke_puffs(how: int = 3) -> CPUParticles3D:
	var puffs := CPUParticles3D.new()
	puffs.position = Vector3(0, 1.0, 1.2)
	puffs.amount = [0, 7, 16, 20][how]
	puffs.lifetime = 2.6
	puffs.local_coords = false
	var puff := SphereMesh.new()
	puff.radius = 0.3
	puff.height = 0.6
	puff.radial_segments = 6
	puff.rings = 3
	puffs.mesh = puff
	puff.material = Look.fading_smoke(puffs, [Color.BLACK, Color(0.62, 0.62, 0.62, 0.28), Color(0.2, 0.2, 0.2, 0.5), Color(0.09, 0.09, 0.09, 0.55)][how])
	puffs.direction = Vector3.UP
	puffs.spread = 12.0
	puffs.gravity = Vector3(0, 0.6, 0)
	puffs.initial_velocity_min = 1.0
	puffs.initial_velocity_max = 2.0
	puffs.scale_amount_min = 0.6
	puffs.scale_amount_max = 1.7 if how >= 2 else 1.0
	return puffs


## The slope cut under the body's ends ("body_chamfer"), as [height, length]; zero for none.
func _chamfer(def: Dictionary) -> Vector2:
	if OS.get_cmdline_user_args().has("--crash-any-contact"):
		return Vector2.ZERO
	if def.get("boat") is Dictionary:        # a boat's bow alone, as its own model's keel rises (card Q10); its stern stays square, down in the water with the propeller
		var rake = def["boat"].get("bow")
		return Vector2(float(rake[0]), float(rake[1])) if rake is Array and rake.size() >= 2 and not OS.get_cmdline_user_args().has("--boatdam-break=bow") else Vector2.ZERO
	var c = def.get("body_chamfer")
	if c is Array and c.size() >= 2:
		return Vector2(float(c[0]), float(c[1]))
	return Vector2(minf(0.2, body_size.y * 0.45), 0.8)


## A "solid" with "round": true. A square skid that came to a roof was now and then pushed down through it, not up
## (2 landings in 61 on one flat roof; tools/heli_land.gd, "skids"); a round one never was.
func _add_bar(size: Vector3, at: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var bar := CapsuleShape3D.new()
	bar.radius = size.x * 0.5
	bar.height = maxf(size.z, size.x)
	cs.shape = bar
	cs.position = at
	cs.rotation.x = PI * 0.5
	add_child(cs)


func _add_box(size: Vector3, at: Vector3, color: Color, solid: bool, shown: bool = true, chamfer := Vector2.ZERO, both_ends := true) -> void:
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
		if chamfer.x > 0.0 and chamfer.y > 0.0:
			# A box with its two lower ends cut away on a slope, front (+Z) and back (a boat: front only).
			var h := size * 0.5
			var cy := minf(chamfer.x, size.y * 0.9)
			var cz := minf(chamfer.y, h.z * 0.9)
			var pts := PackedVector3Array()
			for x in [-h.x, h.x]:
				for z in [-h.z, h.z]:
					pts.append(Vector3(x, h.y, z))                              # the top's corners
					if z < 0.0 and not both_ends:
						pts.append(Vector3(x, -h.y, z))
						continue
					pts.append(Vector3(x, -h.y + cy, z))                        # the end's face stops cy over the bottom
					pts.append(Vector3(x, -h.y, z - signf(z) * cz))             # the bottom starts cz in from the end
			var cv := ConvexPolygonShape3D.new()
			cv.points = pts
			cs.shape = cv
		else:
			var bs := BoxShape3D.new()
			bs.size = size
			cs.shape = bs
		cs.position = at
		add_child(cs)


func _physics_process(delta: float) -> void:
	if _road_fx:
		_road_trails(delta)
	if not multiplayer.is_server():
		_guest_step(delta)
		return
	if driver_id > 1 and _heard:
		_silent_for += delta
		if _silent_for > SILENT_FOR and not Net.hole("silent"):
			_let_go_controls()
	if driver_id > 1:                 # a guest is driving: say which of its controls this position is the result of
		net_seq = _used_seq
		if _speed_held > 0:
			_speed_held -= 1
		else:
			net_vel = linear_velocity
			net_spin = angular_velocity
		_next_controls()
		_used_seq = _in_seq
		net_tick += 1
	# Crashes: a sharp change of speed in the frames just after something touched the body.
	# The blow is the whole change of speed over the few steps after the touch, measured from
	# the speed before it. One step's change was not enough: the touch is often reported a step
	# late, and a fast car that sinks into another is pushed apart over several steps, so a car
	# T-boned at 40 m/s took less than one hit at 20, or nothing at all (tools/crash.gd).
	# The measure runs TOUCH_STEPS steps from the first touch, whatever else touches meanwhile.
	# "The speed before" is the one of the last LOOK_BACK steps furthest from now, not the one
	# two steps back: a touch can be reported up to eight steps late, by when the car has long
	# stopped, and a van run into a post at 20 m/s took nothing (pool P67, tools/crash_classes.gd).
	if _any_contact_old == null:
		_any_contact_old = OS.get_cmdline_user_args().has("--crash-any-contact")      # (the break: the measure before item 176, for tools/car_drops.gd to fail)
	# A landing (item 176): how fast the car was falling in its last steps touching nothing (no wheel
	# on anything, no touch of the body), taken as a blow of the ground once something stops the fall
	# or checks it sharply. A wheel is a ray, not a body, so without this a car that falls onto its
	# springs and never grounds its body is not hurt; the springs and the body stop a fall over more
	# steps than a blow is measured, so the look-back saw only a part; and a scrape on the way down (a
	# van's tail on the edge it fell from) does not end the fall. Driving down a slope is not falling:
	# the wheels are on it, so nothing is gathered; and a hop that lands on a slope it then drives down
	# is let go after LAND_RUN steps on its wheels with the fall not stopped.
	if not _any_contact_old and boat.is_empty() and not freeze:      # (item 373: a frozen car moved by the traffic down a hill is not falling)
		var wheels_on := false
		for w in _rear + _steered:
			wheels_on = wheels_on or (w is VehicleWheel3D and w.is_in_contact())
		var on := wheels_on
		if not on:
			var st := PhysicsServer3D.body_get_direct_state(get_rid())
			on = st != null and st.get_contact_count() > 0
		if on:
			_land_run = _land_run + 1 if wheels_on else 0      # (only rolling on counts: a body dragged over an edge is still falling)
			if linear_velocity.y > -1.0 or linear_velocity.y - _last_vel.y > LAND_CHECK:      # (the fall stopped, or sharply checked: the first wheels down took half of it in a step)
				if -_air_low > land_from * 0.5:
					if _bumped == 0 and _touch_from == null:
						_bumped_by = 0
					_bumped = maxi(_bumped, 3)
					_touch_normals.append(Vector3.UP)
					_land_speed = maxf(_land_speed, -_air_low)
				_air_low = 0.0
				_land_run = 0
			elif _land_run >= LAND_RUN:
				_air_low = 0.0
				_land_run = 0
		else:
			_air_low = minf(linear_velocity.y, _last_vel.y)      # (the speed just before the touch: an aircraft's dive pulled out of long before is not its landing)
			_land_run = 0
	if _bumped > 0 or _touch_from != null:
		if not _any_contact_old:
			_note_normals()
		if _touch_from == null:
			_touch_from = _older_vel
			if _late_touch_old == null:
				_late_touch_old = OS.get_cmdline_user_args().has("--crash-late-old")      # (the break: the old measure, for tools/crash_classes.gd to fail)
			if not _late_touch_old:
				for v: Vector3 in _vel_ring:
					if (linear_velocity - v).length() > (linear_velocity - _touch_from).length():
						_touch_from = v
			_touch_peak = Vector3.ZERO
		var change: Vector3 = linear_velocity - _touch_from
		if change.length() > _touch_peak.length():
			_touch_peak = change
		_touch_steps += 1
		# (item 176: a blow still going on when its steps are up is measured to its end, up to three
		# times as long: a touch reported a few steps early closed the window halfway through a wall)
		var going: bool = not _any_contact_old and _touch_steps < TOUCH_STEPS * 3 and (linear_velocity - _last_vel).length() > 1.0
		if _touch_steps >= TOUCH_STEPS and not going:
			_bumped = 0
			_touch_steps = 0
			_touch_from = null
			_vel_ring.clear()           # (a bounce after it is measured from after it)
			if _any_contact_old:
				if _age > SETTLE_STEPS and _touch_peak.length() > crash_from:
					_crash(_touch_peak)
					_trip(_touch_peak)
			elif _age > SETTLE_STEPS:
				_blow(_touch_peak, _touch_normals, _land_speed)
			if not _any_contact_old:
				_last_vel = linear_velocity      # (a touch that follows at once is measured from now, not from before this blow: a saloon into a wall at 20 m/s was counted twice, 403 harm for 179, item 176)
			_touch_normals.clear()
			_land_speed = 0.0
	_older_vel = _last_vel
	_last_vel = linear_velocity
	_last_spin = angular_velocity
	if _touch_from == null:
		_vel_ring.append(linear_velocity)
		if _vel_ring.size() > LOOK_BACK:
			_vel_ring.pop_front()
	_age += 1
	if _age % 3 == 1 and not freeze:
		var sea_city = get_tree().current_scene.get("city")
		if sea_city != null:
			sea_city.pass_seabed(self)           # (item 354: through the seabed's slab in a sealed volume under it)
	if _age % 6 == 3 and (not autopilot or fly.has("rotor") or body_size.z > LONG_BODY):      # (traffic is left out; a police helicopter's rotor is not, nor is a bus: 12 m of side sweeping a pavement at a walking pace, item 491)
		warn_walkers(linear_velocity)
	if not bike.is_empty():
		_balance()
	# Water: deeper than it can wade and the engine drowns, for good. The water drags at it either way.
	if not boat.is_empty():
		_wet = -INF                       # (a boat is meant to be in it: its own step says when it is under)
	elif _age % 6 == 0:
		var city = get_tree().current_scene.get("city")
		_wet = float(city.water_depth_at(global_position)) if city != null else -INF      # (item 354: water by place)
		if _wet > wade and not flooded:
			flooded = true
			horn = false
			Hooks.emit("vehicle_flooded", {"vehicle": self, "driver": driver_id})
	_roof_step(delta)
	if not hose.is_empty() and siren and fire == 0 and not wrecked and _age % 15 == 0 and not hose_break:
		_hose_step()
	if fire == 1:
		if _wet > 0.3:
			douse()
		else:
			_burn_left -= delta
			if _age % 30 == 0:           # it may still be rolling: people run from where it is now
				_warn()
			if _burn_left <= 0.0:
				_burst()
	if _wet > 0.3:
		apply_central_force(-linear_velocity * mass * clampf(_wet / maxf(wade, 0.1), 0.0, 1.0) * 1.6)
		# The air in it holds it up for a while as the water comes in (P70: a car off a bank floats
		# for a few seconds, then goes down; before, it dropped 6 m in under 2 s).
		_wet_for += delta
		if not sink.is_empty():
			var held: float = lerpf(float(sink.get("first", 1.1)), float(sink.get("lift", 0.8)), clampf(_wet_for / maxf(0.1, float(sink.get("float", 4.0))), 0.0, 1.0))
			apply_central_force(Vector3.UP * mass * float(ProjectSettings.get_setting("physics/3d/default_gravity", 9.8)) * gravity_scale * held * clampf(_wet / maxf(wade, 0.1), 0.0, 1.0))
	else:
		_wet_for = 0.0
	# Lights are on when someone is driving and it is dark (the light under the data's
	# "lamps_below", worked out once per hour change by core/main.gd: core/daylight.gd).
	lights_on = (driver_id != 0 or autopilot) and Daylight.lamps and not wrecked and not flooded
	if siren and (wrecked or flooded or (driver_id == 0 and not autopilot)):
		siren = false
	if not siren and siren_tone != 0:
		siren_tone = 0
	if not searchlight.is_empty() and not searchlight_aimed:
		searchlight_at = searchlight_aim_point()
	if beacons and (wrecked or flooded):
		beacons = false
	if horn and ((_horn_off > 0 and Time.get_ticks_msec() >= _horn_off) or wrecked or (driver_id == 0 and not autopilot)):
		horn = false
		_horn_off = 0
	if (driver_id == 0 and not autopilot) or wrecked or flooded:
		engine_force = 0.0
		brake = brake_power * 0.25
		in_hand = 0.0
		_hand(delta)
		steering = move_toward(steering, 0.0, delta * 2.5)
		_kerb_turn = 0.0                  # (nobody driving: no kerb's turn is kept for the next driver)
		_kerb_given = 0.0
		steer_seen = roundi(steering / maxf(max_steer, 0.01) * 8.0)
		if not fly.is_empty():            # nobody flying it: the air still holds it up, or does not
			air_seen = Vector3.ZERO
			_fly(0.0, 0.0, 0.0)
		if not boat.is_empty():           # nobody driving it: it still floats, or sinks
			_float(0.0, 0.0, delta)
		_rest_or_not()
		return
	_rest = 0
	if sleeping:                          # (a sleeping body does not feel its own engine's push)
		sleeping = false
	_pedals()
	_hand(delta)
	steering = move_toward(steering - _kerb_given, _steer_want(delta) * _steer_limit(), _steer_rate(delta))
	_kerb_kick(delta)
	steer_seen = roundi(steering / maxf(max_steer, 0.01) * 8.0)
	if not tank.is_empty():
		_tracks(delta)
		_reload = maxf(0.0, _reload - delta)
		var lim: Array = tank.get("lift", [-0.12, 0.35])
		var by := float(tank.get("traverse", 0.9)) * delta
		turret_at.x = wrapf(turret_at.x + clampf(wrapf(aim.x - turret_at.x, -PI, PI), -by, by), -PI, PI)
		turret_at.y = move_toward(turret_at.y, clampf(aim.y, float(lim[0]), float(lim[1])), float(tank.get("lift_speed", 0.5)) * delta)
	if not fly.is_empty():
		# An aircraft's wheels are not driven: the propeller pulls it. Throttle back is the wheel brakes.
		engine_force = 0.0
		brake = maxf(in_brake, -in_throttle) * brake_power
		air_seen = Vector3(roundf(in_throttle * 4.0), roundf(in_pitch * 4.0), roundf(in_steer * 4.0))
		_fly(maxf(in_throttle, 0.0), in_pitch, in_steer)
	if not boat.is_empty():
		_float(in_throttle if in_brake <= 0.0 else -in_brake, in_steer, delta)


## The pedals, every physics step a driver drives (on the host, and on a guest for the car it
## drives): the engine and the brakes from in_throttle and in_brake (back_brakes, above).
func _pedals() -> void:
	engine_force = in_throttle * engine_power * float(Rules.get_value("base:vehicle_power", 1.0))
	brake = in_brake * brake_power
	if not back_brakes or not fly.is_empty() or not boat.is_empty() or not tank.is_empty():
		return
	var rolling := linear_velocity.dot(global_basis.z)
	if (in_throttle < 0.0 and rolling > BACK_BITE) or (in_throttle > 0.0 and rolling < -BACK_BITE):
		engine_force = 0.0
		brake = maxf(brake, absf(in_throttle) * brake_power)


## A boat's wake and spray, a stand-in: white flecks thrown up behind the stern while it moves
## through water, more the faster it goes. Every machine works it out from where the boat was a
## frame ago (a copy that only glides to where the host says has no speed of its own).
## "wake" in the boat section: {"color": "#f2f6f8", "amount": 60} (both optional; "wake": false: none).
func _show_wake(delta: float) -> void:
	if boat.get("wake") is bool and not boat["wake"]:
		return
	var moved := (global_position - _wake_at) / maxf(delta, 0.001)
	_wake_at = global_position
	var speed := Vector2(moved.x, moved.z).length()
	if _wake == null:
		var w: Dictionary = boat["wake"] if boat.get("wake") is Dictionary else {}
		_wake = CPUParticles3D.new()
		_wake.name = "Wake"
		_wake.amount = int(w.get("amount", 60))
		_wake.lifetime = 1.4
		_wake.local_coords = false
		var fleck := QuadMesh.new()
		fleck.size = Vector2(0.35, 0.35)
		_wake.mesh = fleck
		_wake.material_override = Look.mat(Color.from_string(str(w.get("color", "#f2f6f8")), Color.WHITE), {"snap": false})
		_wake.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		_wake.emission_box_extents = Vector3(body_size.x * 0.45, 0.05, 0.3)
		_wake.direction = Vector3(0, 1, -1)
		_wake.spread = 35.0
		_wake.gravity = Vector3(0, -6.0, 0)
		_wake.scale_amount_min = 0.5
		_wake.scale_amount_max = 1.4
		_wake.position = Vector3(0, float(boat["hull"][0].y) + 0.1, -body_size.z * 0.5)
		_wake.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_wake)
	var city = get_tree().current_scene.get("city")
	var stern := to_global(_wake.position)
	var in_water := Buoyancy.water(city, stern.x, stern.z).x > stern.y - 0.3
	_wake.emitting = in_water and speed > 1.5
	_wake.initial_velocity_min = 0.5 + speed * 0.15
	_wake.initial_velocity_max = 1.0 + speed * 0.3


## A boat, every physics step on the host (and on a guest, for the one it drives): the water
## lifts it, drags at it and the outboard pushes it (core/buoyancy.gd). Holed (out of health)
## it takes water over "sink_time" seconds and goes down; once its gunwale is under, the engine
## is drowned for good (`flooded`, as a car's).
func _float(throttle: float, steer: float, delta: float) -> void:
	engine_force = 0.0
	brake = 0.0
	if wrecked and multiplayer.is_server():
		holed += delta
	var afloat := 1.0 - clampf(holed / maxf(float(boat["sink_time"]), 0.1), 0.0, 1.0)
	if buoyancy_off:
		afloat = 0.0
	var dead := wrecked or flooded or (driver_id == 0 and not autopilot) or has_lost("outboard")
	if multiplayer.is_server():
		air_seen = Vector3.ZERO if dead else Vector3(roundf(throttle * 4.0), 0.0, roundf(steer * 4.0))     # (every machine hears the revs)
	var city = get_tree().current_scene.get("city")
	afloat_stats = Buoyancy.step(self, boat, city, 0.0 if dead else throttle, 0.0 if dead else steer, max_steer, afloat, delta)
	if multiplayer.is_server() and not flooded and afloat < 1.0 and float(afloat_stats["under"]) > 0.15:      # (a sound hull pushed under comes up again)
		flooded = true
		horn = false
		Hooks.emit("vehicle_flooded", {"vehicle": self, "driver": driver_id})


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
##               "center_of_mass": [0, 0.9, 0.1], "inertia": [2.0, 3.0, 1.5],
##               "engines": ["engine_l", "engine_r"] }   parts of the model, left to right:
##                                      lose one and its share of the thrust goes with it
## Controls: throttle (0..1), pitch (+1 pulls the nose up), roll (+1 rolls left, and steers
## the nose wheel left on the ground; the rudder follows it). With hands off it flies level
## at about twice its stall speed, levels its wings, and points into the air it moves through,
## so banking turns it. A wing that has come off lifts nothing and it rolls that way; with
## no propeller there is no pull.
func _fly(throttle: float, pitch: float, roll: float) -> void:
	if fly.has("rotor"):
		_hover(pitch, roll)
		return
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
	# "engines": the parts that are its engines (an airliner's two). Each one lost takes its
	# share of the pull with it, and the one that is left pulls the nose round towards the gap.
	var engines: Array = fly.get("engines", [])
	var pull := 1.0
	var skew := 0.0                 # more than 0: the left one is gone, so the nose swings left
	if not engines.is_empty():
		pull = 0.0
		for i in engines.size():
			if not has_lost(str(engines[i])):
				pull += 1.0 / engines.size()
			elif engines.size() > 1:
				skew += 1.0 - 2.0 * i / (engines.size() - 1.0)
	if throttle > 0.0 and not wrecked and not flooded and not has_lost("propeller"):
		apply_central_force(fwd * throttle * pull * thrust * float(Rules.get_value("base:vehicle_power", 1.0)) * clampf(1.0 - 0.6 * vf / top, 0.2, 1.0))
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
	if skew != 0.0 and pull > 0.0:
		acc.y += skew * throttle * 0.35
	if stalled:
		acc.x += 1.5 * a                          # the nose drops
	if not wing_l:
		acc.z -= 3.0 * a * a
	if not wing_r:
		acc.z += 3.0 * a * a
	apply_torque(b * (acc * inertia))
	flight = {"airspeed": vf, "aoa": aoa, "slip": slip, "lift": lift, "stalled": stalled}


## Two wheels. A bike's wheels are on its centre line, so nothing but this holds it up.
## Ridden, it leans as far as the turn it is making asks for (the lean at which a real
## bike would balance: the sideways pull of the turn against its weight), and the steering
## is held to what "lean" allows at the speed it is going, so that a fast bike turns by
## leaning and hardly moves its bars. Standing with nobody on, it is held upright as if on
## its stand, but only gently: knocked further over than "fall", it is left lying until
## someone gets on. A wreck falls over.
##   "bike": { "lean": 0.6,          radians: the furthest it leans
##             "upright": [9, 25, 6],  ridden: how fast it goes to its lean (per second);
##                                   standing: how hard it is pulled upright, and the damping
##             "fall": 1.0,          radians over at which a riderless one stays down
##             "inertia": [0.35, 0.35, 2.0],   about its length it is made heavy to turn: the tyres'
##                                   sideways grip acts at the road, and would only roll a light one over
##             "lean_time": 0.45,    seconds the steering (and so the lean, which follows it) takes to go
##                                   all the way over on a key, easing in and out (a playtester: "the
##                                   tilting on the bike should be a little bit more gradual"); 0: at once
##             "throw_from": 9,      m/s: a crash this hard throws the rider off (item 611; _throw_rider)
##             "wheelie": { ... } }  the front wheel up on the wheelie key: see _wheelie
func _balance() -> void:
	var b := global_basis.orthonormalized()
	var roll := atan2(b.x.y, b.y.y)                  # more than 0: its left side is up
	var manned := driver_id != 0 or autopilot
	if looped != 0 and looped != driver_id:          # someone else is on it (or nobody): its fall is over
		looped = 0
	if manned:
		_down = false
	elif absf(roll) > float(bike.get("fall", 1.0)):
		_down = true
	if wrecked or _down or looped != 0:
		return
	var hold: Array = bike.get("upright", [9.0, 25.0, 6.0])
	# (Through the physics engine's own state, as in _agree_with_host: the node's copy of
	# the spin is from before the wheels pushed this step, and writing it back threw the
	# suspension's work away, so the nose crept up until the front wheel left the road.)
	var live := PhysicsServer3D.body_get_direct_state(get_rid())
	var w := b.inverse() * live.angular_velocity
	if not manned:
		apply_torque(b.z * (-float(hold[1]) * clampf(roll, -1.2, 1.2) - float(hold[2]) * w.z) * inertia.z)
		return
	var v := linear_velocity.dot(b.z)
	var most := float(bike.get("lean", 0.6))
	var want := -clampf(atan(v * v * tan(steering) / (_base * 9.8)), -most, most)
	live.angular_velocity += b.z * (clampf((want - roll) * float(hold[0]), -6.0, 6.0) - w.z)
	if bike.get("wheelie") is Dictionary and driver_id != 0:
		_wheelie(live, b, w, v)
	else:
		_wheelie_on = false
		wheelie = 0.0


## The steering asked for this step, before the speed's limit. A car: the control as it is. A
## bike: the control eased in and out over the file's "lean_time" (critically damped, so it
## starts gently and settles without overshooting); the lean follows the steering (_balance),
## so the bike tips into a turn and back out of it over that time, not at once.
func _steer_want(delta: float) -> float:
	if bike.is_empty():
		return in_steer
	var t := float(bike.get("lean_time", 0.0))
	if t <= 0.0 or delta <= 0.0:
		_bike_steer = in_steer
		_bike_steer_v = 0.0
		return in_steer
	var k := 5.0 / t                     # (about 96 percent of the way there in "lean_time")
	_bike_steer_v += ((in_steer - _bike_steer) * k * k - 2.0 * k * _bike_steer_v) * delta
	_bike_steer = clampf(_bike_steer + _bike_steer_v * delta, -1.0, 1.0)
	return _bike_steer


## A bike's wheelie (a playtester: "pressing control or shift on the bike should make you do a
## wheelie"). The wheelie key (in_pitch above a half: the "wheelie" action, or the pad's stick
## pulled back) with the throttle open lifts the front wheel; the throttle holds it up; easing
## off, closing it or braking puts it down; and holding the key on past the balance point takes
## it over backwards: past "fall" the rider lets go and it goes over (`looped`), lying where it
## lands until someone gets on again. From the file's "bike": "wheelie" (all optional):
##   "wheelie": { "rise": 1.8,      radians a second the nose comes up, key held, full throttle
##                "angle": 0.5,     radians up where full throttle alone holds it (part throttle: lower)
##                "creep": 0.35,    radians a second it goes on climbing past "angle" while the key is held
##                "drop": 1.6,      radians a second it comes down, throttle eased off or brake on
##                "ease": 0.25,     throttle below which it comes down
##                "fall": 1.2,      radians up past which it goes over backwards
##                "min_speed": 1.5 } m/s it must be going for the front to come up
func _wheelie(live: PhysicsDirectBodyState3D, b: Basis, w: Vector3, v: float) -> void:
	var wh: Dictionary = bike["wheelie"]
	var nose := asin(clampf(b.z.y, -1.0, 1.0))     # more than 0: the front is up
	var gas := in_throttle
	var key := in_pitch > 0.5
	var ease := float(wh.get("ease", 0.25))
	if not _wheelie_on:
		var front_down := false
		for f: VehicleWheel3D in _steered:
			front_down = front_down or f.is_in_contact()
		var rear_down := false
		for r: VehicleWheel3D in _rear:
			rear_down = rear_down or r.is_in_contact()
		wheelie = 0.0
		if not (key and gas > ease and rear_down and front_down and v >= float(wh.get("min_speed", 1.5))):
			return
		_wheelie_on = true
		_wheelie_base = nose
	var lift := nose - _wheelie_base
	if lift > float(wh.get("fall", 1.2)):          # overdone: the rider lets go, and over it goes
		_wheelie_on = false
		wheelie = lift
		looped = driver_id
		return
	var angle := float(wh.get("angle", 0.5))
	var rate: float
	if gas <= ease or in_brake > 0.1:
		rate = -float(wh.get("drop", 1.6))
	elif key:
		rate = (float(wh.get("rise", 1.8)) if lift < angle else float(wh.get("creep", 0.35))) * gas
	else:                                            # the throttle alone holds it, lower for less
		rate = clampf((angle * gas - lift) * 3.0, -float(wh.get("drop", 1.6)), float(wh.get("rise", 1.8)))
	if rate < 0.0 and lift <= 0.03:                  # down on both wheels again
		_wheelie_on = false
		wheelie = 0.0
		return
	wheelie = lift
	live.angular_velocity += b.x * (-rate - w.x)     # (turning about +x, the left, puts the nose down)


## The most the front wheel may be turned just now. A car: its lock. A bike: no more than
## makes the turn its furthest lean can balance, so the faster it goes the less the bars move.
## A tracked vehicle, every physics step (on the host, and on a guest for the one it is
## driving). It does not steer its wheels: it turns by running one track faster than the
## other, so it turns on the spot as well as on the move, and its tracks do not slide
## sideways. A vehicle file's "tank" gives the numbers (all optional):
##   "tank": { "turn": 0.7, "turn_gain": 2.5,   radians a second at full lock, and how fast it gets there
##             "traverse": 0.9, "lift_speed": 0.5, "lift": [-0.12, 0.35],
##                                      the turret's turning speed, the gun's, and how far
##                                      down and up the gun goes (radians)
##             "muzzle": 4.9,           metres from the gun's pivot to its mouth
##             "reload": 2.5, "range": 600, "recoil": 60000,
##             "blast": { "radius": 8, "damage": 500, ... },   as a weapon's (core/combat.gd explode)
##             "sound": "sounds/explosion.wav", "sound_pitch": 1.6 }
## The driver's view aims the gun (core/player.gd sends aim_input); the fire button asks
## for a shot (request_fire). The model's "turret" part turns and its "gun" part lifts.
func _tracks(delta: float) -> void:
	steering = 0.0
	if multiplayer.is_server():
		steer_seen = roundi(in_steer * 8.0)
	var on_ground := false
	for w in get_children():
		if w is VehicleWheel3D and w.is_in_contact():
			on_ground = true
			break
	if not on_ground:
		return
	var live := PhysicsServer3D.body_get_direct_state(get_rid())
	if live == null:
		return
	var b := global_basis.orthonormalized()
	var want := in_steer * float(tank.get("turn", 0.7))
	if absf(want) > 0.01 or absf(in_throttle) > 0.01:      # (it stands so still that the engine's push would not wake it)
		sleeping = false
	# The tracks decide how fast it turns, not the grip of four wheels that do not steer:
	# the turning speed is kept here and put on the body each step.
	_turn = move_toward(_turn, want, delta * float(tank.get("turn_gain", 2.5)))
	live.angular_velocity += b.y * (_turn - live.angular_velocity.dot(b.y))
	if absf(in_throttle) < 0.05:          # tracks do not coast: with the pedals let go it stands
		brake = maxf(brake, brake_power * 0.3)
	live.linear_velocity -= b.x * live.linear_velocity.dot(b.x) * minf(1.0, delta * 8.0)


## Put the turret and the gun where turret_at says (the host's own, exactly; a guest's a
## little smoothed, since it hears of them some times a second).
func _pose_gun(exact: bool = false) -> void:
	if is_instance_valid(_turret):
		var to := _turret_rest * Basis(Vector3.UP, turret_at.x)
		_turret.basis = to if exact or multiplayer.is_server() else _turret.basis.slerp(to, 0.35).orthonormalized()
	if is_instance_valid(_gun):
		_gun.basis = _gun_rest * Basis(Vector3.RIGHT, -turret_at.y)


## Where the gun pivots, facing the way the hull faces: what the driver's view measures its aim from.
func gun_pivot() -> Transform3D:
	if is_instance_valid(_gun) and is_instance_valid(_turret):
		return Transform3D(global_basis.orthonormalized(), _turret.global_transform * _gun.position)
	return Transform3D(global_basis.orthonormalized(), to_global(Vector3(0, 1.9, 1.5)))


## The gun's mouth, and the way it points (its z).
func muzzle() -> Transform3D:
	_pose_gun(true)
	var t: Transform3D = _gun.global_transform.orthonormalized() if is_instance_valid(_gun) else gun_pivot() * Transform3D(Basis(Vector3.UP, turret_at.x) * Basis(Vector3.RIGHT, -turret_at.y), Vector3.ZERO)
	return Transform3D(t.basis, t * Vector3(0, 0, float(tank.get("muzzle", 4.9))))


@rpc("any_peer", "call_local", "unreliable_ordered")
func aim_input(turn: float, lift: float) -> void:
	if multiplayer.is_server() and Net.sender() == driver_id and not tank.is_empty():
		aim = Vector2(wrapf(Net.control(turn, -1.0e6, 1.0e6), -PI, PI), Net.control(lift, -1.5, 1.5))


@rpc("any_peer", "call_local", "reliable")
func request_fire() -> void:
	if multiplayer.is_server() and Net.sender() == driver_id and driver_id != 0:
		fire_gun(driver_id)


## Host: fire the gun, if it is loaded. The shell goes where the gun points, at once, and
## bursts on what it meets. True if it fired.
func fire_gun(by: int) -> bool:
	if not multiplayer.is_server() or tank.is_empty() or wrecked or flooded or _reload > 0.0:
		return false
	_reload = float(tank.get("reload", 2.5))
	var m := muzzle()
	var dir := m.basis.z.normalized()
	# The shell's way is measured from the gun's hinge, not its mouth: what stands against
	# the barrel, inside its length, is met (and bursts there) instead of being passed through.
	var hinge: Vector3 = m.origin - dir * float(tank.get("muzzle", 4.9))
	var q := PhysicsRayQueryParameters3D.create(hinge, m.origin + dir * float(tank.get("range", 600.0)))
	q.exclude = [get_rid()]
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(q)
	shots += 1
	last_shot = {"from": m.origin, "at": hit.get("position", q.to), "hit": not hit.is_empty()}
	apply_impulse(-dir * float(tank.get("recoil", 60000.0)), m.origin - global_position)
	Hooks.emit("tank_fired", {"vehicle": self, "by": by, "at": last_shot["at"]})
	var combat = get_tree().current_scene.get("combat")
	if not hit.is_empty() and combat != null:
		var blast: Dictionary = (tank.get("blast", {}) as Dictionary).duplicate()
		blast["skip"] = self            # (its own shell bursting at its bow does not wear its own armour)
		combat.explode(hit["position"] - dir * 0.2, blast, by)
	return true


## The gun has fired: a flash and a bang at its mouth, on every machine.
func _show_shot() -> void:
	var at: Vector3 = muzzle().origin
	var main := get_tree().current_scene
	var flash := OmniLight3D.new()
	flash.light_color = Color(1.0, 0.8, 0.5)
	flash.light_energy = 8.0
	flash.omni_range = 18.0
	var ball := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 0.7
	sphere.height = 1.4
	sphere.radial_segments = 8
	sphere.rings = 4
	ball.mesh = sphere
	ball.material_override = Look.mat(Color(1.0, 0.85, 0.5), {"glow": "#ffd080"})
	flash.add_child(ball)
	main.add_child(flash)
	flash.global_position = at
	get_tree().create_timer(0.09).timeout.connect(flash.queue_free)
	var file := str(tank.get("sound", "sounds/explosion.wav"))
	var stream: AudioStream = Mods.sound(_mod_dir.path_join(file))
	if stream == null:
		stream = Mods.sound(Mods.dir_of("base").path_join(file))
	if stream:
		var voice := AudioStreamPlayer3D.new()
		voice.stream = stream
		voice.unit_size = 40.0
		voice.max_distance = 600.0
		voice.pitch_scale = float(tank.get("sound_pitch", 1.6))
		voice.bus = "Explosions"
		main.add_child(voice)
		voice.global_position = at
		voice.finished.connect(voice.queue_free)
		voice.play()


## How far the wheels may turn this step: slowly for a key, and as fast as the stick moves
## (up to a limit) when it is a stick that moves (core/controls.gd, "steering").
func _steer_rate(delta: float) -> float:
	var moved := absf(in_steer - _last_steer)
	_last_steer = in_steer
	var jump := float(Controls.steering.get("key_jump", 0.4))
	var now := 0.0 if moved > jump or delta <= 0.0 else moved / delta
	stick_speed = maxf(now, stick_speed * exp(-delta / 0.1))      # (a stick's events come between steps: hold its speed a moment)
	if not _player_steers():
		return Controls.steer_step(stick_speed, max_steer, delta, 0.0, AI_STEERING)
	var rate := Controls.steer_step(stick_speed, max_steer, delta, linear_velocity.dot(global_basis.z), _steer_own)
	var want := in_steer if bike.is_empty() else _bike_steer
	if absf(want) < absf(steering) / maxf(max_steer, 0.01) - 0.001 or want * steering < 0.0:      # (back toward the middle: the wheels' own pull helps)
		rate *= Controls.steer_num("centre", _steer_own)
	return rate


## A player is at the wheel (item 628's feel is theirs; traffic and the police steer as before).
func _player_steers() -> bool:
	return driver_id != 0 and not autopilot


func _steer_limit() -> float:
	if bike.is_empty():
		if not _player_steers():
			return max_steer
		return max_steer * lerpf(1.0, Controls.steer_num("fast_lock", _steer_own), Controls.speed_share(linear_velocity.dot(global_basis.z), _steer_own))
	var v := linear_velocity.dot(global_basis.z)
	return minf(max_steer, atan(_base * 9.8 * tan(float(bike.get("lean", 0.6))) / maxf(v * v, 1.0)))


## A helicopter, every physics step (where _fly would run for an aeroplane). "rotor" inside
## a vehicle file's "flight" makes it one:
##   "flight": { "top_speed": 50, "center_of_mass": [0, 1.2, 0], "inertia": [1.2, 1.6, 0.9],
##               "rotor": { "climb": 0.6,      full throttle: this much more lift than its weight
##                          "sink": 0.35,      throttle right back: this much less
##                          "damp": 1.2,       how hard climbing and sinking are damped (so it
##                                             climbs at about 9.8 x climb / damp m/s)
##                          "tilt": 0.38,      radians it leans to go forwards or back
##                          "bank": 0.35,      radians it banks in a turn at speed
##                          "hold": [7, 4.5],  how hard it is held at that lean, and the damping
##                          "yaw": [2.4, 2.6], how hard the pedals (and the turn) turn it, and the damping
##                          "brake": 0.03,     radians it leans against each m/s of drift, hands off
##                          "spin_up": 2.5,    seconds for the rotor to reach flying speed
##                          "spin_down": 4 } } seconds for it to run down with the engine off
## The engine (item 240) is the pilot's switch (`engine_on`, the "engine" key): off, the rotor
## runs down and it lifts less and less; on its skids it lifts only at full revs.
## Controls: throttle up climbs and back sinks; with it centred it holds its height. Pitch
## leans it (nose down goes forwards); roll turns it, and banks it when it is moving. The
## pedals (in_yaw, card Q5) turn the nose alone, as hard at any speed, and ask for no bank. Hands
## off it levels itself and slows to a hover. On its skids with the throttle not forward it
## sits. With the rotor gone it falls; with the tail rotor gone it spins.
func _hover(pitch: float, roll: float) -> void:
	var r: Dictionary = fly["rotor"]
	var b := global_transform.basis.orthonormalized()
	var v := linear_velocity
	var running := ((driver_id != 0 and engine_on) or autopilot) and not wrecked and not flooded and not has_lost("rotor")
	var dt := get_physics_process_delta_time()
	if running:
		rotor_spin = move_toward(rotor_spin, 1.0, dt / maxf(float(r.get("spin_up", 2.5)), 0.1))
	else:
		rotor_spin = move_toward(rotor_spin, 0.0, dt / maxf(float(r.get("spin_down", 4.0)), 0.1))
	brake = brake_power                      # skids do not roll
	var grounded := false
	for wheel in get_children():
		if wheel is VehicleWheel3D and wheel.is_in_contact():
			grounded = true
			break
	var flat := Vector3(v.x, 0.0, v.z)
	var top := float(fly.get("top_speed", 50.0))
	var most := float(r.get("tilt", 0.38))
	apply_central_force(-flat * flat.length() * mass * 9.8 * tan(most) / (top * top))
	var ahead := Vector3(b.z.x, 0.0, b.z.z).normalized()
	flight = {"airspeed": v.dot(ahead), "aoa": 0.0, "slip": 0.0, "lift": 0.0, "stalled": false}
	if rotor_spin <= 0.0 or (grounded and (in_throttle <= 0.0 or rotor_spin < 0.999)):     # (on its skids it lifts only at full revs)
		if grounded:
			_settle_parked()
		return
	var share := 1.0 + in_throttle * float(r.get("climb", 0.6) if in_throttle > 0.0 else r.get("sink", 0.35))
	var lift := mass * 9.8 * share / clampf(b.y.y, 0.5, 1.0) * rotor_spin
	apply_central_force(b.y * lift)
	apply_central_force(Vector3.DOWN * v.y * mass * float(r.get("damp", 1.2)) * rotor_spin)
	flight["lift"] = lift
	# Leaning and turning. About its own axes a turn is: x nose down, y nose left, z left side up.
	var w := b.inverse() * angular_velocity
	var nose := asin(clampf(b.z.y, -1.0, 1.0))
	var side := atan2(b.x.y, b.y.y)
	var hold: Array = r.get("hold", [7.0, 4.5])
	var yaw: Array = r.get("yaw", [2.4, 2.6])
	var acc := Vector3.ZERO
	var vf := v.dot(ahead)
	var vl := v.dot(Vector3(b.x.x, 0.0, b.x.z).normalized())
	var bank := float(r.get("bank", 0.35))
	var stop := float(r.get("brake", 0.03))          # radians it leans against each m/s of drift, hands off
	var want_nose := pitch * most
	var want_side := -roll * bank * clampf(absf(vf) / 12.0, 0.0, 1.0)
	if absf(pitch) < 0.05:
		want_nose = clampf(vf * stop, -most, most)     # going forwards: nose up, to stop
	if absf(roll) < 0.05:
		want_side = clampf(vl * stop, -bank, bank)     # drifting left: left side up
	acc.x = -(want_nose - nose) * float(hold[0]) - w.x * float(hold[1])
	acc.z = (want_side - side) * float(hold[0]) - w.z * float(hold[1])
	# The pedals turn it on the spot; the faster it flies, the more it turns by banking instead.
	# With the yaw keys as well it is still one pair of pedals: together no harder than either alone (Gemini, 2026-12-23).
	var pedals := roll / (1.0 + absf(vf) / 15.0) + in_yaw
	if _yaw_fault != "double":
		pedals = clampf(pedals, -1.0, 1.0)
	if _yaw_fault == "half" and absf(roll) > 0.05 and absf(in_yaw) > 0.05:
		pedals *= 0.5
	if _yaw_fault == "weak":
		pedals /= 1.0 + absf(vf) / 15.0
	acc.y = pedals * float(yaw[0]) - w.y * float(yaw[1])
	if has_lost("tail_rotor"):
		acc.y += 4.0
	apply_torque(b * (acc * inertia * rotor_spin))


## A helicopter sat on its skids, not lifting (item 356; walaby, 2026-12-09: "when the
## helicopter is grounded, the ui containing the stats vibrates"). Its braked skid wheels and
## its skid solids both bear on the ground and fight: the body was told 0.13 m/s and 0.14 rad/s
## every step and crept some 2 cm/s, never asleep. Nearly still, on ground that is itself
## still (not a bus's roof, a boat), it is held still. A knock over SETTLE_BELOW gets through.
static var _yaw_fault := _yaw_fault_asked()     # (made faults, tools/heli_keys.gd: "double" the two turns added up and "half" half of them, K16; "weak" the yaw weaker the faster it flies, K14)
static func _yaw_fault_asked() -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--helikeys-break="):
			return a.get_slice("=", 1)
	return ""
const SETTLE_BELOW := 0.4         # m/s, and rad/s
var settle_parked := true         # (off: as before item 356, for tools/heli_still.gd --helistill-break)

func _settle_parked() -> void:
	var live := PhysicsServer3D.body_get_direct_state(get_rid())
	if live == null or not settle_parked or live.linear_velocity.length() > SETTLE_BELOW or live.angular_velocity.length() > SETTLE_BELOW:
		return
	for i in live.get_contact_count():
		if live.get_contact_collider_velocity_at_position(i).length() > 0.02:
			return
	for w in get_children():
		if w is VehicleWheel3D and w.is_in_contact():
			var under = w.get_contact_body()
			if under is RigidBody3D or under is CharacterBody3D or under is AnimatableBody3D:
				return
	live.linear_velocity = Vector3.ZERO
	live.angular_velocity = Vector3.ZERO


## Has this part come off? (See `lost`.)
func has_lost(part_name: String) -> bool:
	return lost != "" and ("," + lost + ",").contains("," + part_name + ",")


## An aircraft's moving parts, as everyone sees them: the propeller turning with the
## throttle, the elevator, ailerons and rudder following the controls.
## The weather on this car (WS8), on every machine, four times a second while it is driven: the
## wipers by the record's rain, `open` (W10: a roof or the land over it), and the spray from the wet,
## the open and its speed (worked out from how far it went since the last look, so the host's own
## car and a guest's glided copy agree). Parked, wrecked or drowned: no wipers, no spray, no ray.
## A boat and an aircraft throw none (a wake is a boat's; Part 7 leaves wind on an aircraft out).
## The wipers swing on any model with parts "wiper_l" and "wiper_r", from the shared clock.
func _weather_look(delta: float) -> void:
	if wipers > 0 and _wiper_parts == null and figure != null:
		_wiper_parts = []
		for part_name in ["wiper_l", "wiper_r"]:
			var p: Node3D = figure.parts.get(part_name) if figure.get("parts") is Dictionary else null
			if p != null:
				_wiper_parts.append([p, p.basis])
	if _wiper_parts is Array and not (_wiper_parts as Array).is_empty():
		var main: Node = get_tree().current_scene
		var t: float = main.radio.now() if main != null and main.get("radio") != null else Time.get_ticks_msec() / 1000.0
		var rate: float = [0.0, 0.7, 1.4][clampi(wipers, 0, 2)]           # sweeps a second, there and back
		for wp: Array in _wiper_parts:
			(wp[0] as Node3D).basis = wp[1] * Basis(Vector3.FORWARD, (0.5 - 0.5 * cos(t * rate * TAU)) * 1.4 if wipers > 0 else 0.0)
	_wx_look -= delta
	if _wx_look > 0.0:
		return
	var dt := 0.25 - _wx_look
	_wx_look = 0.25
	var going := (driver_id != 0 or autopilot) and not wrecked and not flooded
	if not going:
		wipers = 0
		spray = 0.0
		_wx_from = Vector3.INF
		return
	var main: Node = get_tree().current_scene
	var keeper: Node = main.get("weather_keeper") if main != null else null
	var rec: Dictionary = keeper.record if keeper != null and not (keeper.record as Dictionary).is_empty() else Weather.now()
	wipers = int(rec.get("wipers", 0))
	var speed := 0.0
	if _wx_from != Vector3.INF and dt > 0.0:
		speed = (global_position - _wx_from).length() / dt
	_wx_from = global_position
	var wet := float(rec.get("wet", 0.0))
	if wet <= 0.0 or not boat.is_empty() or not fly.is_empty():
		spray = 0.0
		return
	open = Weather.open_at(global_position, [get_rid()])
	spray = Weather.spray_for(wet, open, speed)


## The spinning blades' disc (item 269: a flat grey disc at a fifth drew as a pale smeared sheet
## over the whole view from the helicopter's seat). Clear in the middle of each sweep, with two
## faint dark streaks turning slowly (as a camera's shutter catches blades) and a thin tip ring,
## lit by the scene so it is dark at night. Closed and culled, so one face is drawn from any side.
static var _blur_shader: Shader = null
static func _blur_mat(rotor: bool, reach: float) -> ShaderMaterial:
	if _blur_shader == null:
		_blur_shader = Shader.new()
		_blur_shader.code = """shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, specular_disabled, shadows_disabled;
uniform vec3 tint = vec3(0.09, 0.09, 0.10);
uniform float blades = 2.0;
uniform float reach = 1.0;
uniform float strength = 0.22;
varying vec2 at;
void vertex() { at = VERTEX.xz; }
void fragment() {
	float r = length(at) / reach;
	float a = atan(at.y, at.x) - TIME * 1.7;
	float streak = pow(0.5 + 0.5 * cos(a * blades), 24.0);
	float body = 0.035 + streak * strength * smoothstep(0.08, 0.35, r);
	float tip = smoothstep(0.90, 0.96, r) * (1.0 - smoothstep(0.97, 1.0, r)) * 0.10;
	ALBEDO = tint;
	ROUGHNESS = 1.0;
	ALPHA = clamp((body + tip) * (1.0 - smoothstep(0.97, 1.0, r)), 0.0, 1.0);
}
"""
	var m := ShaderMaterial.new()
	m.shader = _blur_shader
	m.set_shader_parameter("blades", 2.0 if rotor else 3.0)
	m.set_shader_parameter("reach", maxf(reach, 0.1))
	return m


func _show_air(delta: float) -> void:
	var manned := (driver_id != 0 or autopilot) and not wrecked
	if fly.has("rotor"):
		manned = ((driver_id != 0 and engine_on) or autopilot) and not wrecked and not has_lost("rotor")
	var seen :=Vector3(in_throttle, in_pitch, in_steer) if (multiplayer.is_server() or predicting) else air_seen / 4.0
	if not manned:
		seen = Vector3.ZERO
	var full := 30.0 if fly.has("rotor") else 9.0 + 45.0 * maxf(seen.x, 0.0)       # (a rotor turns at one speed; the lever changes its bite)
	_prop_speed = move_toward(_prop_speed, full if manned else 0.0, delta * (12.0 if fly.has("rotor") else 20.0))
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
			"rotor":
				turn = Basis(Vector3.UP, _prop_angle)
			"tail_rotor":
				turn = Basis(Vector3.RIGHT, _prop_angle * 3.0)
			"elevator":
				turn = Basis(Vector3.RIGHT, seen.y * 0.4)              # nose up: its trailing edge rises
			"aileron_l":
				turn = Basis(Vector3.RIGHT, seen.z * 0.35)             # rolling left: the left one rises, the right one falls
			"aileron_r":
				turn = Basis(Vector3.RIGHT, -seen.z * 0.35)
			"rudder":
				turn = Basis(Vector3.UP, -seen.z * 0.4)                # turning left: its trailing edge swings left
		part.transform = Transform3D(rest.basis * turn, rest.origin)


## How far `p` is from getting in: from the vehicle's middle, or from its nearest entrance.
func reach_from(p: Vector3) -> float:
	var d := p.distance_to(global_position) if enter_reach <= 0.0 or entrances.is_empty() else INF
	for at in entrances:
		d = minf(d, p.distance_to(to_global(at)))
	return d if enter_reach <= 0.0 or d <= enter_reach else INF


## What the door nearest `p` is for: "drive" (the wheel), "ride" (a passenger seat only), or ""
## when the vehicle names no "drive_doors" (every door does both).
func door_role(p: Vector3) -> String:
	if drive_doors.is_empty() or entrances.is_empty():
		return ""
	var best := -1
	var best_d := INF
	for i in entrances.size():
		var d := p.distance_to(to_global(entrances[i]))
		if d < best_d:
			best = i
			best_d = d
	return "drive" if drive_doors.has(best) else "ride"


## Is taking it the theft of a police car (request_enter)?
func is_police_car() -> bool:
	return def_id.contains("police") or def_id.contains("cruiser")


@rpc("any_peer", "call_local", "reliable")
func request_enter() -> void:
	if multiplayer.is_server() and driver_id == 0 and seat_of(Net.sender()) < 0:
		if not _may_board(Net.sender()):
			return
		if home_place != "" and not _home_wheel(Net.sender()):
			return
		var was_driven := autopilot
		if autopilot and bool(Rules.get_value("base:drivers_put_out", true)):
			put_out_driver(Net.sender())          # the game was driving: there is someone in the seat
		autopilot = false                         # a player's now: nothing else clears it for a unit whose crew are on foot
		seat_left = false
		driver_id = Net.sender()
		# A guest's own car starts on the guest's machine from the speed and spin shared here (_set_predicting).
		# They were filled in only from the next physics step, and the guest can be told it is the driver
		# before that: its car then started from what the last guest's drive had left (a parked car lunged
		# off at the speed it was left at) or from nothing (a car taken while moving stopped dead).
		if driver_id > 1:
			if "--lag-break=speed" in OS.get_cmdline_user_args():      # (testing only: what was there is left, and kept for half a second: tools/lag.gd's "taken again" must FAIL)
				_speed_held = 30
			else:
				net_vel = linear_velocity
				net_spin = angular_velocity
		# A police car put on in passing (a unit's, a patrol's) is a player's once taken: no police unit's,
		# and kept where it is left when its square is put away (core/city.gd _stash).
		if is_police_car() and bool(get_meta("data", {}).get("transient", false)):
			set_meta("data", {"id": def_id, "xform": transform})
		# Item 640: a parked car is somebody's. Traffic and a crewed unit report their own theft
		# (ambient.gd, police.gd); here is the rest, and every police car: a patrol's, a unit's with its
		# crew aboard or on foot, a parked one. Whether anyone saw is the crime file's "seen".
		# Every player who has had the wheel: once one has, those riding in it are no witnesses when another takes it
		# (police.gd not_a_crime).
		var drove: Array = get_meta("drove", [])
		if not drove.has(driver_id):
			set_meta("drove", drove + [driver_id])
		if (not was_driven or is_police_car()) and home_place == "" and not has_meta("spawned_by") and int(get_meta("taken_by", -1)) != driver_id:
			set_meta("taken_by", driver_id)
			Hooks.emit("police_car_stolen" if is_police_car() else "vehicle_stolen", {"vehicle": self, "by": driver_id})
		if is_police_car():
			remove_from_group("patrols")      # (only now: the patrol it was is a witness to its own theft, above)
		# Taken over in the air (item 439), the rotor is turning already: the engine stays on at full
		# revs rather than falling while it runs up. On its skids it starts cold (tools/heli_keys.gd).
		if fly.has("rotor") and not wrecked and not has_lost("rotor") and leave_hold() > 0.0:
			engine_on = true
			rotor_spin = 1.0
		Hooks.emit("vehicle_entered", {"vehicle": self, "driver": driver_id})


static var _board_said := 0           # (ms) when a refusal was last printed: once a second, however many a guest sends

## Host: a guest gets in only from near it (the guest looks within 4 m, core/player.gd; the host's
## picture of the guest is a little behind, and a long vehicle's middle is far from its doors),
## and only if it is not already in another vehicle (one player at fifty wheels).
var reserved_for := 0  # host sets a peer id for a keyed car, -1 for unissued stock

func _may_board(peer: int) -> bool:
	if reserved_for != 0 and reserved_for != peer:
		return false
	if peer == multiplayer.get_unique_id() or Net.hole("board"):
		return true
	var main := get_tree().current_scene
	var body: Node3D = main.players.get_node_or_null(str(peer)) as Node3D if main != null and main.get("players") != null else null
	if body == null or not body.global_position.is_finite():
		return false
	var p := body.global_position
	var near := p.distance_to(global_position) <= 20.0
	for at in entrances:
		near = near or p.distance_to(to_global(at)) <= maxf(enter_reach, 4.0) + 10.0
	if not near:
		var door := INF
		for at in entrances:
			door = minf(door, p.distance_to(to_global(at)))
		if Time.get_ticks_msec() - _board_said >= 1000:
			_board_said = Time.get_ticks_msec()
			print("BOARD refused %d's request for %s: the host has them %.1f m from its middle%s" % [peer, name, p.distance_to(global_position),
				", %.1f m from its nearest entrance" % door if door < INF else ""])
		return false
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v != self and (int(v.driver_id) == peer or v.seat_of(peer) >= 0):
			return false
	return true


## A home that moves (H10): only its owner takes the wheel (core/home.gd: the network id of the
## owner, if they are in the game).
func _home_wheel(peer: int) -> bool:
	var homes = get_tree().current_scene.get("homes")
	return homes != null and int(homes.state_of(home_place)) == peer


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


## Are the roof lights flashing: the siren going, or the beacons on (a police unit at work, T8c)?
## A vehicle with no roof lights never is.
func flashing() -> bool:
	return not _lamps.is_empty() and (siren or beacons or beacons_always)


## At night (the lamps lit, core/daylight.gd) flashing roof lights throw their colour on the street
## around: one light, in the colour of whichever lamp is lit, at the lamps' beat. By day, or not
## flashing, none.
func _show_beacon(flashing: bool) -> void:
	var want := flashing and Daylight.lamps and _beacon_reach > 0.0
	if want and _beacon_light == null:
		_beacon_light = OmniLight3D.new()
		_beacon_light.omni_range = _beacon_reach
		_beacon_light.light_energy = 2.0
		_beacon_light.shadow_enabled = false
		_beacon_light.position = _lamps[0].position + Vector3.UP * 0.3
		add_child(_beacon_light)
	if _beacon_light == null:
		return
	_beacon_light.visible = want
	if want:
		var lit: int = int(Time.get_ticks_msec() / 220) % _lamps.size()
		_beacon_light.light_color = _lamps[lit].get_meta("colour", Color.WHITE)


## Is this vehicle's night glow showing (for the tests)?
func beacon_glowing() -> bool:
	return _beacon_light != null and _beacon_light.visible


## The driver switches the siren on or off (a vehicle that has one). Guests ask the host.
@rpc("any_peer", "call_local", "reliable")
func set_siren(on: bool) -> void:
	if multiplayer.is_server() and Net.sender() == driver_id and driver_id != 0 and siren_file != "":
		siren = on and not wrecked and not flooded


## Where the searchlight is to point (host): the thing it follows, or the ground "ahead" metres in
## front and below.
## --alive-break=beam: the beam follows nothing (tools/alive.gd searchlight must FAIL).
static var BEAM_BROKEN := OS.get_cmdline_user_args().has("--alive-break=beam")
func searchlight_aim_point() -> Vector3:
	if is_instance_valid(searchlight_follow) and searchlight_follow.is_inside_tree() and not BEAM_BROKEN:
		return searchlight_follow.global_position
	var fwd := Vector3(global_basis.z.x, 0.0, global_basis.z.z)
	fwd = fwd.normalized() if fwd.length() > 0.01 else Vector3.FORWARD
	return global_position + fwd * float(searchlight.get("ahead", 20.0)) + Vector3.DOWN * 30.0


## Is the searchlight lit: switched on, somebody flying, at night (the lamps lit), not wrecked.
func searchlight_lit() -> bool:
	return not searchlight.is_empty() and searchlight_on and (driver_id != 0 or autopilot) and Daylight.lamps and not wrecked and not flooded


## The way the beam points, in the world (for the tests); ZERO with no beam.
func searchlight_dir() -> Vector3:
	return -_spot.global_basis.z if _spot != null else Vector3.ZERO


func _show_searchlight(delta: float) -> void:
	var want := searchlight_lit()
	if want and _spot == null:
		_spot = SpotLight3D.new()
		var at: Array = searchlight.get("pos", [0, -1, 2])
		_spot.position = Vector3(float(at[0]), float(at[1]), float(at[2]))
		_spot.spot_range = float(searchlight.get("range", 90.0))
		_spot.spot_angle = float(searchlight.get("angle", 12.0))
		_spot.light_energy = float(searchlight.get("energy", 10.0))
		_spot.spot_attenuation = 0.4
		_spot.shadow_enabled = false
		add_child(_spot)
		_spot.global_basis = Basis.looking_at(Vector3.DOWN, Vector3.FORWARD)
	if _spot == null:
		return
	_spot.visible = want
	var to: Vector3 = searchlight_at - _spot.global_position
	if want and to.length() > 0.5:
		# It swings round to what it follows at its own pace ("turn", per second), not at once.
		var n := to.normalized()
		var goal := Basis.looking_at(n, Vector3.FORWARD if absf(n.y) > 0.98 else Vector3.UP)
		var now := _spot.global_basis.orthonormalized().get_rotation_quaternion()
		_spot.global_basis = Basis(now.slerp(goal.get_rotation_quaternion(), clampf(delta * float(searchlight.get("turn", 2.5)), 0.0, 1.0)))


## The driver switches the searchlight on or off. Guests ask the host.
@rpc("any_peer", "call_local", "reliable")
func set_searchlight(on: bool) -> void:
	if multiplayer.is_server() and Net.sender() == driver_id and driver_id != 0 and not searchlight.is_empty():
		searchlight_on = on


## The driver swaps the siren's tone (the horn pressed while it goes, core/car_sound.gd). It stays
## on the tone it was put on until the next press or the siren is switched off (item 298).
@rpc("any_peer", "call_local", "reliable")
func set_siren_tone(tone: int) -> void:
	if multiplayer.is_server() and Net.sender() == driver_id and driver_id != 0 and siren and siren_second != "":
		siren_tone = clampi(tone, 0, 1)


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


## A player asks for a passenger seat (the first free one, or the one asked for). Not
## somebody already in this vehicle, and not in a wreck.
@rpc("any_peer", "call_local", "reliable")
func request_ride(want: int = -1) -> void:
	var who := Net.sender()
	if not multiplayer.is_server() or who == driver_id or seat_of(who) >= 0 or wrecked or not _may_board(who):
		return
	var seat := want if want >= 0 and want < riders.size() and riders[want] == 0 else riders.find(0)
	if seat < 0:
		return
	var now := riders.duplicate()          # (a new array, so the change is seen and shared)
	now[seat] = who
	riders = now
	Hooks.emit("vehicle_boarded", {"vehicle": self, "rider": who, "seat": seat})


## A passenger gets out.
@rpc("any_peer", "call_local", "reliable")
func request_leave_seat() -> void:
	if multiplayer.is_server():
		drop_rider(Net.sender())


## A passenger moves over to the empty wheel (core/player.gd _no_way_out). One request, so a refusal
## (somebody else got there first, a home's own wheel) leaves them in the seat they had.
@rpc("any_peer", "call_local", "reliable")
func request_move_over() -> void:
	var who := Net.sender()
	if not multiplayer.is_server() or driver_id != 0 or autopilot or wrecked or flooded or seat_of(who) < 0 or not _may_board(who):
		return
	if home_place != "" and not _home_wheel(who):
		return
	drop_rider(who)
	request_enter()


## Host: a player is no longer in a passenger seat (got out, died, left the game).
func drop_rider(peer: int) -> void:
	var seat := seat_of(peer)
	if seat < 0:
		return
	var now := riders.duplicate()
	now[seat] = 0
	riders = now
	Hooks.emit("vehicle_left", {"vehicle": self, "rider": peer, "seat": seat})


## Getting out of an aircraft in the air (item 212; walaby, 2026-12-07: one key press put the
## pilot and a passenger out of a flying helicopter). Off the ground the use key must be held
## this many seconds, a mark filling meanwhile (core/player.gd _leave_step); on the ground, or
## in a vehicle that does not fly, a tap does it (0). From the file's "flight", both optional:
##   "leave_hold"    seconds the use key is held to get out in the air (1.0; 0: a tap, always)
##   "leave_height"  metres of air under every wheel or skid that count as flying (1.0)
## Each machine works it out for itself (a ray down from each wheel), the host's word not needed.
## A passenger stays seated when the pilot leaves: the aircraft falls or glides with them in it.
static var air_guard := true      # tests only (tools/airseat.gd, --airseat-break=hold): false is the old way, a tap gets out anywhere
func leave_hold() -> float:
	if not air_guard or fly.is_empty() or wrecked or flooded or not is_inside_tree():
		return 0.0
	var hold := float(fly.get("leave_hold", 1.0))
	if hold <= 0.0:
		return 0.0
	var clear := float(fly.get("leave_height", 1.0))
	var space := get_world_3d().direct_space_state
	var wheels := 0
	for wheel in get_children():
		if wheel is VehicleWheel3D:
			wheels += 1
			var w: VehicleWheel3D = wheel
			var q := PhysicsRayQueryParameters3D.create(w.global_position, w.global_position + Vector3.DOWN * (w.wheel_radius + w.wheel_rest_length + clear))
			q.exclude = [get_rid()]
			if space.intersect_ray(q):
				return 0.0
	if wheels == 0:
		var q := PhysicsRayQueryParameters3D.create(global_position, global_position + Vector3.DOWN * (2.0 + clear))
		q.exclude = [get_rid()]
		if space.intersect_ray(q):
			return 0.0
	return hold


## The helicopter's engine switch (item 240): the pilot's "engine" key asks; the host turns it
## on or off. Started, the rotor runs up over "spin_up" seconds and it lifts only at full revs;
## stopped in the air, the rotor runs down and it comes down (see _hover).
@rpc("any_peer", "call_local", "reliable")
func request_engine(on: bool) -> void:
	if multiplayer.is_server() and Net.sender() == driver_id and driver_id != 0 and fly.has("rotor") and not wrecked:
		engine_on = on


@rpc("any_peer", "call_local", "reliable")
func request_exit() -> void:
	if multiplayer.is_server() and Net.sender() == driver_id:
		Hooks.emit("vehicle_exited", {"vehicle": self, "driver": driver_id})
		clear_driver()


## The driver's controls for this step. Call it every physics step while driving (the
## player does; a script driving for a player can). On the host it acts at once. On a
## guest it is numbered and sent to the host, and drives the guest's own copy meanwhile.
func drive(throttle: float, steer: float, braking: float, pitch: float = 0.0, hand: float = 0.0, yaw: float = 0.0) -> void:
	if multiplayer.is_server():
		drive_input(throttle, steer, braking, 0, pitch, hand, yaw if yaw_sent else 0.0)
		return
	_want_hand = clampf(hand, 0.0, 1.0)
	_want = Vector3(clampf(throttle, -1.0, 1.0), clampf(steer, -1.0, 1.0), clampf(braking, 0.0, 1.0))
	_want_pitch = clampf(pitch, -1.0, 1.0)
	_want_yaw = clampf(yaw, -1.0, 1.0)
	_want_fresh = true


@rpc("any_peer", "call_local", "unreliable_ordered")
func drive_input(throttle: float, steer: float, braking: float, seq: int = 0, pitch: float = 0.0, hand: float = 0.0, yaw: float = 0.0) -> void:
	if multiplayer.is_server() and Net.sender() == driver_id:
		if Net.hole("drive"):          # (clampf lets a NaN through: the old way, for --troll-break=drive)
			in_throttle = clampf(throttle, -1.0, 1.0)
			in_steer = clampf(steer, -1.0, 1.0)
			in_brake = clampf(braking, 0.0, 1.0)
			in_pitch = clampf(pitch, -1.0, 1.0)
			in_hand = clampf(hand, 0.0, 1.0)
			in_yaw = clampf(yaw, -1.0, 1.0)
			_in_seq = seq
			return
		var c := [seq, Net.control(throttle, -1.0, 1.0), Net.control(steer, -1.0, 1.0), Net.control(braking, 0.0, 1.0, 1.0),      # (a NaN brake reads as the brake on)
			Net.control(pitch, -1.0, 1.0), Net.control(hand, 0.0, 1.0), Net.control(yaw, -1.0, 1.0)]
		if driver_id == 1:                 # the host's own player: nothing to wait for
			_use_controls(c)
			return
		if _waiting_of != driver_id:
			_waiting.clear()               # (what the last driver sent and never used)
			_held_steps = 0
			_waiting_of = driver_id
		_waiting.append(c)
		_heard = driver_id > 1
		_silent_for = 0.0
		if _waiting.size() > (1 if latest_only else WAIT_MOST * 4):      # (a flood)
			_waiting.pop_front()


## Host, each step of a car a guest drives: the next of its controls. None there (they are late, or
## lost): the last ones hold, as a foot stays where it is, and when the late ones come as many of
## them are passed over as there were steps run without them. So the host's car has always run as many
## steps as the guest's had at the same controls, and the two agree.
func _next_controls() -> void:
	if _waiting_of != driver_id or _waiting.is_empty():
		_held_steps += 1
		return
	while _waiting.size() > 1 and (_held_steps > 0 or _waiting.size() > WAIT_MOST):
		_waiting.pop_front()
		_held_steps -= 1
	_held_steps = 0
	var c: Array = _waiting.pop_front()
	_waited_least = mini(_waited_least, _waiting.size())
	_wait_look += 1
	if _wait_look >= LOOK_WAIT:
		for i in (_waited_least - 1 if linear_velocity.length() < 1.0 else mini(_waited_least - 1, 1)):      # (all at once with the car standing, where nobody can see it)
			c = _waiting.pop_front()
		_wait_look = 0
		_waited_least = _waiting.size()
	_use_controls(c)


func _use_controls(c: Array) -> void:
	_in_seq = c[0]
	in_throttle = c[1]
	in_steer = c[2]
	in_brake = c[3]
	in_pitch = c[4]
	in_hand = c[5]
	in_yaw = c[6]


## A guest's machine, every physics step: send the controls, and if this is the car its
## own player is driving, simulate it here and keep it agreeing with the host.
func _guest_step(delta: float) -> void:
	var now := Time.get_ticks_msec()
	var mine: bool = driver_id == multiplayer.get_unique_id() and driver_id != 0 and not wrecked and not flooded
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
			_outbox.append([now + Net.lag * 500.0, [_want.x, _want.y, _want.z, _seq, _want_pitch, _want_hand, _want_yaw if yaw_sent else 0.0]])
	while not _outbox.is_empty() and _outbox[0][0] <= now:
		var sent: Array = _outbox.pop_front()[1]
		rpc_id(1, "drive_input", sent[0], sent[1], sent[2], sent[3], sent[4], sent[5], sent[6])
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
	in_hand = _want_hand
	_pedals()
	_hand(delta)
	steering = move_toward(steering - _kerb_given, _steer_want(delta) * _steer_limit(), _steer_rate(delta))
	_kerb_kick(delta)
	if not bike.is_empty():
		in_pitch = _want_pitch           # (the wheelie key: see _wheelie)
		_balance()
	if not tank.is_empty():
		_tracks(delta)
	if not fly.is_empty():
		in_pitch = _want_pitch
		in_yaw = _want_yaw
		engine_force = 0.0
		brake = maxf(in_brake, -in_throttle) * brake_power
		_fly(maxf(in_throttle, 0.0), in_pitch, in_steer)
	if not boat.is_empty():
		_float(in_throttle if in_brake <= 0.0 else -in_brake, in_steer, delta)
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
	# A step this machine has not run yet, reply after reply: it stood still and ran fewer steps than
	# the host did meanwhile, so the usual gap is not the usual one any more. (Left to the count above,
	# that took most of a second, and a machine that stopped again before then was never put right: its
	# car ended 4 to 8 m from the host's.)
	_ahead = _ahead + 1 if not _history.is_empty() and wanted > int(_history[-1][0]) else 0
	if _ahead >= AHEAD_MOST and not slow_gap:
		_ahead = 0
		_gap = told[5] - told[0]
		_lead = [_gap]
		wanted = told[5]
		predict_stats["gaps"] = int(predict_stats.get("gaps", 0)) + 1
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
	_ahead = 0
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


## Nobody driving it: put to sleep once it has stood still on its wheels for REST_STEPS steps (REST_STEPS
## above). Not a boat or an aircraft (the water and the air still hold them), nor one on fire.
func _rest_or_not() -> void:
	if rest_off or sleeping or freeze or not boat.is_empty() or not fly.is_empty() or fire == 1:
		_rest = 0
		return
	var on := false
	for w in _rear + _steered:
		on = on or (w is VehicleWheel3D and w.is_in_contact())
	if not on or _bumped > 0 or _touch_from != null or linear_velocity.length() > REST_SPEED or angular_velocity.length() > REST_SPEED:
		_rest = 0
		return
	_rest += 1
	if _rest >= REST_STEPS:
		_rest = 0
		linear_velocity = Vector3.ZERO
		angular_velocity = Vector3.ZERO
		sleeping = true


## Does it have one? (Not an aircraft or a tank: Space is their brakes.)
func has_handbrake() -> bool:
	return not handbrake.is_empty() and not _rear.is_empty() and fly.is_empty() and tank.is_empty()


## The handbrake, every physics step after the foot brake is set (on the host, and on a guest
## for the car it drives): the back wheels are braked and their tyres let go, so with the
## wheel turned the tail swings out. The grip comes back over a moment once it is let go.
## Then every share of the tyres' grip at once (_grip_share).
func _hand(delta: float) -> void:
	_wet_ask()
	if not has_handbrake():
		_grip_share()
		return
	var want := clampf(in_hand, 0.0, 1.0)
	hand_seen = want if want >= hand_seen else move_toward(hand_seen, want, float(handbrake["release"]) * delta)
	_grip_share()
	_drift(delta)
	if want > 0.0:
		var eased := 1.0
		if drifting:
			eased -= float(handbrake["drift"].get("throttle", 0.0)) * clampf(in_throttle, 0.0, 1.0)
		for w: VehicleWheel3D in _rear:
			w.brake = maxf(w.brake, want * float(handbrake["force"]) * eased)


## The drift ("drift" in the handbrake, above), every physics step from _hand. The slip is the angle
## from the car's path to its nose; counter-steer is the front wheels turned back towards the path.
## With counter-steer the body's turning is brought to the path's own turning plus whatever brings
## the tail to the angle the counter-steer asks for, and the path is turned after the nose, its
## speed kept. Not on a bike (it leans instead).
func _drift(delta: float) -> void:
	var d: Dictionary = handbrake.get("drift", {})
	var v := linear_velocity * Vector3(1, 0, 1)
	var fwd := global_basis.z * Vector3(1, 0, 1)
	if d.is_empty() or not bike.is_empty() or delta <= 0.0 or v.length() < float(d["min_speed"]) or fwd.length() < 0.5:
		drifting = false
		_drift_path = Vector3.ZERO
		return
	var slip := v.signed_angle_to(fwd, Vector3.UP)
	var path_turn := 0.0 if _drift_path == Vector3.ZERO else _drift_path.signed_angle_to(v, Vector3.UP) / delta
	var was := _drift_path
	_drift_path = v
	var from := deg_to_rad(float(d["from"]))
	if absf(slip) > from and hand_seen > 0.0:
		drifting = true
	elif absf(slip) < from * 0.5:
		drifting = false
	if was != Vector3.ZERO and was.length() - v.length() > 25.0 * delta:
		drifting = false              # it hit something (no tyre stops it that fast): the drift is over, its speed not given back
	if not drifting or absf(slip) > deg_to_rad(float(d["lost"])):
		return
	var counter := clampf(-steering / maxf(max_steer, 0.01) * signf(slip), 0.0, 1.0)
	# Only after a real handbrake breakaway. Give keyboard drivers a little of
	# the catch between full lock and the opposite key, then unwind on release.
	var assist := clampf(float(d.get("assist", 0.0)), 0.0, 1.0)
	if assist > 0.0 and in_throttle > 0.0 and v.dot(fwd) > 0.0 and global_basis.y.y > 0.8:
		var into := clampf(steering * signf(slip) / maxf(max_steer, 0.01), 0.0, 1.0)
		var power := smoothstep(0.32, 0.66, in_throttle)
		var catch := lerpf(1.0, assist, maxf(into, hand_seen))
		counter = maxf(counter, catch * power)
	if counter <= 0.0:
		return
	var aim := signf(slip) * deg_to_rad(float(d["angle"])) * (1.0 - counter)
	var want_turn := path_turn + (aim - slip) * float(d["settle"])
	var av := angular_velocity
	av.y = move_toward(av.y, want_turn, float(d["catch"]) * minf(1.0, counter * 3.0) * delta)
	angular_velocity = av
	var turn := signf(slip) * minf(absf(slip), counter * float(d["carry"]) * delta)
	var path := v.rotated(Vector3.UP, turn)
	if was != Vector3.ZERO:
		path = path.normalized() * maxf(path.length(), was.length() - float(d["scrub"]) * delta)
	linear_velocity = Vector3(path.x, linear_velocity.y, path.z)
	_drift_path = path


## The wet's share of grip now: 1 dry or under a roof, wet_grip on open road wet through.
func wet_share() -> float:
	return 1.0 - (1.0 - wet_grip) * wet_open


## Every share of the tyres' grip at once, each physics step after the brake is set: the wet's on
## all four, times the handbrake's on the back two. A bare hub stays 0.5. And the brake is cut to
## what the wet tyres can hold (see wet_grip). A grip by surface, if somebody wants slippery grass,
## is one more share here.
func _grip_share() -> void:
	var wet := wet_share()
	var hand := lerpf(1.0, float(handbrake["grip"]), hand_seen) if has_handbrake() else 1.0
	for w: VehicleWheel3D in _steered:
		w.wheel_friction_slip = float(w.get_meta("grip", 2.6)) * (1.0 if w.has_meta("bare") else wet * tyres)
	for w: VehicleWheel3D in _rear:
		w.wheel_friction_slip = float(w.get_meta("grip", 2.6)) * hand * (1.0 if w.has_meta("bare") else wet * tyres)
	if wet < 1.0:
		brake = minf(brake, brake_power * wet)


## How wet it is here, four times a second while somebody drives it (or the traffic does): the
## shared sum (Weather.wet_now, the same on every machine at the same hour) times whether the sky
## is overhead. Nobody driving: kept as it was.
func _wet_ask() -> void:
	_wet_in -= 1
	if _wet_in > 0:
		return
	_wet_in = 15
	if driver_id == 0 and not autopilot:
		return
	if not multiplayer.is_server() and not wet_on_guest:
		wet_open = 0.0
		return
	var wet := Weather.wet_now()
	wet_open = 0.0 if wet <= 0.0 else wet * Weather.open_at(global_position, [get_rid()])


## On a guest every other body is a puppet of the host's and cannot be pushed, so the
## guest's own car would stop dead against a pedestrian or a crate that the host's car
## knocks flying. It drives through those instead: people, other players, light props.
## People on foot in its way (P54; mods/base/rules/dodging.json). Ten times a second on the
## host, for anything not driven by the game (traffic keeps to its lanes and stops for people:
## mods/base/scripts/ambient.gd): whoever stands where it will be within "look_secs", near
## enough its line (its half width, or the file's "dodge_wide" for wings, and "margin"; up and
## down as well, so a plane at head height counts and one well over the roofs does not), gets
## out of the way sideways (core/npc.gd see_coming: by what they can see or hear of it, item 655,
## then one dive, core/npc.gd dodge). A helicopter's rotor, turning with somebody
## (or the game) at the controls, sends whoever is under it and less than "wash_high" below it
## away from the spot under it ("wash_radius"). `vel` is its velocity (a tool gives one).
var dodge_wide := -1.0            # "dodge_wide": metres either side of its line it sweeps (wings, a rotor); -1: half its body's width
var sent_aside := 0               # host, for tests: walkers this vehicle has sent out of its way
var washed := 0                   # host, for tests: and from under its rotor

const LONG_BODY := 8.0            # metres: a body this long (the bus) warns people at a walking pace
func warn_walkers(vel: Vector3) -> void:
	if wrecked and vel.length() < 1.0:
		return
	var conf: Dictionary = Mods.rules.get("base:dodging", {})
	if conf.is_empty() or not bool(Rules.get_value("base:dodging", true)):
		return
	var speed := vel.length()
	var rotor := fly.has("rotor") and (driver_id != 0 or autopilot) and not wrecked and not flooded and not has_lost("rotor")
	var from_speed := float(conf.get("from", 5.0))
	if body_size.z > LONG_BODY:
		from_speed = minf(from_speed, 1.0)         # (a bus's long flank meets people at a crawl, item 491)
	if speed < from_speed and not rotor:
		return
	var dir := vel / speed if speed > 0.01 else Vector3.ZERO
	var reach := speed * float(conf.get("look_secs", 1.6)) + body_size.z * 0.5
	var wide := (dodge_wide if dodge_wide >= 0.0 else body_size.x * 0.5) + float(conf.get("margin", 1.2))
	var tall := body_size.y * 0.5 + float(conf.get("high", 1.8))
	var wash_r := float(conf.get("wash_radius", 9.0)) if rotor else 0.0
	var wash_h := float(conf.get("wash_high", 9.0))
	var secs := float(conf.get("dodge_secs", 1.4))
	var far := maxf(reach + wide, wash_r) + 2.0
	var heard := -1                                   # (worked out once, for the first one in its way)
	for n in get_tree().get_nodes_in_group("npcs"):
		if not n.has_method("dodge") or n.dead or n.knocked > 0.0:
			continue
		var r: Vector3 = n.global_position - global_position
		if r.length() > far:
			continue
		if dir != Vector3.ZERO and speed >= from_speed:
			var along: float = r.dot(dir)
			if along > -body_size.z * 0.25 and along < reach:
				var off: Vector3 = r - dir * along               # from its line to them
				var side := Vector3(off.x, 0.0, off.z)
				if side.length() < wide and absf(off.y) < tall:
					if side.length() < 0.3:                      # dead on the line: off to its right, or the way they face
						side = Vector3(dir.z, 0.0, -dir.x) if Vector3(dir.x, 0.0, dir.z).length() > 0.1 else n.global_basis.x
					var was: int = n.dodges
					if n.has_method("see_coming"):
						if heard == -1:
							heard = 1 if _heard_coming(conf) else 0
						n.see_coming(side, global_position, maxf(along - body_size.z * 0.5, 0.0) / speed, heard == 1, conf)
					else:
						n.dodge(side, secs)
					if n.dodges > was:
						sent_aside += 1
					continue
		if wash_r > 0.0:
			var below: float = -r.y
			var flat := Vector3(r.x, 0.0, r.z)
			if below > -1.0 and below < wash_h and flat.length() < wash_r:
				var was2: int = n.dodges
				n.dodge(flat if flat.length() > 0.3 else Vector3.RIGHT, secs)
				if n.dodges > was2:
					washed += 1


## Can somebody in its way hear it coming, whichever way they face (item 655)? Its horn, its siren,
## or its tyres skidding: a wheel on the ground with less grip left than "skid_grip" (VehicleWheel3D
## skid info, 1 full grip, 0 none) above "skid_from" m/s. Read off the body on the host, never off
## core/car_sound.gd, which is each machine's own and only the nearest cars'.
func _heard_coming(conf: Dictionary) -> bool:
	if horn or siren:
		return true
	if linear_velocity.length() < float(conf.get("skid_from", 3.0)):
		return false
	var grip := float(conf.get("skid_grip", 0.5))
	for w in get_children():
		if w is VehicleWheel3D and w.is_in_contact() and w.get_skidinfo() < grip:
			return true
	return false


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
	engine_on = false
	_let_go_controls()
	_waiting_of = 0                   # (whose controls it waited for: nobody's now, and not kept under a leaver's number)


## Host: a guest at the wheel sends its controls every step. When none has come for this many seconds of the
## game (their program died, their network went), they are taken as let go: the link itself takes 5 to 30 s to
## be given up, and a car with the last throttle still pressed drove on without them all that while. The wheel
## stays theirs, and their next word is obeyed. (tools/rejoin.gd; --rejoin-break=silent: kept pressed, as before.)
const SILENT_FOR := 1.5
var _silent_for := 0.0
var _heard := false                   # a word has come from the guest now at the wheel (a test's made-up driver sends none)

func _let_go_controls() -> void:
	_heard = false
	_silent_for = 0.0
	horn = false
	in_throttle = 0.0
	in_steer = 0.0
	in_brake = 0.0
	in_pitch = 0.0
	in_hand = 0.0
	in_yaw = 0.0
	_waiting.clear()


static func _v3(a, fallback: Vector3) -> Vector3:
	if a is Array and a.size() >= 3:
		return Vector3(a[0], a[1], a[2])
	return fallback


## Who sits where: [[peer, seat point in the vehicle's own space], ...] for the driver and
## every passenger seat taken (the seat point is on the waist line; see "driver" and
## "passengers" above). Used to find who is behind a door a round came through.
func seated() -> Array:
	var out: Array = []
	if driver_id > 0:
		out.append([driver_id, _v3(_driver_def.get("seat"), Vector3(0.38, 0.95, 0.3))])
	for i in mini(riders.size(), seats.size()):
		if riders[i] > 0:
			out.append([int(riders[i]), seats[i]])
	return out
