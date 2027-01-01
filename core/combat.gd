extends Node
## Health, damage and weapons. One of these lives in the game on every machine;
## only the host decides who gets hurt.
##
## A weapon is a data file in a mod's weapons/ folder:
##     { "name": "Pistol", "slot": 2, "kind": "hitscan", "damage": 25, "range": 80,
##       "rate": 3.5, "spread": 0.6, "pellets": 1, "push": 250, "auto": false,
##       "sound": "sounds/pistol.wav", "size": [0.07, 0.14, 0.3], "color": "#2a2a2e",
##       "model": "models/pistol.glb", "muzzle": [0, 0.078, 0.17], "pose": "aim", "view": [0.2, -0.19, -0.42] }
##   kind     "hitscan" (a gun), "flame" (a short cone, one burn per body per pulse),
##            "melee" (no tracer, short reach) or "launcher" (throws a shell
##            that bursts where it lands: see below)
##   rate     shots per second        spread   degrees        pellets  rays per shot
##   push     how hard a hit shoves a loose object            auto     hold to keep firing
##   sound    an audio file inside the same mod (.wav, .ogg or .mp3). Swap the file to change it.
##   model    what it looks like in the hand: a .glb inside the same mod, its zero at the grip and its
##            muzzle along +Z (see art/weapons.py). muzzle: where shots leave it. pose: how the body
##            holds it (a pose in the figure file). view: where it sits in the first-person view.
##            Without a model it is a box of "size" and "color". (core/player.gd shows it.)
##   kick     how hard it kicks in the hand when fired (1 is the pistol). strike_pose: a pose the
##            body takes for a moment each time it is used (a punch). strike_time, strike_hands and
##            view_hands (fists in the first-person view): see core/player.gd, _show_weapon.
##   A "melee" weapon can have moves. Each is a dictionary of what differs from the plain blow:
##            "pose" (default strike_pose), "flip" (the other hand), "time" (seconds in the pose),
##            "damage" and "push" (multipliers), "floors": true (puts down even someone who is
##            standing up to blows), "wait" (seconds before the next blow, instead of 1 / rate).
##     "combo": [ {}, {"flip": true}, {"pose": "kick", "damage": 1.8, "floors": true} ], "combo_window": 0.9
##            blows thrown within the window of each other step through the list and round again
##     "running": { "speed": 6.5, ... }   the blow thrown while moving at least this fast
##     "ground": { ... }                  the blow that lands on someone lying down
##     "behind": { "arc": 110, "damage": 20, ... }
##            the blow that lands on the back of someone who is neither angry nor frightened:
##            from within this arc behind them (a quiet kill with a knife)
##     "block": { "takes": 0.25, "arc": 120, "pose": "block", "open": 0.35 }
##            with the guard up (the "block" stance, see core/player.gd) a melee blow from within
##            the arc ahead does this share of its harm; the guard is open for "open" seconds
##            after a blow of one's own.
##   bleeds   { "rate": 2.0, "time": 8.0 }: whoever it hits goes on losing this much health a
##            second for this long (a cut). A new cut starts the time again; it does not add up.
##            A blow taken on the guard does not cut.
##   wounds   what a gun's rounds do to a person (players and pedestrians; not cars):
##            { "severs": false, "pierce": 0.2, "keeps": 0.6 }                         (the pistol)
##            { "severs_within": 6, "opens": true, "opens_within": 4, "falloff": [6, 30, 0.4] }  (the shotgun)
##     severs        false: never takes a part off, however much a part has taken
##     severs_within metres: takes parts off only this close (a shotgun far off only hurts)
##     pierce        metres of body a round gets through: if there is less of the person than
##                   this on its line (a thigh, an arm) it comes out the far side and goes on
##                   into what is behind with "keeps" of its harm; if more (the trunk, the
##                   head) it lodges. 0 or none: it always stops in the first body.
##     opens         true: one blow (all the pellets of one blast) of the part's "opens.at"
##                   or more lays a part open that has "opens" in the figure file (the torso);
##                   opens_within: only this close. See core/figure.gd, hit_part.
##     falloff       [full to, least from, least]: the harm left with distance, in metres
##            Each wound (a hole in, out or lodged; a part opened; a body blown apart) is the
##            "wound" event, and is told to every machine and kept on the figure (figure.wounds,
##            figure.opened, figure.pulped) for the art to draw.
##   throw    the most speed (metres a second) one use may give a loose thing or a person: "push"
##            is cut down to the thing's weight times this. With it a huge push throws a bin and a
##            car at the same speed instead of sending the bin into orbit (the power fist).
##            lift: how much of the shove goes upwards (0.4: thrown up and away). puff: the size
##            of the dust where a blow lands. floors: true makes every blow of it put people down.
##   charge   { "time": 1.2, "tap": 0.15, "damage": 1.5, "push": 2.0, "throw": 1.8, "wait": 1.4,
##              "sound": "sounds/hum.wav", "pitch": [0.6, 1.8], "pose": "wind_up",
##              "view": { "turn": [0, 0, 0], "move": [0.05, -0.05, 0.25], "shake": 0.01 } }
##            a hand weapon that is wound up: the button held, the blow made when it is let go. Held no
##            longer than "tap" seconds it is the plain blow; from there it grows over "time" seconds to
##            "damage", "push" and "throw" times the plain one, and waits there. "wait": seconds before the
##            next blow after a full one (none: as ever). The sound goes up in pitch as it builds, for
##            everyone; the pose is the body's while it does, and "view" is the first-person model's. The
##            host times it, from when it hears the button go down to when it hears it let go.
##   A "launcher" throws a shell instead of casting a ray:
##     "speed": 45        metres a second as it leaves. It falls as everything falls ("drop": 1 is
##                        the world's gravity, 0 flies straight). It is thrown so that its arc
##                        passes through the point under the crosshair, when that is in reach.
##     "loft": 15         the most (degrees) the shell is lifted above the straight line to that
##                        point to come down on it. A point further off than that reaches is
##                        fired at harder: just fast enough to land on it, up to half as fast again
##                        as "speed". The point is never further than the weapon's "range"
##     "fuse": 5          seconds after which it bursts in the air if it has hit nothing
##     "shell": "models/grenade.glb"     what flies (its nose along +Z); without it, a small ball
##     "blast": { "radius": 7, "damage": 150, "push": 12000, "throw": 15, "lift": 0.5,
##                "sound": "sounds/explosion.wav", "loudness": 45, "noise": 120 }
##                        what a burst does: everything inside the radius that a wall does not
##                        shelter is hurt and thrown, most at the middle and nothing at the edge
##                        ("push" and "throw" as above); the bang; how far people hear it.
##                "pulps_within": 1.2, "tears_within": 3.5, "fling": 10
##                        a person whose body (feet to head) is this close to the burst is blown
##                        apart: every part that can come off does, flung at about "fling" m/s,
##                        the trunk is laid open, and each part the figure file lets break
##                        ("breaks", the torso and hips) breaks into chunks. Further than
##                        "tears_within", nothing comes off: they are only hurt and thrown.
##                "opens_within": 2
##                        closer than this (and not blown apart), each part of the trunk with
##                        "opens" in the figure file (the torso, the hips) is laid open if the
##                        burst's harm to that body reaches the part's "opens" "at"
##                        (explode() also takes "skip": a body the burst leaves alone.)
##                "people": { "radius": 12, "damage": 200 }
##                        optional: what the burst does to a person (a player or someone on
##                        foot), in place of "damage" and (when longer) "radius", so that a big burst can
##                        hurt people further off than it hurts cars, without killing them.
##                        A car's own burst carries one (rules/vehicle_fire.json, "blast").
##   bare_hands  true on one weapon: it is what a player with nothing in their hands does on
##            left mouse when there is nothing to pick up there (a punch). The first one in
##            slot order counts; with none, empty hands only pick things up. It is not in
##            the list of weapons one picks (`order`): "Hands" is that choice.
##   stays_up    (with bare_hands) seconds the fists stay up after a blow or a guard: while
##            they are up, a click punches even at something that could be picked up.
##
## Rules: base:weapons (on/off), base:damage (multiplier), base:player_health, base:respawn_time.
##
## For script mods (host only), through get_tree().current_scene.combat:
##     combat.damage(thing, amount, by_peer)   hurt a player, pedestrian, vehicle or prop
##     combat.heal(peer)                       back to full health
##     combat.health_of(peer)                  works on every machine
## Anything with a  hurt(amount, by, info)  function can be damaged.
## Events: weapon_fired {by, weapon, hits, from, move, ends (a gun's: where each ray ended), number}, player_hurt {id, by, amount, health},
## player_killed {id, by, weapon}, player_respawned {id}, player_run_over {id, by, vehicle, speed},
## npc_hurt, npc_killed, npc_scared, vehicle_wrecked.
## The player who is hurt is told so on their own machine, with where it came from, and sees
## and hears it there (core/hurt_view.gd). For harm of your own, say where it came from:
##     combat.damage(player, 10, 0, {"from": position})
## Everyone sees and hears a person being hit: the body flinches away from the blow and
## makes its "hurt" sound, on every machine (the figure's "flinch" and "voice"; event
## hit_seen). Bleeding does neither.
##     combat.shoot(weapon_id, from, aim, by, exclude)   fire a weapon from anywhere
##     combat.explode(at, {"radius": 7, "damage": 150}, by_peer, weapon_id)
##                        a burst anywhere (host only). What is left out of the dictionary is taken
##                        from the weapon named, or from the first weapon that has a "blast".
##                        Event: explosion {at, radius, by, weapon, hurt}.
##
## Combat and free hands (core/player.gd says what the player sees; rule base:hands_mode; the
## numbers are "hands" in movement/on_foot.json). The host keeps each player's mode: what they
## asked for (request_hands), and combat forced until a time by a blow or a shot from anybody
## ("hit" seconds) or a police chase ("chase" seconds, counted from the last moment they were
## wanted). It shares "hands" {peer: 0 free, 1 combat, 2 combat forced}. A guest's shot asked for
## with free hands is refused; pull_trigger() on a player's own machine draws first, so a script
## that fires for its player works in either mode. fire() and shoot() themselves are not held
## back by the mode: they are for scripts and the host's own people.
##     combat.armed_of(peer)          in combat (host: its record; elsewhere: what it shared)
##     combat.force_combat(peer, seconds)      host: combat for at least that long
## Event: hands_forced {id, seconds, why} on the host.

const Player := preload("res://core/player.gd")
const Prop := preload("res://core/prop.gd")
const Look := preload("res://core/look.gd")
const Movement := preload("res://core/movement.gd")
const Ui := preload("res://core/ui.gd")
const Controls := preload("res://core/controls.gd")
const Options := preload("res://core/options.gd")

var main: Node
var weapons: Dictionary = {}       # "mod:name" -> weapon data
var order: Array = []              # weapon ids in the order of their number keys (2 and up; not the bare_hands one)
var bare := ""                     # the weapon empty hands use (the one marked "bare_hands"), or ""
var health: Dictionary = {}        # peer id -> health (the host's copy is the real one)
var stats := {"shots": 0, "hits": 0, "seen": 0, "own_at_once": 0, "own_echoes": 0, "own_late": 0, "own_unanswered": 0}
var struck := {"told": 0, "found": 0, "flinched": 0, "voiced": 0}    # hits this machine was told of; whose body it found; what it showed
var last_struck: Dictionary = {}   # the last of them: {id, entity, amount, way, known, found, flinched, voiced}
var _struck_due: Dictionary = {}   # host: a body hit this tick -> {node, amount, from, weight}
var last_own_shown := 0            # when this machine last showed a shot of its own player's (ms), for the tests
var last_own_shot := {}             # a guest's last shot of its own, as it showed it: {number, from, ends, steady} (for the tests)
var _mine: Dictionary = {}         # guest: shots of its own it has already shown (their numbers), so the host's word of them is not shown twice
var _later: Array = []             # testing a slow network (Net.lag): [when (ms), what to do]
var shells: Array = []             # shells in the air, as this machine sees them: {weapon, at, vel, by, age, fuse, drop, exclude, node}. The host's are the ones that burst.
var wound_stats := {"through": 0, "in": 0, "out": 0, "lodged": 0, "opened": 0, "pulped": 0}     # host: wounds made, by kind ("through": rounds that came out the far side of someone)
var door_stats := {"through": 0, "inside": 0, "stopped": 0, "last": 0}     # host: rounds into a vehicle with "doors": into someone seated, stopped inside, stopped in the bodywork; who took the last
var wounds_seen := 0              # wounds this machine was told of (_wounded)
var wounds_kept := 0               # ...and how many of them it found the body and part for, and kept on the figure
var blasts := {"count": 0, "hurt": 0, "seen": 0, "last": Vector3.ZERO, "thrown": 0}     # bursts the host made and how many things they hurt; bursts this machine showed, and where the last was; things a weapon with "throw" threw

const RUN_OVER_FROM := 4.0         # a car faster than this (m/s) hurts a player it hits
const RUN_OVER_DAMAGE := 6.0       # health lost per m/s above that

var lost: Dictionary = {}          # peer id -> [part names cut off]. Shared with everyone as "lost".
var _dead: Dictionary = {}         # peer id -> the soonest time they may come back
var _asked: Dictionary = {}        # peer id -> true: dead, and has clicked to come back (base:respawn_on_click)
var _wear: Dictionary = {}         # peer id -> {part: damage taken}
const BodyHealth := preload("res://core/body_health.gd")
var bodies: Dictionary = {}        # host: peer id -> pain, wound bleeding, blood lost, downed (core/body_health.gd, item 319)
var _caps_sent: Dictionary = {}    # host: the last "body" shared (peer -> [pace share, hands share, downed])
var helps := 0                     # host: players helped up by another (for the checks)
var _bleed: Dictionary = {}        # peer id -> health lost per second
var _wounds: Dictionary = {}       # ...and what of it comes from which wound, and whose that is (BodyHealth.wound)
var _bled_by: Dictionary = {}      # peer id -> who to blame if they bleed out
var _bleed_wait := 0.0
var _cuts: Dictionary = {}         # peer id -> [health lost per second, the time it stops, who did it]: a cut from a weapon that "bleeds"
var _last_hurt: Dictionary = {}    # host: peer id -> when harm last stopped their health coming back (rules/health_regen.json)
var regen := {"ticks": 0, "given": 0.0, "held_bleeding": 0}    # host: half-second steps that gave health back, how much in all, and steps a lost limb's bleed held back
var blocks := {"taken": 0, "last": 0.0}          # host: melee blows a guard took the worst of, and what the last one still cost
var last_move: Dictionary = {}                 # player -> the name of the last melee move they made, as this machine worked it out ("c0", "running", "ground", "")
var _combo: Dictionary = {}                    # player -> [weapon, the step of its "combo" last thrown, when]
var _open_until: Dictionary = {}               # host: player -> until when a blow of their own leaves their guard open
var falls := {"taken": 0, "speed": 0.0, "harm": 0.0, "water": 0.0}     # host: hard landings that cost health, the last one's speed (after the water) and cost, and the m/s the water took off the last landing
var _fall_of: Dictionary = {}                  # host: player -> {"ys": its last few heights, "v": believed speed down, "peak": the most while falling}
var drowned := {"taken": 0, "refused": 0}     # host: drowning harm asked for and given, and asked for and refused
var _drown_next: Dictionary = {}   # peer id -> the earliest the host will take drowning harm from them again
var _hit_at: Dictionary = {}       # peer id -> when a car last hit them
var _next_shot: Dictionary = {}    # peer id -> earliest time of their next shot
var _felt_due: Dictionary = {}     # peer id -> what to tell them they felt this tick: {amount, from (summed, by weight), weight, quiet}
var _fx: Node3D
var _flame_voice: Dictionary = {}     # shooter -> the one flamethrower sound playing (item 641)
# Keep a bounded set of lights in one scenario. Destroying a transient light
# alongside disappearing geometry can trip the renderer's unpair path.
const MAX_FLASHES := 12
var _flashes: Array[OmniLight3D] = []
var hud_weapons: Array = []         # the names in the row of weapons on the screen, hands first (for tests)
var hud_current := 0               # which of them is lifted
var _health_bar: Ui.Bar
var _health_label: Label
var _weapon_row: HBoxContainer
var _hud_health := -1
var health_bar_on := false         # hud/health.json "show_health_bar" is not false: the health bar is built (whether it is seen: health_mode)
## When the health bar is seen (item 193: a guest could not find their health on foot):
## hud/health.json "show_health_bar" true is always, false never, and "relevant" (the base
## game's) while it means something: hurt, dead, harmed or healed this moment, wanted by the
## police, or in combat (fists or a weapon out, or a fight forced on them). The player's option
## "HUD bars" (Options.hud_bars, item 457) overrides it: Always or Off. Once it stops meaning anything it stays "linger" seconds, then fades
## over "fade" seconds, as the rest of the HUD does (core/hud_focus.gd).
const HEALTH_HUD := {"show_health_bar": "relevant", "linger": 3.0, "fade": 0.6}
var health_conf: Dictionary = HEALTH_HUD.duplicate()
var health_mode := "relevant"      # "always", "never" or "relevant", from the file
var health_wanted := false         # (for tests) the bar means something now
var health_shown := 0.0            # (for tests) how much of the bar is seen, 0 gone to 1 full
var _health_quiet := 1.0e9         # seconds since the bar last meant something (a new player at full health: long ago)
var _health_read := false
var _health_last := -1.0           # the health last frame: a change (harm or healing) brings the bar in (item 457)
static var BARS_BREAK := OS.get_cmdline_user_args().has("--hudbars-break")     # made fault: on Auto the bar fades while still hurt; tools/hudbars.gd must FAIL
static var HEALTH_OLD := OS.get_cmdline_user_args().has("--healthbar-break")     # made fault: the bar as before item 193 (never on foot); tools/first_minutes.gd must FAIL
var _back_label: Label             # dead: how to come back, in the middle of the screen
var _dead_since := -1              # when this machine saw its own player die (ms), -1 alive
var _hud_text := ""


var missing: Array = []       # [weapon id, "sound"/"model"/"shell", the file named] for each file a weapon names that is not there (setup)


func setup(m: Node) -> void:
	main = m
	name = "Combat"
	var found: Dictionary = Mods.data("weapons")
	for id in found:
		var def: Dictionary = found[id].duplicate()
		def["id"] = id
		def["mod_dir"] = Mods.dir_of(str(id).get_slice(":", 0))
		weapons[id] = def
		# A file it names that is not there is said, once, for the modder: the weapon still loads,
		# silent, or drawn as a box of its "size" (mods/base/weapons/README.md).
		for key in ["sound", "model", "shell"]:
			var at := file_of(def, key)
			if def.has(key) and (at == "" or not FileAccess.file_exists(at)):
				missing.append([id, key, str(def[key])])
				print("Mods: weapons/%s.json (mod %s) names the %s %s, which is not there: it is %s" % [str(id).get_slice(":", 1), str(id).get_slice(":", 0), key, def[key], "silent" if key == "sound" else ("drawn as a box" if key == "model" else "drawn as a ball")])
	order = weapons.keys()
	order.sort_custom(func(a, b):
		var sa := float(weapons[a].get("slot", 99))
		var sb := float(weapons[b].get("slot", 99))
		return sa < sb if sa != sb else str(a) < str(b))
	for id in order:
		if bool(weapons[id].get("bare_hands", false)):
			bare = id
			break
	order.erase(bare)       # what empty hands use is not picked as well: it is "Hands", key 1 (one melee choice, not two)
	_fx = Node3D.new()
	_fx.name = "Effects"
	add_child(_fx)
	Hooks.on("player_joined", func(info):
		health[info.id] = max_health()
		_share())
	# Caught by the police: patched up before being let go, as after a death.
	Hooks.on("player_busted", func(info): heal(int(info.id)))
	Hooks.on("player_left", func(info):
		_whole_again(info.id)
		health.erase(info.id)
		_dead.erase(info.id)
		_asked.erase(info.id)
		_next_shot.erase(info.id)
		winding.erase(info.id)
		_wind_wish.erase(info.id)
		_wind_ends.erase(info.id)
		charge_last.erase(info.id)
		_fall_of.erase(info.id)          # (kept for every guest who had left, until P46's churn found it)
		_last_hurt.erase(info.id)        # (the same, found by churn again: item 409)
		_bled_by.erase(info.id)
		_caps_sent.erase(info.id)
		hands_auto.erase(info.id)        # (item 494: churn K found these kept for a guest who had left)
		hands_chosen.erase(info.id)
		if not Net.hole("ids"):          # (tools/rejoin.gd found these kept; --rejoin-break=ids keeps them: K must FAIL)
			for kept: Dictionary in [_hit_at, _drown_next, _combo, last_move, _open_until, _felt_due]:
				kept.erase(info.id)
		_share())
	Net.shared_changed.connect(func(key, value):
		if key == "health" and not multiplayer.is_server():
			health = value)
	Rules.changed.connect(func(id, _value):
		if id == "base:player_health" and multiplayer.is_server():
			for peer in health:        # changing the rule sets everyone alive to the new full health
				if not _dead.has(peer):
					health[peer] = max_health()
			_share())


func max_health() -> float:
	return float(Rules.get_value("base:player_health", 100))


func health_of(peer: int) -> float:
	return float(health.get(peer, max_health()))


func is_dead(peer: int) -> bool:
	return health.has(peer) and float(health[peer]) <= 0.0


# --- damage (host only) ---

## Hurt something. `by` is the peer id of whoever is to blame, 0 for nobody.
func damage(target: Node, amount: float, by: int = 0, info: Dictionary = {}) -> void:
	if not multiplayer.is_server() or target == null or not is_instance_valid(target):
		return
	amount *= float(Rules.get_value("base:damage", 1.0))
	if amount <= 0.0:
		return
	if target is Player:
		_hurt_player(target.peer_id, amount, by, info)
	elif target.has_method("hurt"):
		if target.get("dead") == false:
			_note_struck(target, amount, info)
		target.hurt(amount, by, info)
		# A round into a car that has "doors" in its file goes on through the bodywork into
		# whoever sits on its line, and no one else (_through_door).
		var doors = target.get("doors")
		if doors is Dictionary and not doors.is_empty() and info.has("weapon") and info.get("at") is Vector3 and info.get("dir") is Vector3 and target.has_method("seated"):
			_through_door(target, amount, by, info)
			return
		# Otherwise a shot at a car also reaches whoever is driving it, and whoever rides in it,
		# weakened by the bodywork ("shot_through").
		var driver = target.get("driver_id")
		if driver and info.has("weapon"):
			_hurt_player(int(driver), amount * float(target.get("shot_through")), by, info)
		var riders = target.get("riders")
		if riders is PackedInt32Array and info.has("weapon"):
			for rider in riders:
				if rider > 0:
					_hurt_player(rider, amount * float(target.get("shot_through")), by, info)


## Host: a round came into a vehicle at info.at, going info.dir. Its "doors" in the vehicle's file:
##     "doors": { "least": 15, "keeps": 0.55, "sitter": [0.28, 0.8], "depth": 3.0 }
##   least    a round with less harm than this stops in the bodywork (a pistol does 25)
##   keeps    the share of its harm it still has when it comes out the inside
##   sitter   someone seated, as a round meets them: [radius, height above the seat point] (metres)
##   depth    how far into the vehicle the round is followed (metres)
## The first person seated on its line (driver or passenger) takes it; nobody else does. A
## round that meets nobody stops inside. (Without "doors", "shot_through" hurts everyone in it.)
## A blast's pellets are counted together (item 250, walaby 2026-12-07: a close shotgun goes through
## "Yes, up close"): the pellets of one shot on the line of the same person add up, and once their sum
## reaches "least" it goes through as one round (and the count starts again). Close, all eight of a
## shotgun's are on the line at full harm and go through; far, the spread leaves one or two there,
## weakened by the falloff, and the door stops them. --policeguns-break=pellets: each alone, as before.
## Counted in door_stats.
var pellets_alone := OS.get_cmdline_user_args().has("--policeguns-break=pellets")
func _through_door(v: Node, amount: float, by: int, info: Dictionary) -> void:
	var doors: Dictionary = v.doors
	var least := float(doors.get("least", 15.0))
	var pooled := amount < least and info.get("blow") is Dictionary and not pellets_alone
	if amount < least and not pooled:
		door_stats["stopped"] += 1
		return
	var sitter: Array = doors.get("sitter", [0.28, 0.8]) if doors.get("sitter") is Array else [0.28, 0.8]
	var r := float(sitter[0]) if sitter.size() > 0 else 0.28
	var h := float(sitter[1]) if sitter.size() > 1 else 0.8
	var inv: Transform3D = (v as Node3D).global_transform.affine_inverse()
	var a: Vector3 = inv * (info["at"] as Vector3)
	var way: Vector3 = (inv.basis * (info["dir"] as Vector3)).normalized()
	var depth := float(doors.get("depth", 3.0))
	var who := 0
	var first := INF
	for s in v.seated():
		var seat: Vector3 = s[1]
		var t := 0.0
		while t <= depth and t < first:          # (in 4 cm steps: the nearest the line comes to the sitter)
			var p: Vector3 = a + way * t
			var on_axis := Vector3(seat.x, clampf(p.y, seat.y, seat.y + h), seat.z)
			if p.distance_to(on_axis) <= r:
				first = t
				who = int(s[0])
				break
			t += 0.04
	if who == 0:
		door_stats["inside" if not pooled else "stopped"] += 1
		return
	if pooled:
		var pool: Dictionary = (info["blow"] as Dictionary).get_or_add("door_pool", {})
		var sum := float(pool.get(who, 0.0)) + amount
		if sum < least:
			pool[who] = sum
			door_stats["stopped"] += 1
			return
		pool[who] = 0.0
		amount = sum
		door_stats["pooled"] = int(door_stats.get("pooled", 0)) + 1
	door_stats["through"] += 1
	door_stats["last"] = who
	var on := info.duplicate()
	on["door"] = true
	_hurt_player(who, amount * float(doors.get("keeps", 0.55)), by, on)


## Which parts a player has lost (a list of part names).
func lost_of(peer: int) -> Array:
	return lost.get(peer, [])


func _whole_again(peer: int) -> void:
	_wear.erase(peer)
	bodies.erase(peer)
	_bleed.erase(peer)
	_wounds.erase(peer)
	_bled_by.erase(peer)
	_cuts.erase(peer)
	if lost.has(peer):
		lost.erase(peer)
		Net.share("lost", lost)
	if multiplayer.is_server():
		_wounded.rpc(peer, "", "", "whole", Vector3.ZERO)       # (holes and opened parts go too)


func heal(peer: int, amount: float = INF) -> void:
	if multiplayer.is_server() and health.has(peer) and not _dead.has(peer):
		health[peer] = minf(max_health(), float(health[peer]) + amount)
		if amount == INF:              # a full heal puts lost limbs back
			_whole_again(peer)
		_share()


var _harm_off := OS.get_cmdline_user_args().has("--harm-break=off")     # made fault: god mode records nothing (tools/harm_ladder.gd must FAIL)
func _hurt_player(peer: int, amount: float, by: int, info: Dictionary) -> void:
	if _dead.has(peer) or not health.has(peer):
		return
	if main.debug_menu != null and main.debug_menu.god.has(peer):     # god mode, a testers' helper behind the cheat (core/debug_menu.gd; item 294)
		# ...and the harm recorder still counts the hit, off a shadow health (core/harm_recorder.gd,
		# item 621), so a god-mode run says how fast the player would have died.
		if main.get("harm_recorder") != null and not _harm_off:
			main.harm_recorder.record(peer, amount, by, info)
		return
	# The truce at home (player homes H4, core/home.gd): no harm from one player to another while
	# either of them is inside a home that keeps it.
	if by > 0 and by != peer and main.homes != null and main.homes.truce(by, peer):
		return
	# A hit that lands somewhere lands on a body part, as it does for pedestrians.
	var p: Node = main.players.get_node_or_null(str(peer))
	# A guard takes the worst of a blow from in front: a hand weapon's, not a bullet's, and
	# not while a blow of their own has left them open.
	if p and p.stance == "block" and info.get("from") is Vector3 and str(weapons.get(str(info.get("weapon", "")), {}).get("kind", "")) == "melee" and _now() >= float(_open_until.get(peer, 0.0)):
		var guard: Dictionary = p.guard_def()
		var to_blow: Vector3 = info["from"] - p.global_position
		to_blow.y = 0.0
		var ahead: Vector3 = -p.global_basis.z
		if not guard.is_empty() and to_blow.length() > 0.01 and rad_to_deg(ahead.angle_to(to_blow)) <= float(guard.get("arc", 120.0)) * 0.5:
			var whole := amount
			amount *= float(guard.get("takes", 0.25))
			info = info.duplicate()
			info["blocked"] = true
			info["sever"] = false
			blocks["taken"] += 1
			blocks["last"] = amount
			Hooks.emit("player_blocked", {"id": peer, "by": by, "amount": whole, "took": amount})
	# A weapon that cuts leaves them bleeding for a while (not through a guard).
	if info.get("bleeds") is Dictionary and not info.has("blocked"):
		var cut_rate := float(info["bleeds"].get("rate", 2.0))
		_cuts[peer] = [cut_rate, _now() + float(info["bleeds"].get("time", 8.0)), by]
		BodyHealth.wound(_wounds.get_or_add(peer, []), "cut", cut_rate, by)
		_bled_by[peer] = by
	# A blow that floors: a player keeps their feet, but is thrown back.
	# (Not in a vehicle: a throw there was kept until they got out, and a shell into a tank threw its
	# driver into the sky when they came back from dying in it. walaby, 2026-12-06.)
	if p and not p.in_car and bool(info.get("floors", false)) and info.get("dir") is Vector3 and not info.has("blocked"):
		var back: Vector3 = info["dir"]
		p.shove.rpc_id(peer, Vector3(back.x, 0.0, back.z).normalized() * float(info.get("throw", 5.0)) + Vector3.UP * (2.0 + float(info.get("throw", 0.0)) * float(info.get("lift", 0.0))))
	if p and p.figure and info.has("at") and not p.in_car:
		var r: Dictionary = hit_body(p, p.figure, _wear.get_or_add(peer, {}), amount, info)
		amount = r["amount"]
		if not r["cut"].is_empty():
			lost[peer] = lost.get(peer, []) + r["cut"]
			p.show_lost(lost[peer])        # at once, so the next pellet of the same blast finds it gone
			Net.share("lost", lost)
			for part_name in r["cut"]:
				Hooks.emit("limb_severed", {"id": peer, "part": part_name, "by": by})
		if r["bleed"] > 0.0:
			_bleed[peer] = float(_bleed.get(peer, 0.0)) + float(r["bleed"])
			var limb: float = float(p.figure.def["parts"].get(str(r["severed"]), {}).get("bleed", 0.0)) if str(r["severed"]) != "" else 0.0
			BodyHealth.wound(_wounds.get_or_add(peer, []), "limb", limb, by)
			BodyHealth.wound(_wounds[peer], "open", float(r["bleed"]) - limb, by)
			_bled_by[peer] = by
		if r["fatal"]:
			amount = float(health[peer])
	# Pain by the wound's kind; past their shock line, and with the rule on, a player goes down.
	var shocked := BodyHealth.on_hurt(bodies.get_or_add(peer, BodyHealth.fresh()), amount, BodyHealth.kind_of(info, weapons), BodyHealth.shock_line(0.5, 0.5)) \
			and float(health[peer]) - amount > 0.0 and bool(Rules.get_value("base:downed", true))
	# What the hurt player is told. Everything in one tick goes as one message (a shotgun
	# blast is a dozen hurts at once), from the middle of where it all came from.
	var took := minf(amount, float(health[peer]))
	if took > 0.0 and p != null:
		_note_struck(p, took, info)
	if took > 0.0:
		var due: Dictionary = _felt_due.get_or_add(peer, {"amount": 0.0, "from": Vector3.ZERO, "weight": 0.0, "quiet": true})
		due["amount"] += took
		due["quiet"] = due["quiet"] and info.has("bleeding")
		var source := _source(info)
		if source[0]:
			due["from"] += source[1] * took
			due["weight"] += took
	health[peer] = maxf(0.0, float(health[peer]) - amount)
	if amount > 0.0 and not (info.has("bleeding") and bool(_regen_def().get("while_bleeding", false))) and not (info.has("drowning") and bool(_regen_def().get("while_drowning", false))):
		_last_hurt[peer] = _now()      # harm puts off health coming back by the rule's "delay"
	if amount > 0.0 and info.has("weapon") and not info.has("bleeding"):
		force_combat(peer, float(Movement.conf()["hands"].get("hit", 20.0)), "hit")      # a blow or a shot from anybody: combat
	# Bleeding is not a fresh attack: nobody is blamed for each drop, only for the death.
	Hooks.emit("player_hurt", {"id": peer, "by": 0 if info.has("bleeding") else by, "amount": amount, "health": health[peer]})
	if shocked and float(health[peer]) > 0.0:
		bodies[peer].erase("stand_requested")
		BodyHealth.go_down(bodies[peer])
		Hooks.emit("player_downed", {"id": peer, "by": by})
	if float(health[peer]) <= 0.0:
		bodies.erase(peer)
		_dead[peer] = _now() + float(Rules.get_value("base:respawn_time", 3.0))
		_asked.erase(peer)
		_bleed.erase(peer)
		_wounds.erase(peer)
		_cuts.erase(peer)
		for e in main.entities.get_children():      # let go of everything
			if e is Prop and e.holder == peer:
				e.drop()
			elif e.get("driver_id") == peer:
				e.clear_driver()
			if e.has_method("drop_rider"):        # and of a passenger seat
				e.drop_rider(peer)
		var death := {"id": peer, "by": by, "weapon": str(info.get("weapon", ""))}
		if Modes.current_id == "base:no_bull":
			death["cause"] = _death_cause(info)
		Hooks.emit("player_killed", death)
		if Modes.current_id == "base:no_bull":
			_share()
			return
		if by != 0 and by != peer:
			Modes.announce("Player %d was killed by player %d" % [peer, by])
		else:
			Modes.announce("Player %d died" % peer)
	_share()


func _death_cause(info: Dictionary) -> String:
	if info.has("fall"):
		return "fell"
	if info.has("drowning"):
		return "drowned"
	if info.has("bleeding"):
		return "bled to death"
	if info.has("train"):
		return "hit by a train"
	if info.has("vehicle"):
		var vehicle: Node = info["vehicle"]
		var name_text := str(Mods.defs.get(vehicle.def_id, {}).get("name", "a vehicle"))
		return "hit by " + name_text
	if info.has("crash"):
		return "died in a crash"
	var weapon := str(info.get("weapon", ""))
	if weapons.has(weapon):
		return "killed with " + str(weapons[weapon].get("name", weapon))
	return "cause unknown"


## Host: what a hit does to a person's body (a player's or a pedestrian's figure), by what the
## weapon's details allow (see shoot and explode): a part cut off, a part laid open, holes
## where a round went in and came out or lodged, or the whole body blown apart. Returns the
## figure's answer (figure.hit_part) and "cut": every part that came off.
func hit_body(body: Node, fig: Node, wear: Dictionary, amount: float, info: Dictionary) -> Dictionary:
	var can_sever: bool = bool(Rules.get_value("base:gore", true)) and bool(info.get("sever", true))
	var weapon_id := str(info.get("weapon", ""))
	if info.get("pulp") is Vector3 and bool(Rules.get_value("base:gore", true)) and not fig.pulped:
		var before: Array = fig.cuts.duplicate()
		fig.pulp(info["pulp"], float(info.get("fling", 9.0)))
		var cut: Array = []
		for part_name in fig.cuts:
			if not before.has(part_name):
				cut.append(part_name)
		_wound(body, "", "pulped", info["pulp"], weapon_id)
		return {"part": "", "amount": amount, "severed": "", "opened": "", "fatal": true, "falls": true, "bleed": 0.0, "cut": cut}
	var r: Dictionary = fig.hit(info["at"], amount, wear, can_sever, {"blow": info.get("blow"), "opens": bool(info.get("opens", false))})
	r["cut"] = [r["severed"]] if r["severed"] != "" else []
	if r["opened"] != "":
		fig.open_part(r["opened"])
		_wound(body, r["opened"], "opened", info["at"], weapon_id)
	# A burst close by (its "opens_within") lays the trunk open, wherever on the body it landed.
	if bool(info.get("opens_trunk", false)) and can_sever:
		for part_name in fig.def.get("parts", {}):
			var opens = fig.def["parts"][part_name].get("opens")
			if opens is Dictionary and fig.parts.has(part_name) and not fig.opened.has(part_name) and amount >= float(opens.get("at", 60.0)):
				fig.open_part(part_name)
				_wound(body, part_name, "opened", info["at"], weapon_id)
				r["fatal"] = r["fatal"] or bool(opens.get("fatal", false))
				r["bleed"] = float(r["bleed"]) + float(opens.get("bleed", 0.0))
	# Holes are gore too: with base:gore off a round hurts but leaves no mark (item 184; before it,
	# holes were drawn whatever the rule said).
	var w = info.get("wound")
	if w is Dictionary and str(w.get("part", "")) != "" and r["severed"] != str(w["part"]) and bool(Rules.get_value("base:gore", true)):
		_wound(body, str(w["part"]), "in" if bool(w["through"]) else "lodged", w["in"], weapon_id)
		if bool(w["through"]):
			_wound(body, fig.part_at(w["out"]), "out", w["out"], weapon_id)
	return r


## Where a hurt came from, as far as its details say: [known, where].
func _source(info: Dictionary) -> Array:
	if info.get("from") is Vector3:
		return [true, info["from"]]
	var v = info.get("vehicle")
	if v is Node3D and is_instance_valid(v):
		return [true, v.global_position]
	if info.get("at") is Vector3 and info.get("dir") is Vector3:
		return [true, info["at"] - info["dir"] * 3.0]
	return [false, Vector3.ZERO]


## Host: a person was hit. Everything on one body in one tick is one hit to look at.
func _note_struck(body: Node, amount: float, info: Dictionary) -> void:
	var fig = body.get("figure")
	if info.has("bleeding") or info.has("drowning") or fig == null or not is_instance_valid(fig) or not (fig.def.has("flinch") or fig.def.has("voice")):
		return
	var due: Dictionary = _struck_due.get_or_add(body.get_instance_id(), {"node": body, "amount": 0.0, "from": Vector3.ZERO, "weight": 0.0})
	due["amount"] += amount
	var source := _source(info)
	if source[0]:
		due["from"] += source[1] * amount
		due["weight"] += amount


## Host: tell everyone who was hit this tick.
func _tell_struck() -> void:
	for key in _struck_due:
		var due: Dictionary = _struck_due[key]
		var body = due["node"]
		if not is_instance_valid(body) or not body.is_inside_tree() or body.is_queued_for_deletion():
			continue
		var known: bool = float(due["weight"]) > 0.0
		var peer: int = body.peer_id if body is Player else 0
		_struck.rpc(peer, "" if peer != 0 else str(body.name), due["amount"], due["from"] / float(due["weight"]) if known else Vector3.ZERO, known)
	_struck_due.clear()


## On every machine: the host's word that someone was hit (a player by number, anyone
## else by their name among the entities). Their body flinches away from where it came
## from and makes its hurt sound. A player's own machine leaves the sound to the hurt
## view, which has its own (core/hurt_view.gd).
@rpc("authority", "call_local", "unreliable")
func _struck(peer: int, entity: String, amount: float, from: Vector3, known: bool) -> void:
	struck["told"] += 1
	var body: Node = main.players.get_node_or_null(str(peer)) if peer != 0 else main.entities.get_node_or_null(entity)
	var fig = body.get("figure") if body != null else null
	var way := Vector3.ZERO
	var flinched := false
	var voiced := false
	if fig != null and is_instance_valid(fig) and body.is_inside_tree():
		struck["found"] += 1
		if known:
			way = body.global_position - from
			way.y = 0.0
			way = way.normalized()
		flinched = fig.flinch(way, amount)
		if peer == 0 or peer != multiplayer.get_unique_id():
			voiced = fig.voice("hurt")
		struck["flinched"] += int(flinched)
		struck["voiced"] += int(voiced)
	last_struck = {"id": peer, "entity": entity, "amount": amount, "way": way, "known": known, "found": fig != null, "flinched": flinched, "voiced": voiced}
	Hooks.emit("hit_seen", {"id": peer, "entity": body if peer == 0 else null, "amount": amount, "from": from, "known": known, "flinched": flinched, "voiced": voiced})


## Host: tell each player hurt this tick, on their own machine.
func _tell_hurt() -> void:
	for peer in _felt_due:
		if peer != multiplayer.get_unique_id() and not multiplayer.get_peers().has(peer):
			continue
		var due: Dictionary = _felt_due[peer]
		var known: bool = float(due["weight"]) > 0.0
		_felt.rpc_id(peer, due["amount"], due["from"] / float(due["weight"]) if known else Vector3.ZERO, known, due["quiet"])
	_felt_due.clear()


## Whether a dead player lies where they fell until they ask to come back (the rule
## base:respawn_on_click), rather than coming back by themselves after the respawn time.
func waits_for_click() -> bool:
	return Modes.current_id == "base:no_bull" or bool(Rules.get_value("base:respawn_on_click", true))


@rpc("authority", "call_local", "reliable")
func _bare_hands() -> void:
	var me: Node = main.local_player()
	if me != null:
		me._select(0)


## A dead player asks to come back (a click, or jump, on their machine). Heard only once the
## respawn time has passed, so the trigger still held from the fight that killed them, or a
## click in the first moment, does not cut the fall short.
@rpc("any_peer", "call_local", "reliable")
func ask_back() -> void:
	if not multiplayer.is_server():
		return
	var peer := Net.sender()
	if _dead.has(peer) and _now() >= float(_dead[peer]):
		_asked[peer] = true


## Drowning. A player's breath is kept on their own machine (the host has no way to know
## it). Out of breath under water, that machine says so twice a second, and the host takes
## the health if the body really is under water there, and not more often than that.
@rpc("any_peer", "call_local", "reliable")
func request_drown() -> void:
	if not multiplayer.is_server() or main == null:
		return
	var peer := Net.sender()
	var p: Node = main.players.get_node_or_null(str(peer))
	var swim: Dictionary = Movement.conf()["swim"]
	var city = main.get("city")
	var deep_enough: bool = p != null and city != null and float(city.water_depth_at(p.global_position)) > float(swim["float"]) + float(swim["under"]) - 0.2
	if not deep_enough or p.in_car or _dead.has(peer) or not bool(Rules.get_value("base:swimming", true)) or _now() < float(_drown_next.get(peer, 0.0)):
		drowned["refused"] += 1
		return
	_drown_next[peer] = _now() + 0.4
	drowned["taken"] += 1
	_hurt_player(peer, float(swim["drown"]) * 0.5 * float(Rules.get_value("base:damage", 1.0)), 0, {"drowning": true})
	Hooks.emit("player_drowning", {"id": peer, "health": health_of(peer)})


## Falls. The host watches how fast each player is coming down, from where it sees the
## body, so a guest's machine cannot leave a landing out. The speed counts while the body
## is in the "fall" stance (its own machine's word that it is in the air), or is dropping
## too steeply to be running downhill. It is believed only as far as gravity could have
## got it there: a body moved by hand (a respawn, a mod) has not fallen. A landing harder
## than "safe" costs health, in proportion up to "dead" (movement/on_foot.json, "fall").
## A caught ledge and a car seat are soft. Water softens, up to a point: deep water takes
## "water_takes" m/s off the speed it is met at, shallower water its share of that by how
## deep it is against "water_deep" (both in rules/fall_harm.json), so a long drop into a
## deep pool is a splash, the same drop into a puddle is the ground. Rule base:fall_harm.
var _watch_clock := 0.0          # seconds of the game's own time the fall watch has run (a run with no window is faster than the clock)


func _watch_falls(delta: float) -> void:
	_watch_clock += delta
	var fall: Dictionary = Movement.conf()["fall"]
	var on: bool = bool(Rules.get_value("base:fall_harm", true))
	for p in main.players.get_children():
		if not (p is Player):
			continue
		var id: int = p.peer_id
		var y: float = p.global_position.y
		var soft: bool = not on or p.in_car or _dead.has(id) or p.stance == "climb" or p.stance == "vault" or p.stance == "swim" or p.stance == "dive"
		var st: Dictionary = _fall_of.get_or_add(id, {"ys": [], "flat": [], "v": 0.0, "peak": 0.0, "across": 0.0})
		var flat: Array = st["flat"]
		flat.append(p.global_position)
		if flat.size() > 10:            # ten steps: a sixth of a second
			flat.pop_front()
		var across: float = Vector2(p.global_position.x - flat[0].x, p.global_position.z - flat[0].z).length() / (maxf(1.0, flat.size() - 1.0) * delta)
		st["across"] = across           # (speed_seen: what a running blow is judged by)
		var lately: Array = st.get_or_add("lately", [])
		lately.append([_watch_clock, across])
		while not lately.is_empty() and _watch_clock - float(lately[0][0]) > 0.35:      # a third of a second of the game's time (speed_peak: what a bail is judged by)
			lately.pop_front()
		if soft:
			# Into deep water: that is a landing too, met at the speed it was falling.
			if on and (p.stance == "swim" or p.stance == "dive") and not p.in_car and not _dead.has(id) and float(st["peak"]) > 0.0:
				_fell(p, float(st["peak"]) + p.get_gravity().length() * delta, fall)
			st["ys"] = [y]
			st["v"] = 0.0
			st["peak"] = 0.0
			continue
		var ys: Array = st["ys"]
		ys.append(y)
		if ys.size() > 10:
			ys.pop_front()
		var over: float = maxf(1.0, ys.size() - 1.0) * delta
		var seen: float = (float(ys[0]) - y) / over
		var g: float = p.get_gravity().length()
		st["v"] = clampf(seen, 0.0, float(st["v"]) + g * delta * 1.5 + 0.3)
		if (p.stance == "fall" or p.stance == "skate_air" or p.stance == "bail" or seen > across * 1.3 + 3.0) and float(st["v"]) > float(st["peak"]):
			st["peak"] = st["v"]
		if seen >= 1.0:
			continue
		# It has stopped coming down. What was seen is the speed half a window before the ground.
		var hit: float = float(st["peak"]) + (g * over * 0.5 if float(st["peak"]) > 0.0 else 0.0)
		st["peak"] = 0.0
		st["v"] = 0.0
		if hit > float(fall["safe"]):
			_fell(p, hit, fall)


## Host: a player has landed at `hit` m/s (on the ground, or in water). Water there takes some
## of it off; what is left over "safe" costs health. Returns the harm.
func _fell(p: Node, hit: float, fall: Dictionary) -> float:
	var wet := water_soaks(p)
	falls["water"] = wet
	hit -= wet
	if hit <= float(fall["safe"]):
		return 0.0
	var id: int = p.peer_id
	var share: float = clampf((hit - float(fall["safe"])) / maxf(0.1, float(fall["dead"]) - float(fall["safe"])), 0.0, 1.0)
	var harm: float = float(fall["harm"]) * share * float(Rules.get_value("base:damage", 1.0))
	falls["taken"] += 1
	falls["speed"] = hit
	falls["harm"] = harm
	_hurt_player(id, harm, 0, {"fall": true})
	Hooks.emit("player_fell", {"id": id, "speed": hit, "harm": harm, "health": health_of(id)})
	return harm


## How many m/s of a fall the water where this player is takes off (rules/fall_harm.json
## "water_takes", in full where it is "water_deep" or deeper). 0 on dry ground.
func water_soaks(p: Node) -> float:
	var city = main.get("city")
	if city == null:
		return 0.0
	var top := float(city.water_over(p.global_position + Vector3.UP * 0.05))     # (item 354: -INF in a sealed volume or on dry land)
	if top <= p.global_position.y - 0.05:
		return 0.0
	var def: Dictionary = Mods.rules.get("base:fall_harm", {})
	var full := maxf(0.1, float(def.get("water_deep", 3.0)))
	# How deep it is here: from the surface down to the first solid thing under it.
	var down := PhysicsRayQueryParameters3D.create(Vector3(p.global_position.x, top, p.global_position.z), Vector3(p.global_position.x, top - full - 1.0, p.global_position.z))
	down.exclude = [p.get_rid()]
	down.collide_with_areas = false
	var floor_hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(down)
	var deep: float = top - float(floor_hit.position.y) if not floor_hit.is_empty() else full
	return float(def.get("water_takes", 15.0)) * clampf(deep / full, 0.0, 1.0)


## On the hurt player's own machine: the host's word that they were hurt.
@rpc("authority", "call_local", "reliable")
func _felt(amount: float, from: Vector3, known: bool, quiet: bool) -> void:
	if main != null and main.get("hurt_view") != null:
		main.hurt_view.felt(amount, from, known, quiet)


func _physics_process(delta: float) -> void:
	if main != null and not shells.is_empty():
		_move_shells(delta)
	if main == null or not multiplayer.is_server():
		return
	_run_over()
	_watch_falls(delta)
	_hands_wait -= delta
	if _hands_wait <= 0.0:
		_hands_wait = 0.25
		_hands_step()
	# Lost limbs bleed. Taken in half-second sips so it does not flood the event hooks.
	_bleed_wait -= delta
	if _bleed_wait <= 0.0:
		_bleed_wait = 0.5
		var rate := float(Rules.get_value("base:bleeding", 1.0))
		for peer in _bleed.keys():
			if rate > 0.0 and not _dead.has(peer):
				_hurt_player(peer, float(_bleed[peer]) * rate * 0.5, _bleeder(peer), {"bleeding": true})
		for peer in _cuts.keys():
			if _now() >= float(_cuts[peer][1]):
				_cuts.erase(peer)
				BodyHealth.wound(_wounds.get_or_add(peer, []), "cut", 0.0, 0)
			elif rate > 0.0 and not _dead.has(peer):
				_hurt_player(peer, float(_cuts[peer][0]) * rate * 0.5, _bleeder(peer), {"bleeding": true})
		_regenerate(0.5)
		_body_step(0.5)
	for peer in _dead.keys():
		if Modes.current_id == "base:no_bull" and Modes.current != null and not Modes.current.card.is_empty():
			if peer == 1 and Modes.state.has("ended") and _asked.erase(peer):
				Modes.current.take_next_train()
			continue
		if _now() < float(_dead[peer]) or (waits_for_click() and not _asked.has(peer)):
			continue
		_dead.erase(peer)
		_asked.erase(peer)
		var p: Node = main.players.get_node_or_null(str(peer))
		if p == null:
			health.erase(peer)
		else:
			health[peer] = max_health()
			_whole_again(peer)
			if Modes.current_id == "base:no_bull":
				_bare_hands.rpc_id(peer)
			var back_at: Vector3 = main.come_back_at(peer, "died")     # (a hook, a home, or the map's spawn)
			print("COMEBACK player %d after dying, at %s (%s)" % [peer, str(back_at.snapped(Vector3.ONE * 0.1)), main.last_come_back.get("by", "?")])
			if not p.is_local:
				p.global_position = back_at
			p.teleport.rpc_id(peer, back_at)
			Hooks.emit("player_respawned", {"id": peer})
		_share()
	if not _felt_due.is_empty():
		_tell_hurt()
	if not _struck_due.is_empty():
		_tell_struck()


const Aboard := preload("res://core/aboard.gd")
static var own_wheel_break := OS.get_cmdline_user_args().has("--boathead-break=runover")      # made fault (tools/boat_head.gd): the vehicle runs over whoever has just taken its wheel
## Cars hurt people on foot. Looks a moment ahead of each moving car, so the player is
## thrown clear rather than stopping the car like a bollard.
func _run_over() -> void:
	var now := _now()
	for v in get_tree().get_nodes_in_group("vehicles"):
		var speed: float = v.linear_velocity.length()
		if speed < RUN_OVER_FROM:
			continue
		var half: Vector3 = v.body_size * 0.5
		var local_vel: Vector3 = v.global_basis.inverse() * v.linear_velocity
		var ahead: float = local_vel.z * 0.12
		for p in main.players.get_children():
			var peer: int = p.peer_id
			if p.in_car or _dead.has(peer) or now < float(_hit_at.get(peer, -10.0)) + 1.0:
				continue
			if not own_wheel_break and (int(v.driver_id) == peer or v.seat_of(peer) >= 0):      # a guest given the seat a moment ago, whose own word (in_car) is still on its way (card Q9)
				continue
			# Standing in or on this one (a houseboat's deck: core/aboard.gd): carried by it, not
			# met by it. Only this one: any other still hits them. Their own word, and the host has them in it.
			if p.aboard != "" and p.aboard == String(v.name) and v.is_in_group("walkable") and Aboard.reach(v, p.global_position) <= float(Aboard.conf()["margin"]):
				continue
			var at: Vector3 = v.global_transform.affine_inverse() * (p.global_position + Vector3.UP * 0.9)
			if absf(at.x) > half.x + 0.45 or at.y < -0.6 or at.y > 2.2:       # beside it, under it, or standing on the roof
				continue
			if at.z < -half.z - 0.45 + minf(ahead, 0.0) or at.z > half.z + 0.45 + maxf(ahead, 0.0):
				continue
			# Someone seated (docs/objects.md, section 5, "Run over"): the car meets the seat's thing
			# first. Under its loose_at the thing stops the car and the sitter is unhurt; at or over
			# it, the thing comes loose and every sitter on it is thrown off (core/seats.gd).
			if main.get("seats") != null and main.seats.car_meets_sitter(p, v, speed):
				continue
			run_over_player(p, v, speed)


## Host: a car (`v`, going `speed` m/s) hits a player on foot: thrown along the car's way and hurt by
## the speed. (core/seats.gd throws a sitter off a seat knocked loose with this too.)
func run_over_player(p: Node, v: Node, speed: float) -> void:
	var peer: int = p.peer_id
	_hit_at[peer] = _now()
	var by: int = v.driver_id if v.driver_id != peer else 0
	var down: Dictionary = Movement.conf()["knocked_down"]
	if speed >= float(down["car_from"]) and not OS.get_cmdline_user_args().has("--knockdown-break") and p.has_method("knock_down"):
		p.knock_down.rpc_id(peer, v.linear_velocity * 0.9 + Vector3.UP * 3.0)      # (item 612: off their feet, and up again; tools/crash_jolt.gd)
	else:
		p.shove.rpc_id(peer, v.linear_velocity * 0.9 + Vector3.UP * 3.0)          # (slower: a player keeps their feet)
	Hooks.emit("player_run_over", {"id": peer, "by": by, "vehicle": v, "speed": speed})
	var amount := (speed - RUN_OVER_FROM + 1.0) * RUN_OVER_DAMAGE * float(Rules.get_value("base:damage", 1.0))
	if amount > 0.0:
		_hurt_player(peer, amount, by, {"vehicle": v})


## The rule file rules/health_regen.json (its value is how fast; its other fields the rest).
func _regen_def() -> Dictionary:
	return Mods.rules.get("base:health_regen", {})


## Host: health comes back to players left unhurt (rules/health_regen.json). Its value scales
## the speed (0 is off); "delay" is the seconds after the last harm before it starts,
## "full_seconds" how long nothing to full takes at 1; "while_bleeding" lets someone who has
## lost a limb heal through the bleed (off: the bleed wins), "while_drowning" lets drowning
## harm leave the delay alone. The dead stay dead. Guests see it through the shared "health".
func _regenerate(step: float) -> void:
	var def := _regen_def()
	var speed := float(Rules.get_value("base:health_regen", 0.0))
	var full_s := float(def.get("full_seconds", 20.0))
	if speed <= 0.0 or full_s <= 0.0:
		return
	var per_s := max_health() / full_s * speed
	var now := _now()
	var delay := float(def.get("delay", 6.0))
	var gave := false
	for peer in health.keys():
		if _dead.has(peer) or float(health[peer]) <= 0.0 or float(health[peer]) >= max_health():
			continue
		if now - float(_last_hurt.get(peer, -INF)) < delay:
			continue
		if _bleed.has(peer) and float(Rules.get_value("base:bleeding", 1.0)) > 0.0 and not bool(def.get("while_bleeding", false)):
			regen["held_bleeding"] += 1
			continue
		var before := float(health[peer])
		health[peer] = minf(max_health(), before + per_s * step)
		regen["ticks"] += 1
		regen["given"] += float(health[peer]) - before
		gave = true
	if gave:
		_share()


## A press while down queues one attempt for this injury only. The host
## observes the same minimum recovery time as waking without help.
@rpc("any_peer", "call_local", "reliable")
func try_stand() -> void:
	if not multiplayer.is_server():
		return
	var peer := Net.sender()
	var state: Dictionary = bodies.get(peer, {})
	if not health.has(peer) or _dead.has(peer) or not bool(state.get("downed", false)):
		return
	state["stand_requested"] = true


## Host: which player a player dies by, bled out now.
func _bleeder(peer: int) -> int:
	return int(BodyHealth.bleeder(_wounds.get(peer, []), int(_bled_by.get(peer, 0)))[0])


## Host, every half second (item 319): each player's pain fades and wounds bleed; a downed one
## bleeds more, comes round once the pain is low, or is helped up by another player who stands by
## them ("help_reach", "help_secs"). What a guest needs (their pace and hands, downed) is shared.
func _body_step(step: float) -> void:
	var d := BodyHealth.part("downed")
	for peer in bodies.keys():
		var s: Dictionary = bodies[peer]
		if _dead.has(peer) or not health.has(peer):
			continue
		if not bool(Rules.get_value("base:downed", true)) and bool(s["downed"]):
			BodyHealth.wake(s)
		var loss := BodyHealth.step(s, step)
		if loss > 0.0:
			_hurt_player(peer, loss, _bleeder(peer), {"bleeding": true})
		if _dead.has(peer) or not bodies.has(peer) or not bool(s["downed"]):
			continue
		var me: Node3D = main.players.get_node_or_null(str(peer))
		var by_them := 0
		for other in main.players.get_children():
			var o := int(str(other.name)) if str(other.name).is_valid_int() else 0
			if o == peer or o == 0 or _dead.has(o) or bool((bodies.get(o, {}) as Dictionary).get("downed", false)) or other.get("in_car") == true or me == null:
				continue
			if (other as Node3D).global_position.distance_to(me.global_position) <= float(d.get("help_reach", 1.7)):
				by_them = o
				break
		s["help"] = float(s["help"]) + step if by_them != 0 else 0.0
		if by_them != 0 and float(s["help"]) >= float(d.get("help_secs", 2.0)):
			health[peer] = maxf(float(health[peer]), BodyHealth.help_up(s))
			helps += 1
			if not BodyHealth.unbound:             # (what is laid open and what is cut is bound; a stump goes on: core/npc.gd help_up)
				_cuts.erase(peer)
				var stump := BodyHealth.bind(_wounds.get(peer, []))
				if stump > 0.0:
					_bleed[peer] = stump
				else:
					_bleed.erase(peer)
			Hooks.emit("player_helped_up", {"id": peer, "by": by_them})
		elif bool(s.get("stand_requested", false)) and float(s["down_for"]) >= float(d.get("least_secs", 6.0)):
			# No free HP or regrown limbs. Get ordinary wound clotting moving again.
			s["pain"] = minf(float(s["pain"]), float(d.get("wake_pain", 30.0)))
			BodyHealth.wake(s)
		elif BodyHealth.comes_round(s):
			BodyHealth.wake(s)
		if not bool(s["downed"]):
			s.erase("stand_requested")
	_share()


## A hurt arm, pain or blood loss widens a player's spread (item 319): the weapon's own spread, plus
## one degree, over the share of their hands left. The same on host and guest (shared caps).
func _hand_spread(def: Dictionary, peer: int) -> float:
	var cap := hand_cap_of(peer)
	return 0.0 if cap >= 0.999 else (float(def.get("spread", 0.0)) + 1.0) * (1.0 / maxf(cap, 0.1) - 1.0)


## Is this player down (item 319)? Every machine, from what the host shares.
func is_downed(peer: int) -> bool:
	var b = Net.shared.get("body", {})
	return b is Dictionary and b.get(peer) is Array and bool(b[peer][2])


## The share of their pace (0 to 1) this player's legs, pain and blood leave them. Every machine.
func move_cap_of(peer: int) -> float:
	var b = Net.shared.get("body", {})
	return float(b[peer][0]) if b is Dictionary and b.get(peer) is Array else 1.0


## The share of their hands left: a player's shot spreads by one over it. Every machine.
func hand_cap_of(peer: int) -> float:
	var b = Net.shared.get("body", {})
	return float(b[peer][1]) if b is Dictionary and b.get(peer) is Array else 1.0


func _share() -> void:
	# The idle title has no players. Do not repopulate Net.shared after Leave.
	if main != null and not main.in_game and health.is_empty():
		return
	if not multiplayer.is_server():
		return
	var caps: Dictionary = {}
	for peer in bodies:
		var bp: Node = main.players.get_node_or_null(str(peer)) if main != null else null
		var fig_def: Dictionary = bp.figure.def if bp != null and bp.figure else {}
		var s: Dictionary = bodies[peer]
		var line := BodyHealth.shock_line(0.5, 0.5)
		var row := [snappedf(BodyHealth.move_cap(fig_def, _wear.get(peer, {}), s, line), 0.05), snappedf(BodyHealth.hand_cap(fig_def, _wear.get(peer, {}), s, line), 0.05), bool(s["downed"])]
		if row != [1.0, 1.0, false]:
			caps[peer] = row
	BodyHealth.conf()
	if caps != _caps_sent and not BodyHealth.unshared:
		_caps_sent = caps.duplicate(true)
		Net.share("body", caps)
	var out: Dictionary = {}
	for peer in health:
		out[peer] = int(ceil(float(health[peer])))
	Net.share("health", out)


# --- winding up a blow ("charge" at the top of this file) ---

var winding: Dictionary = {}         # peer id -> [weapon id, when it began, its sound or null, its number]: who is winding up a blow, as this machine has it (the host's is the one that counts)
var _wind_wish: Dictionary = {}      # host: peer id -> [weapon id, until when]: asked a moment too early (the weapon not in the hand yet, the last blow not over); it begins as soon as it may
var _wind_ends: Dictionary = {}      # host: peer id -> [the charge's number, when]: a blow made; everyone is told it is over, for whoever lost the message of the blow itself
var _wind_count := 0                 # host: every charge has a number, so that a late end never ends the next one (0: a guest's own, the host's word not here yet)
var _blow: Array = [0, 0.0]          # host: the charge the shot being made now lets go (its number, 0 for none, and how far it was): told with the shot
var lose_fired := false              # (a check: this machine hears of nobody's shots, as if the messages were lost. tools/fist_charge.gd)
var charge_last: Dictionary = {}     # peer id -> how far the last blow of theirs was wound up (0 to 1), as this machine had it
var fault_no_charge := "--heavy-break=charge" in OS.get_cmdline_user_args()      # (made fault: a blow held is no more than a tap. tools/heavy.gd must FAIL)


## What a weapon file says of winding it up ({}: it has none).
func charge_def(weapon_id: String) -> Dictionary:
	var c = weapons.get(weapon_id, {}).get("charge")
	return c if c is Dictionary else {}


## How far this player's blow is wound up, 0 to 1, as this machine has it.
func charge_of(peer: int, weapon_id: String = "") -> float:
	var w: Array = winding.get(peer, [])
	if w.is_empty() or (weapon_id != "" and str(w[0]) != weapon_id):
		return 0.0
	var c := charge_def(str(w[0]))
	return clampf((_now() - float(w[1]) - float(c.get("tap", 0.15))) / maxf(0.05, float(c.get("time", 1.0))), 0.0, 1.0)


## This machine's own player begins to wind up the weapon in hand, or with "" lets it go with no blow.
func wind_up(weapon_id: String) -> void:
	var own := multiplayer.get_unique_id()
	if multiplayer.is_server():
		_wind(own, weapon_id)
		return
	_wind_shown(own, weapon_id)
	if Net.lag > 0.0:
		_later.append([Time.get_ticks_msec() + Net.lag * 500.0, func(): request_wind.rpc_id(1, weapon_id)])
	else:
		request_wind.rpc_id(1, weapon_id)


@rpc("any_peer", "call_remote", "reliable")
func request_wind(weapon_id: String) -> void:
	if multiplayer.is_server():
		_wind(Net.sender(), weapon_id)


## Host: somebody begins, or stops. Only with that weapon in hand, and able to strike with it.
func _wind(peer: int, weapon_id: String) -> void:
	if weapon_id == "":
		_wind_wish.erase(peer)
		_wind_over(peer)
		return
	if weapon_id.length() > 128 or winding.has(peer) or charge_def(weapon_id).is_empty():
		return
	if _may_wind(peer, weapon_id) and _now() >= float(_next_shot.get(peer, 0.0)):
		_wind_wish.erase(peer)
		_wind_count += 1
		_wind_told.rpc(peer, weapon_id, _wind_count)
	elif not _wind_wish.has(peer):
		_wind_wish[peer] = [weapon_id, _now() + 0.6]


## Host: whatever this player was winding up is over, on every machine.
func _wind_over(peer: int) -> void:
	if winding.has(peer):
		_wind_told.rpc(peer, "", int(winding[peer][3]))


## Is this machine's own player's charge gone, with the button still down: the host stopped it, or never let it begin?
func wind_lost(peer: int) -> bool:
	return not winding.has(peer) and not _wind_wish.has(peer)


func _may_wind(peer: int, weapon_id: String) -> bool:
	var p: Node = main.players.get_node_or_null(str(peer)) if main != null else null
	return p != null and str(p.weapon) == weapon_id and not p.in_car and not _dead.has(peer) and not is_dead(peer) and not is_downed(peer) and bool(Rules.get_value("base:weapons", true)) and not (p.figure and not p.figure.can_hold())


@rpc("authority", "call_local", "reliable")
func _wind_told(peer: int, weapon_id: String, number: int) -> void:
	if weapon_id == "":
		if winding.has(peer) and int(winding[peer][3]) == number:
			_wind_shown(peer, "")
	elif peer == multiplayer.get_unique_id() and not multiplayer.is_server():
		if winding.has(peer) and int(winding[peer][3]) == 0:
			winding[peer][3] = number      # (a guest has shown its own already: only which one it is)
	else:
		_wind_shown(peer, weapon_id, number)


func _wind_shown(peer: int, weapon_id: String, number: int = 0) -> void:
	var was: Array = winding.get(peer, [])
	if not was.is_empty() and is_instance_valid(was[2]):
		was[2].queue_free()
	winding.erase(peer)
	if weapon_id == "":
		return
	winding[peer] = [weapon_id, _now(), null, number]
	var p: Node = main.players.get_node_or_null(str(peer))
	var stream: AudioStream = Mods.sound(file_of(charge_def(weapon_id).merged({"mod_dir": weapons[weapon_id].get("mod_dir", "")}), "sound"))
	if p == null or stream == null:
		return
	if stream is AudioStreamWAV and stream.loop_mode == AudioStreamWAV.LOOP_DISABLED:
		stream = stream.duplicate()
		stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		stream.loop_end = int(stream.get_length() * stream.mix_rate)
	var hum := AudioStreamPlayer3D.new()
	hum.stream = stream
	hum.unit_size = 5.0
	hum.max_distance = 60.0
	hum.bus = "Gunfire"
	hum.position = Vector3.UP * 0.3
	hum.volume_db = -60.0
	p.add_child(hum)
	hum.play()
	winding[peer][2] = hum
	_wind_sound(peer)


func _wind_sound(peer: int) -> void:
	var w: Array = winding[peer]
	if not is_instance_valid(w[2]):
		return
	var full := charge_of(peer)
	var c := charge_def(str(w[0]))
	var pitch: Array = c["pitch"] if c.get("pitch") is Array and c["pitch"].size() == 2 else [0.6, 1.8]
	w[2].pitch_scale = clampf(lerpf(float(pitch[0]), float(pitch[1]), full), 0.05, 8.0)
	w[2].volume_db = lerpf(-22.0, -4.0, sqrt(full)) if full > 0.0 else -60.0


## Every frame, every machine: the sounds climb, and whoever can no longer strike is winding nothing up.
func _wind_step() -> void:
	for peer in _wind_wish.keys():
		var wish: Array = _wind_wish[peer]
		if _now() > float(wish[1]):
			_wind_wish.erase(peer)
			if peer != 1 and peer in multiplayer.get_peers():
				_wind_told.rpc_id(peer, peer, "", 0)      # (no: what it shows of its own stops)
		else:
			_wind(peer, str(wish[0]))
	for peer in _wind_ends.keys():
		if _now() >= float(_wind_ends[peer][1]):
			_wind_told.rpc(peer, "", int(_wind_ends[peer][0]))
			_wind_ends.erase(peer)
	for peer in winding.keys():
		if multiplayer.is_server() and not _may_wind(peer, str(winding[peer][0])):
			_wind_over(peer)
		elif main.players.get_node_or_null(str(peer)) == null:
			_wind_shown(peer, "")
		else:
			_wind_sound(peer)


# --- shooting ---

## The local player pulls the trigger. `aim` is the point their crosshair is on.
## The host decides what the shot hits, as always. A guest does not wait to be told: it
## shows its own shot at once (the kick, the flash, the tracer, the bang), worked out
## the same way the host will, and lets the host's word of that shot go by when it comes.
## The spread is drawn from a number sent with the request, so both work out the same.
## `lying`: what the blow is aimed at is lying down (a hand weapon's "ground" move). Returns
## the name of the move made, as this machine worked it out ("" for a gun).
func pull_trigger(weapon_id: String, aim: Vector3, lying: bool = false) -> String:
	var own := multiplayer.get_unique_id()
	if is_downed(own):
		return ""                            # down: no fighting (item 319)
	var own_player: Node = main.local_player()
	if own_player != null and not own_player.armed():
		own_player.set_hands(true)           # a trigger pulled with free hands draws first (the host is told before the shot)
		hands_stats["drawn"] += 1
	if multiplayer.is_server():
		return str(last_move.get(own, "")) if fire(own, weapon_id, aim) else ""
	var own_body: Node3D = main.local_player()
	var move := ""
	if str(weapons.get(weapon_id, {}).get("kind", "hitscan")) == "melee" and own_body != null:
		move = next_move(own, weapon_id, Vector2(own_body.velocity.x, own_body.velocity.z).length(), lying)
	var number := (randi() & 0x3fffffff) | 1
	if Net.predict and _fire_here(weapon_id, aim, number, move):
		_mine[number] = Time.get_ticks_msec()
	if Net.lag > 0.0:
		_later.append([Time.get_ticks_msec() + Net.lag * 500.0, func(): request_fire.rpc_id(1, weapon_id, aim, number)])
	else:
		request_fire.rpc_id(1, weapon_id, aim, number)
	return move


## Which of a hand weapon's moves this player's next blow is, and note that it was made:
## "ground" at someone lying down, "running" at a run, else the next step of its "combo"
## ("c0", "c1", ...; the steps go on while blows follow each other inside "combo_window"),
## or "" for a weapon with no moves. The host works it out for everyone; a guest works out
## its own as well, to show its blow without waiting.
func next_move(peer: int, weapon_id: String, speed: float, lying: bool) -> String:
	var def: Dictionary = weapons.get(weapon_id, {})
	var now := _now()
	var last: Array = _combo.get(peer, ["", -1, -100.0])
	var step := -1
	var move := ""
	if lying and def.get("ground") is Dictionary:
		move = "ground"
	elif def.get("running") is Dictionary and speed >= float(def["running"].get("speed", 6.5)):
		move = "running"
	elif def.get("combo") is Array and not def["combo"].is_empty():
		var going: bool = str(last[0]) == weapon_id and now - float(last[2]) <= float(def.get("combo_window", 0.9))
		step = (int(last[1]) + 1) % def["combo"].size() if going else 0
		move = "c%d" % step
	_combo[peer] = [weapon_id, step, now]
	last_move[peer] = move
	return move


## What a move changes about the plain blow ({} for none): see the top of this file.
func move_of(def: Dictionary, move: String) -> Dictionary:
	if move.begins_with("c") and move.substr(1).is_valid_int():
		var steps = def.get("combo")
		var i := int(move.substr(1))
		return steps[i] if steps is Array and i >= 0 and i < steps.size() and steps[i] is Dictionary else {}
	var found = def.get(move) if move != "" else null
	return found if found is Dictionary else {}


## Is this someone who does not know a blow is coming: a person neither angry nor
## frightened, with the blow coming from within the arc behind them?
func _unaware(target: Node, from: Vector3, conf: Dictionary) -> bool:
	if not (target is Node3D) or target.get("angry") == null or target.get("dead") == true or target.get("limp") == true:
		return false
	if float(target.get("angry")) > 0.0 or float(target.get("scared")) > 0.0:
		return false
	var to_blow: Vector3 = from - target.global_position
	to_blow.y = 0.0
	var front: Vector3 = target.global_basis.z          # (people face their own +Z)
	front.y = 0.0
	if to_blow.length() < 0.01 or front.length() < 0.01:
		return false
	return rad_to_deg(front.angle_to(to_blow)) >= 180.0 - float(conf.get("arc", 110.0)) * 0.5


## How fast the host has seen a player moving over the ground, in metres a second.
func speed_seen(peer: int) -> float:
	return float(_fall_of.get(peer, {}).get("across", 0.0))


## The fastest the host has seen this player move over the last third of a second. A bail
## is judged by this: a guest's word that it has bailed comes a trip late, and by then the
## body has stopped against what threw it (two-copy test, a 150 ms line: 4.9 m/s seen of 7.8).
func speed_peak(peer: int) -> float:
	var most := speed_seen(peer)
	for v in _fall_of.get(peer, {}).get("lately", []):
		if _watch_clock - float(v[0]) <= 0.35:
			most = maxf(most, float(v[1]))
	return most


@rpc("any_peer", "call_local", "reliable")
func request_fire(weapon_id: String, aim: Vector3, number: int = 0) -> void:
	if not multiplayer.is_server():
		return
	if not Net.hole("fire") and (not Net.finite(aim) or weapon_id.length() > 128):     # (a NaN aim is a NaN ray, and a NaN push on whatever it meets)
		Net.refuse("fire")
		return
	if not armed_of(Net.sender()) and not Player.HANDS_OLD:          # free hands: the host does not take the shot (item 178)
		hands_stats["refused"] += 1
		_wind(Net.sender(), "")
		return
	fire(Net.sender(), weapon_id, aim, number)


## A guest's own shot, shown on its own machine without waiting. Nothing is hurt by it:
## the same rays the host will cast, against this machine's copy of the world, for the
## tracers and the dust. False if the host is going to refuse the shot.
func _fire_here(weapon_id: String, aim: Vector3, number: int, move: String = "") -> bool:
	var def: Dictionary = weapons.get(weapon_id, {})
	var p: Node3D = main.local_player()
	if def.is_empty() or p == null or not bool(Rules.get_value("base:weapons", true)) or p.in_car or p.dead:
		return false
	if p.figure and not p.figure.can_hold():
		return false
	var from: Vector3 = p.global_position + Vector3.UP * p.shot_height()
	if (aim - from).length() < 0.05:
		return false
	var reach := float(def.get("range", 60.0))
	var ends := PackedVector3Array()
	if str(def.get("kind", "hitscan")) == "launcher":
		ends.append(from + _launch_push(def, from, aim))       # (the shell is made where the shot is shown)
	else:
		for d: Vector3 in _spray(def, from, aim, (-float(def.get("spread", 0.0)) * (1.0 - p.steadiness()) + _hand_spread(def, multiplayer.get_unique_id())), number):
			var hit: Dictionary = ray(def, from, from + d * reach, [p.get_rid()])
			ends.append(hit.position if hit.has("position") else from + d * reach)
	stats["own_at_once"] += 1
	last_own_shot = {"number": number, "from": from, "ends": ends, "steady": p.steadiness()}
	_show_shot(weapon_id, from, ends, multiplayer.get_unique_id(), move)
	return true


## The way each of a weapon's shots leaves: one direction per pellet, spread inside its
## cone. number 0 = draw the spread afresh; otherwise the same number gives the same spread.
func _spray(def: Dictionary, from: Vector3, aim: Vector3, extra_spread: float, number: int) -> Array:
	var rng := RandomNumberGenerator.new()
	if number != 0:
		rng.seed = number
	else:
		rng.randomize()
	var dir := (aim - from).normalized()
	var side := dir.cross(Vector3.UP)
	side = side.normalized() if side.length() > 0.01 else Vector3.RIGHT
	var up := side.cross(dir)
	var cone := tan(deg_to_rad(float(def.get("spread", 0.0)) + extra_spread))
	var out: Array = []
	if def.get("kind") == "flame":
		# A solid centre for accurate close work and evenly spaced edge samples.
		# The host and the predicting guest use the same ring for a shot number.
		out.append(dir)
		var count := clampi(int(def.get("pellets", 7)) - 1, 3, 12)
		var angle := rng.randf() * TAU
		for i in count:
			var a := angle + TAU * i / count
			out.append((dir + (side * cos(a) + up * sin(a)) * cone).normalized())
		return out
	for i in maxi(1, int(def.get("pellets", 1))):
		var d := dir
		if cone > 0.0:
			var turn := rng.randf() * TAU
			var off := sqrt(rng.randf()) * cone
			d = (dir + side * cos(turn) * off + up * sin(turn) * off).normalized()
		out.append(d)
	return out


## What a weapon's shot from `from` to `to` meets first. A bullet goes on through a shop's window (core/windows.gd):
## "through" holds the places where it did. No "position": it met nothing. Every line a gun's shot is tried or made
## along uses this, on every machine, so the crosshair, a guest's own shot and the host's agree.
func ray(def: Dictionary, from: Vector3, to: Vector3, exclude: Array = []) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(from, to)
	q.exclude = exclude
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var hit: Dictionary = space.intersect_ray(q)
	var panes = main.get("windows")
	if panes == null or str(def.get("kind", "hitscan")) != "hitscan":
		return hit
	var through: Array = []
	while not hit.is_empty() and through.size() < 8 and panes.lets_through(hit.position, hit.collider):
		through.append(hit.position)
		if (hit.position as Vector3).distance_to(to) <= 0.01:
			hit = {}
			break
		q.from = hit.position + (to - from).normalized() * 0.01
		hit = space.intersect_ray(q)
	if not through.is_empty():
		hit["through"] = through
	return hit


## What a shot along `look` from `start` (on the line of the player's view) is aimed at: the
## ray's hit, with "at" its position, or with only "at", the point the weapon's range away
## when the ray meets nothing. (core/player.gd fires with it; tools/heavy.gd checks it.)
func aim_along(def: Dictionary, start: Vector3, look: Vector3, exclude: Array = []) -> Dictionary:
	var far := start + look.normalized() * maxf(20.0, float(def.get("range", 60.0)))
	var hit := ray(def, start, far, exclude)
	hit["at"] = hit["position"] if hit.has("position") else far
	return hit


## The file a weapon's "sound", "model" or "shell" names: in the weapon's own mod
## ("sounds/rivet.wav"), or another mod's, its id before a colon ("base:models/smg.glb"), so a mod
## weapon can borrow the base game's gun model (mods/example_weapon/). "" if it names nothing.
func file_of(def: Dictionary, key: String) -> String:
	var given := str(def.get(key, ""))
	return Mods.model_path(str(def.get("mod_dir", "")), given) if given != "" else ""


## Host only. Returns true if the shot was allowed. A blow that was being wound up is over either way.
func fire(peer: int, weapon_id: String, aim: Vector3, number: int = 0) -> bool:
	var wished := _wind_wish.erase(peer)
	var wound_up := int(winding[peer][3]) if winding.has(peer) else 0
	_blow = [wound_up, charge_of(peer, weapon_id)]
	var made := _fire_for(peer, weapon_id, aim, number)
	_blow = [0, 0.0]
	if winding.has(peer):
		_wind_over(peer)                     # (refused, or it showed nothing)
	elif wound_up != 0:
		_wind_ends[peer] = [wound_up, _now() + 0.4]      # (the blow's own message ends it; this is for whoever lost that, and comes after it)
	elif wished and peer != 1 and peer in multiplayer.get_peers():
		_wind_told.rpc_id(peer, peer, "", 0)      # (it never began here: what the guest shows of its own stops)
	return made


func _fire_for(peer: int, weapon_id: String, aim: Vector3, number: int) -> bool:
	var def: Dictionary = weapons.get(weapon_id, {})
	if def.is_empty() or not bool(Rules.get_value("base:weapons", true)):
		return false
	var p: Node3D = main.players.get_node_or_null(str(peer))
	if p == null or p.in_car or _dead.has(peer) or is_downed(peer):
		return false
	if p.figure and not p.figure.can_hold():       # nothing to hold it with
		return false
	var now := _now()
	if now < float(_next_shot.get(peer, 0.0)):
		return false
	# A little slack, so a shot that arrives slightly early over the network still counts.
	var move := ""
	if str(def.get("kind", "hitscan")) == "melee":
		move = next_move(peer, weapon_id, speed_seen(peer), false)
		_open_until[peer] = now + float(def.get("block", {}).get("open", 0.35)) if def.get("block") is Dictionary else now
	var wound := charge_of(peer, weapon_id)
	var wait: float = float(move_of(def, move).get("wait", 0.0))
	if wound > 0.0:
		wait = charged_wait(def, wound)
	_next_shot[peer] = now + 0.85 * (wait if wait > 0.0 else 1.0 / maxf(0.1, float(def.get("rate", 2.0))))
	# Crouched, the shot leaves lower and the spread is tighter (the guest's own picture of it does the same).
	shoot(weapon_id, p.global_position + Vector3.UP * p.shot_height(), aim, peer, [p.get_rid()], (-float(def.get("spread", 0.0)) * (1.0 - p.steadiness()) + _hand_spread(def, peer)), 1.0, number, move, {}, 0.0 if fault_no_charge else wound)
	return true


## Seconds before the next blow, after one wound up this far.
func charged_wait(def: Dictionary, wound: float) -> float:
	var plain := 1.0 / maxf(0.1, float(def.get("rate", 2.0)))
	return lerpf(plain, float(def["charge"].get("wait", plain)), wound) if def.get("charge") is Dictionary else plain


## Host only. Fire a weapon from anywhere at a point: a player's shot, a patrol car, a turret
## a mod adds. `by` is the peer to blame (0 = nobody), `exclude` the bodies the shot ignores
## (pass get_rid() of the shooter). Returns how many rays hit something. `number` fixes the
## spread (see pull_trigger); leave it 0.
## `move`: which of a hand weapon's moves this is (see next_move); landing on someone who is
## lying down it becomes the weapon's "ground" move whatever it was. `wound`: how far it was wound up
## (0 to 1, for a weapon with a "charge").
func shoot(weapon_id: String, from: Vector3, aim: Vector3, by: int = 0, exclude: Array = [], extra_spread: float = 0.0, damage_scale: float = 1.0, number: int = 0, move: String = "", blame: Dictionary = {}, wound: float = 0.0) -> int:
	var def: Dictionary = weapons.get(weapon_id, {})
	if def.is_empty() or not multiplayer.is_server() or (aim - from).length() < 0.05:
		return 0
	if str(def.get("kind", "hitscan")) == "launcher":
		# A shell, not a ray: every machine makes its own to look at where the shot is shown
		# (_show_shot), and the host's is the one that bursts.
		var way := _launch_push(def, from, aim)
		stats["shots"] += 1
		get_tree().call_group("npcs", "hear_shot", from, float(def.get("noise", 45.0)), by, missed_by(from, PackedVector3Array([aim]), exclude) if by != 0 else INF)
		if by != 0:
			last_move[by] = ""
		Hooks.emit("weapon_fired", {"by": by, "weapon": weapon_id, "hits": 0, "from": from, "move": ""})
		_fired.rpc(weapon_id, from, PackedVector3Array([from + way]), by, number, "", _blow[0], _blow[1])
		return 0
	var reach := float(def.get("range", 60.0))
	var more: Dictionary = def["charge"] if wound > 0.0 and def.get("charge") is Dictionary else {}
	var amount := float(def.get("damage", 10.0)) * damage_scale * lerpf(1.0, float(more.get("damage", 1.0)), wound)
	var push := float(def.get("push", 100.0)) * lerpf(1.0, float(more.get("push", 1.0)), wound)
	var throw := float(def.get("throw", 0.0)) * lerpf(1.0, float(more.get("throw", 1.0)), wound)
	var ends := PackedVector3Array()
	var hits := 0
	var wounds: Dictionary = def["wounds"] if def.get("wounds") is Dictionary else {}
	var blows: Dictionary = {}           # body -> {part: harm}: this one shot's harm to each body (see figure.hit_part, "opens")
	var burning := str(def.get("kind", "")) == "flame"
	for d: Vector3 in _spray(def, from, aim, extra_spread, number):
		var start := from
		var skip: Array = exclude.duplicate()
		var left := float(wounds.get("pierce", 0.0))      # metres of body this round can still get through
		var keep := 1.0                                    # the share of its harm it still has
		var end := from + d * reach
		for passed in 4:                                   # (through one body into the next, a few at most)
			var hit: Dictionary = ray(def, start, from + d * reach, skip)
			for pane: Vector3 in hit.get("through", []):       # (a shop's window on the way: it breaks)
				main.windows.shot(pane)
			if not hit.has("position"):
				end = from + d * reach
				break
			if passed == 0:
				hits += 1
			end = hit.position
			var target: Node = hit.collider
			if burning and blows.has(target):
				break   # repeated samples still stop at the same wall
			if def.get("ground") is Dictionary and target.get("limp") == true:
				move = "ground"
			elif def.get("behind") is Dictionary and _unaware(target, from, def["behind"]):
				move = "behind"
			var how: Dictionary = move_of(def, move)
			var gap: float = from.distance_to(hit.position)
			var details := {"weapon": weapon_id, "at": hit.position, "dir": d, "from": from,
				"sever": bool(def.get("severs", true)) and bool(wounds.get("severs", true)) and gap <= float(wounds.get("severs_within", INF)),
				"opens": bool(wounds.get("opens", false)) and gap <= float(wounds.get("opens_within", INF)),
				"blow": blows.get_or_add(target, {}),
				"floors": bool(how.get("floors", def.get("floors", false))), "move": move, "bleeds": def.get("bleeds")}
			details.merge(blame)          # (a person's blow: by_who and by_body, docs/people.md Job 2; `by` stays 0, so no player is blamed)
			if def.has("throw"):
				details["throw"] = throw
				details["lift"] = float(def.get("lift", 0.0))
			# A round in a person goes through them if there is less of them on its line than it
			# can get through ("pierce"), and lodges if not.
			var through := false
			var fig = target.get("figure")
			if (target is Player or target.is_in_group("npcs")) and fig != null and is_instance_valid(fig) and str(def.get("kind", "hitscan")) == "hitscan":
				var depth := 0.0
				var back: Vector3 = hit.position - d * 0.6              # (from just before the body, so the part it entered counts whole)
				for part_name in fig.parts:
					depth += fig.path_through(str(part_name), back, d)
				through = left > 0.0 and depth < left
				details["wound"] = {"part": fig.part_at(hit.position), "in": hit.position, "out": hit.position + d * depth, "through": through, "depth": depth}
				if through:
					left -= depth
			if burning:
				details["burn"] = true
				details["ignite"] = float(def.get("ignite", 0.0))
			if target is RigidBody3D and not target.freeze and not burning:
				var shove := push * float(how.get("push", 1.0)) * keep
				if def.has("throw"):                 # no faster than this, whatever it weighs
					shove = minf(shove, target.mass * throw)
					blasts["thrown"] += 1
				target.sleeping = false
				target.apply_impulse((d + Vector3.UP * float(def.get("lift", 0.0))).normalized() * shove, hit.position - target.global_position)
			damage(target, amount * float(how.get("damage", 1.0)) * keep * _falloff(wounds, gap), by, details)
			if not burning and target is StaticBody3D and main.get("windows") != null:      # a building: the window there breaks (core/windows.gd)
				if not main.windows.shot(hit.position) and main.get("bullet_marks") != null and not hit.normal.is_zero_approx():
					main.bullet_marks.shot(hit.position, hit.normal)      # (a wall that was not a pane, the road, the ground: it keeps the mark)
			if not through:
				break
			wound_stats["through"] += 1
			keep *= float(wounds.get("keeps", 0.6))
			skip.append(target.get_rid())
			start = hit.position
		ends.append(end)
	stats["shots"] += 1
	stats["hits"] += hits
	# Gunfire is loud: everyone on foot nearby hears it. "noise" in the weapon file is the distance.
	# They are told how near the shot came to anybody (item 169): a shot into a hydrant frightens
	# people but is nobody's business to phone in; a shot at a person is.
	var noise := float(def.get("noise", 0.0 if str(def.get("kind", "hitscan")) == "melee" else 45.0))
	if noise > 0.0:
		get_tree().call_group("npcs", "hear_shot", from, noise, by, missed_by(from, ends, exclude) if by != 0 else INF)
	if by != 0:
		last_move[by] = move
	Hooks.emit("weapon_fired", {"by": by, "weapon": weapon_id, "hits": hits, "from": from, "move": move, "ends": ends, "number": number})
	_fired.rpc(weapon_id, from, ends, by, number, move, _blow[0], _blow[1])
	return hits


## How near a shot came to a person (metres; 0 if it hit one, INF if nobody was near): the
## least distance from a living person on foot or a player, other than the bodies in `exclude`
## (the shooter), to any of the lines from `from` to `ends`. A listener who would phone the
## police compares it with their crowd file's "shot_at_within" (core/npc.gd hear_shot, item 169):
## a gun used on somebody is a crime to report, a shot into a hydrant or a bin is not.
## --scenery-break=calls says 0 every time (every shot was at somebody, as before item 169):
## tools/scenery_shots.gd must FAIL.
var _scenery_break := OS.get_cmdline_user_args().has("--scenery-break=calls")
func missed_by(from: Vector3, ends: PackedVector3Array, exclude: Array = []) -> float:
	if _scenery_break:
		return 0.0
	var reach := 0.0
	for e in ends:
		reach = maxf(reach, from.distance_to(e))
	var people: Array = get_tree().get_nodes_in_group("npcs")
	if main.get("players") != null:
		people.append_array(main.players.get_children())
	var least := INF
	for who in people:
		if not who is CollisionObject3D or not is_instance_valid(who) or who.get("dead") == true or exclude.has(who.get_rid()):
			continue
		var at: Vector3 = who.global_position
		if at.distance_to(from) > reach + 3.0:
			continue
		for e in ends:
			var way := e - from
			if way.length() < 0.01:
				continue
			for up: float in [0.0, 0.9]:       # (the body's middle and its chest: a line over the head still counts as at them)
				var p := at + Vector3.UP * up
				# Only somebody out in front of the muzzle is shot at: one standing beside or behind
				# the shooter as they fire at a hydrant (or into the air) is not (tools/crowd_fight.gd's
				# pavement: the one just punched, 1.4 m off, was phoned in for a shot straight up).
				if (p - from).dot(way.normalized()) < SHOT_AT_FROM:
					continue
				least = minf(least, p.distance_to(Geometry3D.get_closest_point_to_segment(p, from, e)))
	return least
const SHOT_AT_FROM := 1.0       # metres out from the muzzle along the shot before a person counts as in its way


## How much of a shot's harm is left at `gap` metres: "falloff": [full to, least from, least]
## in the weapon's "wounds" (a shotgun's pellets spend themselves). 1 without it.
func _falloff(wounds: Dictionary, gap: float) -> float:
	var f = wounds.get("falloff")
	if not (f is Array) or f.size() < 3:
		return 1.0
	var near := float(f[0])
	var far := maxf(near + 0.01, float(f[1]))
	return lerpf(1.0, float(f[2]), clampf((gap - near) / (far - near), 0.0, 1.0))


## Host: a wound to a person (a hole, a part laid open, a body blown apart). Kept on their
## figure here, told to every machine (_wounded), and given to mods as the "wound" event:
##     {id (a player) or entity, part, kind ("in", "out", "lodged", "opened", "pulped"), at, weapon}
func _wound(body: Node, part: String, kind: String, at: Vector3, weapon_id: String) -> void:
	wound_stats[kind] = int(wound_stats.get(kind, 0)) + 1
	var peer: int = body.peer_id if body is Player else 0
	Hooks.emit("wound", {"id": peer, "entity": null if peer != 0 else body, "part": part, "kind": kind, "at": at, "weapon": weapon_id})
	_wounded.rpc(peer, "" if peer != 0 else str(body.name), part, kind, at)


## Every machine: the host's word of a wound (see _wound). Holes go on the figure's list for
## the art to draw; an opened part opens; a body blown apart comes apart here too.
@rpc("authority", "call_local", "reliable")
func _wounded(peer: int, entity: String, part: String, kind: String, at: Vector3) -> void:
	var body: Node = main.players.get_node_or_null(str(peer)) if peer != 0 else main.entities.get_node_or_null(entity)
	var fig = body.get("figure") if body != null else null
	if fig == null or not is_instance_valid(fig):
		return
	if kind == "whole":
		fig.opened.clear()
		fig.wounds.clear()
		fig.broken.clear()
		fig.chunks_made.clear()
		fig.pulped = false
		return
	if not bool(Rules.get_value("base:gore", true)):
		return                     # (the host's rule, which every guest holds: core/rules.gd. The host sends none with it off; this keeps a guest clean of any that crossed with the switch)
	wounds_seen += 1
	if kind == "opened":
		fig.open_part(part, multiplayer.is_server())       # (the host's own already burst when it happened)
		wounds_kept += int(fig.opened.has(part))
	elif kind == "pulped":
		if not fig.pulped:
			fig.pulp(at)
		wounds_kept += 1
	else:
		wounds_kept += int(fig.add_wound(part, at, kind))


## The host's word that a shot was fired, on every machine. A guest that has already
## shown this shot of its own lets it go by.
@rpc("authority", "call_local", "unreliable")
func _fired(weapon_id: String, from: Vector3, ends: PackedVector3Array, by: int = 0, number: int = 0, move: String = "", ended: int = 0, wound: float = 0.0) -> void:
	if lose_fired:
		return
	if Net.lag > 0.0 and not multiplayer.is_server():
		_later.append([Time.get_ticks_msec() + Net.lag * 500.0, func(): _fired_now(weapon_id, from, ends, by, number, move, ended, wound)])
	else:
		_fired_now(weapon_id, from, ends, by, number, move, ended, wound)


func _fired_now(weapon_id: String, from: Vector3, ends: PackedVector3Array, by: int, number: int, move: String = "", ended: int = 0, wound: float = 0.0) -> void:
	if number != 0 and _mine.has(number):
		_mine.erase(number)
		stats["own_echoes"] += 1
		return
	if by != 0 and by == multiplayer.get_unique_id() and not multiplayer.is_server():
		stats["own_late"] += 1         # a shot of this guest's own that it only sees now (the old way, or one it wrongly thought would be refused)
	_show_shot(weapon_id, from, ends, by, move, ended, wound)


## A busy frame can skip the extra light. The visible effect still plays.
## Only borrow idle lights so an older timer cannot turn off a later flash.
func _flash(at: Vector3, reach: float, energy: float, tint: Color, seconds: float, fade: bool) -> void:
	var lamp: OmniLight3D
	for candidate in _flashes:
		if not candidate.visible:
			lamp = candidate
			break
	if lamp == null:
		if _flashes.size() >= MAX_FLASHES:
			return
		lamp = OmniLight3D.new()
		lamp.hide()
		_fx.add_child(lamp)
		_flashes.append(lamp)
	lamp.position = at
	lamp.omni_range = reach
	lamp.light_color = tint
	lamp.light_energy = energy
	lamp.show()
	var life := lamp.create_tween()
	if fade:
		life.tween_property(lamp, "light_energy", 0.0, seconds)
	else:
		life.tween_interval(seconds)
	life.tween_callback(lamp.hide)


## The flash, the tracer, the dust and the bang, on this machine. `ended`: the number of the charge this
## blow let go and `wound` how far it was, as the host tells it (a late word of one blow leaves the next
## charge alone); -1 for a guest's own, shown at once: whatever it was winding up.
func _show_shot(weapon_id: String, from: Vector3, ends: PackedVector3Array, by: int = 0, move: String = "", ended: int = -1, wound: float = 0.0) -> void:
	stats["seen"] += 1
	if by != 0 and by == multiplayer.get_unique_id():
		last_own_shown = Time.get_ticks_msec()
	var def: Dictionary = weapons.get(weapon_id, {})
	if ended < 0:
		wound = charge_of(by, weapon_id)
	charge_last[by] = wound
	if winding.has(by) and (ended < 0 or int(winding[by][3]) == ended):
		_wind_shown(by, "")
	var launcher := str(def.get("kind", "hitscan")) == "launcher"
	if launcher and not ends.is_empty():
		_add_shell(weapon_id, from, ends[0] - from, by)
	if weapon_id == bare and by != 0:             # empty hands threw a blow: the fists come up (on every machine, a window or none)
		var puncher: Node = main.players.get_node_or_null(str(by))
		if puncher != null and puncher.has_method("raise_fists") and puncher.weapon == "":
			puncher.raise_fists()
	preload("res://core/foley.gd").shot(main, def, from, ends)      # where each round met something, its sound (card S01; counted with no screen too)
	if DisplayServer.get_name() == "headless":
		return
	var gun := str(def.get("kind", "hitscan")) != "melee"
	# What you see starts at the muzzle of the gun in the shooter's hand (the shot itself
	# was worked out by the host from the shooter's chest).
	var start := from
	var shooter: Node = main.players.get_node_or_null(str(by)) if by != 0 else null
	if gun and shooter != null and shooter.has_method("muzzle"):
		start = shooter.muzzle()
	if shooter != null and shooter.has_method("kicked"):
		shooter.kicked(def, move)
	var burning := str(def.get("kind", "")) == "flame"
	if burning:
		_flame_jet(start, ends)
	elif gun:
		_flash(start, 7.0, 3.0, Color(1.0, 0.85, 0.55), 0.05, false)
		if not ends.is_empty() and (launcher or ends[0].distance_to(start) > 0.3):
			# The flame at the muzzle: a small bright block, a different size and turn each shot.
			var flame := MeshInstance3D.new()
			var fm := BoxMesh.new()
			fm.size = Vector3(randf_range(0.04, 0.07), randf_range(0.04, 0.07), randf_range(0.1, 0.18))
			flame.mesh = fm
			flame.material_override = _glow_mat(Color(1.0, 0.82, 0.45))
			flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_fx.add_child(flame)
			var along := (ends[0] - start).normalized()
			flame.look_at_from_position(start + along * fm.size.z * 0.5, start + along * 2.0, Vector3.UP if absf(along.y) < 0.99 else Vector3.RIGHT)
			flame.rotate(along, randf() * TAU)
			get_tree().create_timer(0.05).timeout.connect(flame.queue_free)
	for end in ends:
		if launcher or burning:
			break
		if gun:
			_tracer(start, end)
		if end.distance_to(from) < float(def.get("range", 60.0)) - 0.01:
			_puff(end, float(def.get("puff", 0.10 if gun else 0.16)) * (1.0 + wound))
	var stream: AudioStream = Mods.sound(file_of(def, "sound")) if preload("res://core/foley.gd").own_sound(def, from, ends) else null      # (a hand weapon's blow that met nothing is its swing alone: card S01)
	if stream:
		# One held voice per shooter (item 641): a flame's pulse every eighth of a second does not start a
		# new layered one-shot; the one sounding follows the muzzle and the next starts when it ends.
		var held = _flame_voice.get(by) if burning else null
		if held != null and is_instance_valid(held) and held.playing:
			held.position = start
			return
		var player := AudioStreamPlayer3D.new()
		player.stream = stream
		if burning:
			_flame_voice[by] = player
		player.position = start
		player.unit_size = float(def.get("loudness", 14.0))
		player.max_distance = 250.0
		player.pitch_scale = randf_range(0.96, 1.04) * (1.0 - 0.2 * wound)      # (wound up: deeper, and further off)
		player.volume_db = 3.0 * wound
		player.bus = "Gunfire"
		_fx.add_child(player)
		player.finished.connect(player.queue_free)
		player.play()


# A single batched, short-lived plume per pulse. The sampled endpoints already
# include any cover, so both predicted and replicated fire stop at the hit.
var _ember: SphereMesh


func _flame_jet(start: Vector3, ends: PackedVector3Array) -> void:
	if ends.is_empty():
		return
	if _ember == null:
		_ember = SphereMesh.new()
		_ember.radial_segments = 7
		_ember.rings = 3
		_ember.height = 1.0
		var mat := StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo = true
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_ember.material = mat
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = true
	batch.mesh = _ember
	batch.instance_count = ends.size() * 12
	var index := 0
	for ray in ends.size():
		var axis := ends[ray] - start
		var reach := axis.length()
		if reach < .05:
			continue
		var basis := Basis.looking_at(axis.normalized(), Vector3.RIGHT if absf(axis.y) > .98 * reach else Vector3.UP)
		for i in 12:
			var t := (i + .5) / 12.0
			var width := minf(.09 + t * reach * .115, reach * .44)
			var length := minf(reach * .18, reach * 2.0 * minf(t, 1.0 - t))
			var hot := Color(1, .93, .35, .94) if ray == 0 else Color(1, .56, .06, .64)
			var c := hot.lerp(Color(1, .10, .01, .18), t * t)
			var shape := basis * Basis.from_scale(Vector3(width, width, length))
			batch.set_instance_transform(index, Transform3D(shape, axis * t))
			batch.set_instance_color(index, c)
			index += 1
	batch.visible_instance_count = index
	var jet := MultiMeshInstance3D.new()
	jet.multimesh = batch
	jet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_fx.add_child(jet)
	jet.global_position = start
	var tw := jet.create_tween().set_parallel()
	tw.tween_property(jet, "position:y", jet.position.y + .28, .19)
	tw.tween_property(jet, "transparency", 1.0, .15).set_delay(.04)
	tw.chain().tween_callback(jet.queue_free)


# --- shells and bursts ---

func _gravity() -> float:
	return float(PhysicsServer3D.area_get_param(main.get_world_3d().space, PhysicsServer3D.AREA_PARAM_GRAVITY))


## The way a launcher's shell leaves so that its arc passes through `aim` (the lower of the
## two arcs that do), but lifted above the straight line to the point by no more than the
## weapon's "loft" (degrees). A point further than that (or out of reach) gets the whole
## loft and the shell comes down short of it. So the lift grows smoothly with the distance
## and stops at the loft: up to iteration 132 a point just in reach was lobbed at 40
## degrees and one just out of it shot straight, and as the point under nothing is the
## weapon's range away, near the edge of reach, a level aim at the sky went up 36 degrees
## and one 3 degrees higher went straight (walaby: "some angles that are greatly
## exaggerated and others are not"; tools/heavy.gd checks every compass angle and pitch).
## Nothing pulls the shell down: straight at the point.
func _launch_way(def: Dictionary, from: Vector3, aim: Vector3) -> Vector3:
	var straight := (aim - from).normalized()
	var g := _gravity() * float(def.get("drop", 1.0))
	var v := float(def.get("speed", 45.0))
	var flat := Vector3(aim.x - from.x, 0.0, aim.z - from.z)
	var across := flat.length()
	if g <= 0.01 or across < 0.5:
		return straight
	var up := aim.y - from.y
	var line := atan2(up, across)
	var under := v * v * v * v - g * (g * across * across + 2.0 * up * v * v)
	# (Out of reach: the angle the lower arc reaches at the edge of reach, so nothing jumps there.)
	var rise := atan2(v * v - sqrt(maxf(under, 0.0)), g * across)
	rise = clampf(rise, line, line + deg_to_rad(float(def.get("loft", 90.0))))
	rise = minf(rise, maxf(line, deg_to_rad(85.0)))        # never over the top and backwards
	return (flat / across * cos(rise) + Vector3.UP * sin(rise)).normalized()


## _launch_way, as long as the shell leaves fast: 1 is the file's "speed". A point the whole loft reaches at
## that speed gets 1; one further off, just enough more to come down on it. Up to 2026-12-23 the shell fell short
## of every such point (the launcher's: past about 55 m of its range of 100; tools/launcher_aim.gd).
var launch_hardest := 1.5            # the most, as a share of "speed": gravity turned right up still wins

func _launch_push(def: Dictionary, from: Vector3, aim: Vector3) -> Vector3:
	var way := _launch_way(def, from, aim)
	var g := _gravity() * float(def.get("drop", 1.0))
	var across := Vector2(aim.x - from.x, aim.z - from.z).length()
	var flat := Vector2(way.x, way.z).length()
	if g <= 0.01 or across < 0.5 or flat < 0.01:
		return way
	var over := across * way.y / flat - (aim.y - from.y)      # how far over the point it would pass if nothing pulled it down
	if over < 0.01:
		return way
	var need := sqrt(g * 0.5 / over) * across / flat           # it is there after across / (need * flat) s, and has fallen `over`
	return way * clampf(need / maxf(0.1, float(def.get("speed", 45.0))), 1.0, launch_hardest)


## A shell leaves, on this machine. `way`: where to, as long as it leaves fast (_launch_push). It flies
## the same arc on every machine; the host's bursts where it lands, the others just stop there and are
## told of the burst.
func _add_shell(weapon_id: String, from: Vector3, way: Vector3, by: int) -> void:
	var def: Dictionary = weapons.get(weapon_id, {})
	var shooter: Node = main.players.get_node_or_null(str(by)) if by != 0 else null
	var out := from + way.normalized() * 0.7                  # clear of the hands; but never through a wall the shooter stands against
	var q := PhysicsRayQueryParameters3D.create(from, out)
	q.exclude = [shooter.get_rid()] if shooter is CollisionObject3D else []
	if not main.get_world_3d().direct_space_state.intersect_ray(q).is_empty():
		out = from
	var s := {"weapon": weapon_id, "at": out, "vel": way * float(def.get("speed", 45.0)), "by": by, "age": 0.0,
		"fuse": float(def.get("fuse", 5.0)), "drop": float(def.get("drop", 1.0)), "exclude": [shooter.get_rid()] if shooter is CollisionObject3D else [], "node": null}
	if DisplayServer.get_name() != "headless":
		var node: Node3D = null
		if def.has("shell"):
			node = Mods.model(file_of(def, "shell"))
			if node:
				Look.convert(node, {}, true)
		if node == null:
			var ball := MeshInstance3D.new()
			var sm := SphereMesh.new()
			sm.radius = 0.05
			sm.height = 0.1
			sm.radial_segments = 6
			sm.rings = 3
			ball.mesh = sm
			ball.material_override = Look.mat("#3a3f33")
			node = ball
		_fx.add_child(node)
		node.global_position = s["at"]
		s["node"] = node
	shells.append(s)


func _move_shells(delta: float) -> void:
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var g := _gravity()
	var still: Array = []
	for s: Dictionary in shells:
		s["age"] += delta
		var vel: Vector3 = s["vel"]
		vel.y -= g * float(s["drop"]) * delta
		var at: Vector3 = s["at"]
		var to: Vector3 = at + vel * delta
		var q := PhysicsRayQueryParameters3D.create(at, to)
		q.exclude = s["exclude"]
		var hit: Dictionary = space.intersect_ray(q)
		var where := to
		var over: bool = float(s["age"]) >= float(s["fuse"]) or to.y < -300.0
		if not hit.is_empty():
			over = true
			where = hit.position + hit.normal * 0.12
		var node = s["node"]
		if not over:
			s["at"] = to
			s["vel"] = vel
			if node != null and is_instance_valid(node):
				node.look_at_from_position(to, to - vel, Vector3.UP if absf(vel.normalized().y) < 0.99 else Vector3.RIGHT)      # nose (+Z) first
				s["puffs"] = int(s.get("puffs", 0)) + 1
				if int(s["puffs"]) % 2 == 0:        # a thin trail of smoke, so the arc can be seen
					_puff(at, 0.06)
			still.append(s)
			continue
		if node != null and is_instance_valid(node):
			node.queue_free()
		if multiplayer.is_server():
			explode(where, {}, int(s["by"]), str(s["weapon"]))
	shells = still


## What a burst does and looks like: the "blast" of the weapon named, or of the first
## weapon that has one, with `conf` on top.
func _blast_of(weapon_id: String, conf: Dictionary = {}) -> Dictionary:
	var base: Dictionary = {}
	var found = weapons.get(weapon_id, {}).get("blast")
	if not (found is Dictionary):
		for id in order:
			if weapons[id].get("blast") is Dictionary:
				found = weapons[id]["blast"]
				weapon_id = id
				break
	if found is Dictionary:
		base = found.duplicate()
	base.merge(conf, true)
	base["from_weapon"] = weapon_id
	return base


## Host only: a burst at a point. Everything loose or alive inside the radius, and not
## sheltered by a wall, is hurt and thrown: most at the middle, nothing at the edge.
## Returns how many things it hurt. See the top of this file for `conf`.
func explode(at: Vector3, conf: Dictionary = {}, by: int = 0, weapon_id: String = "") -> int:
	if main == null or not multiplayer.is_server():
		return 0
	var b := _blast_of(weapon_id, conf)
	var radius := maxf(0.5, float(b.get("radius", 6.0)))
	var harm := float(b.get("damage", 120.0))
	var push := float(b.get("push", 8000.0))
	var throw := float(b.get("throw", 15.0))
	var lift := float(b.get("lift", 0.5))
	var people: Dictionary = b.get("people") if b.get("people") is Dictionary else {}
	var people_radius := maxf(radius, float(people.get("radius", radius)))      # (never shorter than the burst itself)
	var people_harm := float(people.get("damage", harm))
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var ball := SphereShape3D.new()
	ball.radius = maxf(radius, people_radius)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = ball
	q.transform = Transform3D(Basis.IDENTITY, at)
	var seen: Dictionary = {}
	var hurt := 0
	for found in _inside(space, q):
		var body = found.get("collider")
		if body == null or not is_instance_valid(body) or seen.has(body):
			continue
		seen[body] = true
		if body == b.get("skip"):          # (a car that bursts deals with itself)
			continue
		if not (body is RigidBody3D or body is Player or body.has_method("hurt")):
			continue
		var size = body.get("body_size")
		# Its middle. (A player's zero is at their feet; a car's is on the road under it.)
		var mid: Vector3 = body.global_position
		if body is Player:
			mid += Vector3.UP * 0.9
		elif size is Vector3:
			mid += body.global_basis.y * size.y * 0.5
		var reach: float = minf(size.x, size.z) * 0.5 if size is Vector3 else 0.3      # (a car is hit at its side, not its middle)
		var gap := mid.distance_to(at)
		var person: bool = body is Player or body.is_in_group("npcs")
		var share := clampf(1.0 - maxf(0.0, gap - reach) / (people_radius if person else radius), 0.0, 1.0)
		if share <= 0.0:
			continue
		# A wall between the burst and the body shelters it.
		var see := PhysicsRayQueryParameters3D.create(at, mid)
		see.exclude = [body.get_rid()]
		var wall: Dictionary = space.intersect_ray(see)
		if not wall.is_empty() and wall.collider is StaticBody3D and wall.position.distance_to(at) < gap - 0.3:
			continue
		var way := (mid - at).normalized() if gap > 0.05 else Vector3.UP
		var thrown_way := (way + Vector3.UP * lift).normalized()
		# It lands on the side of the body that faces the burst: that door, that arm.
		var touch: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(at, mid))
		var landed: Vector3 = touch.position if not touch.is_empty() and touch.collider == body else mid
		hurt += 1
		var details := {"weapon": weapon_id, "at": landed, "dir": way, "from": at, "floors": true, "blast": true}
		# A person close to the burst: within "pulps_within" of their body (the line from their
		# feet to the top of their head) they are blown apart; further than "tears_within" no
		# part comes off, only harm.
		var fig = body.get("figure")
		if (body is Player or body.is_in_group("npcs")) and fig != null and is_instance_valid(fig):
			var feet: Vector3 = fig.global_position
			var near: float = Geometry3D.get_closest_point_to_segment(at, feet, feet + fig.global_basis.y.normalized() * 1.7).distance_to(at)
			if near <= float(b.get("pulps_within", 0.0)):
				details["pulp"] = at
				details["fling"] = float(b.get("fling", 9.0))
			elif near > float(b.get("tears_within", INF)):
				details["sever"] = false
			if near <= float(b.get("opens_within", 0.0)):
				details["opens_trunk"] = true
		damage(body, (people_harm if person else harm) * share, by, details)
		if not is_instance_valid(body) or not body.is_inside_tree():
			continue
		if body is Player:
			if not body.in_car:
				body.shove.rpc_id(body.peer_id, thrown_way * throw * share)
		elif body is RigidBody3D and not body.freeze:
			body.sleeping = false
			body.apply_impulse(thrown_way * minf(push, body.mass * throw) * share, (mid - body.global_position) + (at - mid).limit_length(0.4))
	blasts["count"] += 1
	blasts["hurt"] += hurt
	get_tree().call_group("npcs", "hear_shot", at, float(b.get("noise", 120.0)))
	Hooks.emit("explosion", {"at": at, "radius": radius, "by": by, "weapon": weapon_id, "hurt": hurt})
	if main.get("windows") != null:
		main.windows.blast(at, radius)
	_exploded.rpc(at, radius, str(b["from_weapon"]))
	return hurt


## Every shape inside a burst's ball, but none of the town's own: the ground, the kerbs and
## the walls (static bodies) are left out. The engine hands back at most 128 shapes a
## query, and the ground under a burst can be made of more than that by itself, which
## filled the list and left out the car or the person standing in the blast (Iteration 139:
## "sometimes the tank shots don't seem to do damage"). So each static body met is
## excluded and the ball is asked again, until the answer is not full.
func _inside(space: PhysicsDirectSpaceState3D, q: PhysicsShapeQueryParameters3D) -> Array:
	const MOST := 128
	var out: Array = []
	var town: Array[RID] = []
	for attempt in 16:
		q.exclude = town
		var found: Array = space.intersect_shape(q, MOST)
		var more := false
		out.clear()             # (each asking finds again all that moves)
		for f in found:
			var body = f.get("collider")
			if body is StaticBody3D and not body.has_method("hurt"):      # (a fence that breaks is kept)
				if not town.has(f["rid"]):
					town.append(f["rid"])
					more = true
			else:
				out.append(f)
		if found.size() < MOST or not more:
			break
	q.exclude = []
	return out


## The host's word of a burst, on every machine: the flash, the ball of fire, the smoke,
## the bits and the bang.
@rpc("authority", "call_local", "reliable")
func _exploded(at: Vector3, radius: float, weapon_id: String) -> void:
	blasts["seen"] += 1
	blasts["last"] = at
	if DisplayServer.get_name() == "headless":
		return
	var b := _blast_of(weapon_id)
	_flash(at + Vector3.UP * 0.5, radius * 3.0, 8.0, Color(1.0, 0.72, 0.35), 0.35, true)
	# The ball of fire: bright, then orange, then gone, in a quarter of a second.
	for layer in [[0.5, Color(1.0, 0.93, 0.6), 0.16], [0.75, Color(1.0, 0.55, 0.15), 0.26]]:
		var fire := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 1.0
		sm.height = 2.0
		sm.radial_segments = 8
		sm.rings = 4
		fire.mesh = sm
		fire.material_override = _glow_mat(layer[1])
		fire.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fire.position = at
		fire.scale = Vector3.ONE * radius * 0.12
		_fx.add_child(fire)
		var grow := fire.create_tween()
		grow.tween_property(fire, "scale", Vector3.ONE * radius * float(layer[0]) * 0.6, float(layer[2]))
		grow.tween_callback(fire.queue_free)
	_fx.add_child(_blast_bits(at, 12, 2.4, Color(0.16, 0.16, 0.16, 0.45), radius * 0.16, Vector3(0, 1.2, 0), radius * 0.2, radius * 0.5, false))
	_fx.add_child(_blast_bits(at, 22, 0.9, Color(1.0, 0.7, 0.3), 0.07, Vector3(0, -12.0, 0), radius * 1.2, radius * 2.4, true))
	var stream: AudioStream = Mods.sound(Mods.model_path(str(weapons.get(str(b.get("from_weapon", "")), {}).get("mod_dir", "")), str(b.get("sound", ""))))
	if stream:
		var player := AudioStreamPlayer3D.new()
		player.stream = stream
		player.position = at
		player.unit_size = float(b.get("loudness", 45.0))
		player.max_distance = 900.0
		player.pitch_scale = randf_range(0.94, 1.04)
		player.bus = "Explosions"
		_fx.add_child(player)
		player.finished.connect(player.queue_free)
		player.play()


## One part of what a burst throws out: `count` balls of `size`, as smoke or as sparks.
func _blast_bits(at: Vector3, count: int, life: float, color: Color, size: float, pull: Vector3, slow: float, fast: float, sparks: bool) -> CPUParticles3D:
	var bits := CPUParticles3D.new()
	bits.position = at
	bits.amount = count
	bits.lifetime = life
	bits.one_shot = true
	bits.explosiveness = 1.0
	bits.local_coords = false
	var bit := SphereMesh.new()
	bit.radius = size
	bit.height = size * 2.0
	bit.radial_segments = 6
	bit.rings = 3
	bits.mesh = bit
	bit.material = Look.mat(color, {"unshaded": true}) if sparks else Look.fading_smoke(bits, color)
	bits.direction = Vector3.UP
	bits.spread = 85.0
	bits.gravity = pull
	bits.initial_velocity_min = slow
	bits.initial_velocity_max = fast
	if not sparks:
		bits.damping_min = 2.0
		bits.damping_max = 4.0
	bits.scale_amount_min = 0.6
	bits.scale_amount_max = 1.6
	bits.emitting = true
	get_tree().create_timer(life + 0.5).timeout.connect(bits.queue_free)
	return bits


func _tracer(from: Vector3, to: Vector3) -> void:
	var length := from.distance_to(to)
	if length < 0.5:
		return
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.025, 0.025, length)
	mi.mesh = bm
	mi.material_override = _glow_mat(Color(1.0, 0.9, 0.5))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_fx.add_child(mi)
	mi.look_at_from_position((from + to) * 0.5, to, Vector3.UP if absf((to - from).normalized().y) < 0.99 else Vector3.RIGHT)
	get_tree().create_timer(0.07).timeout.connect(mi.queue_free)


func _puff(at: Vector3, radius: float) -> void:
	var mi := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = radius
	sm.height = radius * 2.0
	sm.radial_segments = 8
	sm.rings = 4
	mi.mesh = sm
	var dust := _dust_mat()
	mi.material_override = dust
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.position = at
	_fx.add_child(mi)
	var tween := mi.create_tween()
	tween.tween_property(mi, "scale", Vector3.ONE * 2.4, 0.22)
	tween.parallel().tween_property(dust, "albedo_color:a", 0.0, 0.22).set_ease(Tween.EASE_IN)     # (thins as it spreads, so it is not there one frame at full size and gone the next)
	tween.tween_callback(mi.queue_free)


## The dust where a round lands (tools/fx_look.gd checks it).
## Lit by the scene (pool P85: drawn unshaded it was a glowing cream ball at night), and a
## material of its own for each puff, so the puff can thin away.
func _dust_mat() -> StandardMaterial3D:
	var dust := StandardMaterial3D.new()
	if OS.get_cmdline_user_args().has("--fxlook-break"):
		dust.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED      # (tools/fx_look.gd must go red)
	dust.albedo_color = Color(0.78, 0.75, 0.68, 0.8)
	dust.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	dust.roughness = 1.0
	dust.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	return dust


func _glow_mat(color: Color) -> ShaderMaterial:
	return Look.mat(color, {"unshaded": true})


# --- what the local player sees ---

## Dead: the body lies where it fell (its ragdoll), and once the respawn time is up the
## screen says how to come back. With base:respawn_on_click off it says nothing.
func _back_prompt(me: Node, at: int) -> void:
	if _back_label == null:
		_back_label = Ui.label("", Ui.SIZE + 7, Ui.TEXT)
		_back_label.add_theme_constant_override("outline_size", 6)
		_back_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
		_back_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_back_label.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		_back_label.grow_horizontal = Control.GROW_DIRECTION_BOTH
		_back_label.position.y += 60
		main.hud.add_child(_back_label)
	if not me.dead:
		_dead_since = -1
	elif _dead_since < 0:
		_dead_since = at
	var text := ""
	if Modes.current_id == "base:no_bull" and Modes.state.has("ended"):
		if not _back_label.has_theme_stylebox_override("normal"):
			_back_label.add_theme_stylebox_override("normal", Ui.box(22, 16, Color(0.05, 0.06, 0.08, 0.94)))
		text = str(Modes.state["ended"]["text"])
		if multiplayer.is_server():
			if not me.dead or at - _dead_since >= int(float(Rules.get_value("base:respawn_time", 3.0)) * 1000.0):
				text += "\nClick to take the next train"
		else:
			text += "\nJoin again for the next city."
	elif me.dead and waits_for_click() and at - _dead_since >= int(float(Rules.get_value("base:respawn_time", 3.0)) * 1000.0):
		text = ("Press %s (jump) to come back" % Controls.plain("{a}")) if Controls.pad else "Click to come back"      # (the pad's own name for the button: a stranger does not know which is jump)
	elif not me.dead and is_downed(me.peer_id):
		text = Controls.say_keys("Downed   ·   Press <jump> to get up after the stun, or have a friend stand nearby")
	if _back_label.text != text:
		_back_label.text = text
		_back_label.visible = text != ""

## The weapons row, and the health bar if hud/health.json "show_health_bar" is on (it is off
## in the base game: health comes back by itself, and the hurt vignette shows how hurt you are).
func build_hud() -> void:
	if _weapon_row == null:
		_weapon_row = HBoxContainer.new()
		_weapon_row.add_theme_constant_override("separation", 2)
		_weapon_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		main.weapons_panel.add_child(_weapon_row)
		main.weapons_panel.show()
	_read_health_hud()


## hud/health.json: when the health bar is seen (HEALTH_HUD says what each key does).
func _read_health_hud() -> void:
	health_conf = HEALTH_HUD.duplicate()
	var found: Dictionary = Mods.data("hud")
	for id in found:
		if str(id).get_slice(":", 1) == "health":
			health_conf = HEALTH_HUD.duplicate()
			health_conf.merge(found[id], true)
	var said = health_conf.get("show_health_bar")
	if said is bool:
		health_mode = "always" if said else "never"
	else:
		health_mode = str(said) if str(said) in ["always", "never", "relevant"] else "relevant"
	if HEALTH_OLD:
		health_mode = "never"
	show_health_bar(health_mode != "never")


## Put the health bar on the screen, or take it off (a script mod can call this too).
func show_health_bar(on: bool) -> void:
	health_bar_on = on
	if on and health_mode == "never":
		health_mode = "always"       # (a script mod's call: on means seen)
	elif not on:
		health_mode = "never"
	_build_health_bar(on)


## The player's option "HUD bars" (core/options.gd, item 457) over the file's: Always is
## "always", Off is "never", and Auto is what hud/health.json (or a script mod) says.
func health_mode_now() -> String:
	match Options.hud_bars:
		"always":
			return "always"
		"off":
			return "never"
	return health_mode


func _build_health_bar(on: bool) -> void:
	if on and _health_bar == null:
		_health_bar = main.vital("HEALTH", 100, 8, Ui.TEXT)
		_health_bar.name = "HealthBar"
		_health_label = Ui.label("", Ui.SIZE)
		_health_label.custom_minimum_size.x = 30
		_health_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		_health_bar.get_parent().add_child(_health_label)
		main.vitals.move_child(_health_bar.get_parent(), 0)       # health first, whatever was put there before
		_hud_health = -1
	elif not on and _health_bar != null:
		var group := _health_bar.get_parent()
		main.vitals.remove_child(group)
		group.queue_free()
		_health_bar = null
		_health_label = null
		if main.vitals.get_child_count() == 0:
			main.vitals_panel.hide()


## The health bar's number and colour, and whether it is seen (HEALTH_HUD): every frame, on
## every machine for its own player, headless too.
func _health_hud(delta: float) -> void:
	if main == null or main.get("vitals") == null or not main.get("in_game"):
		return
	var me: Node = main.local_player()
	if me == null:
		return
	if not _health_read:
		_health_read = true
		_read_health_hud()
	var mode := health_mode_now()
	var built := _health_bar != null and is_instance_valid(_health_bar)
	if built != (mode != "never"):
		_build_health_bar(mode != "never")
	if _health_bar == null or not is_instance_valid(_health_bar):
		health_wanted = false
		health_shown = 0.0
		return
	var left := health_of(me.peer_id)
	var hp := int(ceil(left))
	_health_bar.value = left / maxf(max_health(), 1.0)          # (the most health is a rule, and can change)
	if hp != _hud_health:
		_hud_health = hp
		_health_bar.colour = Ui.WARN if hp <= 30 else Ui.TEXT
		_health_label.text = str(hp) if hp > 0 else "DEAD"
		_health_label.add_theme_color_override("font_color", Ui.WARN if hp <= 30 else Ui.TEXT)
	var hurt := left < max_health() - 0.5 and not BARS_BREAK
	var changed := _health_last >= 0.0 and absf(left - _health_last) > 0.01      # harm or healing, this frame
	_health_last = left
	var heat := int(Net.shared.get("heat", {}).get(me.peer_id, 0)) > 0          # wanted by the police
	health_wanted = mode == "always" or (mode == "relevant" and (hurt or changed or heat or bool(me.get("dead")) or armed_of(me.peer_id)))
	_health_quiet = 0.0 if health_wanted else _health_quiet + delta
	var on := _health_quiet <= float(health_conf.get("linger", 3.0))
	var secs := 0.2 if on else float(health_conf.get("fade", 0.6))
	health_shown = move_toward(health_shown, 1.0 if on else 0.0, delta / maxf(secs, 0.001))
	var group := _health_bar.get_parent() as Control
	if group != null:
		group.modulate.a = health_shown
		if group.visible != (health_shown > 0.0):
			group.visible = health_shown > 0.0      # (core/hud_focus.gd fades the whole panel once nothing in it is seen)


func _process(_delta: float) -> void:
	if not winding.is_empty() or not _wind_wish.is_empty() or not _wind_ends.is_empty():
		_wind_step()
	var at := Time.get_ticks_msec()
	while not _later.is_empty() and at >= float(_later[0][0]):
		var due: Callable = _later.pop_front()[1]
		due.call()
	for number in _mine.keys():
		if at - int(_mine[number]) > 3000:         # the host never spoke of it: refused, or its word was lost on the way
			_mine.erase(number)
			stats["own_unanswered"] += 1
	_health_hud(_delta)          # (headless too: tools/first_minutes.gd reads it)
	if main == null or main.get("hud") == null or not main.get("in_game") or DisplayServer.get_name() == "headless":
		return
	var me: Node = main.local_player()
	if me == null:
		return
	_back_prompt(me, at)
	refresh_weapon_row(me)


## The weapons row, filled for `me` (also called by tools/weaponsfit.gd, which has no window).
var tight := false          # the vitals and the weapons ask for more than the screen's width: the row drops its padding and shrinks its type (keys keep their numbers) (core/hud_focus.gd sets it; item 722)


func refresh_weapon_row(me: Node) -> void:
	if _weapon_row == null:
		build_hud()
	# The weapons in a row, the one in hand lifted. With keys each has its number; with a
	# pad the bumpers that step through them stand at the ends.
	var names: Array = ["Hands"]
	var held := 0
	if bool(Rules.get_value("base:weapons", true)):
		for i in order.size():
			names.append(str(weapons[order[i]].get("name", order[i])))
			if me.weapon == order[i]:
				held = i + 1
	var device: String = Controls.kind_now() if Controls.pad else "keys"
	var focus: Node = main.get("hud_focus")
	if focus != null and is_instance_valid(me.vehicle) and focus.armed(me.vehicle):
		names = [str(me.vehicle.tank.get("name", "Gun"))]      # in a vehicle with a gun, only that gun (core/hud_focus.gd)
		held = 0
		device = "vehicle"
	var text := "%s|%d|%s|%s" % [device, held, "|".join(names), tight]
	if text == _hud_text:
		return
	_hud_text = text
	hud_weapons = names
	hud_current = held
	for old in _weapon_row.get_children():
		_weapon_row.remove_child(old)
		old.queue_free()
	if device != "keys" and device != "vehicle" and names.size() > 1:
		_weapon_row.add_child(Ui.line("{lb}", Ui.SMALL))
	for i in names.size():
		var chip := Ui.panel(1 if tight else 4, 2, Ui.LIFT if i == held else Color(0, 0, 0, 0))
		chip.add_child(Ui.label(str(names[i]) if device != "keys" else "%d %s" % [i + 1, names[i]], Ui.SMALL - 2 if tight else Ui.SMALL, Ui.TEXT if i == held else Ui.DIM))
		_weapon_row.add_child(chip)
	if device != "keys" and device != "vehicle" and names.size() > 1:
		_weapon_row.add_child(Ui.line("{rb}", Ui.SMALL))


# --- combat and free hands (see the top of this file) ---

var hands_chosen: Dictionary = {}       # host: peer -> true combat, false free hands, as they last asked
var hands_auto: Dictionary = {}         # host: peer -> combat forced until this time (_now())
var hands_stats := {"asked": 0, "refused": 0, "forced": 0, "drawn": 0}
var _hands_shared: Dictionary = {}
var _hands_wait := 0.0


func hands_on() -> bool:
	return bool(Rules.get_value("base:hands_mode", true))


func _hands_start() -> bool:
	return str(Movement.conf()["hands"].get("start", "free")) == "combat"


## Is this player in combat? Host: its own record; elsewhere: what the host shared.
func armed_of(peer: int) -> bool:
	if not hands_on():
		return true
	if multiplayer.multiplayer_peer == null or multiplayer.is_server():
		return _now() < float(hands_auto.get(peer, -1.0)) or bool(hands_chosen.get(peer, _hands_start()))
	return int(Net.shared.get("hands", {}).get(peer, 1 if _hands_start() else 0)) > 0


## Is this player's combat forced now (a blow, a chase)? Host: its record; elsewhere: the share.
func forced_of(peer: int) -> bool:
	if multiplayer.multiplayer_peer == null or multiplayer.is_server():
		return _now() < float(hands_auto.get(peer, -1.0))
	return int(Net.shared.get("hands", {}).get(peer, 0)) == 2


@rpc("any_peer", "call_local", "reliable")
func request_hands(on: bool) -> void:
	if not multiplayer.is_server():
		return
	var peer := Net.sender()
	hands_stats["asked"] += 1
	hands_chosen[peer] = on
	if not on:
		hands_auto.erase(peer)       # put away by choice: a forced spell ends too
	_share_hands()


## Host: combat for this player for at least `seconds` from now.
func force_combat(peer: int, seconds: float, why: String = "") -> void:
	if not multiplayer.is_server() or not hands_on() or seconds <= 0.0:
		return
	var until := _now() + seconds
	if until > float(hands_auto.get(peer, -1.0)):
		if _now() >= float(hands_auto.get(peer, -1.0)):
			hands_stats["forced"] += 1
			Hooks.emit("hands_forced", {"id": peer, "seconds": seconds, "why": why})
		hands_auto[peer] = until
	_share_hands()


## Host, four times a second: a chase keeps its players in combat; what has changed is shared.
func _hands_step() -> void:
	if not hands_on():
		return
	var heat: Dictionary = Net.shared.get("heat", {})
	for peer in heat:
		if not Net.hole("ids") and main != null and main.players.get_node_or_null(str(peer)) == null:
			continue                 # (gone, and "heat" not shared again yet: their entry would be made anew for good; tools/rejoin.gd K)
		if int(heat[peer]) > 0:
			force_combat(int(peer), float(Movement.conf()["hands"].get("chase", 30.0)), "chase")
	_share_hands()


func _share_hands() -> void:
	if main == null or main.get("players") == null:
		return
	var out := {}
	var now := _now()
	for p in main.players.get_children():
		var peer := int(p.peer_id)
		out[peer] = 2 if now < float(hands_auto.get(peer, -1.0)) else (1 if bool(hands_chosen.get(peer, _hands_start())) else 0)
	if out != _hands_shared:
		_hands_shared = out
		Net.share("hands", out)


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0
