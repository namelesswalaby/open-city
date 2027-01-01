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
##     "blocks": 0.35          in a fight with their fists up, the share of hand blows from in front
##                             of them they take on the guard (P65, 2026-12-07). A blocked blow costs
##                             the "takes" share of the "block" of what they hit with (weapons/; fists
##                             0.25), within its "arc", and does not stop them, cut them or floor
##                             them. Not blocked: a blow from the side or behind, one just after their
##                             own (the weapon's "open"), and a move that floors (the kick at the end
##                             of a combination, a running blow, an overhead bat): it goes through the
##                             guard in full. "block_arc" (degrees) puts another arc in its place.
## Spawn data can settle it for one person: "fighter": true or false.
## The rule base:fight_back switches all of it off. Events: npc_angry {entity, at},
## npc_struck {entity, at, hits}, npc_blocked {entity, by, amount, took}.
##
## Someone can carry a gun (or any weapon that is not a hand weapon):
##     "fights_with": "base:pistol"   what they fight with
##     "armed": 0.06           how many of these people carry it (1 = all; if not given, all
##                             of them do when "fights_with" is a gun). Spawn data can
##                             settle it: "armed": true or false (and spawn data that gives
##                             "fighter" without it means bare hands). Those who carry fight
##                             whoever hurts them, with whatever it was, and do not run from shots.
##     "shoots_from": 16       metres: nearer than this, with a clear view, they stand and fire
##     "aim_spread": 4.0       degrees their shots scatter by; "aim_damage": 0.6 of the weapon's harm
## People differ, and the data file says by how much:
##     "nerve": [0.05, 0.95]   how hard each is to frighten, 0 to 1 (a range to draw from, or one
##                             number). A shot is heard as a danger from 1.5 - nerve times as far
##                             as the weapon's noise carries, and they run for that much longer:
##                             the timid bolt from a shot a street away, the bold only from one
##                             close by. Those who hit back ("fights_back") are the boldest of
##                             the kind. Someone armed with less nerve than "runs_below" (0.35)
##                             runs from shots all the same, and still fires back if hurt.
##     "temper": [0.0, 1.0]    how quick each is to anger, 0 to 1. They stay after you for
##                             0.5 + temper times "anger_time" and strike that much more often.
##     "draws_at": 0.6         someone armed with at least this much temper goes for a player who
##                             fires a gun near them (within 0.6 of how far its noise carries),
##                             hurt or not. Left out: nobody does (officers wait for their orders).
## With neither given a person has 0.5 of each, which changes nothing. Spawn data can settle
## either for one person: "nerve": 0.9, "temper": 0.1. Host only; nothing of it is sent.
## The gun is in the hand only while they are after someone (`drawn`, shared with everyone).
## For script mods: go_after(peer, seconds) sets someone on a player (the police do it for
## their officers); `hold_fire` keeps them from using the weapon (an arrest, not a fight).
## Event: npc_fired {entity, at, hits}.

var walk_speed := 1.6
var _brisk := 0.0
var _crossing_pace := 0.0
static var no_hurry := OS.get_cmdline_user_args().has("--kerbstep-break=hurry")
## A manner (mods/base/people/manners.json; the people's day, step T6): "drunk", or "". From the
## spawn data, so every machine has it; what it does to the walk is the host's, the lean is drawn
## on every machine.
var manner := ""
var _manner: Dictionary = {}
var _sway_t := 0.0            # where in their sway they are (radians)
var _sway_rate := 0.0
var _stop_left := 0.0         # seconds left standing still
var _next_stop := 0.0         # seconds until they next stand still
var _picks: Dictionary = {}    # their manner's "picks_fights", when they are one of its share (the drunk; docs/people.md Job 2)
var _pick_t := 0.0            # seconds until they next look for somebody to go for
var picked := 0               # fights they have picked (host only; for tests)
var off_line := 0.0           # metres off their line at the last step (host; for tools/hours.gd)
var path: Array = []          # points to walk between, in a loop
var path_i := 0
var one_way := false          # an errand's route (item 292, mods/base/scripts/ambient.gd): walked to its end once, not round and round
var arrived := false          # ...and its end reached: they stand there until the keeper sends them on
var crossings := PackedInt32Array()   # ...and the points of it where the next stretch crosses a road (they wait at the kerb for traffic)
var knocked := 0.0            # seconds left lying on the ground
var _stuck := 0.0
const AROUND_HOLD := 1.0        # seconds a step round something in the way is kept once begun (item 533)
var _around_left := 0.0
var _around_since := 99.0
var _around_side := 1.0
var _around_tries := 0
var kept_off := 0               # steps turned aside from a motorway or a ramp (_keep_off), for the tests
const FEET := 0.95              # the body's middle is this far over the ground it stands on
var walked := 0.0             # total metres walked, for tests and stats
var dead := false
var corpse_time := 20.0       # seconds a dead body stays before it is cleared away
var run_speed := 4.5
var flees := true             # runs from gunfire ("flees": false in the data file for someone who does not)
var sees_harm := 14.0         # metres: somebody killed or run down this near, in plain sight, frightens them as a shot does ("sees_harm"; 0 = never; scaled by nerve)
var scared := 0.0             # seconds left running away
var _danger := Vector3.ZERO
var _haven = null             # while frightened: a place to make for first (see make_for); null when there is none
var figure: Node3D            # the modelled body, if the data file names one ("figure": "base:person")
var person := 0               # this person's number: everything about them comes from it (their looks here; their name and the rest in core/people.gd). The same on every machine.
var lost := ""                # parts that have been cut off, comma separated. Set by the host, shared with everyone.
var bleed := 0.0              # health lost per second from severed parts and open wounds (host only)
var _open_bleed := 0.0        # the share from open wounds that aid can bind
var cut := 0.0                # ...and from a cut, which stops (a weapon that "bleeds"): the rate, and
var cut_left := 0.0           # the seconds it has left
var legless := false          # cannot get up again (host only)
var lying_friction := 0.9      # how well the body grips the ground when it is down ("lying_friction" in the data file)
var roll_brake := 6.0          # how hard a body that is down resists rolling, in turns of speed lost a second (rad/s each second; "roll_brake")
var topple := 1.5              # how fast somebody going loose on their feet starts to tip over (rad/s; "topple"): straight up, a body would balance
static var stagger_untold := OS.get_cmdline_user_args().has("--npc-break=untold")      # (both machines: what is shared must match)
const SLIDE_OUT := 5.0         # m/s2
static var _break := ""        # made faults for tools/shove_fall.gd and tools/fall_cases.gd: --npc-break=brake | lift | roll | balance | yaw | hurry | prop | room | loose | edge | seat | untold | chatter
var grab_standing := false    # empty hands pick this person up even on their feet, instead of punching them
var fighter := false          # one of those who hit back (host only)
var fights_with := ""
var strike_every := 0.9
var anger_time := 20.0
var stands_blows := 25.0
var angry := 0.0              # seconds left going after `foe` (host only)
var foe := 0                  # the player they are after (peer id; host only)
var foe_body: Node3D = null   # or the person they are after, when it is a person (go_after_body; docs/people.md Job 2; host only)
static var brawl_peer_only := OS.get_cmdline_user_args().has("--brawl-break=peer")   # (made fault: the quarry looked up among the players only)
static var brawl_keep_body := OS.get_cmdline_user_args().has("--brawl-break=keep")   # (made fault, item 470: a player's blow leaves them on the person)
var guard := false            # fists up. Set by the host, shared with everyone.
var strikes := 0              # blows thrown. Set by the host, shared: each machine swings the arm when it goes up.
var carries := ""             # the gun they carry, "" = none (host only; see "armed")
var drawn := ""               # the weapon in their hand just now. Set by the host, shared with everyone.
var hold_fire := false        # after someone but not to hurt them (host only; script mods set it)
var relentless := false       # set on by go_after(): does not give up because the quarry is in a car or far off
var nerve := 0.5              # 0 to 1: how hard to frighten (drawn in setup() from the spawn data, the same on every machine; what it decides is the host's)
var temper := 0.5             # 0 to 1: how quick to anger (host only)
var draws_at := 2.0           # armed, with this much temper: goes for someone shooting nearby (2 = never)
var _crowd: Dictionary = {}   # the data file's "crowd": how a fight seen, or a shot heard from further off, is met (see_fight)
var watching := 0.0           # seconds left standing to watch a fight (host only)
var _watch_at := Vector3.ZERO
var _call_in := -1.0          # seconds until their call to the police goes in (-1: no call; host only)
var _call_started_us := 0
var _call_about := 0:         # the player the call is about
	set(value):
		_call_about = value
		_call_started_us = Time.get_ticks_usec()
var called := false           # has called the police (host only; for tests)
var reaction := ""            # how they last met a fight: "fled", "watched", "joined" (host only; for tests)
## Walked into by a player (item 214; mods/base/people/bumps.json, core/people.gd `bumps`). Host only.
var party := ""               # people out together (spawn data "party"): friends, as a household is (bumps.json)
var party_leader: Node3D = null   # out together (docs/people.md Job 3; ambient.gd _put_party): the one they keep beside (host only; null: they lead or walk alone)
var party_slot := 0               # 1: on the leader's right; 2: on the left; in file, this many places behind
var talking := 0.0                # seconds left stood talking with their party (host only; the shared pose "talk" shows it)
var _talk_next := -1.0            # seconds until a party's leader next stops to talk (-1: not yet drawn)
var _party_head := Vector3.ZERO   # the leader's way, smoothed, that the follower keeps beside
var _in_file := false             # no room beside the leader (a wall, the kerb, the lanes): behind them
var _file_look := 0.0
var _party_stuck := 0.0
var _party_last := Vector3.ZERO     # where they were a frame ago: the speed they truly made, not the one they were given
var _party_made := 2.0              # that speed, smoothed
var stats_lost := 0               # times they lost their leader and the party was over for them (for tests)
var _party_far := 0.0             # seconds kept more than PARTY_LOST from their place: lost, the party over for them
var _meant := 0.0                 # the speed they set themselves last step, when it is over their pace (a party member catching up): not a blow
static var fault_meant := OS.get_cmdline_user_args().has("--together-break=meant")   # --together-break=meant: their own hurry is taken for a blow again (tools/together.gd must FAIL)
var party_scattered := 0          # times a fright ended their party (for tests)
const PARTY_SIDE := 0.8           # metres beside the leader
const PARTY_FILE := 0.9           # metres behind, a place each, in file
const PARTY_LOST := 6.0
var nudges := 0               # times walked into and stepped aside (for tests)
var bumped_down := 0          # times run into and knocked down (for tests)
var aimed_answer := ""        # how they last answered a gun aimed at them: draw, hands_up, flee, word, back_off (host only; reactions.json "aimed_at")
var hands_up := 0.0           # seconds left with their hands up once the aim is off them (host only; the shared pose shows it)
var _hands_by := 0            # the player whose aim put them up
var _hands_aimed := false     # that player still aims at them (the last look)
var _hands_then := ""         # what they do when the hands come down ("flee")
var _aimed_since: Dictionary = {}    # peer -> when their aim first fell on this person (unbroken since)
var _aimed_said: Dictionary = {}     # peer -> when this person last answered their aim ("again_after")
var _aim_look := randf() * 0.5       # seconds to the next look for guns aimed at them (twice a second)
var _kind_reactions: Dictionary = {} # the kind's own "reactions", over reactions.json's
var bump_answer := ""         # how they last answered being knocked down: back_off, word, shove, fight; joined (a friend's), came_over (an officer)
var shoves := 0               # shoves given back (for tests)
var _bump_by := 0             # the player who knocked them down, answered on getting up
var _bump_mode := ""          # in a fight over a bump: "shove" (one push, then done) or "fists" (bare hands)
var _aside_left := 0.0
var _aside_dir := Vector3.ZERO
var _came_over := false       # an officer standing by after a bump: hold_fire is theirs to give back
var _nudge_said := -100.0
var _hurt_at := -100.0
static var eye_line := 0.6 if OS.get_cmdline_user_args().has("--crowd-break=hip") else 0.7      # metres over their middle a blow is seen from, to 0.3 over the middle of the one struck (=hip: the old line, 0.6 to the middle)
static var break_aboard_feet := OS.get_cmdline_user_args().has("--metroriders-break=feet")      # made fault: a person aboard posed 0.95 m (FEET) over the floor whatever their height, as before item 210 (tools/metro_riders.gd must FAIL)
const CROWD_SHOVE_MAX := 6.0      # m/s: a push from the people crowding them up to this is a shove; more is a blow or a car
static var break_crowd := OS.get_cmdline_user_args().has("--bus-break=crowd")      # made fault: a crowd's shove is a fall again (tools/bus.gd --bus-crowd must FAIL, some runs)

## Item 565: someone on foot within 1.2 m, up and walking, so the speed came from bodies pressing each
## other at a door. Judged only on the rare step a speed looks like a blow.
func _crowd_shoved() -> bool:
	if break_crowd:
		return false
	for o in get_tree().get_nodes_in_group("npcs"):
		if o != self and o.global_position.distance_to(global_position) < 1.2 and not o.dead and float(o.get("knocked")) <= 0.0:
			return true
	return false

static var break_board_server := OS.get_cmdline_user_args().has("--bus-break=board")      # made fault: the jump inside made through the node alone, as before item 438 (tools/bus.gd --bus-crowd, with --bus-break=reboard, must FAIL)
static var break_board_sweep :=OS.get_cmdline_user_args().has("--bus-break=sweep")      # made fault: frozen first and then moved inside, as before item 260 (whoever stands by the door may be flung: tools/bus.gd fails some runs, not every one)
static var crowd_blind :=OS.get_cmdline_user_args().has("--crowd-break=blind")      # tools/crowd.gd must FAIL with it: nobody sees a blow
var shoots_from := 16.0
var aim_spread := 4.0
var aim_damage := 0.6
var shots := 0                # shots fired (host only; for tests)
var _drawn_shown := ""
var _gun: Node3D
var _stun := 0.0              # seconds left reeling from a blow taken standing (host only)
var _next_strike := 0.0
var _strikes_shown := 0
var _strike_left := 0.0
var blocks := 0.0             # the share of hand blows from the front taken on the guard (host only)
var block_arc := 0.0          # degrees; 0: the arc of the weapon's own "block"
var parries := 0              # blows taken on the guard. Set by the host, shared: each machine shows the block.
var _parries_shown := 0
var _last_strike := -10.0     # when they last threw a blow (host): the guard is open just after
var limp := false             # lying loose: limbs hang and flop. Set by the host, shared with everyone.
var _limp_shown := false
var _limp: Node               # the ragdoll (core/limp.gd), if the figure describes one
var staggering := false       # a powered stagger (core/stagger.gd, rule base:active_ragdoll) holds the limp until it hands over. Shared: a guest draws them stepping under a body that tips, not hanging loose from one stood upright
var _lost_shown := ""
var _wear: Dictionary = {}    # damage taken per part (host only)
var _bled_by := 0
var _bled_by_who := 0          # the person whose blow left them bleeding (a person's number; by is then 0)

const Figure := preload("res://core/figure.gd")
const Limp := preload("res://core/limp.gd")
const Wreckage := preload("res://core/wreckage.gd")      # (a body lies where it fell while a player is near: card B01)
const Stagger := preload("res://core/stagger.gd")
const Aboard := preload("res://core/aboard.gd")
const People := preload("res://core/people.gd")
const Weather := preload("res://core/weather.gd")
const Umbrella := preload("res://core/umbrella.gd")
const Mood := preload("res://core/mood.gd")
const Reactions := preload("res://core/reactions.gd")      # how they answer a gun aimed at them (docs/people.md Job 1)
const BodyHealth := preload("res://core/body_health.gd")
const Robot := preload("res://core/robot.gd")

# --- Health by body part, pain and being downed (item 319; core/body_health.gd; people/body.json) ---
var body: Dictionary = BodyHealth.fresh()   # host: pain, wound bleeding, blood lost, downed
var downed := false              # on the ground from pain, alive, unable to fight. Set by the host, shared with everyone.
var downs := 0                   # host: times gone down (for the checks)
var helped := 0                  # host: times helped up (for the checks)
var _helping: Node3D = null      # host: the downed friend they are going to help up
var _help_t := 0.0
var _ask_left := 0.0             # host: downed, seconds until a helper is asked for again ("ask_again")
var _help_friend := false        # host: helping one they know who was hurt (friend_hurt), for at most _help_left seconds
var _help_left := 0.0
var friend_answer := ""          # host: how they last answered one they know being hurt (reactions.json "friend_hurt"; for checks)
# One of a force (an officer's file "force": the police, the county's, ...): every other of it is theirs by
# affiliation, a tie like a household's, and some know each other too (People.force_knows: the same watch).
var force := ""
var force_watches := 0
var maimed_answer := ""          # host: how they last answered a partner maimed (reactions.json "partner_maimed"; item 656; for checks)
var _routed_until := -INF        # host: routed (a partner maimed in front of them): till then nobody sets them on a player again
# A body found (docs/people.md Job 5; reactions.json "body_found"; tools/body_found.gd). Host only.
var killed_at_us := 0
var killed_by := 0               # host: the player who killed them (0: none, or a person: killed_by_who)
var killed_by_who := 0           # host: the person who killed them
var body_told := false           # host, a body: somebody near has been told it is lying there (once; till then it is looked at again)
var _quiet_since := 0.0          # host, a body: when the last danger near it was (its death, a fight)
var _body_look := 0.0
var _keep_until := 0.0           # host, a body: kept till then though corpse_time is up (people round it)
var found_answer := ""           # host: how they last answered a body found (for checks)
var _found_do := ""              # host: "call", "film" or "gather" while at it ("" for none)
var _found_body: Node3D = null
var _found_spot := Vector3.ZERO
var _found_left := 0.0
var _found_walk := 0.0
var _found_there := false
var _found_call := -1.0          # seconds till the call goes in ("call"), -1 for none
var _friend_said: Dictionary = {}    # host: who did it ("p<peer>" or "w<person>") -> when they last answered them ("again_after")
var _crawl_from := Vector3.ZERO
var _since_blast := INF        # host: seconds since a blast last caught them
static var blast_once := OS.get_cmdline_user_args().has("--carfire-break=once")     # made fault (tools/carfire.gd): only the blast that floors them holds the crawl off

# Mood and bad days (item 318; core/mood.gd; mods/base/people/moods.json). Host only, but for
# `breaking` and `pose`, which are shared so that a guest sees the same break.
var mood := 0.0                  # host: the mood shown (below 0 is bad); moves toward mood_base + the thoughts
var mood_base := 0.0             # host: the mood they came into the street with (Mood.start)
var mood_on := false             # host: a player is near, so their mood is kept
var _thoughts: Array = []        # host: [name, value, until (s)]
var kept := Vector2.ZERO          # host: what their kept thoughts do to nerve (x) and temper (y) at a reaction's lookup (item 456; people.gd sets it)
var felt := 0                    # host: thoughts felt (for the checks)
var breaking := ""               # the break they are in ("" for none: a "do" of moods.json). Set by the host, shared with everyone.
var pose := ""                   # one shared pose for a look the figure is asked to take ("sulk", "cry"; "" for none). Set by the host, shared with everyone.
var breaks := 0                  # host: breaks begun (for the checks)
var break_log: Array = []        # host: the "do" of each break begun (for the checks)
var _brk: Dictionary = {}
var _brk_left := 0.0
var _brk_target: Node3D = null
var _brk_hits := 0
var _brk_dir := Vector3.ZERO
var _brk_near := 0.0
var _mood_look := 0.0
var regard: Dictionary = {}      # host: player's peer id -> what this person thinks of them (below 0 against; moods.json "regard")
var robot: Dictionary = {}       # a robot's settings (core/robot.gd; {} for a person). Every machine, from the kind's file.
var sparks := 0                  # hits that threw sparks off a robot. Set by the host, shared: each machine shows the burst.
var _sparks_shown := 0
var malfunction := ""            # host: the malfunction a robot is in ("" for none; a row of robots.json "malfunctions")
var malfunctions := 0            # host: malfunctions begun (for the checks)
var full_health := 100.0         # the health they came into the street with
var rogue := false               # host: an officer after a player the force has stood down from (Mood.goes_rogue)
static var breaks_unshared := OS.get_cmdline_user_args().has("--mood-break=unshared")      # tools/mood.gd =guest must FAIL with it: a guest never sees a break

## The weather on foot (Ada's design, Iteration 287, Part 8; WS5). A kind whose data file has
## "in_rain" minds it, if they walk a pavement (a path of two points or more) and have no manner
## (the drunk neither hurries nor carries one):
## - **an umbrella** while the rain is "umbrella_from" or more and their own number's share is
##   under the weather's "umbrellas": the same people every wet day, worked out on every machine,
##   nothing sent. A look: a plain dark cone on a stick until the PC's model and pose.
## - **hurry**: while the rain is "hurry_from" or more they walk at weather/states.json's "hurry".
## - **cover** (host): when the rain first passes "hurry_from", one with no umbrella makes for the
##   doorway of an open place within "cover_within" m (core/hours_keeper.gd, cover_near), walking,
##   with no alarm and no fear, and stands in it until the rain is under "cover_till" or
##   "cover_most" seconds have gone, then goes back to their pavement and on.
## The weather is read once every half second for everybody (weather(), below), never each step.
var minds_rain := false
var _in_rain: Dictionary = {}
var umbrella := false            # carrying one now (every machine, from the weather and their number)
var _umbrella_node: Node3D       # the stand-in cone, only for a person with no figure or a model that would not load
var _umbrella_held := false      # the PC's model is in the figure's hand (core/umbrella.gd, Windows 109)
var _umbrella_look := 0.0        # seconds to the next look at the sky (every machine)
var _rain_was := 0.0             # host: the rain at their last step
var cover = null                 # host: the doorway they are making for or stand in, or null
var _cover_left := 0.0
var sheltered := 0.0             # host: seconds stood in a doorway out of the rain (for the checks)
const Errand := preload("res://core/street_errand.gd")
var errand: Dictionary = {}        # host: the errand in hand (docs/people.md P3, Job 6): {name, steps, i, since}; {} for none
var _err: Dictionary = {}          # host: the errand's place, goal, seconds left and pose (core/street_errand.gd)
var _err_look := -1.0              # host: seconds to the errand's next think (each person's turn set off by their number)
var _err_next := -1.0              # host: seconds till they next think of taking one
static var _wx: Dictionary = {}
static var _wx_ms := -100000


## The weather now, shared by everybody on foot: worked out at most twice a second.
static func weather() -> Dictionary:
	var now := Time.get_ticks_msec()
	if _wx.is_empty() or now - _wx_ms >= 500:
		_wx = Weather.now()
		_wx_ms = now
	return _wx


## Would this person carry an umbrella in this weather? (The same answer on every machine.)
func wants_umbrella(r: Dictionary) -> bool:
	return minds_rain and float(r.get("rain", 0.0)) >= float(_in_rain.get("umbrella_from", 0.2)) \
		and (Figure.number_for(person, "umbrella") % 1000) / 1000.0 < float(r.get("umbrellas", 0.0))


## Their walking pace now: times the weather's hurry in hard rain.
func walk_pace() -> float:
	if minds_rain and float(weather().get("rain", 0.0)) >= float(_in_rain.get("hurry_from", 0.5)):
		return walk_speed * float(Weather.files().get("states", {}).get("hurry", 1.0)) * move_cap()
	return walk_speed * move_cap()


func run_pace() -> float:
	return run_speed * move_cap()


## The share of their pace their legs, pain and blood leave them (core/body_health.gd). Host.
func move_cap() -> float:
	if _wear.is_empty() and float(body["pain"]) <= 0.0 and float(body["lost"]) <= 0.0:
		return 1.0
	return BodyHealth.move_cap(figure.def if figure else {}, _wear, body, shock_line())


## The share of their hands their arms, pain and blood leave them: their aim spreads by one over it.
func hand_cap() -> float:
	if _wear.is_empty() and float(body["pain"]) <= 0.0 and float(body["lost"]) <= 0.0:
		return 1.0
	return BodyHealth.hand_cap(figure.def if figure else {}, _wear, body, shock_line())


func shock_line() -> float:
	return BodyHealth.shock_line(nerve, temper)

## The metro's L8: someone standing in a train's car (core/trains.gd makes them) is kept in the
## car's own space, as a player is (core/aboard.gd): `aboard` names the car, `aboard_at` is their
## feet in it, `aboard_yaw` their facing. Every machine draws them at the car's place times that,
## so a guest never sees them lag behind it at speed. On the host they stand, are frozen to the car,
## can be hurt, knocked down and killed as in the street (they lie on its floor), and when frightened
## they run to the far end of the car from the danger. Shared with everyone.
var aboard := ""
var aboard_at := Vector3.ZERO
var aboard_yaw := 0.0
## Item 205: seated on a car's bench, their middle is this far over aboard_at (their feet on the car's
## floor in front of the seat's middle), not FEET. Shared, so every machine draws them on the seat.
var aboard_sit := 0.0

## Sitting (objects job 4, item 188; docs/objects.md section 5, "People sit too"). On the host a
## walker looks for a seat now and then (core/seats.gd choose_for: the people's "sitting" numbers in
## mods/base/people/sitting.json, their own "sits"), walks to it, sits for a while drawn from their
## number, and gets up for the time, the rain, a stranger beside the shy, a player taking the seat, the
## seat going, or anything that alarms them (a shot, a fight, a car, a fire, a blow): they stand first
## and then do what it did. "sits" (0 to 1, how readily) is the kind's file's, else the people's range
## drawn by their own number, plus their manner's ("manners" in sitting.json); spawn data can settle it.
## `sitting` is shared, so every machine poses them; the seat itself is in the seats' table.
const Seats := preload("res://core/seats.gd")
var sits := 0.0               # 0 to 1: how readily they sit (host)
var seat := ""                # host: the seat they sit on, or are walking to ("" for none)
var sitting := false          # on the seat now. Set by the host, shared with everyone.
var sit_first := false        # waiting for a bus: the shelter's bench before standing (mods/base/scripts/buses.gd)
var sat_count := 0            # host: times they sat (for the checks)
var stood_for := ""           # host: why they last got up (for the checks)
var _half := 0.85             # half the body's height: its middle over its feet
var _round := 0.3             # the radius of its round ends
const RISE_SECS := 0.65       # how long the drawn body takes to get up (core/human_rig.gd, rising: 0.64 s)
var _no_room := 0             # host: times running they found no room to stand up where they lie (_standing_spot)
var _propped := 0.0           # host: seconds loose, upright and no longer tipping: something is holding them up (_slide_down)
var _rise_left := 0.0         # host: seconds still getting up: they neither walk nor turn until they are
var _why := ""                # host: what last alarmed them (the cause a sitter gets up for)
var _sit_left := 0.0
var _sit_look := 0.0
var _sit_rest := 0.0
var _sit_t := 0.0
var _sit_from := Vector3.ZERO
var _sit_going := 0.0
var _sit_health := 0.0
var _sit_thing: Node = null
var _sit_last := ""
var _up_grace := 0.0          # host: seconds after getting up in which a push is not a blow


## Their traits (core/people.gd traits(): read off their nerve and temper as they are now, and their number).
func traits() -> Array:
	return People.traits(person, nerve, temper)


## The nerve and temper a reaction is looked up with: their own, moved by what their kept thoughts
## do to them (`kept`, from their cast record: core/mood.gd kept_offset; item 456), held to 0..1.
func felt_nerve() -> float:
	return clampf(nerve + kept.x, 0.0, 1.0)


func felt_temper() -> float:
	return clampf(temper + kept.y, 0.0, 1.0)


func setup(def: Dictionary, data: Dictionary) -> void:
	# Pick a clothing colour that is the same on every player's machine.
	# (data "pick" names the person outright: a driver put out of a car is the same person
	# who was seen at the wheel. data "colors": {role: "#rrggbb"} fixes single colours: a uniform.)
	var at: Vector3 = data.get("xform", Transform3D.IDENTITY).origin
	var pick := int(data["pick"]) if data.has("pick") else absi(int(at.x * 7.0 + at.z * 13.0))
	if def.has("roster"):
		pick = People.roster_pick(pick, str(def.roster))
	person = pick
	manner = str(data.get("manner", ""))
	_manner = People.manners.get(manner, {}) if manner != "" else {}
	if data.get("history") is Dictionary:      # (their medical history comes back with them from their cast record, item 434)
		body["history"] = data["history"].duplicate(true)
	if data.get("kept") is Array and (data["kept"] as Array).size() == 2:      # (their kept thoughts' push on nerve and temper, item 456)
		kept = Vector2(float(data["kept"][0]), float(data["kept"][1]))
	lost =str(data.get("lost", ""))       # (somebody who comes back to their street still lacks what they lost: mods/base/scripts/people.gd)
	if not data.has("color") and def.get("colors", []).size() > 0:
		data = data.duplicate()
		data["color"] = def["colors"][pick % def["colors"].size()]
	super.setup(def, data)
	add_to_group("npcs")
	walk_speed = float(def.get("speed", 1.6))
	_brisk = float(def.get("brisk", walk_speed))
	walk_speed *= _between(def.get("pace_range"), pick, "walking pace")
	# Use the same street design even when the host draws no bodies.
	if bool(def.get("street_looks", false)):
		var look: Dictionary = Mods.data("figures").get(def.get("figure", ""), {})
		var carriage := Figure.carriage_for(look.get("gait", {}), pick)
		walk_speed *= float(carriage.get("speed", 1.0))
		var rig: Dictionary = look.get("human_rig", {})
		var designs := int(rig.get("count", 0))
		if designs > 0:
			var style := Figure.street_style(pick, designs)
			for older in def.get("older_styles", []):
				if style == int(older):
					walk_speed *= float(def.get("older_pace", 1.0))
					break
	health = float(def.get("health", 100.0))
	full_health = health
	robot = Robot.of(def)
	corpse_time = float(def.get("corpse_time", 20.0))
	run_speed = float(def.get("run_speed", 4.5))
	flees = bool(def.get("flees", true))
	force = str(def.get("force", ""))
	force_watches = int(def.get("force_watches", 0))
	sees_harm = float(def.get("sees_harm", 14.0))
	path = data.get("path", [])
	path_i = int(data.get("path_i", 0))
	_in_rain = def.get("in_rain", {}) if def.get("in_rain") is Dictionary else {}
	minds_rain = not _in_rain.is_empty() and manner == "" and path.size() >= 2
	_rain_was = float(weather().get("rain", 0.0))
	aboard = str(data.get("aboard", ""))
	aboard_at = data.get("aboard_at", Vector3.ZERO)
	aboard_yaw = float(data.get("aboard_yaw", 0.0))
	lying_friction = float(def.get("lying_friction", 0.9))
	roll_brake = float(def.get("roll_brake", 6.0))
	topple = float(def.get("topple", 1.5))
	if _break == "":
		_break = "none"
		for a in OS.get_cmdline_user_args():
			if a.begins_with("--npc-break="):
				_break = a.get_slice("=", 1)
	grab_standing = bool(def.get("grab_standing", false))
	fights_with = str(def.get("fights_with", ""))
	strike_every = float(def.get("strike_every", 0.9))
	blocks = float(data.get("blocks", def.get("blocks", 0.0)))
	block_arc = float(def.get("block_arc", 0.0))
	anger_time = float(def.get("anger_time", 20.0))
	stands_blows = float(def.get("stands_blows", 25.0))
	party = str(data.get("party", ""))
	fighter = bool(data["fighter"]) if data.has("fighter") else Figure.number_for(pick, "nerve") % 1000 < int(float(def.get("fights_back", 0.0)) * 1000.0)
	shoots_from = float(def.get("shoots_from", 16.0))
	aim_spread = float(def.get("aim_spread", 4.0))
	aim_damage = float(def.get("aim_damage", 0.6))
	# Nerve is drawn with the number that settles who hits back, so those are the boldest.
	nerve = float(data["nerve"]) if data.has("nerve") else _span(def.get("nerve"), 1.0 - (Figure.number_for(pick, "nerve") % 1000) / 999.0)
	temper = float(data["temper"]) if data.has("temper") else _span(def.get("temper"), (Figure.number_for(pick, "temper") % 1000) / 999.0)
	if not _manner.is_empty():
		# (The drunk: slower, bolder, quicker to anger, readier to hit back, easier to floor.)
		walk_speed *= float(_manner.get("speed", 1.0))
		nerve = clampf(nerve + float(_manner.get("nerve", 0.0)), 0.0, 1.0)
		temper = clampf(temper + float(_manner.get("temper", 0.0)), 0.0, 1.0)
		stands_blows *= float(_manner.get("stands_blows", 1.0))
		if not fighter and not data.has("fighter"):
			fighter = Figure.number_for(pick, "manner fights") % 1000 < int(float(_manner.get("fights_back", 0.0)) * 1000.0)
		var every: Variant = _manner.get("sway_every", [4, 4])
		_sway_rate = TAU / maxf(0.5, _span(every, (Figure.number_for(pick, "sway") % 1000) / 999.0))
		_sway_t = float(Figure.number_for(pick, "sway at") % 628) / 100.0
		_next_stop = _span(_manner.get("stop_every", [10, 10]), randf())
		var picks: Variant = _manner.get("picks_fights")
		if picks is Dictionary and Figure.number_for(pick, "picks_fights") % 1000 < int(float(picks.get("share", 0.0)) * 1000.0):
			_picks = picks
			_pick_t = _span(picks.get("every", [60, 60]), randf())
	_half = float(def.get("height", 1.7)) * 0.5
	if data.has("aboard_seat_y"):      # (put down already seated, so a guest never has them in the aisle first: core/trains.gd _seat)
		aboard_sit = float(data["aboard_seat_y"]) + _half
		sitting = true
	_round = float(def.get("radius", 0.3))
	var sc := Seats.people_conf()
	sits = float(data["sits"]) if data.has("sits") else (float(def["sits"]) if def.has("sits") else _span(sc.get("sits", 0.0), (Figure.number_for(pick, "sits") % 1000) / 999.0))
	if manner != "" and sc.get("manners") is Dictionary:
		sits = clampf(sits + float(sc["manners"].get(manner, 0.0)), 0.0, 1.0)
	_sit_look = float(Figure.number_for(pick, "sit look") % 100) / 50.0      # (not all on the same step)
	draws_at = float(def.get("draws_at", 2.0))
	_crowd = def.get("crowd", {}) if def.get("crowd") is Dictionary else {}
	_kind_reactions = def.get("reactions", {}) if def.get("reactions") is Dictionary else {}
	mood_base = Mood.start(self, def, at)
	if not robot.is_empty():
		mood_base = 0.0                # (a robot keeps no mood)
	mood = mood_base
	_mood_look = float(Figure.number_for(pick, "mood look") % 100) / 50.0      # (not all on the same step)
	anger_time *= 0.5 + temper
	strike_every *= 1.25 - 0.5 * temper
	var own := own_gun(def, data, pick)
	if own != "":
		fights_with = own
	var gun_kind := str(Mods.data("weapons").get(fights_with, {}).get("kind", "melee")) if fights_with != "" else "melee"
	if gun_kind != "melee":
		# (Spawn data that settles "fighter" for one person and says nothing of "armed" means their hands.)
		var has_it: bool = bool(data["armed"]) if data.has("armed") else own != "" or (not data.has("fighter") and Figure.number_for(pick, "armed") % 1000 < int(float(def.get("armed", 1.0)) * 1000.0))
		if has_it:
			carries = fights_with
			fighter = true
			flees = flees and nerve < float(def.get("runs_below", 0.35))
		else:
			fights_with = ""            # this one has only their hands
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
	# (A kind with "own_clothes": true keeps its own "colors" and "looks" in the street: the wardrobe,
	# mods/base/people/clothes.json, dresses everybody else for the place and hour. A uniform, a mod's people.)
	var fixed: Dictionary = {} if bool(def.get("own_clothes", false)) else data.get("colors", {})
	for role in fixed:
		colors[role] = Color.from_string(str(fixed[role]), Color.GRAY)
	# "build": {"height": [0.93, 1.07], "width": [0.9, 1.16]} makes each one a little taller
	# or shorter, broader or slighter. The same person is the same on every machine.
	var build: Dictionary = def.get("build", {})
	var tall := _between(build.get("height", [1.0, 1.0]), pick, "tall")
	var wide := _between(build.get("width", [1.0, 1.0]), pick, "wide")
	figure = Figure.new()
	# data "pieces": {group: piece} chooses pieces of the figure (an outfit's hat: core/clothes.gd).
	# (A kind with "own_clothes" wears its own "pieces" instead, {"hair": "hat"}: a dockhand's hard hat.)
	var pieces_from: Variant = def.get("pieces", {}) if bool(def.get("own_clothes", false)) else data.get("pieces", {})
	var pieces: Dictionary = pieces_from if pieces_from is Dictionary else {}
	if def.has("figure") and figure.build(str(def["figure"]), colors, {"pick": pick, "size": Vector3(tall * wide, tall, tall), "look": pieces,
			"fixed": fixed, "mechanical": not robot.is_empty(), "later": bool(data.get("body_later", false)), "street_looks": bool(def.get("street_looks", false)) and pieces.is_empty()}):
		for child in get_children():
			if child is MeshInstance3D:
				child.queue_free()        # the stand-in capsule
		figure.position.y = -float(def.get("height", 1.7)) * 0.5
		add_child(figure)
		if not _manner.is_empty():
			figure.rotation.z = float(_manner.get("lean", 0.07)) * (1.0 if pick % 2 == 0 else -1.0)      # (a lean, the same on every machine)
		_limp = Limp.new()
		add_child(_limp)
		_limp.setup(figure, self)
		if not robot.is_empty():
			Robot.dress(figure, robot)     # (no blood, nothing laid open, its severed parts twitch: core/robot.gd)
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


## A share (0 to 1) of the way through what a data file gives: a range [low, high], or one
## number for everybody. With nothing given, 0.5.
func _span(given, share: float) -> float:
	if given is Array and given.size() >= 2:
		return lerpf(float(given[0]), float(given[1]), share)
	return float(given) if given is float or given is int else 0.5


## A number between range[0] and range[1], always the same for the same pick and name.
func _between(span, pick: int, what: String) -> float:
	if not span is Array or span.size() < 2:
		return 1.0
	return lerpf(float(span[0]), float(span[1]), (Figure.number_for(pick, what) % 1000) / 999.0)


func _net_interest() -> bool:
	return true


func _net_extras() -> Array:
	return ([] if Robot.unshared else [".:sparks"]) + [".:manner", ".:lost", ".:limp"] + ([] if stagger_untold else [".:staggering"]) + ([] if BodyHealth.unshared else [".:downed"]) + [ ".:guard", ".:strikes", ".:parries", ".:drawn", ".:aboard", ".:aboard_at", ".:aboard_yaw", ".:aboard_sit", ".:sitting"] + ([] if breaks_unshared else [".:breaking", ".:pose"])


func can_pick_up() -> bool:
	return limp or dead or grab_standing


## Aboard a train's car: put where the car is, in its own space (every machine), and on the
## host the little a person does in a car. False when not aboard.
func _ride(delta: float) -> bool:
	if aboard == "":
		return false
	var car: Node3D = Aboard.find(get_tree(), aboard)
	if car == null:
		return true            # (the car is not made here: the host's core/trains.gd takes its riders away with it)
	if multiplayer.is_server():
		if not freeze:
			# Put in their place inside while still a loose body (a jump, as a teleport), and only then held.
			# Item 260: frozen first, the pose moved them from the bus's door to its inside in one step, and
			# Jolt moves a kinematic body there with the speed that takes (some 100 m/s): whoever stood by the
			# door was flung, 6 to 8 s after the doors opened, 40 to 259 m/s, with nothing near them.
			if not break_board_sweep:
				linear_velocity = Vector3.ZERO
				angular_velocity = Vector3.ZERO
				_pose_aboard(car)
				# Item 438: and in the physics server itself, speeds zeroed there. Through the node alone the step
				# still took the jump as speed: tools/bus.gd --bus-crowd saw one who got on move 5.16 m and the
				# person beside the door flung at 183 m/s in that step.
				if not break_board_server:
					PhysicsServer3D.body_set_state(get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, global_transform)
					PhysicsServer3D.body_set_state(get_rid(), PhysicsServer3D.BODY_STATE_LINEAR_VELOCITY, Vector3.ZERO)
					PhysicsServer3D.body_set_state(get_rid(), PhysicsServer3D.BODY_STATE_ANGULAR_VELOCITY, Vector3.ZERO)
			freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
			freeze = true
		if knocked > 0.0 and not legless:
			knocked = maxf(knocked - delta, 0.0)
		limp = dead or legless or knocked > 0.0
		if angry > 0.0 and not limp and not sitting:
			if _chase_aboard(car, delta):
				return true
			car = Aboard.find(get_tree(), aboard)      # (perhaps the next car: through the gangway)
			if car == null:
				return true
		if sitting:
			# Item 205 (item 187's rules): a shot, a blow, a fright or a fight gets them up off the seat first.
			var why := "dead" if dead else ("knocked" if limp else ("fight" if angry > 0.0 else ("alarm" if scared > 0.0 else "")))
			if why == "" and Aboard.find(get_tree(), aboard) != null and (_seats() == null or _seats().place(seat) == null):
				why = "gone"
			if why != "":
				stand_up(why, not limp)
		if scared > 0.0 and not limp:
			scared -= delta
			var box := Aboard.inside_of(car)
			var away: Vector3 = car.global_transform.affine_inverse() * _danger
			var dir := 1.0 if aboard_at.z >= away.z else -1.0
			var z := clampf(aboard_at.z + dir * run_pace() * delta, box.position.z + 0.5, box.end.z - 0.5)
			for o in get_parent().get_children():       # (item 204: they stop short of anyone in their way, a body's width off)
				if o != self and o.get("aboard") == aboard and absf(float(o.aboard_at.x) - aboard_at.x) < 0.7:
					var oz := float(o.aboard_at.z)
					if (oz - aboard_at.z) * dir > 0.0:
						z = minf(z, maxf(aboard_at.z, oz - 0.7)) if dir > 0.0 else maxf(z, minf(aboard_at.z, oz + 0.7))
			walked += absf(z - aboard_at.z)
			aboard_at.z = z
			aboard_yaw = 0.0 if dir < 0.0 else PI
	_pose_aboard(car)
	return true


## Item 225, host: taken into train car `car`'s space where they stand or lie in it (core/trains.gd's
## _board_loose: an officer who ran aboard, a body killed there), so the car carries them as it does
## its riders and a body lies on its floor. False if they are not in it.
func board(car: Node3D) -> bool:
	if not multiplayer.is_server() or aboard != "" or car == null:
		return false
	var box := Aboard.inside_of(car)
	var local := car.global_transform.affine_inverse() * global_position
	if local.x < box.position.x - 0.3 or local.x > box.end.x + 0.3 or local.z < box.position.z - 0.3 or local.z > box.end.z + 0.3:
		return false
	aboard_at = Vector3(clampf(local.x, box.position.x + 0.3, box.end.x - 0.3), box.position.y, clampf(local.z, box.position.z + 0.3, box.end.z - 0.3))
	var f := car.global_basis.inverse() * global_basis.z
	aboard_yaw = atan2(f.x, f.z)
	aboard = String(car.name)
	linear_velocity = Vector3.ZERO
	angular_velocity = Vector3.ZERO
	freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
	freeze = true
	_chase_v = Vector3.ZERO
	_pose_aboard(car)
	return true


## Item 225, host: off the train on foot, where they stand in it (it stands at a station).
func step_off() -> void:
	if not multiplayer.is_server() or aboard == "":
		return
	aboard = ""
	sitting = false
	freeze = false
	sleeping = false
	linear_velocity = Vector3.ZERO
	angular_velocity = Vector3.ZERO
	rotation = Vector3(0, rotation.y, 0)


## Item 225, host: after someone while aboard a train's car. The fight's own rules (_fight: the run
## at them, the blows, the gun, calling it off) say where to go and when to strike; the step is taken
## in the car's space, kept inside it, and handed on to the next car of the train through its gangway.
## Once the one they are after is off this train and it stands at a station, they step off after them.
## True when they stepped off.
var _chase_v := Vector3.ZERO     # their speed in the car's space (for the fight's "stuck")
func _chase_aboard(car: Node3D, delta: float) -> bool:
	var scene := get_tree().current_scene
	var trains = scene.get("trains")
	var st: Dictionary = trains.car_state(aboard) if trains != null else {}
	var who: Node3D = _quarry(scene)
	var theirs: Dictionary = trains.car_state(str(who.get("aboard"))) if who != null and trains != null else {}
	var same: bool = not st.is_empty() and not theirs.is_empty() and theirs["line"] == st["line"] and int(theirs["n"]) == int(st["n"])
	if who != null and not same and not st.is_empty() and absf(float(st["v"])) < 0.05:
		step_off()
		return true
	var basis := car.global_basis
	_fight(delta, basis * _chase_v, run_pace())
	var lv := basis.inverse() * Vector3(linear_velocity.x, 0.0, linear_velocity.z)
	linear_velocity = Vector3.ZERO           # (a frozen body: what the fight asked for is taken here, never pushed into a player)
	angular_velocity = Vector3.ZERO
	var was := aboard_at
	var box := Aboard.inside_of(car)
	var want := aboard_at + Vector3(lv.x, 0.0, lv.z) * delta
	var at := Vector3(clampf(want.x, box.position.x + 0.3, box.end.x - 0.3), aboard_at.y, clampf(want.z, box.position.z + 0.3, box.end.z - 0.3))
	if absf(want.z - at.z) > 0.001 and not st.is_empty():
		# at an end: through the gangway into the next car of the train, if there is one there
		var p := car.global_transform * Vector3(at.x, aboard_at.y + 0.1, want.z + signf(want.z - at.z) * 0.4)
		var prefix := "Train_%s_%d_" % [st["line"], int(st["n"])]
		for b in get_tree().get_nodes_in_group("walkable"):
			if b != car and str(b.name).begins_with(prefix) and Aboard.reach(b, p) <= 0.05:
				var q: Vector3 = b.global_transform.affine_inverse() * p
				var bb := Aboard.inside_of(b)
				aboard = String(b.name)
				aboard_at = Vector3(clampf(q.x, bb.position.x + 0.3, bb.end.x - 0.3), bb.position.y, clampf(q.z, bb.position.z + 0.3, bb.end.z - 0.3))
				_chase_v = Vector3.ZERO
				return false
	aboard_at = at
	_chase_v = (aboard_at - was) / maxf(delta, 0.0001)
	walked += (aboard_at - was).length()
	if who != null:
		var look: Vector3 = car.global_transform.affine_inverse() * who.global_position - aboard_at
		if Vector2(look.x, look.z).length() > 0.1:
			aboard_yaw = atan2(look.x, look.z)
	return false


## Item 205, host: sit on seat `name` of the car they are aboard (core/seats.gd's t:<car>:<i>), at
## once: put in the seats' table, drawn on it by every machine (aboard_at their feet before it on the
## floor, aboard_sit their middle over that). False when the seat is gone or taken.
func sit_aboard(name: String) -> bool:
	var keeper := _seats()
	var car: Node3D = Aboard.find(get_tree(), aboard)
	if keeper == null or car == null:
		return false
	var xf = keeper.place(name)
	if xf == null:
		return false
	if seat != "" and seat != name:
		stand_up("moved", false)
	seat = name
	if not keeper.person_sit(name, self):
		seat = ""
		return false
	var local: Transform3D = car.global_transform.affine_inverse() * (xf as Transform3D)
	var floor_y := Aboard.inside_of(car).position.y
	var look := -local.basis.z
	aboard_at = Vector3(local.origin.x, floor_y, local.origin.z)
	aboard_yaw = atan2(look.x, look.z)
	aboard_sit = local.origin.y - float(Seats.conf()["drop"]) + _half - floor_y
	sitting = true
	sat_count += 1
	_sit_left = INF                   # (a rider keeps their seat until their stop or a fright)
	_sit_health = health
	_pose_aboard(car)
	Hooks.emit("npc_sat", {"entity": self, "seat": name})
	return true


## Item 209: no longer aboard a train's car, and loose (a rider left on the rails when their car
## was not there: frozen and passed through by every train until then). Host only; `aboard` is shared.
func off_train() -> void:
	if not multiplayer.is_server() or aboard == "" or Aboard.find(get_tree(), aboard) != null:
		return
	aboard = ""
	freeze = false
	sleeping = false


func _pose_aboard(car: Node3D) -> void:
	var b := Basis(Vector3.UP, aboard_yaw)
	var up := _half       # (item 210: the body's own half-height, its feet on the floor; FEET, 0.95, stood a 1.7 m person 0.1 m off it)
	if break_aboard_feet:
		up = FEET
	if sitting and aboard_sit > 0.0:
		up = aboard_sit       # (item 205: seated on a bench, their middle this far over the floor)
	if limp:
		b = b * Basis(Vector3.RIGHT, -PI / 2.0)      # lying on the car's floor
		up = 0.25
	global_transform = car.global_transform * Transform3D(b, aboard_at + Vector3.UP * up)


func _process(delta: float) -> void:
	if aboard != "" and not multiplayer.is_server():
		var car: Node3D = Aboard.find(get_tree(), aboard)
		if car != null:
			_pose_aboard(car)
	if lost != _lost_shown:
		_show_lost(false)
	if sparks != _sparks_shown:
		_sparks_shown = sparks
		Robot.spark_fx(self)
	if minds_rain:
		_umbrella_look -= delta
		if _umbrella_look <= 0.0:
			_umbrella_look = 0.25
			var up := wants_umbrella(weather()) and not limp and not dead and drawn == "" and aboard == ""
			# (down under a roof, a deck or the land: W10, asked only of those who would carry one; WS8)
			_show_umbrella(up and Weather.open_at(global_position + Vector3.UP * 0.9, [get_rid()]) > 0.5)
	if drawn != _drawn_shown:
		if _drawn_shown == "" and figure and not dead and not limp:
			figure.say("draws")        # (a line of their own, if they have one: on every machine, as the gun is)
		_drawn_shown = drawn           # (before the pose is chosen: it is the gun's)
		_show_drawn()
	if (dead or limp) and figure and _break != "chatter":      # (`dead` is the host's alone; a guest knows them by `limp`)
		figure.hush()
	if figure:
		# Fists up while in a fight, and a swing each time a blow is thrown.
		if parries != _parries_shown:
			# A blow taken on the guard: the arms come up into the weapon's block, on every machine.
			_parries_shown = parries
			_strike_left = 0.3
			figure.flip = false
			figure.pose = block_pose()
		elif strikes != _strikes_shown:
			_strikes_shown = strikes
			_strike_left = 0.18
			figure.pose = "punch"
			figure.flip = strikes % 2 == 0         # one hand, then the other: the same on every machine
		elif _strike_left > 0.0:
			_strike_left -= delta
		else:
			var wanted := "guard" if guard and not limp else ("sit" if sitting and not limp and not dead else "")
			if wanted == "" and _umbrella_held and is_instance_valid(figure.held) and str(figure.held.name) == "Umbrella":
				wanted = str(Umbrella.data().get("pose", "umbrella"))
			if wanted == "" and pose != "" and not limp and not dead:
				wanted = pose          # the shared pose the host set (hands_up; a break's sulk, cry, kneel)
			if drawn != "" and _gun != null and not limp:
				wanted = str(_gun.get_meta("pose", "aim"))
			figure.flip = false
			if figure.pose != wanted:
				figure.pose = wanted
	if limp != _limp_shown and not staggering:
		_limp_shown = limp
		if _limp:
			if limp:
				if multiplayer.is_server():
					tip_over()
				_limp.start()
			else:
				_limp.stop()


## The umbrella up or down (every machine, a look). The PC's model in the figure's hand, in its
## pose (core/umbrella.gd, looks/umbrella.json; Windows 109), tinted by the person's own number;
## a person with no figure, or if the model will not load, gets the old stand-in: a dark cone on
## a stick held at the right side, its colour from "in_rain"'s "colors" by their number.
func _show_umbrella(on: bool) -> void:
	umbrella = on
	if figure != null and _umbrella_node == null:
		if on and not _umbrella_held:
			_umbrella_held = Umbrella.give(figure, Figure.number_for(person, "umbrella colour"))
		elif not on and _umbrella_held:
			Umbrella.take(figure)
			_umbrella_held = false
		if _umbrella_held or not on:
			return
	if on and _umbrella_node == null:
		_umbrella_node = Node3D.new()
		_umbrella_node.name = "Umbrella"
		var colors: Array = _in_rain.get("colors", ["#1b1d22"])
		var mat := Look.mat(str(colors[Figure.number_for(person, "umbrella colour") % maxi(colors.size(), 1)]) if not colors.is_empty() else "#1b1d22", {"rough": 0.7})
		var stick := MeshInstance3D.new()
		var rod := CylinderMesh.new()
		rod.top_radius = 0.012
		rod.bottom_radius = 0.012
		rod.height = 1.05
		rod.radial_segments = 4
		rod.rings = 1
		stick.mesh = rod
		stick.position = Vector3(0.22, 0.65, 0.05)
		stick.material_override = Look.mat("#202020")
		_umbrella_node.add_child(stick)
		var canopy := MeshInstance3D.new()
		var cone := CylinderMesh.new()
		cone.top_radius = 0.03
		cone.bottom_radius = 0.55
		cone.height = 0.28
		cone.radial_segments = 8
		cone.rings = 1
		canopy.mesh = cone
		canopy.position = Vector3(0.22, 1.2, 0.05)
		canopy.material_override = mat
		_umbrella_node.add_child(canopy)
		add_child(_umbrella_node)
	if _umbrella_node != null:
		_umbrella_node.visible = on


## The gun this person carries because of who they are ("carries" on a painted person's row in their figure's
## human_rig.painted: {"gun", "share" of them who have it}), or "". Spawn data that settles who is armed or fights wins,
## and somebody with pieces of their own (an outfit's hat) is drawn as another person, so has none: see setup().
static func own_gun(def: Dictionary, data: Dictionary, who: int) -> String:
	var pieces: Variant = data.get("pieces", {})
	if not bool(def.get("street_looks", false)) or bool(def.get("own_clothes", false)) or (pieces is Dictionary and not pieces.is_empty()) or not bool(data.get("armed", not data.has("fighter"))):
		return ""
	var rig: Dictionary = Mods.data("figures").get(str(def.get("figure", "")), {}).get("human_rig", {})
	var one := Figure.painted_for(rig, who)
	var has: Dictionary = {} if one.is_empty() else rig.painted["%02d" % int(one.style)].get("carries", {})
	return str(has.get("gun", "")) if Figure.number_for(who, "own gun") % 1000 < int(float(has.get("share", 0.0)) * 1000.0) else ""


## Put the drawn weapon in the hand, or take it out (every machine, for looks).
func _show_drawn() -> void:
	if figure == null:
		return
	if is_instance_valid(_gun) and is_same(figure.held, _gun):
		figure.hold(null)
	_gun = null
	var combat = get_tree().current_scene.get("combat")
	var def: Dictionary = combat.weapons.get(drawn, {}) if combat != null else {}
	if def.is_empty() or not (def.has("size") or def.has("model")):
		return
	var model: Node3D = Mods.model(str(def.get("mod_dir", "")).path_join(str(def["model"]))) if def.has("model") else null
	if model != null:
		Look.convert(model, {}, true)
	else:
		var size: Vector3 = _v3(def.get("size", []), Vector3(0.08, 0.14, 0.3))
		model = Node3D.new()
		var box := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = size
		box.mesh = bm
		box.material_override = Look.mat(def.get("color", "#2a2a2e"), {"rough": 0.6})
		box.position = Vector3(0, size.y * 0.25, size.z * 0.5 - 0.06)
		model.add_child(box)
	model.name = "Held"
	model.set_meta("pose", str(def.get("pose", "aim")))
	model.set_meta("hands", def.get("hands", {}))
	var follow: Variant = null
	if def.has("held_turn"):
		follow = Basis.from_euler(_v3(def["held_turn"], Vector3.ZERO) * (PI / 180.0))
	if figure.hold(model, follow):
		_gun = model
	else:
		model.free()


## For script mods (host only): set this person on a player for `seconds`. They run at
## them and use what they fight with, unless `hold_fire` is set. Call it again to keep
## them at it; calm() calls them off.
func go_after(peer: int, seconds: float = 20.0) -> void:
	if dead or legless or routed():
		return             # (routed: the police's 0.5 s round would send them straight back in: item 656)
	if angry <= 0.0 or foe != peer:
		Hooks.emit("npc_angry", {"entity": self, "at": peer})
	angry = seconds
	foe = peer
	foe_body = null
	scared = 0.0
	relentless = true


## The same for a person (docs/people.md Job 2): set this one on `target`, another person on
## foot, for `seconds`. They run at them and fight with what they fight with; the struck one
## answers as they answer a player's blow. Nobody's heat moves: no player did it. Host only.
func go_after_body(target: Node3D, seconds: float = 20.0) -> void:
	if dead or legless or target == null or target == self or not is_instance_valid(target) or bool(target.get("dead")):
		return
	if angry <= 0.0 or foe_body != target:
		Hooks.emit("npc_angry", {"entity": self, "at": 0, "by_who": int(target.get("person")) if target.get("person") != null else 0, "target": target})
	angry = seconds
	foe = 0
	foe_body = target
	scared = 0.0
	watching = 0.0
	sleeping = false
	if breaking != "":
		end_break()


## Whoever they are after: the person (foe_body) or the player (foe). Null when gone.
func _quarry(scene: Node) -> Node3D:
	if foe_body != null:
		if is_instance_valid(foe_body) and not brawl_peer_only:
			return foe_body
		if not is_instance_valid(foe_body):
			foe_body = null
	if scene.get("players") == null:
		return null
	return scene.players.get_node_or_null(str(foe))


func calm() -> void:
	# (item 317: also one whose anger has run out while still marked as after someone, so nothing set on
	# a player is left steering them)
	if angry > 0.0 or foe != 0 or foe_body != null or relentless or _came_over:
		if foe != 0 and not rogue and Mood.goes_rogue(self, foe):
			# (item 318: a hot-tempered officer whose regard for this player has hit bottom keeps after
			# them when the force stands down: on purpose, with their fists, never a gun)
			rogue = true
			angry = float(Mood.conf().get("rogue", {}).get("secs", 60.0))
			relentless = true
			hold_fire = false
			_came_over = false
			_bump_mode = "fists"
			Hooks.emit("npc_rogue", {"entity": self, "at": foe})
			return
		if rogue and angry > 0.0:
			return                           # (a rogue is not called off: their anger runs out by itself)
		rogue = false
		_calm()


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
			_die(_bled_by, _bled_by_who)
	if not dead and multiplayer.is_server() and (downed or float(body["pain"]) > 0.0 or float(body["bleed"]) > 0.0):
		health -= BodyHealth.step(body, delta)      # pain fades, wounds bleed and clot (item 319)
		if health <= 0.0:
			_die(_bled_by, _bled_by_who)
	if _ride(delta):
		return
	if multiplayer.is_server():
		limp = dead or legless or knocked > 0.0      # down for now or for good: the limbs let go
		# A body that is down and nearly still resists rolling. Grip stops a slide but not a
		# roll, and spin damping only slows one: lying across a hillside a body rolled down it
		# like a log at a steady walking pace for good. This is a steady brake on its spin, so
		# on an ordinary slope it comes to rest; down a steep bank it still tumbles.
		# Until they are down only the roll about their own length is braked: braking all of it held
		# somebody at a lean, standing with their limbs loose instead of falling (item 687b-2).
		if limp and not freeze and holder == 0 and linear_velocity.length() < 1.5 and _break != "roll":
			var along := global_basis.y.normalized()
			var roll := angular_velocity if absf(along.y) < 0.5 or _break == "brake" else along * angular_velocity.dot(along)
			var spin := roll.length()
			angular_velocity -= roll if spin <= roll_brake * delta else roll * (roll_brake * delta / spin)
		if limp and not freeze and holder == 0:
			_slide_down(delta)
		if seat != "" and _sit_step(delta):
			return
	if party != "" and scared > 0.0 and multiplayer.is_server():
		_party_over()              # a fright scatters them: each runs by their own nerve, the party is over
	if dead and multiplayer.is_server() and not body_told and holder == 0 and robot.is_empty():
		_body_look -= delta          # a body lying still, the danger gone: found (Job 5), twice a second
		if _body_look <= 0.0:
			_body_look = 0.5
			_body_poll()
	if multiplayer.is_server() and not freeze:
		Errand.watch(self)           # a reaction in hand drops an errand whole (P3)
		_err_look -= delta
		if _err_look <= 0.0:         # (an errand's think: every think_every s, each person's turn set off by their number)
			var every := float(Errand.data().get("think_every", 0.5))
			if _err_look < -0.9 and _err_next < 0.0:
				var first: Array = Errand.data().get("every", [30, 90])
				_err_next = randf() * float(first[1])
				_err_look = every * float(person % 10) / 10.0
			else:
				_err_look = every
				Errand.think(self, every)
	if not multiplayer.is_server() or holder != 0 or freeze or dead:
		return
	var flat := Vector3(linear_velocity.x, 0, linear_velocity.z)

	if (downed or knocked > 0.0) and _driven_over():
		return
	if downed:
		_downed_step(delta)
		return
	if knocked > 0.0:
		if _helping != null:
			_help_end()        # (knocked off their feet on the way or off their knees: the help is over; item 472)
		knocked -= delta
		if knocked <= 0.0:
			if legless:
				knocked = 1.0      # nothing to stand on
			elif linear_velocity.length() < 0.6:
				var spot := _standing_spot()
				if spot == Vector3.INF:
					_no_room += 1
					knocked = 0.5      # no room to stand up here (under a car, a stair): they lie there and try again
					return
				_no_room = 0
				_upright(true)
				global_position = spot
				rotation = Vector3(0, _rising_yaw(), 0)
				angular_velocity = Vector3.ZERO
				_rise_left = 0.0 if _break == "hurry" else RISE_SECS
				_rejoin()                # (thrown off their pavement: back to it the short way)
				if _bump_by != 0:
					_answer_bump(_bump_by)
					_bump_by = 0
			else:
				knocked = 0.5      # still tumbling, check again shortly
		return
	if _rise_left > 0.0:           # on their way up (core/human_rig.gd, rising): up first, then off about their business
		_rise_left -= delta
		if flat.length() <= run_pace() + 1.5:
			linear_velocity = Vector3(0, linear_velocity.y, 0)
			return
		_rise_left = 0.0
	# Going to a friend or kneeling by them, unless something has just thrown them faster than they can
	# run: then on to the bump and run-down below, as anyone (item 472: a car went through a kneeling helper).
	if _helping != null and flat.length() <= run_pace() + 1.5 and _help_step(delta, flat):
		return

	if _call_in >= 0.0:              # on the phone to the police (see_fight)
		_call_in -= delta
		if _call_in < 0.0:
			called = true
			Hooks.emit("crowd_called", {"entity": self, "by": _call_about, "at": _watch_at, "incident_us": _call_started_us})

	# Moving much faster than our own pace means something hit or threw us.
	var pace := run_pace() if scared > 0.0 or angry > 0.0 else walk_pace()
	if _up_grace > 0.0:
		# Just up off a seat: a body pressed against them for a moment (a player taking the seat they
		# left) is pushed off, not taken for a blow (item 188: it knocked them flying).
		_up_grace -= delta
		if flat.length() > pace:
			linear_velocity = Vector3(flat.normalized().x * pace, linear_velocity.y, flat.normalized().z * pace)
			flat = Vector3(linear_velocity.x, 0, linear_velocity.z)
	# Pressed by a player on foot (item 214): judged here, from where they are and how fast they
	# go, the same for the host's body (which a person stops dead) and a guest's (which the
	# network puts down on top of them, and which used to fling them over).
	# Not what they meant to do themselves last step: one of a party hurrying to catch the others up
	# goes at up to 2.2 times their pace (_party_step), and from Iteration 606 that was taken for a
	# blow: anyone 3 m behind their friends was thrown to the ground with nobody near.
	var fast := flat.length() > maxf(pace, _meant) + 1.5 or (fault_meant and flat.length() > pace + 1.5)
	_meant = 0.0
	var bumper: Node3D = _bumped_by()
	if bumper != null and (fast or _pressing(bumper)):
		# (someone already fighting this player keeps their feet: a charge is no way to win a fight)
		if (bumper.foot_v.length() < float(_bumps().get("knocks_at", 6.5)) or (angry > 0.0 and foe == bumper.peer_id)) and not _break_of().contains(",fall,"):
			if _aside_left <= 0.0 or fast:
				_nudge(bumper, flat, pace)
		else:
			_bump_down(bumper)
			return
	elif fast and _struck_by == null and flat.length() < CROWD_SHOVE_MAX and _crowd_shoved():          # (not when a car has just taken them off a seat: that is a hit, whoever sits by them)
		# Pressed by the people round them (six walking to one door): pushed on, not a fall (item 565).
		linear_velocity = Vector3(flat.normalized().x * pace, linear_velocity.y, flat.normalized().z * pace)
	elif fast:
		_upright(false)
		knocked = 4.0
		_floored_at = Time.get_ticks_msec()
		_stagger("hit")
		var by := culprit()
		if by == 0:
			for v in get_tree().get_nodes_in_group("vehicles"):
				if v.driver_id != 0 and v.global_position.distance_to(global_position) < 5.0:
					by = v.driver_id
		Hooks.emit("npc_knocked", {"entity": self, "by": by})
		Mood.feel(self, "knocked_down")
		if by != 0:
			Mood.regard_by(self, by, "knocked_down")
		_run_down(by)
		_alarm()
		return

	_aim_look -= delta               # a gun aimed at them (docs/people.md Job 1), twice a second
	if _aim_look <= 0.0:
		_aim_look = 0.5
		_aimed_poll()
	if hands_up > 0.0 and (angry > 0.0 or scared > 0.0):
		_hands_down(false)

	if _found_do != "" and _found_step(delta, flat):
		return                     # round a body found: a call, filming it, or in the ring (Job 5)

	if angry > 0.0:                # after whoever hit them
		_fight(delta, flat, pace)
		return

	if hands_up > 0.0:             # hands up, facing the gun, while it stays on them and `secs` after
		_hands_step(delta)
		return

	if _aside_left > 0.0:          # stepping out of a player's way (item 214)
		_aside_left -= delta
		var aside := float(_bumps().get("aside_speed", 2.2))
		_round_heavy(_aside_dir)       # (item 449: a car sending them on across a crossing hurried them into the bus driving beside them)
		if _stand_for_driving(aside):
			return
		linear_velocity = Vector3(_aside_dir.x * aside, linear_velocity.y, _aside_dir.z * aside)
		walked += flat.length() * delta
		return

	_mood_look -= delta              # their mood, now and then, and perhaps a bad day (item 318)
	if _mood_look <= 0.0:
		var every := float(Mood.conf().get("look_every", 2.0))
		_mood_look = every
		var row := Mood.look(self, every)
		if not row.is_empty():
			start_break(row)
	if breaking != "" and _break_step(delta, flat):
		return

	if scared > 0.0:               # run straight away from the danger
		scared -= delta
		if _fled_by.is_empty() or global_position.distance_to(_fled_by.back()) > 1.5:
			_fled_by.append(global_position)          # (where they ran: the way back, item 343)
			if _fled_by.size() > 48:
				_fled_by.pop_front()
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
			if _call_in < 0.0:
				called = false       # (the next fight is called in afresh)
			_stuck = 0.0
			_rejoin()
		flee_dir = _keep_off(_round_heavy(flee_dir), pace, _haven != null)
		linear_velocity = Vector3(flee_dir.x * pace, linear_velocity.y, flee_dir.z * pace)
		angular_velocity.y = wrapf(atan2(flee_dir.x, flee_dir.z) - rotation.y, -PI, PI) * 6.0
		walked += flat.length() * delta
		return

	if watching > 0.0:             # stood watching a fight: still, facing it (see_fight)
		watching -= delta
		var look := _watch_at - global_position
		linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
		if Vector2(look.x, look.z).length() > 0.2:
			angular_velocity.y = wrapf(atan2(look.x, look.z) - rotation.y, -PI, PI) * 6.0
		_stuck = 0.0
		if watching <= 0.0:
			if _call_in < 0.0:
				called = false       # (the next fight is called in afresh)
			_rejoin()
		return

	if not errand.is_empty() and Errand.step(self, delta, flat, pace):
		return                     # an errand: into a shop, stood about, outside the pub (docs/people.md Job 6)
	if party_leader != null and _party_step(delta, flat, pace):
		return
	if minds_rain and _rain_step(delta, flat, pace):
		return
	if party != "" and party_leader == null and _talk_step(delta):
		return
	if _sit_choose(delta):
		return
	if path.is_empty():
		return
	if arrived:                    # at the end of an errand: a while there (the keeper sends them on)
		linear_velocity = Vector3(0, linear_velocity.y, 0)
		_stuck = 0.0
		return
	if not _picks.is_empty() and bool(Rules.get_value("base:fight_back", true)):
		# Now and then one of them goes for somebody near (the drunk who picks fights): bare hands if
		# "fists", and never somebody holding a weapon.
		_pick_t -= delta
		if _pick_t <= 0.0:
			_pick_t = _span(_picks.get("every", [60, 60]), randf())
			var other := _nearest_person(float(_picks.get("within", 6.0)))
			if other != null and str(other.carries) == "" and not other.has_meta("police_unit"):
				if bool(_picks.get("fists", true)):
					_bump_mode = "fists"
				go_after_body(other, anger_time)
				picked += 1
				return
	if not _manner.is_empty() and _back_to == null:
		# Standing still now and then (the drunk), and not taken for stuck while they do.
		if _stop_left > 0.0:
			_stop_left -= delta
			linear_velocity = Vector3(0, linear_velocity.y, 0)
			_stuck = 0.0
			return
		_next_stop -= delta
		if _next_stop <= 0.0:
			_stop_left = _span(_manner.get("stops", [3, 3]), randf())
			_next_stop = _span(_manner.get("stop_every", [10, 10]), randf())
	var goal: Vector3 = _back_to if _back_to != null else path[path_i]
	if on_crossing():
		pace = maxf(pace, _crossing_pace)
	var retracing := _back_to != null and not _retrace.is_empty()
	if retracing:
		goal = _retrace_goal(delta)
		retracing = not _retrace.is_empty()
	var to: Vector3 = goal - global_position
	to.y = 0.0
	_stuck = _stuck + delta if flat.length() < walk_speed * 0.3 else 0.0
	if retracing and _stuck > 6.0:
		_retrace = []                # (the trail blocked too: a car parked on it) straight for their way
		_stuck = 0.0
	walked += flat.length() * delta
	if _rail_held(goal):
		linear_velocity = Vector3(0, linear_velocity.y, 0)      # a railroad crossing shut ahead: wait behind its line (item 789)
		_stuck = 0.0
		return
	rail_waiting = false
	if to.length() < 0.7 or _stuck > 6.0:
		if path.size() == 1 and _back_to == null and to.length() < 0.7:
			linear_velocity = Vector3(0, linear_velocity.y, 0)      # at their post (a shop keeper's one point): stand there, not drift about it (kerbstep_plot, item 550)
			_stuck = 0.0
			return
		_crossing_pace = 0.0
		if _back_to != null:
			_back_to = null          # back on their own pavement: on along it
		elif one_way and path_i >= path.size() - 1:
			arrived = true           # where the errand was to
		elif one_way and crossings.has(path_i) and _traffic_at(path[path_i], path[path_i + 1], delta):
			linear_velocity = Vector3(0, linear_velocity.y, 0)      # at the kerb: the next stretch crosses a road, and a car is coming
			_stuck = 0.0
			return
		else:
			path_i = (path_i + 1) % path.size()
		_stuck = 0.0
		return
	var dir := to.normalized()
	if not _manner.is_empty() and _back_to == null and path.size() >= 2:
		dir = _sway(dir, delta)
	# Blocked for a moment (someone coming the other way, a bench): step around to the right.
	# Held for a while, not dropped the step they move (a bus shelter's back panel is 3 m of wall: one
	# short step aside, then back into it, walked on the spot, item 533), and the other side the next time.
	_around_since += delta
	if party != "":
		# (a party's leader keeps to the short step: held longer, they would walk away from their friends)
		if _stuck > 0.6:
			dir = (dir + dir.cross(Vector3.UP) * 1.5).normalized()
	elif _stuck > 0.6 and _around_left <= 0.0:
		# Blocked again soon after: the same side for longer (a 3 m panel), the other side from the third time.
		_around_tries = _around_tries + 1 if _around_since < 3.0 else 1
		if _around_tries >= 3:
			_around_side = -_around_side
		if _around_tries > 4:
			_around_tries = 1
		_around_left = AROUND_HOLD * float(mini(_around_tries, 3))
		_around_since = 0.0
	if party == "" and _around_left > 0.0:
		_around_left -= delta
		dir = (dir + dir.cross(Vector3.UP) * 2.0 * _around_side).normalized()
	dir = _keep_off(_round_heavy(dir), pace, false)
	if _stand_for_driving(pace):
		return
	if _crossing_pace > 0.0:
		_meant = pace
	if not on_crossing():
		dir = _keep_lanes(dir, pace)
	linear_velocity = Vector3(dir.x * pace, linear_velocity.y, dir.z * pace)
	angular_velocity.y = wrapf(atan2(dir.x, dir.z) - rotation.y, -PI, PI) * 6.0


## --- Out together (docs/people.md Job 3) ---
## A follower keeps a place PARTY_SIDE beside their leader (slot 1 on the right, 2 on the left), or,
## where a look to that side finds a wall or the kerb's lanes, PARTY_FILE a place behind, in file.
## While the leader stands talking they stand at their place facing them. Busy leaders (a fight, a
## fall) are waited for; a dead or lost one ends the party. True while it moves them.
static var together_break := OS.get_cmdline_user_args().has("--together-break=apart")   # --together-break=apart: followers walk their own way (tools/together.gd must FAIL)
func _party_step(delta: float, flat: Vector3, pace: float) -> bool:
	var lead: Node3D = party_leader
	if angry > 0.0 or seat != "":
		return false               # (busy: a fight, a seat; still of the party)
	if together_break or not is_instance_valid(lead) or lead.dead or party == "" or lead.party != party:
		_leave_party(not together_break)
		return false
	var head := Vector3(lead.linear_velocity.x, 0, lead.linear_velocity.z)
	if head.length() > 0.4:
		_party_head = (_party_head.lerp(head.normalized(), minf(1.0, delta * 4.0))) if _party_head != Vector3.ZERO else head.normalized()
	elif _party_head == Vector3.ZERO:
		_party_head = Vector3(sin(lead.rotation.y), 0, cos(lead.rotation.y))
	var ahead := _party_head.normalized() if _party_head.length() > 0.05 else Vector3.FORWARD
	var side := ahead.cross(Vector3.UP).normalized() * (PARTY_SIDE if party_slot <= 1 else -PARTY_SIDE)
	_file_look -= delta
	if _file_look <= 0.0:
		_file_look = 0.3
		_in_file = _no_room_beside(lead, side)
	var place: Vector3 = lead.global_position + (-ahead * PARTY_FILE * maxi(1, party_slot) if _in_file else side)
	var to := place - global_position
	to.y = 0.0
	var d := to.length()
	_party_far = _party_far + delta if d > PARTY_LOST else 0.0
	if _party_far > 5.0:
		_leave_party(true)         # lost them: the party is over for this one
		stats_lost += 1
		return false
	var stand: bool = lead.talking > 0.0 or bool(lead.get("arrived")) or lead.scared > 0.0 or lead.angry > 0.0 or lead.knocked > 0.0 or bool(lead.get("downed")) or bool(lead.get("sitting"))
	var want := pose
	if lead.talking > 0.0 and d < 0.6:
		want = "talk"
	elif pose == "talk":
		want = ""
	if pose != want:
		pose = want
	_stuck = 0.0
	if stand and d < 0.4:
		linear_velocity = Vector3(0, linear_velocity.y, 0)
		var look: Vector3 = lead.global_position - global_position
		angular_velocity.y = wrapf(atan2(look.x, look.z) - rotation.y, -PI, PI) * 6.0
		return true
	var v: Vector3 = (Vector3.ZERO if stand else Vector3(lead.linear_velocity.x, 0, lead.linear_velocity.z)) + to * 2.0
	var top := maxf(pace, walk_speed) * (3.0 if d > 6.0 else 2.2 if d > 3.0 else 1.5)   # (a long way behind: a jog, so a car's way round or a stepped aside costs seconds, not a quarter minute)
	if not stand:
		top = maxf(top, Vector2(lead.linear_velocity.x, lead.linear_velocity.z).length() * 1.4)   # a leader in a hurry is caught up with, not trailed (the cap was under their pace)
	if v.length() > top:
		v = v.normalized() * top
	if d > 1.2 and v.length() > 0.1:
		# Fallen behind: round what is in the way, as a walker does (a lamp post, a bench, a car).
		var made := Vector2(global_position.x - _party_last.x, global_position.z - _party_last.z).length() / maxf(delta, 0.001)
		_party_made = lerpf(_party_made, minf(made, 10.0), minf(1.0, delta * 5.0))
		_party_stuck = _party_stuck + delta if _party_made < walk_speed * 0.3 else 0.0
		var way := v.normalized()
		if _party_stuck > 0.5:
			# round it, one side and then the other every 1.5 s (a wall on one side ends it on the other)
			var turn := 1.5 if int((_party_stuck - 0.5) / 1.5) % 2 == 0 else -1.5
			way = (way + way.cross(Vector3.UP) * turn).normalized()
		v = way * v.length()
	else:
		_party_stuck = 0.0
		_party_made = 2.0
	_party_last = global_position
	linear_velocity = Vector3(v.x, linear_velocity.y, v.z)
	_meant = v.length()
	var face := ahead if d < 1.5 and not stand else v
	if face.length() > 0.05:
		angular_velocity.y = wrapf(atan2(face.x, face.z) - rotation.y, -PI, PI) * 6.0
	walked += flat.length() * delta
	return true


## A look to the side from the leader: a wall (anything solid that is not a body) within a metre,
## or the lanes there.
func _no_room_beside(lead: Node3D, side: Vector3) -> bool:
	var city = get_tree().current_scene.get("city")
	var spot: Vector3 = lead.global_position + side
	if city != null and city.has_method("in_lanes") and city.lane_guard and city.in_lanes(spot + Vector3.DOWN * FEET):
		return true
	var q := PhysicsRayQueryParameters3D.create(lead.global_position, lead.global_position + side.normalized() * 1.0)
	q.exclude = [get_rid(), lead.get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	return not hit.is_empty() and hit["collider"] is StaticBody3D


## The leader of a party: now and then (every 30 to 90 s) they stop on the pavement for 8 to 20 s and
## talk, facing the others. True while they stand.
func _talk_step(delta: float) -> bool:
	if talking > 0.0:
		talking -= delta
		linear_velocity = Vector3(0, linear_velocity.y, 0)
		_stuck = 0.0
		var other := _party_near()
		if other != null:
			var look: Vector3 = other.global_position - global_position
			angular_velocity.y = wrapf(atan2(look.x, look.z) - rotation.y, -PI, PI) * 6.0
		if talking <= 0.0:
			talking = 0.0
			if pose == "talk":
				pose = ""
		elif pose == "":
			pose = "talk"
		return true
	if _talk_next < 0.0:
		_talk_next = randf_range(30.0, 90.0)
	_talk_next -= delta
	if _talk_next <= 0.0 and not on_crossing() and not arrived and _party_near() != null:
		_talk_next = randf_range(30.0, 90.0)
		talking = randf_range(8.0, 20.0)
		return true
	return false


## The nearest of their party within a few metres (null: none).
func _party_near() -> Node3D:
	var best: Node3D = null
	var best_d := 4.0
	for o in get_tree().get_nodes_in_group("npcs"):
		if o != self and o.get("party") == party and not o.dead:
			var dd := global_position.distance_to(o.global_position)
			if dd < best_d:
				best_d = dd
				best = o
	return best


## Out of a party (a dead or lost leader): on their own way again, and (`over`) no longer of it.
func _leave_party(over: bool = true) -> void:
	party_leader = null
	if over:
		party = ""
	if pose == "talk":
		pose = ""
	_rejoin()


## A fright: the party is over for all of them, each left to run (or not) by their own nerve.
func _party_over() -> void:
	var word := party
	for o in get_tree().get_nodes_in_group("npcs"):
		if o.get("party") == word and o.global_position.distance_to(global_position) < 30.0:
			o.party = ""
			if o.party_leader != null and o != self:
				o.party_leader = null
				o._rejoin()
			o.party_leader = null
			o.talking = 0.0
			o.party_scattered += 1
			if o.pose == "talk":
				o.pose = ""
	party = ""
	party_leader = null


## Walking a stretch of an errand that crosses a road (ambient.gd _send_on marks it; they looked for
## traffic at its kerb, _traffic_at): the lanes are what they mean to cross, so the lane guard is not
## asked, and a car that asks them out of its way sends them on across, not sideways (step_aside)
## (item 388; walaby, 2026-12-09: "these npcs cant get over the curb and are twtiching out"). On the
## region's crossings each car sent them aside, the next sent them back, and they stood at the
## junction's edge flicking left and right. `--kerbstep-break` puts both back as they were:
## tools/kerb_step.gd must FAIL with it.
static var crossing_break := OS.get_cmdline_user_args().has("--kerbstep-break")
func on_crossing() -> bool:
	return one_way and _back_to == null and path_i > 0 and crossings.has(path_i - 1) and not crossing_break


## Whether a vehicle holds them at the kerb of the crossing from `a` to `b` (item 292: an errand's
## route steps off one block's pavement onto the next one's, across a road). Item 343: only one
## coming towards the crossing's middle that would be there before they are across counts, or a
## driven one standing within KERB_NEAR * 2 (a bus stood at the junction pulls away into whoever
## stepped off in front of it); one driving away or past, or parked, holds nobody. After
## KERB_PATIENT seconds they go when the traffic has stopped for them: a standing car no longer holds
## them, and a moving one only if it could not stop short of them braking at KERB_BRAKE m/s each
## second (the cars slow for somebody in front of them: ambient.gd, _walker_ahead). A wait of
## KERB_MOST seconds ends it whatever comes (gridlock), and they go. Looked at four times a second.
## `--kerb-break` is the rule before item 343 (anything moving within KERB_LOOK, or driven within
## KERB_NEAR * 2, for up to KERB_MOST): tools/walkabout.gd's kerb verdict must FAIL with it.
const KERB_LOOK := 22.0
const KERB_NEAR := 7.0
const KERB_PATIENT := 5.0
const KERB_BRAKE := 5.0
const KERB_MOST := 20.0
static var kerb_break := OS.get_cmdline_user_args().has("--kerb-break")
var _kerb_t := 0.0
var _kerb_seen := 0             # msec of the last look at a kerb: a gap means a new wait
var kerb_waited := 0.0           # seconds waited at this kerb (tools/walkabout.gd times the waits)
var kerb_for := ""               # what they wait for: the vehicle, how far, how fast (tools/walkabout.gd)
var _kerb_busy := false
var kerb_waits := 0               # crossings waited at (tools/errands.gd)
var rail_waiting := false        # standing behind a shut railroad crossing's line (item 789; tools/crossing.gd)
static var _xings: Node = null


## A railroad crossing (mods/base/scripts/crossings.gd, item 789) shut between here and `goal`: wait.
func _rail_held(goal: Vector3) -> bool:
	if _xings == null or not is_instance_valid(_xings):
		_xings = Hooks.get_node_or_null("base_crossings")
		if _xings == null:
			return false
	if not _xings.any() or not _xings.walker_held(global_position, goal):
		return false
	if not rail_waiting:
		_xings.note_walker(self)
	rail_waiting = true
	return true


## Standing at a kerb now, held by the traffic (tools/walkabout.gd: not stuck, and the wait timed).
func at_kerb() -> bool:
	return _kerb_busy and Time.get_ticks_msec() - _kerb_seen < 500


func _traffic_at(a: Vector3, b: Vector3, delta: float) -> bool:
	var now := Time.get_ticks_msec()
	if now - _kerb_seen > 500:       # (a new kerb, or the last wait broken off: frightened, sat down)
		kerb_waited = 0.0
		_kerb_t = 0.0
		_kerb_busy = false
	_kerb_seen = now
	_kerb_t -= delta
	kerb_waited += delta
	# A light can hold them longer than a car. Check before the gridlock timeout,
	# since a slow walker may need to wait through a whole turn of the lights.
	var mid := (a + b) * 0.5
	var city = get_tree().current_scene.get("city")
	if city != null and city.has_method("light_for") and not city.signals.is_empty():
		var road: Dictionary = city.on_road(mid)
		if not road.is_empty():
			var end := 0 if float(road.t) < 0.5 else 1
			var junction: Vector2i = road.ends[end]
			var arm: Vector2i = road.ends[1 - end]
			var along: float = minf(road.t, 1.0 - road.t) * road.length
			if along <= city.STOP_LINE_AT and city.signals.has(junction):
				var times: Array = city.signal_times()
				var step: int = city.signal_step
				var remaining := 0.0
				while city.light_for(arm, junction, step) == "red":
					remaining += float(times[step % 3])
					step += 1
				var distance := Vector2(b.x - a.x, b.z - a.z).length()
				var normal := walk_pace()
				var green := float(times[0])
				var available := remaining - float(city._signal_time)
				var needed := distance / (green - 0.25)   # leave a quarter second for the first step
				if needed > maxf(normal, _brisk):
					_follow_pavement(city, a, b)
					return true
				if needed > normal and not no_hurry:
					# Start with the green beside them, not on the preceding all-red gap.
					if available <= green + float(times[1]) + float(times[2]) and available > green + float(times[1]) + float(times[2]) - 0.25:
						_crossing_pace = needed
				if distance >= maxf(normal, _crossing_pace) * available or (needed > normal and _crossing_pace == 0.0):
					_kerb_busy = true
					kerb_for = "the light"
					_kerb_t = 0.0
					return true
	if kerb_waited > KERB_MOST:
		kerb_waited = 0.0
		_kerb_busy = false
		return false
	if _kerb_t > 0.0:
		return _kerb_busy
	_kerb_t = 0.25
	var was := _kerb_busy
	_kerb_busy = false
	var across := Vector2(b.x - a.x, b.z - a.z).length() / maxf(0.5, walk_speed) + 1.5     # seconds they are on the road
	var patient := kerb_waited > KERB_PATIENT
	for v in get_tree().get_nodes_in_group("vehicles"):
		var rel := Vector2(mid.x - v.global_position.x, mid.z - v.global_position.z)
		var d: float = rel.length()
		if d > KERB_LOOK or not (v.get("linear_velocity") is Vector3):
			continue
		var vel := Vector2(v.linear_velocity.x, v.linear_velocity.z)
		var speed: float = vel.length()
		var driven: bool = (v.get("autopilot") == true or int(v.get("driver_id") if v.get("driver_id") != null else 0) != 0) and v.get("wrecked") != true
		var holds := false
		if kerb_break:
			holds = speed > 1.0 or (driven and d < KERB_NEAR * 2.0) or (d < KERB_NEAR and speed > 0.3)
		elif speed <= 1.0:
			holds = (driven and d < KERB_NEAR * 2.0 and not patient) or (d < KERB_NEAR and speed > 0.3)
		else:
			var coming: float = vel.dot(rel / maxf(d, 0.01))      # m/s towards the crossing's middle
			if d < KERB_NEAR:
				holds = true                 # (on the crossing, or all but)
			elif coming > 0.5 and d / coming < across:
				holds = not patient or speed * speed / (2.0 * KERB_BRAKE) + speed * 0.4 > d - KERB_NEAR
		if holds:
			_kerb_busy = true
			kerb_for = "%s %.0f m off at %.1f m/s%s" % [v.name, d, speed, ", driven" if driven else ""]
			break
	if _kerb_busy and not was:
		kerb_waits += 1
	if not _kerb_busy:
		kerb_waited = 0.0
	return _kerb_busy


## A road too wide even at a brisk walk: leave the errand and follow this sidewalk.
func _follow_pavement(city: Node, a: Vector3, b: Vector3) -> void:
	var best := INF
	var next := 0
	var side := (b - a).cross(Vector3.UP).normalized()
	var local := [a, a + side * 2.0]
	for loop: Array in city.pavement_loops():
		for i in loop.size():
			var point: Vector3 = loop[i]
			var gap := (point - a).length_squared()
			if gap < best:
				best = gap
				local = loop
				next = (i + 1) % loop.size()
	path = local.duplicate()
	path_i = next
	crossings.clear()
	one_way = false
	_kerb_busy = false
	kerb_waited = 0.0


## The seats' keeper (core/seats.gd), or null.
func _seats() -> Node:
	var m := get_tree().current_scene
	return m.get("seats") if m != null and m.get("seats") != null else null


## Host, walking: now and then, look for a seat to sit on (core/seats.gd choose_for). True when
## one is chosen (from the next step they walk to it: _sit_step).
func _sit_choose(delta: float) -> bool:
	_sit_rest -= delta
	_sit_look -= delta
	if _sit_look > 0.0 or _sit_rest > 0.0 or aboard != "" or (sits <= 0.0 and not sit_first) or _back_to != null:
		return false
	var c := Seats.people_conf()
	_sit_look = float(c.get("look_every", 2.0))
	var keeper := _seats()
	if keeper == null:
		return false
	var s: String = keeper.choose_for(self)
	if s == "":
		return false
	seat = s
	sitting = false
	_sit_going = 0.0
	return true


## Host, with a seat chosen or sat on. True while this step was the seat's (walking to it, or on
## it); false once they have got up, so the rest of the step does what got them up.
func _sit_step(delta: float) -> bool:
	var keeper := _seats()
	var why := ""
	var fast := Vector3(linear_velocity.x, 0, linear_velocity.z).length() > walk_speed + 1.5 and not sitting
	if keeper == null:
		why = "gone"
	elif dead:
		why = "dead"
	elif holder != 0:
		why = "held"
	elif knocked > 0.0 or fast:
		why = "knocked"
	elif angry > 0.0:
		why = _why if _why != "" else "fight"
	elif scared > 0.0 or watching > 0.0:
		why = _why if _why != "" else "alarm"
	elif sitting and health < _sit_health:
		why = "hurt"
	_why = ""
	if why != "":
		stand_up(why, why != "held" and why != "knocked" and why != "dead")
		return false
	var xf = keeper.place(seat)
	var c := Seats.people_conf()
	if not sitting:
		# Walking to it: to a point in front of it, then down onto it. Taken meanwhile, gone, or
		# not reached in "walk_most" seconds (a wall between): they give it up and walk on.
		_sit_going += delta
		if xf == null or not keeper.free_for(seat, self) or _sit_going > float(c.get("walk_most", 10.0)):
			_sit_last = seat
			seat = ""
			_sit_rest = 5.0
			_rejoin()
			return false
		var x := xf as Transform3D
		var front: Vector3 = x.origin - x.basis.z * 0.6
		var to := front - global_position
		to.y = 0.0
		if to.length() < 0.45 or (_sit_going > 4.0 and to.length() < 1.0):
			if not keeper.person_sit(seat, self):
				_sit_last = seat
				seat = ""
				_sit_rest = 5.0
				return false
			sitting = true
			sat_count += 1
			_sit_t = 0.0
			_sit_from = global_position
			_sit_left = _span(c.get("stay", [20, 120]), (Figure.number_for(person, "stay " + seat) % 1000) / 999.0)
			_sit_health = health
			_sit_look = 0.5
			freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
			freeze = true
			linear_velocity = Vector3.ZERO
			angular_velocity = Vector3.ZERO
			_sit_thing = keeper._thing(seat)
			if _sit_thing is PhysicsBody3D:
				add_collision_exception_with(_sit_thing)
			Hooks.emit("npc_sat", {"entity": self, "seat": seat})
			return true
		var dir := to.normalized()
		linear_velocity = Vector3(dir.x * walk_pace(), linear_velocity.y, dir.z * walk_pace())
		angular_velocity.y = wrapf(atan2(dir.x, dir.z) - rotation.y, -PI, PI) * 6.0
		return true
	if xf == null:
		stand_up("gone")
		return false
	if not keeper.free_for(seat, self):
		stand_up("taken")
		return false
	if (Engine.get_physics_frames() + get_instance_id()) % 3 == 0 and _seat_struck():
		return false
	# On it: put on the seat's place each step (a seat on a loose thing goes where it goes), facing the
	# way it looks, the hips on its top (the feet "drop" under it, as a player's).
	var x2 := xf as Transform3D
	var look := -x2.basis.z
	var at: Vector3 = x2.origin - Vector3.UP * float(Seats.conf()["drop"]) + Vector3.UP * _half
	_sit_t += delta
	global_transform = Transform3D(Basis(Vector3.UP, atan2(look.x, look.z)), _sit_from.lerp(at, minf(1.0, _sit_t / maxf(0.01, float(Seats.conf()["time"])))))
	_sit_left -= delta
	_sit_look -= delta
	if _sit_left <= 0.0:
		stand_up("time")
		return false
	if _sit_look <= 0.0:
		_sit_look = 0.5
		var leave: String = keeper.person_leaves(self)
		if leave != "":
			stand_up(leave)
			return false
	return true


## Host: a vehicle about to run into them where they sit. Sitting they are held still, so it stopped dead against
## them, or passed, and they sat on: off the seat now and going the way it goes, and the next step finds them moving
## far faster than their own pace, as anyone hit on foot (_run_down). True when they were struck.
var _struck_by: Node3D            # host: the vehicle that has just taken them off a seat (for _run_down)
var _struck_at := 0                # ...and when (ms): a mark older than a second is stale (a fall long after is not the car's)
func _seat_struck() -> bool:
	if _break == "seat":
		return false
	var from := float((Mods.rules.get("base:run_down", {}) as Dictionary).get("from", 4.0))
	for v in get_tree().get_nodes_in_group("vehicles"):
		if not v is RigidBody3D or v.linear_velocity.length_squared() < from * from or v.global_position.distance_squared_to(global_position) > 144.0 or v.get("body_size") == null:
			continue
		var there: Transform3D = v.global_transform.affine_inverse()
		var at: Vector3 = there * global_position
		var way: Vector3 = there.basis * (v.linear_velocity as Vector3)
		var half: Vector3 = v.body_size * 0.5 + Vector3(_round, _round + 0.1, _round + 0.1)          # (sideways: their body's own width and no more: a car going by with air between is not a hit)
		# (where the car is over the next 0.05 s, till this looks again: it must not reach a body held still)
		for ahead in [0.0, 0.025, 0.05]:
			var p: Vector3 = at - way * ahead
			if absf(p.x) <= half.x and absf(p.z) <= half.z and absf(p.y) <= half.y + _half:
				var push: Vector3 = v.linear_velocity
				_struck_by = v
				_struck_at = Time.get_ticks_msec()
				var was_seat := seat
				stand_up("run down", false)
				var keeper := _seats()
				if keeper != null:
					keeper.struck_by(was_seat, v)          # (what they sat on goes with the car, not held still for it to stop against)
				global_position.y += 0.35          # (clear of the seat)
				linear_velocity = push + Vector3.UP * 1.0
				angular_velocity = push.cross(Vector3.DOWN) * 0.4
				return true
	return false


## Host: get up from the seat (or give up walking to it), for `why` (kept in stood_for, for the
## checks). `move`: stand where there is room by the seat (not when they are being carried, knocked
## flying, or are dead: they go where that takes them). The seat is freed in the table.
func stand_up(why: String, move := true) -> void:
	if seat == "":
		return
	var was := seat
	var keeper := _seats()
	seat = ""
	stood_for = why
	_sit_last = was
	_sit_rest = float(Seats.people_conf().get("rest", 45.0))
	if sitting and aboard != "":
		# Item 205: up off a car's bench, into the aisle in front of it (in the car's space; they stay
		# frozen to the car, as standing riders are).
		sitting = false
		aboard_sit = 0.0
		if move:
			aboard_at.x *= 0.3          # (near the aisle's middle: clear of the grab rail over the bench, item 210)
		linear_velocity = Vector3.ZERO
		Hooks.emit("npc_stood", {"entity": self, "seat": was, "why": why})
		if keeper != null:
			keeper.person_stood(was, self)
		return
	if sitting:
		sitting = false
		if freeze and holder == 0:
			freeze = false
		if move and keeper != null and keeper.place(was) != null:
			global_position = keeper.stand_spot(was, self) + Vector3.UP * FEET
			rotation = Vector3(0, rotation.y, 0)
		linear_velocity = Vector3.ZERO
		_up_grace = 0.5 if move else 0.0
		if is_instance_valid(_sit_thing) and _sit_thing is PhysicsBody3D:
			if why == "run down":
				# (taken off a seat by a car: still inside the thing for a moment, which the car is carrying off. They pass through it
				# and are not thrown out of it by it: Codex on Iteration 973.)
				var thing: Node = _sit_thing
				get_tree().create_timer(0.6).timeout.connect(func():
					if is_instance_valid(self) and is_instance_valid(thing):
						remove_collision_exception_with(thing))
			else:
				remove_collision_exception_with(_sit_thing)
		_sit_thing = null
		Hooks.emit("npc_stood", {"entity": self, "seat": was, "why": why})
		if OS.get_cmdline_user_args().has("--sitpeople"):
			print("SIT person %s got up from %s: %s" % [name, was, why])
	if keeper != null:
		keeper.person_stood(was, self)
	_stuck = 0.0
	if move and not dead and knocked <= 0.0:
		_rejoin()


## The weather's step (host; Part 8): the rain first passing "hurry_from" sends one with no
## umbrella to an open doorway near by; there they stand until it eases or "cover_most" seconds
## have gone, then go back to their pavement. True while this step was theirs (making for the
## doorway or standing in it).
func _rain_step(delta: float, flat: Vector3, pace: float) -> bool:
	var rain := float(weather().get("rain", 0.0))
	var hard := float(_in_rain.get("hurry_from", 0.5))
	if rain >= hard and _rain_was < hard and cover == null and not wants_umbrella(weather()):
		var keeper = get_tree().current_scene.get("hours_keeper")
		if keeper != null and keeper.has_method("cover_near"):
			cover = keeper.cover_near(global_position, float(_in_rain.get("cover_within", 30.0)))
			_cover_left = float(_in_rain.get("cover_most", 45.0))
			_stuck = 0.0
	_rain_was = rain
	if cover == null:
		return false
	_cover_left -= delta
	var to: Vector3 = (cover as Vector3) - global_position
	to.y = 0.0
	if rain < float(_in_rain.get("cover_till", 0.4)) or _cover_left <= 0.0 or _stuck > 6.0:
		cover = null                 # it eased, or they have stood long enough, or cannot get there: on
		_stuck = 0.0
		_rejoin()
		return false
	if to.length() < 0.45:           # in the doorway: stand
		linear_velocity = Vector3(0, linear_velocity.y, 0)
		_stuck = 0.0
		sheltered += delta
		return true
	_stuck = _stuck + delta if flat.length() < pace * 0.3 else 0.0
	var dir := to.normalized()
	if _stuck > 0.6:
		dir = (dir + dir.cross(Vector3.UP) * 1.5).normalized()
	dir = _keep_off(_round_heavy(dir), pace, true)
	var speed := minf(pace, to.length() * 3.0 + 0.3)      # (slowing into the doorway, not past it)
	linear_velocity = Vector3(dir.x * speed, linear_velocity.y, dir.z * speed)
	angular_velocity.y = wrapf(atan2(dir.x, dir.z) - rotation.y, -PI, PI) * 6.0
	walked += flat.length() * delta
	return true


## The drunk's walk: off their line by up to "sway" metres either side and back, steering for
## a point that swings across it; never towards the road (city.on_road: a sway that would take
## them nearer its middle than 4.6 m is held at their line on that side; tools/walkabout.gd
## counts 4 m, away from a junction, as in the road).
func _sway(dir: Vector3, delta: float) -> Vector3:
	var a: Vector3 = path[(path_i - 1 + path.size()) % path.size()]
	var b: Vector3 = path[path_i]
	var along := Vector3(b.x - a.x, 0, b.z - a.z)
	if along.length() < 0.5:
		return dir
	along = along.normalized()
	var side := along.cross(Vector3.UP)
	var here := global_position - a
	off_line = here.dot(side)
	_sway_t = fposmod(_sway_t + _sway_rate * delta, TAU)
	var want := float(_manner.get("sway", 0.0)) * sin(_sway_t)
	var city = get_tree().current_scene.get("city")
	if city != null and city.has_method("on_road") and absf(want) > absf(off_line) * 0.5:
		var r: Dictionary = city.on_road(global_position + side * (want - off_line))
		var r0: Dictionary = city.on_road(global_position)
		if not r.is_empty() and float(r["off"]) < 4.6 and (r0.is_empty() or float(r["off"]) < float(r0["off"])):
			want = 0.0                # (that way is the road)
	return (dir + side * clampf((want - off_line) * 2.5, -1.5, 1.5)).normalized()


## After a fright, back the shortest way to the nearest place on their own round of the
## pavement, and on from there: not to wherever they had been making for before, which
## could be round the corner. Until Iteration 242 they went straight for that, and the
## walkabout (tools/walkabout.gd) found 6 of 16 who had run from a shot walking down the
## middle of the road to get there, some 8 seconds each.
var _back_to = null              # a place to make for before the next point of the path, or null
func _rejoin() -> void:
	_back_to = null
	_retrace = _fled_by if not retrace_break else []
	_fled_by = []
	_retrace_look = 0.0
	if path.size() < 2:
		return
	var here := Vector2(global_position.x, global_position.z)
	var best := INF
	for i in (path.size() - 1 if one_way else path.size()):      # (an errand's route does not close on itself)
		var a: Vector3 = path[i]
		var b: Vector3 = path[(i + 1) % path.size()]
		var a2 := Vector2(a.x, a.z)
		var along := Vector2(b.x, b.z) - a2
		var k := clampf((here - a2).dot(along) / maxf(along.length_squared(), 0.001), 0.0, 1.0)
		var d := here.distance_to(a2 + along * k)
		if d < best:
			best = d
			path_i = (i + 1) % path.size()
			_back_to = a.lerp(b, k)
	if best < 1.0:
		_back_to = null              # (still on it)
		_retrace = []


## Back to their way after a fright (item 343): a straight line to it can meet a wall (one who ran
## into a courtyard or round a building pressed against it for good, sliding along it to a corner),
## so they go back the way they ran (`_retrace`, a point every 1.5 m of it, the newest last), to the
## earliest point of it in plain sight, and straight to their way once it is in plain sight itself.
## `--walkabout-break=retrace` leaves the trail out (the straight line, as before).
static var retrace_break := OS.get_cmdline_user_args().has("--walkabout-break=retrace")
var _fled_by: Array = []
var _retrace: Array = []
var _retrace_look := 0.0
func _retrace_goal(delta: float) -> Vector3:
	_retrace_look -= delta
	if _retrace_look <= 0.0:
		_retrace_look = 0.5
		if _in_sight(_back_to):
			_retrace = []
			return _back_to
		for i in _retrace.size():
			if _in_sight(_retrace[i]):
				_retrace.resize(i + 1)
				break
	while not _retrace.is_empty() and Vector2(_retrace.back().x - global_position.x, _retrace.back().z - global_position.z).length() < 0.8:
		_retrace.pop_back()
	return _retrace.back() if not _retrace.is_empty() else _back_to


## Nothing of the town's (layer 1, static) between their middle and `p`'s, at a walker's hip.
func _in_sight(p: Vector3) -> bool:
	var from := global_position + Vector3.DOWN * 0.3
	var q := PhysicsRayQueryParameters3D.create(from, Vector3(p.x, from.y, p.z), 1, [get_rid()])
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	return hit.is_empty() or not (hit.collider is StaticBody3D)


## Nobody walks onto a motorway or a ramp (city.no_foot): a step that would is turned
## aside, up to three quarters of the way round, or not taken. Somebody already on one
## (put out of a car there) walks off it the nearest way, unless they were given a place
## to make for (`heading`), which is off it already. A bridge over one is not on it.
func _keep_off(dir: Vector3, pace: float, heading: bool) -> Vector3:
	var city = get_tree().current_scene.get("city")
	if city == null or not city.has_method("no_foot") or dir == Vector3.ZERO:
		return dir
	var feet := global_position + Vector3.DOWN * FEET
	if city.no_foot(feet):
		if heading:
			return dir
		var out: Vector3 = (city.foot_way_out(feet) - feet) * Vector3(1, 0, 1)
		return out.normalized() if out.length() > 0.1 else dir
	var ahead := maxf(1.5, pace * 0.4)
	for turn in [0.0, 0.25, -0.25, 0.5, -0.5, 0.75, -0.75]:
		var d := dir.rotated(Vector3.UP, turn * PI)
		if not city.no_foot(feet + d * ahead):
			if turn != 0.0:
				kept_off += 1
			return d
	kept_off += 1
	return Vector3.ZERO


## A walk keeps out of a road's driving lanes (item 213; city.in_lanes, which leaves junctions out:
## there people cross). A step that would go in is turned aside, a quarter or half round, the way
## that keeps them out; if none does, they are crossing and it is taken. One already in the lanes
## (stepped aside into them, or put down there) is turned towards the nearer edge as they go.
var lane_turns := 0               # steps turned aside from the lanes, for the tests

## (item 265) A fresh look every LANE_EVERY physics steps, staggered between people; between looks the
## last look's turn is kept. Up to five city.in_lanes asks a person a step, 120 people, was a large share
## of a frame's scripts on the bus's road; a walker goes 5 cm in the steps between looks, and looks 1.2 m ahead.
const LANE_EVERY := 3
var _lane_turn := 0.0
var _lane_wait := -1
static var lane_usec := 0         # every person's lane looks added up, for tools/longdrive.gd
static var lane_fault := false    # --longdrive-fault=lanes: a look every step again, as before item 265

func _keep_lanes(dir: Vector3, pace: float) -> Vector3:
	if dir == Vector3.ZERO:
		return dir
	if _lane_wait < 0:
		_lane_wait = get_instance_id() % LANE_EVERY
	if _lane_wait > 0 and not lane_fault:
		_lane_wait -= 1
		return dir if _lane_turn == 0.0 else dir.rotated(Vector3.UP, _lane_turn * PI)
	_lane_wait = LANE_EVERY - 1
	var began := Time.get_ticks_usec()
	_lane_turn = _lane_look(dir, pace)
	lane_usec += Time.get_ticks_usec() - began
	return dir if _lane_turn == 0.0 else dir.rotated(Vector3.UP, _lane_turn * PI)


## The turn, in half turns (0: none), that keeps this step out of the lanes.
func _lane_look(dir: Vector3, pace: float) -> float:
	var city = get_tree().current_scene.get("city")
	if city == null or not city.has_method("in_lanes") or not city.lane_guard:
		return 0.0
	var feet := global_position + Vector3.DOWN * FEET
	var ahead := maxf(1.2, pace * 0.5)
	if city.in_lanes(feet):
		for turn in [0.25, -0.25, 0.5, -0.5]:
			var d := dir.rotated(Vector3.UP, turn * PI)
			if not city.in_lanes(feet + d * 2.5):
				lane_turns += 1
				return turn
		return 0.0
	if not city.in_lanes(feet + dir * ahead):
		return 0.0
	for turn in [0.25, -0.25, 0.5, -0.5]:
		var d := dir.rotated(Vector3.UP, turn * PI)
		if not city.in_lanes(feet + d * ahead):
			lane_turns += 1
			return turn
	return 0.0


## A traffic car asks them out of its way (mods/base/scripts/ambient.gd, item 213): they step
## `side`-wards for `secs`, as from a player who walks into them (_nudge: _aside_dir, the bumps
## file's "aside_speed"), unless they are busy with something that matters more.
var asides := 0                   # times asked and done, for the tests

func step_aside(side: Vector3, secs: float) -> void:
	if not multiplayer.is_server() or dead or knocked > 0.0 or scared > 0.0 or angry > 0.0 or aboard != "" or sitting or holder != 0 or _aside_left > 0.0:
		return
	side.y = 0.0
	if on_crossing():
		# Halfway over a road a step sideways is a step into the next car's way, and the next one
		# asked them back again: at the kerb they flicked left and right for good (item 388). They
		# hurry on across instead, the way they were going.
		side = (path[path_i] as Vector3) - global_position
		side.y = 0.0
	if side.length() < 0.01:
		return
	_aside_dir = side.normalized()
	_aside_left = secs
	_stop_left = 0.0
	asides += 1


## A gun went off. Called on everyone on foot; those close enough run: how close is a
## matter of nerve. `by`: the player who fired it (0 for nobody: an officer, a burst).
## Someone armed and quick to anger goes for that player instead.
## `missed_by`: how near the shot came to a person (core/combat.gd missed_by; 0: it hit one).
## Only a shot that came within the crowd file's "shot_at_within" metres of somebody is a gun
## used on a person, and only that is phoned in to the police (item 169: a shot into a hydrant
## frightens people, it brought the police until then). Left out of the file: every shot is.
func hear_shot(from: Vector3, radius: float, by: int = 0, missed_by: float = 0.0) -> void:
	if not multiplayer.is_server() or dead or (freeze and aboard == "" and not sitting) or holder != 0:
		return
	_why = "shot"
	var away := global_position.distance_to(from)
	if by != 0:
		Mood.note_shot(from)
	if away <= radius:
		Mood.feel(self, "heard_shot")
	if scared > 0.0 and Time.get_ticks_msec() / 1000.0 - _burnt_at < 1.0:
		return                       # (burned a moment ago: the jet's own noise does not undo the run, item 618)
	if carries != "" and by != 0 and temper >= draws_at and angry <= 0.0 and knocked <= 0.0 and not legless and away <= radius * 0.6 and bool(Rules.get_value("base:fight_back", true)):
		Hooks.emit("npc_angry", {"entity": self, "at": by, "why": "shots"})
		angry = anger_time
		foe = by
		scared = 0.0
		sleeping = false
		_next_strike = Time.get_ticks_msec() / 1000.0 + randf_range(0.7, 1.3)      # (a moment to turn and draw before the first shot)
		return
	if angry > 0.0:
		return
	var tells := missed_by <= float(_crowd.get("shot_at_within", INF))      # (a gun used on somebody: worth a call)
	if not flees or away > radius * (1.5 - nerve):
		if away <= radius * float(_crowd.get("looks_within", 0.0)) and knocked <= 0.0:
			see_fight(from, by, true, tells)        # too bold (or too far) to run, near enough to turn and look (P68)
		return
	if scared <= 0.0:
		Hooks.emit("npc_scared", {"entity": self, "from": from})
	scared = randf_range(6.0, 9.0) * (1.5 - nerve)
	_danger = from
	_haven = null
	sleeping = false
	watching = 0.0
	reaction = "fled"
	if tells:
		_runner_call(by, from)


## One who runs from a fight or a shot, slow to anger, calls the police once clear of it: the
## data file's "crowd"."runner_calls" seconds later (0 or left out: runners never call). P68.
func _runner_call(by: int, at: Vector3) -> void:
	var later := float(_crowd.get("runner_calls", 0.0))
	if later > 0.0 and by != 0 and not called and _call_in < 0.0 and temper < float(_crowd.get("calls_below", -1.0)):
		_call_in = later
		_call_about = by
		_watch_at = at


## A fight in front of them (P68): a blow struck by a player within the data file's
## "crowd"."sees_blow" metres, in plain sight (`loud` false; _crowd_alarm), or a shot heard
## from too far off to run from but within "looks_within" of its noise (`loud` true;
## hear_shot). Who does what is their nerve and temper:
##     a blow: one who hits back ("fights_back") with temper of "joins_temper" or more goes
##             for the player who struck it; one with nerve under "flee_below" runs;
##     the rest (and anybody who hears a shot from far enough) stop and watch it for
##             "watch_secs" seconds, facing it; of those, one with temper under "calls_below"
##             calls the police about that player "call_secs" later, once (event
##             crowd_called {entity, by, at}: mods/base/scripts/police.gd).
## A kind with no "crowd" does none of this. `tells` false: a shot that was at nobody (hear_shot):
## they watch, but nobody calls. Host only.
func see_fight(at: Vector3, by: int, loud: bool, tells: bool = true) -> void:
	if not multiplayer.is_server() or dead or (freeze and aboard == "" and not sitting) or holder != 0 or angry > 0.0 or knocked > 0.0 or scared > 0.0 or _crowd.is_empty():
		return
	if _why != "shot" or not loud:
		_why = "fight"
	if not loud:
		Mood.feel(self, "saw_fight")
	if not loud:
		if fighter and by != 0 and temper >= float(_crowd.get("joins_temper", 2.0)) and bool(Rules.get_value("base:fight_back", true)):
			Hooks.emit("npc_angry", {"entity": self, "at": by, "why": "joined"})
			angry = anger_time
			foe = by
			watching = 0.0
			reaction = "joined"
			sleeping = false
			return
		if flees and nerve < float(_crowd.get("flee_below", 0.0)):
			Hooks.emit("npc_scared", {"entity": self, "from": at})
			scared = randf_range(5.0, 8.0) * (1.5 - nerve)
			_danger = at
			_haven = null
			watching = 0.0
			reaction = "fled"
			sleeping = false
			_runner_call(by, at)
			return
	if watching <= 0.0:
		Hooks.emit("npc_watching", {"entity": self, "at": at, "by": by})
	var call := tells and by != 0 and not called and _call_in < 0.0 and temper < float(_crowd.get("calls_below", -1.0))
	var call_secs := float(_crowd.get("call_secs", 4.0))
	watching = maxf(watching, maxf(_span(_crowd.get("watch_secs", [6, 10]), randf()), call_secs + 1.0 if call else 0.0))
	_watch_at = at
	reaction = "watched"
	sleeping = false
	if call:
		_call_in = call_secs
		_call_about = by


## A player's blow has just landed on this one (host): everybody near enough to see it, with
## nothing built in between, is told (see_fight). The crowd's half of a fist fight.
func _crowd_alarm(by: int) -> void:
	var space := get_world_3d().direct_space_state
	for other in get_tree().get_nodes_in_group("npcs"):
		if other == self or other.dead or other._crowd.is_empty():
			continue
		if other.global_position.distance_to(global_position) > float(other._crowd.get("sees_blow", 0.0)):
			continue
		# Eye to chest: a line at the hip (as _alarm's) met a pub's tables and counter and hid
		# five of fifteen people standing round a fight in it (tools/crowd_fight.gd).
		var q := PhysicsRayQueryParameters3D.create(other.global_position + Vector3.UP * eye_line, global_position + Vector3.UP * (0.0 if eye_line < 0.7 else 0.3), 1, [get_rid(), other.get_rid()])
		var hit := space.intersect_ray(q)
		if hit.is_empty() or not (hit.collider is StaticBody3D):      # (as _alarm: a car or a person in between hides little)
			other.see_fight(global_position, by, false)


## Somebody near was killed or run down, in plain sight: they run from the place, as from
## a shot; how near it must be is a matter of nerve. Before Iteration 242 nobody did: the
## walkabout (tools/walkabout.gd) found seven people within 15 m of a quiet killing, every
## one with a clear sight of it, walking on as if nothing had happened. Host only.
func see_harm(at: Vector3) -> void:
	if not multiplayer.is_server() or dead or (freeze and aboard == "" and not sitting) or holder != 0 or not flees or angry > 0.0 or knocked > 0.0 or sees_harm <= 0.0 or _help_friend:
		return                       # (_help_friend: going to one of theirs who was hurt, Job 4, they do not run from it)
	_why = "harm"
	if global_position.distance_to(at) > sees_harm * (1.5 - nerve):
		return
	Mood.feel(self, "saw_harm")
	if scared <= 0.0:
		Hooks.emit("npc_scared", {"entity": self, "from": at})
	scared = maxf(scared, randf_range(5.0, 8.0) * (1.5 - nerve))
	_danger = at
	_haven = null
	sleeping = false
	watching = 0.0
	reaction = "fled"


## This one has just been killed or knocked down: everybody near enough to see it, with
## nothing built in between, is told (see_harm). Host only.
func _alarm() -> void:
	var space := get_world_3d().direct_space_state
	for other in get_tree().get_nodes_in_group("npcs"):
		if other == self or other.dead or not other.flees or other.global_position.distance_to(global_position) > other.sees_harm * 1.5:
			continue
		var q := PhysicsRayQueryParameters3D.create(other.global_position + Vector3.UP * 0.6, global_position, 1, [get_rid(), other.get_rid()])
		var hit := space.intersect_ray(q)
		if hit.is_empty() or not (hit.collider is StaticBody3D):      # (a car or another person in between hides little)
			other.see_harm(global_position)


## Something nobody stands beside (a car alight): whoever is within `radius` of it moves
## off, even someone who does not run from gunfire. Someone in a fight stays in it. Host only.
func back_off(from: Vector3, radius: float) -> void:
	if not multiplayer.is_server() or dead or (freeze and aboard == "" and not sitting) or holder != 0 or angry > 0.0 or global_position.distance_to(from) > radius:
		return
	_why = "fire"
	if scared <= 0.0:
		Hooks.emit("npc_scared", {"entity": self, "from": from})
	scared = maxf(scared, 3.0)
	_danger = from
	_haven = null
	sleeping = false


## Something is coming straight at them (P54): a car, a plane landing on the road or flying
## low, a boat at the pier's edge (core/vehicle.gd _warn_walkers). They run, not away from it
## (straight down its line, where it is going), but sideways off its line, for `secs`. `side`
## is the way off the line on their side of it, flat. Someone in a fight stays in it, and
## somebody too slow to move (asleep, held, lying down) does not; whether they run from guns
## does not matter: anybody gets out of the way of a car. Host only.
var dodges := 0                 # times they have got out of something's way (host; for tests)

func dodge(side: Vector3, secs: float) -> void:
	if not multiplayer.is_server() or dead or (freeze and aboard == "" and not sitting) or holder != 0 or angry > 0.0 or knocked > 0.0 or aboard != "":
		return
	side.y = 0.0
	if side.length() < 0.01:
		return
	_why = "car"
	if scared <= 0.0:
		Hooks.emit("npc_scared", {"entity": self, "from": global_position - side.normalized() * 3.0})
	if scared <= 0.0 or _danger.distance_to(global_position - side.normalized() * 3.0) > 1.0:
		dodges += 1
	scared = maxf(scared, secs)
	_danger = global_position - side.normalized() * 3.0     # (they run straight away from a point just on the line's side of them)
	_haven = null
	sleeping = false


## A vehicle is coming at them (item 655; core/vehicle.gd warn_walkers, ten times a second while
## they are in its way): do they know? Facing it (within "see_arc" of their front) and not on the
## phone, they see it as soon as they are warned; otherwise only once it is "late_secs" off, unless
## `heard` (its horn, its siren, its tyres skidding). Seen, they flinch for a moment by their nerve
## ("flinch_secs" [at no nerve, at all nerve]), then dive one way for "dive_secs", once, not
## re-aimed: the way off its line ("wrong_way" of the time the other way, across it). `side` is the
## way off its line on their side, flat; `from` where it is; `due` seconds till it reaches them.
## mods/base/rules/dodging.json. Host only.
var _notice_at := -1.0           # host: when (s) the dive starts, once they have noticed; -1 not yet
var _dive_side := Vector3.ZERO    # host: the way they will dive, chosen once when they notice
var _dive_till := 0.0             # host: till when (s) they keep to the dive, warned or not
var noticed := 0                  # times they have noticed a vehicle coming (host; for tests)

func see_coming(side: Vector3, from: Vector3, due: float, heard: bool, conf: Dictionary) -> void:
	var now := Time.get_ticks_msec() / 1000.0
	if now < _dive_till:
		return
	if _notice_at >= 0.0 and now > _notice_at + 1.0:     # (an old notice of something that went by)
		_notice_at = -1.0
	if _notice_at < 0.0:
		var to := from - global_position
		to.y = 0.0
		var arc := float(conf.get("see_arc", 150.0))
		var on_phone := pose == "phone" or _call_in >= 0.0
		var sees := not on_phone and to.length() > 0.01 and rad_to_deg(global_basis.z.angle_to(to)) <= arc * 0.5
		if not sees and not heard and due > float(conf.get("late_secs", 0.3)):
			return
		var fl: Array = conf.get("flinch_secs", [0.5, 0.15])
		_notice_at = now + lerpf(float(fl[0]), float(fl[1]), felt_nerve())
		_dive_side = side if randf() >= float(conf.get("wrong_way", 0.1)) else -side
		noticed += 1
	if now >= _notice_at:
		var secs := float(conf.get("dive_secs", 1.0))
		dodge(_dive_side, secs)
		_dive_till = now + secs
		_notice_at = -1.0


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
	var by_who := int(info.get("by_who", 0)) if by == 0 else 0     # a person's blow (docs/people.md Job 2): their number, `by` 0
	if bool(info.get("blast", false)) and not blast_once:
		_since_blast = 0.0
	_hurt_at = Time.get_ticks_msec() / 1000.0      # (thrown by a blow just now is no bump: item 214)
	var combat_here = get_tree().current_scene.get("combat")
	if multiplayer.is_server() and seat != "":
		_why = "hurt"
		stand_up("hurt")          # (off the seat first, then hurt as anyone standing: a blow that floors floors them)
	if not dead and multiplayer.is_server():
		var took := parry(amount, info)
		if took < amount:
			info = info.duplicate()
			info["blocked"] = true
			info.erase("bleeds")
			info.erase("at")             # (on the arms: no wound, no part of the body counted)
			parries += 1
			Hooks.emit("npc_blocked", {"entity": self, "by": by, "amount": amount, "took": took})
			amount = took
	var core_stop := false
	var struck := ""                     # the part it struck, for the medical history (item 434)
	var maimed := false                  # a part off or laid open (partner_maimed, item 656)
	if not robot.is_empty():
		info = info.duplicate()
		info.erase("bleeds")             # (a robot has nothing in it to bleed: core/robot.gd)
		info.erase("opens_trunk")
		info["opens"] = false
		# Keep a plated chassis intact until the killing blow. A close blast
		# otherwise destroys the whole figure before health is considered.
		if robot.get("armored", false) and not dead and amount < health:
			info.erase("pulp")
			info["sever"] = false
			if info.get("blast", false):
				_up_grace = maxf(_up_grace, .2)  # brace against the blast impulse
	if figure and info.has("at") and combat_here != null:
		var r: Dictionary = combat_here.hit_body(self, figure, _wear, amount, info)
		if not robot.is_empty() and multiplayer.is_server() and not dead:
			var rh := Robot.on_hit(self, str(r.get("part", "")), float(r["amount"]))
			r["amount"] = rh["amount"]
			r["bleed"] = 0.0
			core_stop = bool(rh["stop"])      # (a part off or laid open, the holes, blown apart: core/combat.gd)
		amount = r["amount"]
		struck = str(r.get("part", ""))
		maimed = not r["cut"].is_empty() or str(r.get("opened", "")) != ""
		if not r["cut"].is_empty():
			var names: Array = Array(lost.split(",", false)) + r["cut"]
			lost = ",".join(names)
			_show_lost(false)          # at once, so the next pellet of the same blast finds it gone
			if bool(r["falls"]) and not legless:
				legless = true
				_topple()
			for part_name in r["cut"]:
				if multiplayer.is_server() and robot.is_empty():
					BodyHealth.note_lost(body, str(part_name))
				Hooks.emit("limb_severed", {"entity": self, "part": part_name, "by": by, "by_who": by_who})
		if r["bleed"] > 0.0:
			bleed += float(r["bleed"])
			# A burst can both sever a part and open the trunk in one hit.
			var severed := str(r["severed"])
			var limb_rate := float(figure.def["parts"].get(severed, {}).get("bleed", 0.0)) if severed != "" else 0.0
			_open_bleed += maxf(0.0, float(r["bleed"]) - limb_rate)
			_bled_by = by
			_bled_by_who = by_who
		fatal = bool(r["fatal"])
	if dead:
		return
	if not robot.is_empty() and multiplayer.is_server() and not (figure and info.has("at") and combat_here != null):
		Robot.on_hit(self, "", amount)       # (a hit with no place on the body: sparks all the same)
	fatal = fatal or core_stop
	health -= amount
	sleeping = false
	if info.get("bleeds") is Dictionary:           # a cut: it goes on bleeding for a while
		cut = float(info["bleeds"].get("rate", 2.0))
		cut_left = float(info["bleeds"].get("time", 8.0))
		_bled_by = by
		_bled_by_who = by_who
	var combat_now = get_tree().current_scene.get("combat")
	var by_hand: bool = combat_now != null and str(combat_now.weapons.get(str(info.get("weapon", "")), {}).get("kind", "")) == "melee"
	if info.has("blocked"):
		pass                         # taken on the guard: it does not stop them
	elif not robot.is_empty() and not legless and health > 0.0 and not fatal:
		_stun = float(robot.get("reel", 0.25))     # a robot is never knocked off its feet by a blow: it reels
	elif (angry > 0.0 or by_hand) and amount < stands_blows and not legless and health > 0.0 and not fatal and not bool(info.get("floors", false)):
		_stun = 0.35                 # a light blow from a hand, or any light blow in a fight, is taken standing; it stops them for a moment
	else:
		_upright(false)
		knocked = 4.0
		if not fatal:
			_stagger("blast" if bool(info.get("blast", false)) else "shot", info)
		if by_hand and multiplayer.is_server():
			_alarm()                 # (floored by a blow: a gun is heard instead, hear_shot)
	Hooks.emit("npc_hurt", {"entity": self, "by": by, "by_who": by_who, "amount": amount, "fatal": fatal or health <= 0.0})     # ("fatal": this blow kills: crimes/assault.json, item 604)
	if multiplayer.is_server() and robot.is_empty():
		Mood.feel(self, "hurt")
		_friends_feel()
		if by != 0:
			Mood.regard_by(self, by, "hurt")
	if multiplayer.is_server() and robot.is_empty() and not info.has("blocked") and (by != 0 or by_who != 0):
		# (before the crowd's alarm and a death's: those who know them answer as friends, not as bystanders)
		_tell_friend_hurt(by, by_who, info["by_body"] if info.get("by_body") is Node3D else null)
	if maimed and multiplayer.is_server() and robot.is_empty():
		_tell_partner_maimed(by, by_who, info["by_body"] if info.get("by_body") is Node3D else null)
	if by_hand and (by != 0 or info.get("by_body") is Node3D) and multiplayer.is_server() and not crowd_blind:
		_crowd_alarm(by)           # (a person's blow: by 0, so they watch and nobody calls about a player)
	var shocked := false
	if multiplayer.is_server() and health > 0.0 and not fatal and combat_now != null and robot.is_empty():
		shocked = BodyHealth.on_hurt(body, amount, BodyHealth.kind_of(info, combat_now.weapons), shock_line(), struck)
	if health <= 0.0 or fatal:
		_die(by, by_who)
	elif shocked:
		_go_down(by)
	elif not robot.is_empty() and multiplayer.is_server():
		Robot.after_hit(self)
		if by != 0 and breaking == "":
			_provoked(by, info)
	elif not downed and multiplayer.is_server() and _burned_run(info, by):
		pass                         # (burned: they run, whatever their temper: item 618)
	elif by != 0 and not downed:
		_provoked(by, info)
	elif by == 0 and not downed and info.get("by_body") is Node3D:
		_provoked_by_person(info["by_body"], info)


## One they know was hurt, knocked down or killed (docs/people.md Job 4; reactions.json "friend_hurt";
## host): each person within "within" metres who knows this one (People.knows, or the same party), in a
## clear line ("sight"), on their feet and not already fighting, fleeing or helping, answers from the
## table, once each "again_after" seconds for the same doer: the player `by`, or the person `doer`
## (`by_who` their number). Made fault --friend-break=blind: nobody is told.
func _tell_friend_hurt(by: int, by_who: int, doer: Node3D) -> void:
	if Reactions.break_friend:
		return
	var space := get_world_3d().direct_space_state
	var now := Time.get_ticks_msec() / 1000.0
	var key := ("p%d" % by) if by != 0 else ("w%d" % by_who)
	for other in get_tree().get_nodes_in_group("npcs"):
		if other == self or other == doer or other.dead or other.downed or other.legless or other.knocked > 0.0 or other.holder != 0 or other.aboard != "" or other.sitting:
			continue
		if other.angry > 0.0 or other.scared > 0.0 or other.hands_up > 0.0 or other._helping != null or not other.robot.is_empty():
			continue
		var ev := Reactions.event("friend_hurt", other._kind_reactions)
		if ev.is_empty() or other.global_position.distance_to(global_position) > float(ev.get("within", 12.0)):
			continue
		var knows: String = tie_with(other)
		if knows == "" or now - float(other._friend_said.get(key, -INF)) < float(ev.get("again_after", 8.0)):
			continue
		if bool(ev.get("sight", true)):
			var q := PhysicsRayQueryParameters3D.create(other.global_position + Vector3.UP * 0.7, global_position + Vector3.UP * 0.3, 1, [get_rid(), other.get_rid()])
			var hit := space.intersect_ray(q)
			if not hit.is_empty() and hit.collider is StaticBody3D:
				continue
		other._friend_said[key] = now
		other.friend_hurt(self, knows, by, by_who, doer)


## Told one they know (`knows`) was hurt by the player `by` or the person `doer`: the first answer of
## the table they fit. `draw` and `fight` go for the doer; `flee` runs from them (and `calls` the police
## about a player; a call about a person waits for the police's design); `help` goes to the one hurt and
## kneels by them (_help_step). Event person_reacted {entity, event, do, by, by_who}.
func friend_hurt(victim: Node3D, knows: String, by: int, by_who: int, doer: Node3D) -> void:
	var share := (Figure.number_for(person, "share") % 1000) / 999.0
	var facts := {"nerve": felt_nerve(), "temper": felt_temper(), "fighter": fighter, "armed": carries != "", "manner": manner, "trait": traits(),
		"sitting": sitting, "aboard": aboard != "", "share": share, "knows": knows,
		"hour": float(Rules.get_value("base:time_of_day", 12.0))}
	var row := Reactions.answer("friend_hurt", facts, _kind_reactions)
	if row.is_empty():
		return
	var answer := str(row.get("do", "nothing"))
	var scene := get_tree().current_scene
	var who: Node3D = doer
	if by != 0:
		who = scene.players.get_node_or_null(str(by)) if scene.get("players") != null else null
	if who != null and (not is_instance_valid(who) or bool(who.get("dead"))):
		who = null
	if (answer == "draw" or answer == "fight") and (who == null or not bool(Rules.get_value("base:fight_back", true))):
		answer = "help"
	if answer == "flee" and (not flees or who == null):
		answer = "help"
	friend_answer = answer
	sleeping = false
	match answer:
		"draw", "fight":
			var secs := _span(row.get("secs", [10, 18]), share)
			_bump_mode = ""
			if by != 0:
				Hooks.emit("npc_angry", {"entity": self, "at": by, "why": "friend_hurt"})
				angry = secs
				foe = by
				foe_body = null
				scared = 0.0
				watching = 0.0
				_next_strike = Time.get_ticks_msec() / 1000.0 + randf_range(0.5, 1.0)
			else:
				go_after_body(who, secs)
			reaction = "joined"
		"flee":
			Hooks.emit("npc_scared", {"entity": self, "from": who.global_position})
			scared = randf_range(6.0, 9.0) * (1.5 - nerve)
			_danger = who.global_position
			_haven = null
			watching = 0.0
			reaction = "fled"
			if by != 0 and float(row.get("calls", 0.0)) > 0.0 and not called and _call_in < 0.0:
				_call_in = float(row["calls"])
				_call_about = by
				_watch_at = victim.global_position
		"help":
			if victim.downed and victim.being_helped():       # (one helper is enough for somebody downed)
				return
			_helping = victim
			_help_t = 0.0
			_help_friend = true
			_help_left = _span(row.get("secs", [8, 12]), share)
			watching = 0.0
	Hooks.emit("person_reacted", {"entity": self, "event": "friend_hurt", "do": answer, "by": by, "by_who": by_who, "about": victim, "knows": knows})


## How this one is tied to `other`, the strongest first: "party" (out together), a resident's tie
## (People.knows: "household", "neighbour", "workmate"), then two human officers: "workmate" if of
## one force and they know each other personally (People.force_knows: the department's watches),
## else "force" (the badge alone, whatever the department: item 656 run 2, a deputy beside a wounded
## city officer is one of his). Androids carry no force and are nobody's. "" for none.
func tie_with(other: Node3D) -> String:
	if party != "" and other.party == party:
		return "party"
	var k := People.knows(person, other.person)
	if k != "" or force == "" or other.force == "":
		return k
	if other.force != force:
		return "force"
	var own := People.force_knows(person, other.person, force, force_watches)
	return own if own != "" else "force"


## True while routed (partner_maimed): fright first, no orders.
func routed() -> bool:
	return Time.get_ticks_msec() / 1000.0 < _routed_until


## A partner maimed in front of them (item 656; reactions.json "partner_maimed"; host): this one lost a
## part or was laid open. Each human officer of any force within "within" metres, in a clear line, on their
## feet, takes a nerve check whatever their anger: they are not spared it by being in a fight, as
## friend_hurt's are. Androids never. Once each for each one maimed. Made fault --maimed-break=blind.
func _tell_partner_maimed(by: int, by_who: int, doer: Node3D) -> void:
	if force == "" or Reactions.break_maimed:
		return
	var space := get_world_3d().direct_space_state
	var key := "m%d" % get_instance_id()
	for other in get_tree().get_nodes_in_group("npcs"):
		if other == self or other == doer or other.dead or other.downed or other.legless or other.knocked > 0.0 or other.holder != 0 or other.aboard != "":
			continue
		if not other.robot.is_empty() or other.force == "" or other._friend_said.has(key):     # (any department: the badge)
			continue
		var ev := Reactions.event("partner_maimed", other._kind_reactions)
		if ev.is_empty() or other.global_position.distance_to(global_position) > float(ev.get("within", 25.0)):
			continue
		if bool(ev.get("sight", true)):
			var q := PhysicsRayQueryParameters3D.create(other.global_position + Vector3.UP * 0.7, global_position + Vector3.UP * 0.3, 1, [get_rid(), other.get_rid()])
			var hit := space.intersect_ray(q)
			if not hit.is_empty() and hit.collider is StaticBody3D:
				continue
		other._friend_said[key] = Time.get_ticks_msec() / 1000.0
		other.partner_maimed(self, other.tie_with(self), by, by_who, doer)


## Saw `victim`, one of their force, maimed: the first answer of "partner_maimed" they fit. "rout": the
## fight is off and they run from the one who did it (or from the sight, with nobody to run from) for
## "secs", and no order sends them back in till then; the event officer_routed {entity, about, by, by_who,
## from, calls} lets the police put them behind their car and call for help. Anything else: they hold.
## Event person_reacted {entity, event "partner_maimed", do, by, by_who, about, knows}.
func partner_maimed(victim: Node3D, knows: String, by: int, by_who: int, doer: Node3D) -> void:
	var share := (Figure.number_for(person, "share") % 1000) / 999.0
	var facts := {"nerve": felt_nerve(), "temper": felt_temper(), "fighter": fighter, "armed": carries != "", "manner": manner, "trait": traits(),
		"share": share, "knows": knows, "hour": float(Rules.get_value("base:time_of_day", 12.0))}
	var row := Reactions.answer("partner_maimed", facts, _kind_reactions)
	var answer := str(row.get("do", "hold")) if not row.is_empty() else "hold"
	maimed_answer = answer
	sleeping = false
	if answer == "rout":
		var who: Node3D = doer
		if by != 0:
			var scene := get_tree().current_scene
			who = scene.players.get_node_or_null(str(by)) if scene.get("players") != null else null
		if who != null and (not is_instance_valid(who) or bool(who.get("dead"))):
			who = null
		var from: Vector3 = who.global_position if who != null else victim.global_position
		angry = 0.0
		foe = 0
		foe_body = null
		relentless = false
		watching = 0.0
		_helping = null
		_help_friend = false
		scared = _span(row.get("secs", [6, 10]), share)
		_routed_until = Time.get_ticks_msec() / 1000.0 + scared
		_danger = from
		_haven = null
		reaction = "fled"
		Hooks.emit("npc_scared", {"entity": self, "from": from})
		Hooks.emit("officer_routed", {"entity": self, "about": victim, "by": by, "by_who": by_who, "from": from, "calls": bool(row.get("calls", false))})
	Hooks.emit("person_reacted", {"entity": self, "event": "partner_maimed", "do": answer, "by": by, "by_who": by_who, "about": victim, "knows": knows})


## A car has knocked a street thing down near them (card B02; reactions.json "thing_knocked"; host): on their
## feet, with a clear line to it, they look round at it, or step back from it for "secs". Somebody fighting,
## running or lying down does not. Event person_reacted {entity, event "thing_knocked", do, by, by_who}.
var knocked_answer := ""      # how they last answered one (for checks)

func saw_knocked(at: Vector3, by: int, car: Node3D) -> void:
	if not multiplayer.is_server() or dead or downed or legless or limp or knocked > 0.0 or holder != 0 or aboard != "" or angry > 0.0 or scared > 0.0:
		return
	var ev := Reactions.event("thing_knocked", _kind_reactions)
	if ev.is_empty() or global_position.distance_to(at) > float(ev.get("within", 15.0)):
		return
	if bool(ev.get("sight", true)):
		var q := PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 0.7, at + Vector3.UP * 1.0, 1, [get_rid(), (car as RigidBody3D).get_rid()])
		var hit := get_world_3d().direct_space_state.intersect_ray(q)
		if not hit.is_empty() and hit.collider is StaticBody3D and (hit.position as Vector3).distance_to(at + Vector3.UP * 1.0) > 0.5:
			return
	var share := (Figure.number_for(person, "share") % 1000) / 999.0
	var row := Reactions.answer("thing_knocked", {"nerve": felt_nerve(), "temper": felt_temper(), "fighter": fighter, "armed": carries != "", "manner": manner,
		"trait": traits(), "sitting": sitting, "share": share, "hour": float(Rules.get_value("base:time_of_day", 12.0))}, _kind_reactions)
	if row.is_empty():
		return
	var answer := str(row.get("do", "look"))
	if answer == "back_off" and (not flees or sitting):
		answer = "look"
	knocked_answer = answer
	sleeping = false             # (the body's own rest)
	if answer == "back_off":
		Hooks.emit("npc_scared", {"entity": self, "from": at})
		scared = _span(row.get("secs", [1.5, 3]), share)
		_danger = at
		_haven = null
		watching = 0.0
	else:
		watching = maxf(watching, _span(row.get("secs", [2, 4]), share))
		_watch_at = at
	Hooks.emit("person_reacted", {"entity": self, "event": "thing_knocked", "do": answer, "by": by, "by_who": 0})


## What a blow would cost them through their guard (P65): `amount` if it is not blocked.
## Fists up in a fight (`guard`), not knocked down or stunned, a hand weapon's blow from within
## the arc in front of them, not just after their own blow, not a move that floors; then a
## share "blocks" of such blows is taken on the guard, costing the "takes" of their weapon's
## "block". Host only.
func parry(amount: float, info: Dictionary) -> float:
	if blocks <= 0.0 or not guard or limp or legless or knocked > 0.0 or _stun > 0.0 or bool(info.get("floors", false)) or not info.get("from") is Vector3:
		return amount
	var combat_now = get_tree().current_scene.get("combat")
	if combat_now == null or str(combat_now.weapons.get(str(info.get("weapon", "")), {}).get("kind", "")) != "melee":
		return amount
	var block := _block_def()
	if block.is_empty() or Time.get_ticks_msec() / 1000.0 < _last_strike + float(block.get("open", 0.35)):
		return amount
	var to: Vector3 = info["from"] - global_position
	to.y = 0.0
	var arc: float = block_arc if block_arc > 0.0 else float(block.get("arc", 120.0))
	if to.length() < 0.01 or rad_to_deg((global_basis.z).angle_to(to)) > arc * 0.5:
		return amount
	if randf() >= blocks:
		return amount
	return amount * float(block.get("takes", 0.25))


## The "block" of what they hit with (base:fists for bare hands), or {} if it has none.
func _block_def() -> Dictionary:
	var combat_now = get_tree().current_scene.get("combat") if is_inside_tree() else null
	if combat_now == null:
		return {}
	var with: String = fights_with if fights_with != "" and str(combat_now.weapons.get(fights_with, {}).get("kind", "")) == "melee" else str(combat_now.bare)
	var b = combat_now.weapons.get(with, {}).get("block")
	return b if b is Dictionary else {}


func block_pose() -> String:
	return str(_block_def().get("pose", "block"))


## Hit by a car (pool P27, 2026-12-07): until then a car only knocked a person down, unhurt
## at any speed. Now the vehicle that hit them (the moving one whose box they were at) hurts
## them by its speed, and from "limbs_from" m/s it takes the part it met: a leg, usually.
## The numbers are the rule file rules/run_down.json; its value off: knocked down, unhurt.
## Host only. Returns the speed of the hit, or 0 if no vehicle did it (for tools).
var last_run_down := 0.0
func _run_down(by: int) -> float:
	var conf: Dictionary = Mods.rules.get("base:run_down", {})
	if conf.is_empty() or not bool(Rules.get_value("base:run_down", true)):
		return 0.0
	var from := float(conf.get("from", 4.0))
	var hit_by: Node3D = null
	var speed := 0.0
	for v in get_tree().get_nodes_in_group("vehicles"):
		var s: float = v.linear_velocity.length()
		if s < from or s <= speed or v.get("body_size") == null:
			continue
		var at: Vector3 = v.global_transform.affine_inverse() * global_position
		var half: Vector3 = v.body_size * 0.5 + Vector3.ONE * float(conf.get("reach", 1.0))
		if (v == _struck_by and Time.get_ticks_msec() - _struck_at < 1000) or (absf(at.x) <= half.x and absf(at.z) <= half.z and at.y >= -1.5 and at.y <= half.y + 1.0):
			hit_by = v
			speed = s
	_struck_by = null
	if hit_by == null:
		return 0.0
	last_run_down = speed
	var combat_here = get_tree().current_scene.get("combat")
	if combat_here == null:
		return speed
	if speed >= float(conf.get("limbs_from", 14.0)) and figure:
		# The part it met: low on the side the car came from (a bumper is at shin height).
		var toward: Vector3 = hit_by.global_position - global_position
		toward.y = 0.0
		var low: Vector3 = global_position + Vector3.UP * (float(conf.get("bumper", 0.45)) - 0.9) + toward.normalized() * 0.12
		combat_here.damage(self, float(conf.get("limb_harm", 60.0)), by, {"at": low, "crash": true, "floors": true, "vehicle": hit_by})
	var amount := (speed - from + 1.0) * float(conf.get("harm", 6.0))      # (damage() scales it by base:damage)
	if amount > 0.0 and not dead:
		combat_here.damage(self, amount, by, {"crash": true, "floors": true, "vehicle": hit_by})
	return speed


## Driven over where they lie (NAM-91): until then a car went over somebody already on the ground and
## nothing came of it. Now it hurts them as a car hurts anyone (_run_down, rules/run_down.json), once a
## second at most. Not in the first "lying_after" seconds on the ground, when what floored them is still
## going by, and never by the car they were put out of while it rolls on. Host only. True: they died of it.
var _floored_at := -100000
var spared_by: Node3D             # the car they were put out of (core/vehicle.gd)
var driven_over := 0              # times, for the checks
func _driven_over() -> bool:
	var conf: Dictionary = Mods.rules.get("base:run_down", {})
	var now := Time.get_ticks_msec()
	if conf.is_empty() or now - _floored_at < int(float(conf.get("lying_after", 1.0)) * 1000.0) or aboard != "" or not bool(Rules.get_value("base:run_down", true)):
		return false
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.linear_velocity.length() < float(conf.get("from", 4.0)) or v.get("body_size") == null or (v == spared_by and knocked > 0.0):
			continue
		var at: Vector3 = v.global_transform.affine_inverse() * global_position
		var half: Vector3 = v.body_size * 0.5
		if absf(at.x) > half.x or absf(at.z) > half.z or at.y < -1.5 or at.y > 0.5:
			continue
		_floored_at = now
		_struck_by = v
		_struck_at = now
		driven_over += 1
		_run_down(int(v.driver_id))
		return dead
	return false


## A player hurt this person and they lived. With a fist: fight or run. Host only.
func _provoked(by: int, info: Dictionary) -> void:
	var scene := get_tree().current_scene
	var combat = scene.get("combat")
	var weapon: Dictionary = combat.weapons.get(str(info.get("weapon", "")), {}) if combat else {}
	if (str(weapon.get("kind", "")) != "melee" and carries == "") or freeze:
		return                       # (guns are loud: hear_shot() has already sent them running)
	var who: Node3D = scene.players.get_node_or_null(str(by))
	if fighter and bool(Rules.get_value("base:fight_back", true)):
		if angry <= 0.0:
			Hooks.emit("npc_angry", {"entity": self, "at": by})
		angry = anger_time
		foe = by
		if not brawl_keep_body:
			foe_body = null      # (item 470: else _quarry() keeps them on the person, and their blows there carry no name)
		scared = 0.0
	elif flees and who != null and angry <= 0.0:
		if scared <= 0.0:
			Hooks.emit("npc_scared", {"entity": self, "from": who.global_position})
		scared = randf_range(6.0, 9.0)
		_danger = who.global_position
		_haven = null


## Hurt by a weapon whose file has "scares" (seconds, a span: the flamethrower, item 618), anyone not a robot
## runs from where it came, fighter or not, so many seconds. True when they did. Made fault --burn-break=stay.
static var burn_break := OS.get_cmdline_user_args().has("--burn-break=stay")
var _burnt_at := -INF            # host: when a weapon that "scares" last sent them running
func _burned_run(info: Dictionary, by: int) -> bool:
	var combat = get_tree().current_scene.get("combat")
	var weapon: Dictionary = combat.weapons.get(str(info.get("weapon", "")), {}) if combat else {}
	if not weapon.has("scares") or burn_break or freeze or not robot.is_empty():
		return false
	var from: Vector3 = info["from"] if info.get("from") is Vector3 else global_position - Vector3.FORWARD
	var who: Node3D = get_tree().current_scene.players.get_node_or_null(str(by)) if by != 0 else null
	if who != null:
		from = who.global_position
	if scared <= 0.0:
		Hooks.emit("npc_scared", {"entity": self, "from": from})
	angry = 0.0
	foe = 0
	foe_body = null
	scared = _span(weapon["scares"], randf())
	_burnt_at = Time.get_ticks_msec() / 1000.0
	_danger = from
	_haven = null
	reaction = "fled"
	return true


## A person hurt this one and they lived (docs/people.md Job 2): they answer as they answer a
## player's blow, by their own numbers: fight them, or run from them. Host only.
func _provoked_by_person(attacker: Node3D, info: Dictionary) -> void:
	if not is_instance_valid(attacker) or attacker == self or freeze:
		return
	var combat = get_tree().current_scene.get("combat")
	var weapon: Dictionary = combat.weapons.get(str(info.get("weapon", "")), {}) if combat else {}
	if str(weapon.get("kind", "")) != "melee" and carries == "":
		return                       # (guns are loud: hear_shot() has already sent them running)
	if fighter and bool(Rules.get_value("base:fight_back", true)):
		if angry <= 0.0 or foe_body != attacker:
			Hooks.emit("npc_angry", {"entity": self, "at": 0, "by_who": int(attacker.get("person")) if attacker.get("person") != null else 0, "target": attacker})
		angry = anger_time
		foe = 0
		foe_body = attacker
		scared = 0.0
		reaction = "fought"
	elif flees and angry <= 0.0:
		if scared <= 0.0:
			Hooks.emit("npc_scared", {"entity": self, "from": attacker.global_position})
		scared = randf_range(6.0, 9.0)
		_danger = attacker.global_position
		_haven = null
		reaction = "fled"


func _calm(stop := true) -> void:
	angry = 0.0
	rogue = false
	foe = 0
	foe_body = null
	_bump_mode = ""
	if _came_over:
		_came_over = false
		hold_fire = false
	guard = false
	drawn = ""
	relentless = false
	_stuck = 0.0
	if stop:        # (setting the speed also drops a blow's impulse not yet taken by the physics: _go_down asks not to, item 409)
		linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)      # (to a stop at once, so the slowdown is not taken for a blow)


## Walking into people (item 214; walaby and a playtester, 2026-12-07: "you're knocking everybody
## over"; "he's not mad ... he doesn't have the mechanics to get mad yet"). The numbers are
## mods/base/people/bumps.json's (core/people.gd `bumps`); its "about" says what each does.
## Breaks for tools/bumps.gd, which must FAIL with each: --bumps-break=fall (every walk knocks
## down, as before) and --bumps-break=deaf (nobody answers).
static var bumps_break := ""
static func _break_of() -> String:
	if bumps_break == "":
		bumps_break = "-"
		for a in OS.get_cmdline_user_args():
			if str(a).begins_with("--bumps-break="):
				bumps_break += "," + str(a).substr(14) + ","      # (check.py --break passes every break at once)
	return bumps_break

func _bumps() -> Dictionary:
	return People.bumps


## Vehicle scans made with no player near enough to matter (item 499; must stay 0: tools/bumps.gd).
static var idle_car_scans := 0

## A moving vehicle within 6 m: the likelier cause of a push.
func _car_close() -> bool:
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v is RigidBody3D and v.linear_velocity.length() > 2.0 and v.global_position.distance_to(global_position) < 6.0:
			return true
	return false


## The player on foot pressed against this person just now, or null: the nearest one touching
## them (within a body's width), unless a moving vehicle or a throw is the likelier cause.
func _bumped_by() -> Node3D:
	if culprit() != 0 or Time.get_ticks_msec() / 1000.0 - _hurt_at < 0.6:
		return null
	var players = get_tree().current_scene.get("players")
	if players == null:
		return null
	var scanned := false
	if _break_of().contains(",scanfirst,"):         # (the made fault, item 499: the vehicles first, as before)
		scanned = true
		if _car_close():
			return null
	var best: Node3D = null
	var nearest := 1.25
	for p in players.get_children():
		if not p.get("foot_v") is Vector3 or p.in_car or p.dead or str(p.get("aboard")) != "":
			continue
		var d: Vector3 = p.global_position - global_position
		if absf(d.y) > 1.6:
			continue
		var flat_d := Vector2(d.x, d.z).length()
		if flat_d < nearest:
			nearest = flat_d
			best = p
	if best == null:
		idle_car_scans += 1 if scanned else 0
		return null
	if not scanned and _car_close():       # (only now, with a player pressed against them, does a car matter)
		return null
	return best


## Is this player walking into them (not past or away)? Their way over the ground leads at them.
func _pressing(p: Node3D) -> bool:
	var to: Vector3 = global_position - p.global_position
	to.y = 0.0
	return to.length() < 0.95 and p.foot_v.dot(to.normalized()) > 1.0


## Run into by a player: down for a moment, and answered on getting up (_answer_bump). No crime by
## itself (npc_bumped, not npc_knocked). An officer who sees it comes over.
func _bump_down(p: Node3D) -> void:
	_upright(false)
	knocked = float(_bumps().get("down_secs", 2.5))
	_stagger("shove")
	_bump_by = p.peer_id
	Mood.regard_by(self, p.peer_id, "bumped")
	bumped_down += 1
	Mood.feel(self, "knocked_down")
	_aside_left = 0.0
	sleeping = false
	# Thrown off the runner's line, to their own side of it, so the runner is not stopped dead by the
	# body they have just put down (a first try sent it straight on: the runner caught it up and stuck).
	var way: Vector3 = p.foot_v
	way.y = 0.0
	var side := way.normalized().cross(Vector3.UP)
	if side.dot(global_position - p.global_position) < 0.0:
		side = -side
	var throw := float(_bumps().get("thrown_aside", 3.0))
	linear_velocity = way * 0.35 + side * throw + Vector3.UP * 0.5
	angular_velocity = (way * 0.35 + side * throw).cross(Vector3.DOWN) * 0.8          # tips over the way it was sent
	Hooks.emit("npc_bumped", {"entity": self, "by": _bump_by, "at": global_position})
	_officers_see(_bump_by)


## Walked into: they step aside, off the player's line on their own side of it, and keep their feet.
## In a fight or running scared they only keep their feet. Event npc_nudged {entity, by} (once a second at most).
func _nudge(by: Node3D, flat: Vector3, pace: float) -> void:
	nudges += 1
	var now := Time.get_ticks_msec() / 1000.0
	if now - _nudge_said > 1.0:
		Hooks.emit("npc_nudged", {"entity": self, "by": by.peer_id})
		Mood.feel(self, "shoved")
	_nudge_said = now
	if angry > 0.0 or scared > 0.0:
		var keep := flat.normalized() * pace
		linear_velocity = Vector3(keep.x, linear_velocity.y, keep.z)
		return
	var away: Vector3 = global_position - by.global_position
	away.y = 0.0
	var heading: Vector3 = by.foot_v
	heading.y = 0.0
	var dir := away.normalized() if away.length() > 0.01 else Vector3.RIGHT
	if heading.length() > 0.3:
		var side := heading.normalized().cross(Vector3.UP)
		if side.dot(away) < 0.0 or (absf(side.dot(away)) < 0.05 and get_instance_id() % 2 == 0):
			side = -side
		dir = (side + heading.normalized() * 0.3).normalized()
	_aside_dir = dir
	_aside_left = float(_bumps().get("aside_secs", 0.6))
	_stop_left = 0.0
	var aside := float(_bumps().get("aside_speed", 2.2))
	linear_velocity = Vector3(dir.x * aside, linear_velocity.y, dir.z * aside)
	sleeping = false


## A gun aimed at them (docs/people.md Job 1; reactions.json "aimed_at"; host, twice a second): each
## player on foot with a gun in hand and combat on (or the sights up), within "within" metres, whose
## aim passes within 12 degrees of them, with a clear line ("sight"), for "after" seconds, is answered
## from the table, once each "again_after" seconds. One already fighting or fleeing is not asked.
func _aimed_poll() -> void:
	var ev := Reactions.event("aimed_at", _kind_reactions)
	var scene := get_tree().current_scene
	if ev.is_empty() or Reactions.break_blind or scene == null or scene.get("players") == null:
		_aimed_since.clear()
		_hands_aimed = false
		return
	var now := Time.get_ticks_msec() / 1000.0
	var seen: Dictionary = {}
	for p in scene.players.get_children():
		if not _aims_at_me(p, float(ev.get("within", 14.0)), bool(ev.get("sight", true))):
			continue
		var by := int(p.peer_id)
		seen[by] = true
		var since := float(_aimed_since.get(by, now))
		_aimed_since[by] = since
		if now - since + 0.01 < float(ev.get("after", 0.4)) or now - float(_aimed_said.get(by, -INF)) < float(ev.get("again_after", 6.0)):
			continue
		if angry > 0.0 or scared > 0.0 or hands_up > 0.0 or knocked > 0.0 or legless or downed or aboard != "" or sitting:
			continue
		_aimed_said[by] = now
		aimed_at(p)
	for k in _aimed_since.keys():
		if not seen.has(k):
			_aimed_since.erase(k)
	_hands_aimed = seen.has(_hands_by)


## Whether this player holds a gun on this person now: on foot, a gun (not a hand weapon) in hand with
## combat on or the sights up, within `within`, the aim (their facing and `pitch`) within 12 degrees,
## and, with `sight`, nothing solid between.
func _aims_at_me(p: Node3D, within: float, sight: bool) -> bool:
	if p.dead or p.in_car or str(p.weapon) == "":
		return false
	var combat = get_tree().current_scene.get("combat")
	if combat == null or str(combat.weapons.get(str(p.weapon), {}).get("kind", "hitscan")) == "melee":
		return false
	if not (p.aiming or p.armed()):
		return false
	var eye: Vector3 = p.global_position + Vector3.UP * 0.6
	var to := global_position - eye
	if to.length() > within or to.length() < 0.3:
		return false
	var aim := (Vector3.FORWARD.rotated(Vector3.RIGHT, float(p.pitch))).rotated(Vector3.UP, p.rotation.y)
	var flat_aim := Vector2(aim.x, aim.z)
	var flat_to := Vector2(to.x, to.z)
	if flat_aim.length() < 0.01 or absf(rad_to_deg(flat_aim.angle_to(flat_to))) > 12.0:
		return false
	# up and down: the aim passes within 12 degrees of somewhere between their feet and their head
	var d := flat_to.length()
	var up := rad_to_deg(atan2(aim.y, flat_aim.length()))
	var low := rad_to_deg(atan2(to.y - _half, d)) - 12.0
	var high := rad_to_deg(atan2(to.y + _half, d)) + 12.0
	if up < low or up > high:
		return false
	if sight:
		var q := PhysicsRayQueryParameters3D.create(eye, global_position + Vector3.UP * 0.3)
		q.exclude = [p.get_rid(), get_rid()]
		if get_world_3d().direct_space_state.intersect_ray(q):
			return false
	return true


## Told a gun is aimed at them by this player: the first answer of the table they fit (event person_reacted).
func aimed_at(p: Node3D) -> void:
	var by := int(p.peer_id)
	var facts := {"nerve": felt_nerve(), "temper": felt_temper(), "fighter": fighter, "armed": carries != "", "manner": manner, "trait": traits(),
		"sitting": sitting, "aboard": aboard != "", "share": (Figure.number_for(person, "share") % 1000) / 999.0,
		"hour": float(Rules.get_value("base:time_of_day", 12.0))}
	var row := Reactions.answer("aimed_at", facts, _kind_reactions)
	if row.is_empty():
		return
	var answer := str(row.get("do", "nothing"))
	if answer == "draw" and not bool(Rules.get_value("base:fight_back", true)):
		answer = "word"
	if (answer == "flee" or answer == "back_off") and not flees:
		answer = "word"
	aimed_answer = answer
	sleeping = false
	var from: Vector3 = p.global_position
	match answer:
		"draw":
			Hooks.emit("npc_angry", {"entity": self, "at": by, "why": "aimed_at"})
			angry = anger_time
			foe = by
			scared = 0.0
			watching = 0.0
			_next_strike = Time.get_ticks_msec() / 1000.0 + randf_range(0.7, 1.3)
		"hands_up":
			hands_up = _span(row.get("secs", [6, 10]), (Figure.number_for(person, "hands up") % 1000) / 999.0)
			_hands_by = by
			_hands_aimed = true
			_hands_then = str(row.get("then", ""))
			pose = "hands_up"
			watching = 0.0
			_watch_at = from
		"flee", "back_off":
			Hooks.emit("npc_scared", {"entity": self, "from": from})
			scared = (randf_range(6.0, 9.0) if answer == "flee" else _span(row.get("secs", [4, 6]), randf())) * (1.5 - nerve)
			_danger = from
			_haven = null
			watching = 0.0
			reaction = "fled"
			if answer == "flee" and float(row.get("calls", 0.0)) > 0.0 and not called and _call_in < 0.0:
				_call_in = float(row["calls"])
				_call_about = by
				_watch_at = from
		"word":
			var words: Array = row.get("words", [])
			var line := str(words[Figure.number_for(person, "aimed word") % words.size()]) if not words.is_empty() else ""
			watching = maxf(watching, 3.0)
			_watch_at = from
			Hooks.emit("npc_word", {"entity": self, "at": by, "line": line})
	Hooks.emit("person_reacted", {"entity": self, "event": "aimed_at", "do": answer, "by": by, "by_who": 0})


## Hands up: still, facing the one with the gun; the seconds run only while the aim is off them.
func _hands_step(delta: float) -> void:
	var scene := get_tree().current_scene
	var who: Node3D = scene.players.get_node_or_null(str(_hands_by)) if scene.get("players") else null
	if who == null or who.dead:
		_hands_down(false)
		return
	if not _hands_aimed:
		hands_up -= delta
	linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
	var look := who.global_position - global_position
	if Vector2(look.x, look.z).length() > 0.2:
		angular_velocity.y = wrapf(atan2(look.x, look.z) - rotation.y, -PI, PI) * 6.0
	_stuck = 0.0
	if hands_up <= 0.0:
		_hands_down(_hands_then == "flee", who.global_position)


## The hands come down; `run`: then they run from where the gun was.
func _hands_down(run: bool, from: Vector3 = Vector3.ZERO) -> void:
	hands_up = 0.0
	if pose == "hands_up":
		pose = ""
	if run and flees:
		Hooks.emit("npc_scared", {"entity": self, "from": from})
		scared = randf_range(6.0, 9.0) * (1.5 - nerve)
		_danger = from
		_haven = null
		reaction = "fled"
	elif not run:
		_rejoin()


## Up again after a player ran them down: they answer by their nerve and temper (bumps.json "answers").
## Event npc_answered {entity, by, answer}; and npc_word {entity, at, line}, npc_scared, npc_angry as each does.
func _answer_bump(by: int) -> void:
	var scene := get_tree().current_scene
	var who: Node3D = scene.players.get_node_or_null(str(by)) if scene.get("players") else null
	if who == null or who.in_car or who.dead or dead or _break_of().contains(",deaf,"):
		return
	var conf := _bumps()
	var pick: Dictionary = {}
	for a in conf.get("answers", []):
		if not a is Dictionary:
			continue
		if a.has("nerve_below") and nerve >= float(a["nerve_below"]):
			continue
		if a.has("temper_from") and temper < float(a["temper_from"]):
			continue
		if a.has("fighter") and bool(a["fighter"]) != fighter:
			continue
		pick = a
		break
	var answer := str(pick.get("do", "word"))
	if (answer == "shove" or answer == "fight") and not bool(Rules.get_value("base:fight_back", true)):
		answer = "word"
	if answer == "back_off" and not flees:
		answer = "word"
	bump_answer = answer
	sleeping = false
	match answer:
		"back_off":
			Hooks.emit("npc_scared", {"entity": self, "from": who.global_position})
			scared = _span(pick.get("secs", [4, 6]), randf()) * (1.5 - nerve)
			_danger = who.global_position
			_haven = null
		"shove", "fight":
			Hooks.emit("npc_angry", {"entity": self, "at": by, "why": "bumped"})
			foe = by
			foe_body = null      # (item 470: the player is the one now, not a person they were after)
			scared = 0.0
			_bump_mode = "shove" if answer == "shove" else "fists"
			angry = float(pick.get("secs", 12)) * (1.0 if answer == "shove" else 0.5 + temper)
			if answer == "fight":
				_friends_join(by, float(pick.get("secs", 12)))
		_:
			var words: Array = conf.get("words", [])
			var line := str(words[Figure.number_for(person, "word %d" % bumped_down) % words.size()]) if not words.is_empty() else ""
			watching = maxf(watching, _span(pick.get("secs", [2, 3]), randf()))
			_watch_at = who.global_position
			Hooks.emit("npc_word", {"entity": self, "at": by, "line": line})
	Hooks.emit("npc_answered", {"entity": self, "by": by, "answer": answer})


## Friends of somebody who fights over a bump join in: the same household or the same party, near,
## on their feet, with temper enough (bumps.json "friends_within", "friends_temper").
func _friends_join(by: int, secs: float) -> void:
	var conf := _bumps()
	var within := float(conf.get("friends_within", 0.0))
	if within <= 0.0:
		return
	var mine: Dictionary = People.describe(person) if person != 0 else {}
	for other in get_tree().get_nodes_in_group("npcs"):
		if other == self or other.dead or other.legless or other.knocked > 0.0 or other.angry > 0.0 or other.holder != 0 or other.aboard != "":
			continue
		if other.global_position.distance_to(global_position) > within or other.temper < float(conf.get("friends_temper", 0.4)):
			continue
		var friends: bool = party != "" and other.party == party
		if not friends and int(mine.get("household", -1)) >= 0 and other.person != 0:
			var theirs: Dictionary = People.describe(other.person)
			friends = int(theirs.get("household", -2)) == int(mine["household"]) and theirs.get("home") == mine.get("home")
		if not friends:
			continue
		Hooks.emit("npc_angry", {"entity": other, "at": by, "why": "friend"})
		other.foe = by
		other.foe_body = null
		other.scared = 0.0
		other.watching = 0.0
		other._bump_mode = "fists"
		other.angry = secs * (0.5 + other.temper)
		other.bump_answer = "joined"
		other.sleeping = false


## An officer who sees somebody knocked down comes over to the player who did it and stands by
## them, without drawing (bumps.json "officer_sees", "officer_secs"). An officer is somebody the
## police sent (meta police_unit) or of a kind whose name has "officer" in it.
func _officers_see(by: int) -> void:
	var conf := _bumps()
	var sees := float(conf.get("officer_sees", 0.0))
	if sees <= 0.0 or by == 0:
		return
	var space := get_world_3d().direct_space_state
	for o in get_tree().get_nodes_in_group("npcs"):
		if o == self or o.dead or o.knocked > 0.0 or o.angry > 0.0 or o.holder != 0 or o.aboard != "":
			continue
		if not (o.has_meta("police_unit") or str(o.def_id).contains("officer")):
			continue
		if o.global_position.distance_to(global_position) > sees:
			continue
		var q := PhysicsRayQueryParameters3D.create(o.global_position + Vector3.UP * 0.7, global_position + Vector3.UP * 0.3, 1, [get_rid(), o.get_rid()])
		var hit := space.intersect_ray(q)
		if not hit.is_empty() and hit.collider is StaticBody3D:
			continue
		var had: bool = o.hold_fire
		o.go_after(by, float(conf.get("officer_secs", 8.0)))
		o.relentless = false
		if not had:
			o.hold_fire = true
			o._came_over = true
		o.bump_answer = "came_over"


## In a fight (host only): run at the one who hit them and, in reach, hit back.
func _fight(delta: float, flat: Vector3, pace: float) -> void:
	angry -= delta
	var scene := get_tree().current_scene
	var who: Node3D = _quarry(scene)
	var is_person := foe_body != null and who == foe_body      # (a person: no car of theirs to be in, no shove sent to a machine)
	var to := (_toward(who.global_position, str(who.get("aboard"))) - global_position) if who != null else Vector3.ZERO
	to.y = 0.0
	var who_in_car: bool = who != null and who.get("in_car") == true
	if angry <= 0.0 or who == null or bool(who.get("dead")) or (is_person and bool(who.get("legless"))) or ((who_in_car or to.length() > 45.0 or not bool(Rules.get_value("base:fight_back", true))) and not relentless):
		_calm()
		return
	var scene_combat = scene.combat
	var with_now: String = fights_with if fights_with != "" and _bump_mode == "" else str(scene_combat.bare)
	var ranged: bool = str(scene_combat.weapons.get(with_now, {}).get("kind", "melee")) != "melee" and not has_lost_hand()
	guard = not ranged and not hold_fire
	drawn = with_now if ranged and not hold_fire else ""
	if ranged and not hold_fire:
		_gunfight(delta, flat, pace, who, to, with_now)
		return
	var way := to.normalized() if to.length() > 0.05 else Vector3.FORWARD
	angular_velocity.y = wrapf(atan2(way.x, way.z) - rotation.y, -PI, PI) * 8.0
	if _stun > 0.0:
		_stun -= delta
		linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
		return
	if _stand_clear(who, way, pace):
		return
	if to.length() > 1.5 or _routed:
		_stuck = _stuck + delta if flat.length() < pace * 0.3 else 0.0
		if _stuck > 0.4:            # something in the way: slide along it
			way = (way + way.cross(Vector3.UP) * 1.5).normalized()
		way = _round_heavy(way)
		linear_velocity = Vector3(way.x * pace, linear_velocity.y, way.z * pace)
		walked += flat.length() * delta
		return
	linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
	_stuck = 0.0
	var now := Time.get_ticks_msec() / 1000.0
	if hold_fire or who_in_car or now < _next_strike or absf(who.global_position.y - global_position.y) > 2.0:
		return                       # (someone on a roof or a floor above is out of reach, however near on the map)
	if is_person and float(who.get("knocked")) > 0.0:
		return                       # (a person down: stood over, not kicked, as in a bad day's brawl)
	if _bump_mode == "shove" and not is_person:        # a push back, once, and it is let go (item 214)
		shoves += 1
		var push := float(_bumps().get("shove_speed", 3.0))
		for a in _bumps().get("answers", []):
			if a is Dictionary and str(a.get("do", "")) == "shove":
				push = float(a.get("shove", push))
		who.shove.rpc_id(foe, way * push + Vector3.UP * 1.0)
		Hooks.emit("npc_shoved", {"entity": self, "at": foe})
		_calm()
		return
	_next_strike = now + strike_every
	_last_strike = now
	strikes += 1
	var combat = scene.combat
	var with: String = fights_with if fights_with != "" and _bump_mode == "" else combat.bare
	var hits: int = combat.shoot(with, global_position + Vector3.UP * 0.4, who.global_position + Vector3.UP * 0.3, 0, [get_rid()], 0.0, 1.0, 0, "", _blame())
	if hits > 0 and not is_person and foe > 0:
		who.shove.rpc_id(foe, way * 2.5)     # (a person is pushed by the blow itself: combat.shoot)
	Hooks.emit("npc_struck", {"entity": self, "at": foe, "hits": hits, "who": who if is_person else null})


## What a blow or a shot of theirs carries to whoever it lands on, when it is a person they are
## after: who struck (their number, for the cast's "Killed by ...") and the body (for the answer).
func _blame() -> Dictionary:
	return {"by_who": person, "by_body": self} if foe_body != null and foe == 0 else {}


## A person does not shove a car along. On their feet their speed is set afresh every
## step, so against anything that can move they are an engine: an officer running at
## 5 m/s had a parked car rolling at 4 m/s within a second, and it ran down the player
## they were after. So with something heavy just ahead they go round it: along its side,
## by the shorter way, keeping a step off it. (Light things are still kicked out of the way: a cone, a crate, a bin.)
const HEAVY := 5.0               # times their own weight: from this they go round, not through
const LOOK_AHEAD := 1.3          # metres, from the middle of the body
const LOOK_LOW := 0.45           # the look is this far below their middle: a car's boot is lower than a person's belt
const LOOK_MID := 0.1            # ...and a second look this far below it
const BRUSHING := 0.8            # a face more nearly alongside their way than this is one they are brushing past, not one in the way
const LOOK_WIDE := 0.4           # ...and this far to each side as well: a corner that would catch a shoulder
const KEEP_OFF := 0.75           # nearer the thing than this, they edge away from it as they pass
const SIDE_KEPT := 12            # looks (three steps each) the chosen side outlasts the last sight of the thing
var _heavy_face := Vector3.ZERO  # which way the heavy thing ahead faces them (zero: nothing there)
var _heavy_near := 0.0           # how far off it is
var _heavy_side := 0.0           # the side they chose to pass it on, kept while it is in the way
var _heavy_lost := 0             # looks since it was last seen ahead
var _heavy_id := 0               # what it is (an instance id: for tools)

## `-- --shove-break=blind`: nobody steers round the heavy things in their way (tools/shove.gd must FAIL; P100)
static var _BLIND_TO_HEAVY := OS.get_cmdline_user_args().has("--shove-break=blind")

## Item 449: the heavy thing in their way (_round_heavy) is moving, a vehicle driving past them. Going
## round it, along its face, was right for a parked car; beside a bus pulling out or turning it walked
## them along its flank into its side (the sweep's `bus` reds, the walker at x -1.5 in the bus's space).
## So they stand and let it go by, as anyone at a kerb would. `--bus-break=side` is the rule before:
## tools/bus.gd --bus-side (the sweep's `busside`) must FAIL with it.
const DRIVING_PAST := 0.5         # m/s: a heavy thing moving faster than this is waited for, not walked round
const STEP_BACK := 1.1            # metres from their middle to its face: nearer, they step back from it while they wait
static var side_break := OS.get_cmdline_user_args().has("--bus-break=side")
var side_waits := 0               # host, for tools: times they stood for a vehicle going by in their way
var _side_wait_was := false
func _heavy_driving() -> bool:
	if side_break or _heavy_face == Vector3.ZERO or _heavy_near > LOOK_AHEAD:
		return false
	var thing := instance_from_id(_heavy_id) as RigidBody3D
	return thing != null and thing.linear_velocity.length() > DRIVING_PAST


## A vehicle going by in their way (_heavy_driving): they wait for it to pass, and step back from it
## when nearer than STEP_BACK (a bus's middle swings out over the kerb as it turns). True while it does.
func _stand_for_driving(pace: float) -> bool:
	if not _heavy_driving():
		_side_wait_was = false
		return false
	var back: Vector3 = _heavy_face * pace if _heavy_near < STEP_BACK else Vector3.ZERO
	linear_velocity = Vector3(back.x, linear_velocity.y, back.z)
	_stuck = 0.0
	if not _side_wait_was:
		side_waits += 1
	_side_wait_was = true
	return true


## Item 584: the one they are after is in a car on the move. Nobody can take them out of it (police.gd's
## hold_refused: "moving"), so nobody runs into it either, or in front of it: near its side they step back,
## and short of its way they wait, until it is slower than the police file's "stopped_below" and they walk
## up to its door. One who already stands in its way stays there: a driver can still run them down.
## True while they stand clear. (Something light, a bicycle say, is not waited for: HEAVY, as in _round_heavy.)
## `--arrest-break=grab` is the rule before: tools/arrest.gd must FAIL with it.
const CLEAR_OF := 1.1             # metres from their middle to its side: nearer than this they step back
const CLEAR_WAIT := 2.0           # ...and nearer than this they come no closer
const CLEAR_SECS := 1.6           # the way it covers in this long is kept out of
static var grab_break := OS.get_cmdline_user_args().has("--arrest-break=grab")
var stood_clear := 0              # host, for tools: steps they stood clear of a moving car
func _stand_clear(who: Node3D, way: Vector3, pace: float) -> bool:
	if grab_break or who == null or who.get("in_car") != true:
		return false
	var car := _car_they_are_in(who)
	if car == null or car.mass < mass * HEAVY or not car.get("body_size") is Vector3:
		return false
	var half: Vector3 = (car.get("body_size") as Vector3) * 0.5
	var at: Vector3 = car.global_transform.affine_inverse() * global_position
	var go := Vector3(car.linear_velocity.x, 0.0, car.linear_velocity.z)
	if absf(at.y) > half.y + 1.5 or Vector2(at.x, at.z).length() > half.length() + CLEAR_WAIT + go.length() * CLEAR_SECS or not _rolling(car):
		return false
	var near := Vector3(clampf(at.x, -half.x, half.x), 0.0, clampf(at.z, -half.z, half.z))
	var out: Vector3 = car.global_basis * Vector3(at.x - near.x, 0.0, at.z - near.z)      # from its side to them
	out.y = 0.0
	var gap := out.length()
	var stand := gap < CLEAR_WAIT
	if not stand:
		# Its way, as wide as it is and CLEAR_OF more on each side: not stepped into while it is coming.
		var line := go.normalized()
		var r: Vector3 = global_position - car.global_position
		r.y = 0.0
		var on := r.dot(line)
		var off: Vector3 = r - line * on
		var wide := absf(line.dot(car.global_basis.x)) * half.z + absf(line.dot(car.global_basis.z)) * half.x + CLEAR_OF
		stand = on > 0.0 and on < half.z + go.length() * CLEAR_SECS and off.length() < wide + pace * 0.1 \
			and not (off.length() > 0.3 and off.dot(way) > 0.0)          # (on their way out of it: let them)
	if not stand:
		return false
	var back := out / gap * pace if gap < CLEAR_OF and gap > 0.01 else Vector3.ZERO
	linear_velocity = Vector3(back.x, linear_velocity.y, back.z)
	walked += back.length() * get_physics_process_delta_time()
	_stuck = 0.0
	stood_clear += 1
	return true


## The vehicle player `who` is in, at the wheel or as a passenger. (Their own "vehicle" is set on their own
## machine only: for a guest the host asks the vehicles, and remembers which it was.)
var _their_car: RigidBody3D = null
func _car_they_are_in(who: Node3D) -> RigidBody3D:
	var own = who.get("vehicle")
	if own is RigidBody3D and is_instance_valid(own):
		return own
	var peer := int(who.get("peer_id")) if who.get("peer_id") != null else 0
	if peer == 0:
		return null
	if is_instance_valid(_their_car) and (int(_their_car.get("driver_id")) == peer or _their_car.seat_of(peer) >= 0):
		return _their_car
	_their_car = null
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v is RigidBody3D and v.has_method("seat_of") and (int(v.driver_id) == peer or v.seat_of(peer) >= 0):
			_their_car = v
			break
	return _their_car


## Beyond the front or back of `car`, where there is no door: from there they walk round it. (Running
## straight at the driver from behind they pushed a braked car along, and never came to a door.)
func _at_its_end(car: RigidBody3D) -> bool:
	return car.get("body_size") is Vector3 and absf((car.global_transform.affine_inverse() * global_position).z) > (car.get("body_size") as Vector3).z * 0.5


## Moving too fast to take anybody out of: the police file's "stopped_below", the one number for it.
func _rolling(car: RigidBody3D) -> bool:
	var police: Node = Hooks.get_node_or_null("base_police")
	var stopped := 1.0
	if police != null and police.get("response") is Dictionary:
		stopped = float((police.response.get("arrest_from_vehicle", {}) as Dictionary).get("stopped_below", 1.0))
	return car.linear_velocity.length() >= stopped


func _round_heavy(way: Vector3) -> Vector3:
	if _BLIND_TO_HEAVY:
		return way
	# Looked at every third step, each person on a different one.
	if (Engine.get_physics_frames() + get_instance_id()) % 3 == 0:
		var space := get_world_3d().direct_space_state
		var side := way.cross(Vector3.UP) * LOOK_WIDE
		var low := global_position + Vector3.DOWN * LOOK_LOW
		var found := false
		var nearest := INF
		var at := Vector3.ZERO
		var thing: RigidBody3D = null
		var behind_best := {}        # the nearest face they are already past the plane of (only if no other is seen)
		# (At two heights: a car's body starts above a shin and its boot ends below a belt, and
		# which of the two a single look met changed with how the car sat on its springs.)
		var mid := global_position + Vector3.DOWN * LOOK_MID
		for from in [low, low + side, low - side, mid, mid + side, mid - side]:
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + way * LOOK_AHEAD, 0xFFFFFFFF, [get_rid()]))
			if hit.is_empty() or not hit.collider is RigidBody3D or hit.collider.is_in_group("npcs"):
				continue
			var body := hit.collider as RigidBody3D
			if body.mass < mass * HEAVY or body.freeze:
				continue                 # light enough to push, or fixed like a wall (being stuck deals with walls)
			if angry > 0.0 and foe != 0 and body.get("driver_id") == foe and (grab_break or not (_rolling(body) or _at_its_end(body))):
				continue                 # the car of the one they are after, standing, from its side: that they go straight at (item 584)
			var face: Vector3 = hit.normal
			face.y = 0.0
			var far: float = (hit.position as Vector3).distance_to(from)
			# A face whose plane their middle is already past is not the one in their way: a
			# look from a shoulder can start beyond a corner and meet the side round it, while
			# the body is still square in front of the end. (Taken for the end's flank, it lay
			# along their way, was "brushed past" and followed, and ran them into the end: a
			# cornerwise car shoved 0.25 m at 1.0 m/s, item 59.) Used only if nothing else is seen.
			var off_plane: Vector3 = global_position - (hit.position as Vector3)
			off_plane.y = 0.0
			if face.length() > 0.1 and off_plane.dot(face) < 0.0:
				if far < float(behind_best.get("far", INF)):
					behind_best = {"far": far, "at": hit.position, "thing": body, "face": face.normalized()}
				continue
			if face.length() > 0.1 and far < nearest:
				found = true
				nearest = far
				at = hit.position
				thing = body
				_heavy_face = face.normalized()
		if not found and not behind_best.is_empty():
			found = true
			nearest = behind_best["far"]
			at = behind_best["at"]
			thing = behind_best["thing"]
			_heavy_face = behind_best["face"]
		if found:
			_heavy_near = nearest
			_heavy_lost = 0
			if thing.get_instance_id() != _heavy_id:     # a different thing: the side chosen for the last one says nothing about this one
				_heavy_side = 0.0
			_heavy_id = thing.get_instance_id()
			if _heavy_side == 0.0:
				# Towards the end of it that is nearer; square on its middle, whichever is more nearly their way.
				var along_it := _heavy_face.cross(Vector3.UP)
				var off_middle: float = along_it.dot(at - thing.global_position)
				_heavy_side = signf(off_middle) if absf(off_middle) > 0.2 else (1.0 if along_it.dot(way) >= 0.0 else -1.0)
		else:
			_heavy_face = Vector3.ZERO
			_heavy_lost += 1
			if _heavy_lost > SIDE_KEPT:
				_heavy_side = 0.0
	if _heavy_face == Vector3.ZERO:
		return way
	# Along its face: round it by the side they chose, which is kept for as long as it is the
	# same thing, so that they go round it one way and do not dither at its corners. A face
	# they are only brushing past (it lies along their way: the flank of a car they walk
	# beside, or of each of two cars they walk between) they simply follow onward.
	var along := _heavy_face.cross(Vector3.UP)
	var lean := along.dot(way)
	along *= signf(lean) if absf(lean) > BRUSHING else _heavy_side
	return (along + _heavy_face * (0.5 if _heavy_near < KEEP_OFF else 0.0)).normalized()


## Item 225: where to make for on the way to `target` (a player they are after): straight at it, or,
## with a station's stair between them (one down on its platform, the other up in the street, or one
## on the stair), the next point on the way by the stair (core/trains.gd's stair_way). `_routed` says
## which: a routed one keeps going, and does not stop to strike or shoot at a waypoint. With the one
## they are after in a train's car standing open at a station (`their_car`), the way is in at its
## nearest doorway (core/trains.gd's door_way).
var _routed := false
var stair_ways := 0              # host, for tests: steps taken on a way by a stair
func _toward(target: Vector3, their_car := "") -> Vector3:
	_routed = false
	if aboard != "":
		return target
	var trains = get_tree().current_scene.get("trains")
	var via = null
	if trains != null and their_car.begins_with("Train_"):
		via = trains.door_way(global_position, their_car, target)     # (in at a doorway of a train standing open)
	if via == null and trains != null:
		via = trains.stair_way(global_position, target)
	if via == null:
		return target
	_routed = true
	stair_ways += 1
	return via


func has_lost_hand() -> bool:
	return figure != null and not figure.can_hold()


## In a fight with a gun (host only): close to `shoots_from`, then stand and fire while
## there is a clear view; with none, come closer.
var _no_view := 0.0
func _gunfight(delta: float, flat: Vector3, pace: float, who: Node3D, to: Vector3, with: String) -> void:
	var way := to.normalized() if to.length() > 0.05 else Vector3.FORWARD
	angular_velocity.y = wrapf(atan2(way.x, way.z) - rotation.y, -PI, PI) * 8.0
	if _stun > 0.0:
		_stun -= delta
		linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
		return
	_no_view = maxf(0.0, _no_view - delta)
	if to.length() > shoots_from or (_no_view > 0.0 and to.length() > 2.5) or _routed:
		if _stand_clear(who, way, pace):
			return
		_stuck = _stuck + delta if flat.length() < pace * 0.3 else 0.0
		if _stuck > 0.4:
			way = (way + way.cross(Vector3.UP) * 1.5).normalized()
		way = _round_heavy(way)
		linear_velocity = Vector3(way.x * pace, linear_velocity.y, way.z * pace)
		walked += flat.length() * delta
		return
	linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
	_stuck = 0.0
	var now := Time.get_ticks_msec() / 1000.0
	if now < _next_strike:
		return
	var from: Vector3 = global_position + Vector3.UP * 0.5
	var aim := _aim_at(who)
	if not _clear_shot(who):
		_no_view = 0.8                # something in the way: move up
		_next_strike = now + 0.2
		return
	if foe != 0 and is_officer():
		var cops: Node = Hooks.get_node_or_null("base_police")
		if cops != null and cops.has_method("fire_turn") and not cops.fire_turn(self, foe):
			_next_strike = now + 0.2  # as many as may are firing (police.gd "fire_at_once"): they keep their gun on them where they stand and ask again
			return
	_next_strike = now + strike_every * randf_range(0.8, 1.3)
	shots += 1
	var hits: int = get_tree().current_scene.combat.shoot(with, from + way * 0.4, aim, 0, [get_rid()], aim_spread / hand_cap(), aim_damage, 0, "", _blame())
	Hooks.emit("npc_fired", {"entity": self, "at": foe, "hits": hits})


## Of the police: sent by them (meta police_unit), or of a kind with "officer" in its name or "roster": "police" in
## its file (whoever a metro line names as its own).
func is_officer() -> bool:
	return has_meta("police_unit") or str(def_id).contains("officer") or str(Mods.defs.get(str(def_id), {}).get("roster", "")) == "police"


## Where they aim at somebody, and whether nothing is in the way of it (the one they are after, or the vehicle
## that one is in, is not).
func _aim_at(who: Node3D) -> Vector3:
	return who.global_position + Vector3.UP * (0.6 if who.get("in_car") == true else 0.4)


func _clear_shot(who: Node3D) -> bool:
	var q := PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 0.5, _aim_at(who))
	q.exclude = [get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	return not hit or hit.collider == who or (foe != 0 and (hit.collider.get("driver_id") == foe or (hit.collider.has_method("seat_of") and hit.collider.seat_of(foe) >= 0)))


## Host: whether they could fire at this player now: after them with a gun, on their feet, in range, in a clear line
## (police.gd fire_turn asks it of everyone who has a turn, so that one who cannot use it gives it up).
func could_fire(who: Node3D) -> bool:
	if who == null or dead or downed or legless or limp or knocked > 0.0 or _rise_left > 0.0 or holder != 0 or _stun > 0.0 or angry <= 0.0 or foe_body != null \
			or str(foe) != str(who.name) or hold_fire or drawn == "" or has_lost_hand() or _routed:
		return false
	var off := who.global_position - global_position
	var gap := Vector2(off.x, off.z).length()
	return gap <= shoots_from and (_no_view <= 0.0 or gap <= 2.5) and _clear_shot(who)


## Thrown down by something that is not a blow (put out of a car): on the ground, limp,
## for `down` seconds, moving with `push`; then up and, if this is someone who runs,
## running away from `from` for `run` seconds. Host only. Nobody is blamed for it.
func thrown(from: Vector3, push: Vector3, down: float = 1.8, run: float = 7.0) -> void:
	if not multiplayer.is_server() or dead:
		return
	if seat != "":
		stand_up("thrown")
	_upright(false)
	knocked = down
	_floored_at = Time.get_ticks_msec()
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


## Past their shock line (item 319): down on the ground, alive, out of the fight. Someone who was
## fighting a player may die outright ("dies_outright"); anyone else calls a friend over. Host.
func _go_down(by: int) -> void:
	var fighting := angry > 0.0 or rogue
	BodyHealth.go_down(body)
	downed = true
	downs += 1
	_calm(false)                         # (not stopped dead: the blow that floors them throws them all the same, item 409)
	scared = 0.0
	if breaking != "":
		end_break()
	_upright(false)
	knocked = maxf(knocked, 1.0)
	_crawl_from = global_position - global_basis.z      # (crawls on the way they faced, away from what floored them)
	Hooks.emit("npc_downed", {"entity": self, "by": by})
	if fighting and by != 0 and randf() < float(BodyHealth.part("downed").get("dies_outright", 0.0)):
		_die(by)
		return
	_call_helper()
	_ask_left = float(BodyHealth.part("downed").get("ask_again", 1.0)) * randf_range(0.5, 1.0)      # (many floored in one step do not all ask in one step)


## Lying downed: crawling for a while, bleeding, coming round once the pain is low enough. Host.
func _downed_step(delta: float) -> void:
	knocked = maxf(knocked, 0.5)
	var d := BodyHealth.part("downed")
	# Nobody free to help as they went down (a partner in a fight, a friend running from the shot), or whoever came
	# has let go: somebody is asked for again every "ask_again" seconds (0: only the once).
	_ask_left -= delta
	if _ask_left <= 0.0 and float(d.get("ask_again", 1.0)) > 0.0 and not BodyHealth.ask_once:
		_ask_left = float(d.get("ask_again", 1.0))
		_call_helper()
	# (not while still flying or sliding from what floored them: the crawl set the speed outright and
	# stopped a thrown body dead in the air, item 409)
	var still := Vector2(linear_velocity.x, linear_velocity.z).length() < maxf(1.5, float(d.get("crawl", 0.35)) * 3.0) and absf(linear_velocity.y) < 1.5
	# Nor in the first moment down: a blast floors them (combat.gd explode: damage, then the impulse), and the
	# impulse shows in linear_velocity only once the physics step has run, so the crawl read them as still and
	# set its 0.35 m/s over the throw (carfire: someone lying 3.6 m from a car's burst thrown 0.9 m, at 0.1 m/s).
	# So does every blast after that, however long they have been down.
	var settled := minf(float(body["down_for"]), _since_blast) >= float(d.get("crawl_after", 0.1))
	_since_blast += delta
	if float(body["down_for"]) < float(d.get("crawl_secs", 5.0)) and holder == 0 and not legless and still and settled:
		var way := global_position - _crawl_from
		way.y = 0.0
		if way.length() > 0.01:
			way = way.normalized() * float(d.get("crawl", 0.35))
			linear_velocity = Vector3(way.x, linear_velocity.y, way.z)
	if BodyHealth.comes_round(body):
		BodyHealth.wake(body)
		downed = false
		knocked = 0.5                   # (up through the ordinary way of getting up)


## Helped up by a friend, a medic or a player (item 319): wounds bound, pain eased. Host.
func help_up(_by: Node = null) -> bool:
	if not downed or dead:
		return false
	health = maxf(health, BodyHealth.help_up(body))
	cut_left = 0.0
	if not BodyHealth.unbound:              # (whoever helps binds what is laid open; a stump goes on)
		bleed = maxf(0.0, bleed - _open_bleed)
		_open_bleed = 0.0
	downed = false
	helped += 1
	knocked = 0.3
	Hooks.emit("npc_helped_up", {"entity": self, "by": _by})
	return true


## Send the nearest friend on their feet to help: one of their party, or for an officer the nearest
## other officer (their partner kneels by them). Not one who is angry, frightened or held up, and nobody while
## somebody is already on the way or kneeling. Host.
func _call_helper() -> void:
	var within := float(BodyHealth.part("downed").get("friend_within", 25.0))
	var officer := has_meta("police_unit") or str(def_id).contains("officer")
	if party == "" and not officer:
		return                         # (nobody here is theirs: nobody to look for. A fright ends a party, _party_over)
	var best: Node3D = null
	var best_d := within * within
	for o in get_tree().get_nodes_in_group("npcs"):
		if o == self or o.dead or o.downed or o.knocked > 0.0 or o.angry > 0.0 or o.scared > 0.0 or o.hands_up > 0.0 or o.holder != 0 or o.aboard != "":
			continue
		if o._helping == self:
			return
		if o._helping != null:
			continue
		var friend: bool = (party != "" and o.party == party) or (officer and (o.has_meta("police_unit") or str(o.def_id).contains("officer")))
		var dd: float = o.global_position.distance_squared_to(global_position)
		if friend and dd < best_d:
			best_d = dd
			best = o
	if best != null:
		best._helping = self
		best._help_t = 0.0


## Somebody able to is on the way to them or kneeling by them. Host.
func being_helped() -> bool:
	for o in get_tree().get_nodes_in_group("npcs"):
		if o._helping == self and not (o.dead or o.downed or o.knocked > 0.0 or o.angry > 0.0 or o.scared > 0.0 or o.holder != 0):
			return true
	return false


## No longer helping: off their knees. Host.
func _help_end() -> void:
	_helping = null
	_help_friend = false
	if pose == "kneel":
		pose = ""


## Going to a downed friend, kneeling by them, and helping them up. False when not helping. Host.
func _help_step(delta: float, flat: Vector3) -> bool:
	var t := _helping
	if _help_friend:
		_help_left -= delta
	var over: bool = t == null or not is_instance_valid(t) or scared > 0.0 or angry > 0.0
	if not over:
		# (a friend hurt, Job 4: by one who is down, knocked or dead for at most `secs`; by one hurt
		# standing until they are reached. The helper of item 319: while they are down.)
		over = (_help_left <= 0.0 or (_help_t > 0.0 and not t.dead and not t.downed and t.knocked <= 0.0)) if _help_friend else (t.dead or not t.downed)
	if over:
		_help_end()
		return false
	if not _go_to(t.global_position, float(BodyHealth.part("downed").get("help_reach", 1.7)) * 0.8, run_pace(), flat, delta):
		return true
	pose = "kneel"
	_help_t += delta
	if _help_friend and not t.dead and not t.downed and t.knocked > 0.0:
		t.knocked = minf(t.knocked, 0.5)          # (a friend kneeling by them: up sooner than the 4 s alone)
	if t.downed and not t.dead and _help_t >= float(BodyHealth.part("downed").get("help_secs", 2.0)):
		t.help_up(self)
		_helping = null
		_help_friend = false
		pose = ""
	return true


func _die(by: int, by_who: int = 0) -> void:
	if dead:
		return
	downed = false
	dead = true
	health = 0.0
	_topple()
	killed_by = by
	killed_at_us = Time.get_ticks_usec()
	killed_by_who = by_who
	_quiet_since = Time.get_ticks_msec() / 1000.0
	_found_end()
	Hooks.emit("npc_killed", {"entity": self, "by": by, "by_who": by_who})
	if multiplayer.is_server():
		_alarm()
	Wreckage.keep_body(self, corpse_time)      # (card B01: corpse_time is "at least"; while a player is near it lies there)


## The body's time is up: cleared away, unless people are still round it (body_found's "keeps_body").
func _corpse_due() -> void:
	var left := _keep_until - Time.get_ticks_msec() / 1000.0
	if left > 0.0 and is_inside_tree():
		get_tree().create_timer(left).timeout.connect(_corpse_due)
	else:
		queue_free()


## A body (host; docs/people.md Job 5; reactions.json "body_found"): once it lies still and nothing
## dangerous has happened near it for "quiet" seconds (no shot heard within "shots_within" metres, nobody
## fighting within "danger_within"), the "most" people within "within" metres in a clear line, those who
## knew them first and then the nearest, are told, once (body_found). With nobody there it is looked at
## again twice a second, so somebody who comes by later still finds it (item 605; before, it was looked at
## once). Made faults --body-break=blind and --body-break=once.
func _body_poll() -> void:
	if Reactions.break_body:
		return
	var ev := Reactions.event("body_found")
	if ev.is_empty():
		body_told = true
		return
	var now := Time.get_ticks_msec() / 1000.0
	var quiet := float(ev.get("quiet", 10.0))
	for o in get_tree().get_nodes_in_group("npcs"):
		if not o.dead and (o.angry > 0.0 or o.breaking == "fight" or o.breaking == "berserk") and o.global_position.distance_to(global_position) < float(ev.get("danger_within", 15.0)):
			_quiet_since = now
	for shot in Mood._shots:
		if (shot[0] as Vector3).distance_to(global_position) < float(ev.get("shots_within", 30.0)) and Mood.now() - float(shot[1]) < quiet:
			return
	if now - _quiet_since < quiet or linear_velocity.length() > float(ev.get("still_below", 0.3)):
		return
	if Reactions.break_body_once:
		body_told = true
	var space := get_world_3d().direct_space_state
	var near: Array = []
	for other in get_tree().get_nodes_in_group("npcs"):
		if other == self or other.dead or other.downed or other.legless or other.knocked > 0.0 or other.holder != 0 or other.aboard != "" or other.sitting or not other.robot.is_empty():
			continue
		if other.angry > 0.0 or other.scared > 0.0 or other.hands_up > 0.0 or other._helping != null or other._found_do != "" or other.breaking != "":
			continue
		var d: float = other.global_position.distance_to(global_position)
		if d > float(ev.get("within", 12.0)):
			continue
		if bool(ev.get("sight", true)):
			var q := PhysicsRayQueryParameters3D.create(other.global_position + Vector3.UP * 0.7, global_position + Vector3.UP * 0.3, 1, [get_rid(), other.get_rid()])
			var hit := space.intersect_ray(q)
			if not hit.is_empty() and hit.collider is StaticBody3D:
				continue
		var knows: String = tie_with(other)
		near.append([0 if knows != "" else 1, d, other, knows])
	if near.is_empty():
		return                   # nobody near to find it: looked at again in half a second (item 605)
	body_told = true
	near.sort_custom(func(a, b): return a[0] < b[0] or (a[0] == b[0] and a[1] < b[1]))
	var given := {}
	for i in mini(near.size(), int(ev.get("most", 6))):
		var did: String = near[i][2].body_found(self, near[i][3], given)
		given[did] = int(given.get(did, 0)) + 1
	_keep_until = now + float(ev.get("keeps_body", 30.0))


## Told a body lies near (`knows`: how they knew them, "" for a stranger): the first answer of the
## table they fit, `given` the answers already given to this body ("most"). Returns the answer.
func body_found(dead_one: Node3D, knows: String, given: Dictionary) -> String:
	var share := (Figure.number_for(person, "share") % 1000) / 999.0
	var facts := {"nerve": felt_nerve(), "temper": felt_temper(), "fighter": fighter, "armed": carries != "", "manner": manner, "trait": traits(),
		"sitting": sitting, "aboard": aboard != "", "share": share, "knows": knows,
		"hour": float(Rules.get_value("base:time_of_day", 12.0))}
	var row := Reactions.answer("body_found", facts, _kind_reactions, given)
	var answer := str(row.get("do", "nothing"))
	if answer == "flee" and not flees:
		answer = "gather"
	found_answer = answer
	sleeping = false
	match answer:
		"help":
			_helping = dead_one
			_help_t = 0.0
			_help_friend = true
			_help_left = _span(row.get("secs", [12, 18]), share)
			watching = 0.0
		"flee":
			Hooks.emit("npc_scared", {"entity": self, "from": dead_one.global_position})
			scared = randf_range(4.0, 6.0) * (1.5 - nerve)
			_danger = dead_one.global_position
			_haven = null
			watching = 0.0
			reaction = "fled"
		"call", "film", "gather":
			var away: Vector3 = global_position - dead_one.global_position
			away.y = 0.0
			if away.length() < 0.1:
				away = Vector3.FORWARD
			_found_do = answer
			_found_body = dead_one
			_found_spot = dead_one.global_position + away.normalized() * float(row.get("from", 4.0))
			_found_left = _span(row.get("secs", [10, 16]), share)
			_found_walk = 0.0
			_found_there = false
			_found_call = float(row.get("calls", 4.0)) if answer == "call" else -1.0
			watching = 0.0
	Hooks.emit("person_reacted", {"entity": self, "event": "body_found", "do": answer, "by": dead_one.killed_by, "by_who": dead_one.killed_by_who, "body": dead_one})
	return answer


## Round a body found (host): walk to their place in the ring, then stand facing it (pose "film" or
## "phone"; the call goes in "calls" seconds after they get there). False once it is over.
func _found_step(delta: float, flat: Vector3) -> bool:
	var b := _found_body
	_found_left -= delta
	if _found_left <= 0.0 or b == null or not is_instance_valid(b) or scared > 0.0 or angry > 0.0 or hands_up > 0.0 or breaking != "":
		_found_end()
		return false
	if not _found_there:
		_found_walk += delta
		if not _go_to(_found_spot, 0.5, walk_pace(), flat, delta) and _found_walk < 10.0:
			return true
		_found_there = true
	linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
	var look := b.global_position - global_position
	if Vector2(look.x, look.z).length() > 0.2:
		angular_velocity.y = wrapf(atan2(look.x, look.z) - rotation.y, -PI, PI) * 6.0
	_stuck = 0.0
	pose = "film" if _found_do == "film" else ("phone" if _found_do == "call" else "")
	if _found_call >= 0.0:
		_found_call -= delta
		if _found_call < 0.0:
			called = true
			Hooks.emit("body_reported", {"entity": self, "body": b, "by": b.killed_by, "by_who": b.killed_by_who})
			if b.killed_by != 0:
				_call_about = b.killed_by
				_watch_at = b.global_position
				Hooks.emit("crowd_called", {"entity": self, "by": b.killed_by, "at": b.global_position, "incident_us": b.killed_at_us})
	return true


func _found_end() -> void:
	if _found_do == "":
		return
	if pose == "film" or pose == "phone":
		pose = ""
	_found_do = ""
	_found_body = null
	_found_call = -1.0
	if not dead:
		_rejoin()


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
	_propped = 0.0


## Host: somebody loose who a wall, a post or a car is holding up slides down it. Their feet gripped the ground and
## the wall held their back, so they stood there at a lean with their limbs hanging until it was time to get up, and
## a dead one for good. Their feet lose the ground until they are down.
func _slide_down(delta: float) -> void:
	var up_y := absf(global_basis.y.normalized().y)
	if up_y > 0.5 and angular_velocity.length() < 0.5 and linear_velocity.length() < 1.5 and _break != "prop" and _break != "balance":      # ("balance": nothing at all brings down somebody let go upright)
		_propped += delta
	elif up_y <= 0.5:
		_propped = 0.0
	var grip := 0.0 if _propped > 0.2 else lying_friction
	if physics_material_override and physics_material_override.friction != grip:
		physics_material_override.friction = grip
		sleeping = false
	if grip == 0.0 and up_y > 0.5:         # (their feet pushed out from under them, away from what they lean on)
		var up := global_basis.y if global_basis.y.y > 0.0 else -global_basis.y
		var out := -Vector3(up.x, 0.0, up.z)
		var under := PhysicsRayQueryParameters3D.create(global_position, global_position + Vector3.DOWN * (_half + 0.3), collision_mask, [get_rid()])
		if out.length() > 0.02 and not get_world_3d().direct_space_state.intersect_ray(under).is_empty():      # (not afloat, nor in the air)
			apply_force(out.normalized() * mass * SLIDE_OUT, up * -_half)


## Host: how high their middle is with their feet on the ground under it. (Getting up put them 0.4 m over where
## they lay, whatever that was: from a lean, off the ground; item 687b-2.) Nothing under them: as it was.
func _standing_y() -> float:
	if _break == "lift":
		return global_position.y + 0.4
	var y := _stand_y_at(global_position)
	return global_position.y + 0.4 if _break == "float" and is_nan(y) else y      # (made fault: as before, the middle 0.4 m up where there is no ground)


## The height their middle has standing on the ground under `p` (a ray from just over `p` down), or NAN: there is no ground there
## (they lie across a gap, or over the edge of a roof). Was +0.40 m on a miss, which stood them up on nothing.
func _stand_y_at(p: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.2, p + Vector3.DOWN * 1.6, collision_mask, [get_rid()])
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty():
		return NAN
	return float(hit["position"].y) + _half + _round * (1.0 / maxf(hit["normal"].y, 0.5) - 1.0)      # (a round end on a slope touches beside its middle)


## Host: where they stand up: over where they lie, or as near as there is room for them on their feet. A ray under
## their middle finds the ground, but not the next step of a stair, the wall or the car they lie against, and they
## stood up inside it. A little higher is tried first, only where there is ground within 8 cm under their feet (so never
## up on the edge of a stair's next step: _ground_at), then to each side where there is ground to stand on. INF: no room, they stay down and try again every half second, as long as it takes (they used to get up regardless after
## NO_ROOM_MOST tries, 1.70 m tall inside a shelf 0.9 m up: Codex on Iteration 973). The count stays for the checks.
const NO_ROOM_MOST := 12
const FAR_TRIES := 3              # tries with no room (half a second apart) before they look further off than 0.75 m
const NO_ROOM_KG := 20.0          # a loose thing from this weight (a crate, a bench) is in the way of getting up; under it, it is stood up through and pushed aside
func _standing_spot() -> Vector3:
	var y := _standing_y()
	var under := not is_nan(y)
	var at := Vector3(global_position.x, y if under else global_position.y + 0.55, global_position.z)      # (no ground under them: about where a middle stands, lying 0.3 over it)
	if _break == "lift" or _break == "room":
		return at
	if under:
		# (a little higher, if there is ground under their feet there; the next step of a stair is found to the side, below)
		for lift in [0.0, 0.1, 0.2, 0.3]:
			var up: Vector3 = at + Vector3.UP * lift
			if _room_at(up) and (lift == 0.0 or _ground_at(up)):
				return up
	# 0.75: out from under a shelf or a table as deep as they are. After a few tries with no room, further: a body 1.7 m
	# long can lie across a hole too wide for 0.75 m to reach firm ground ("near", the made fault: never further).
	for off in ([0.25, 0.5, 0.75] if _no_room < FAR_TRIES or _break == "near" else [0.25, 0.5, 0.75, 1.0, 1.25]):
		for i in 8:
			var to := at + Vector3(off, 0.0, 0.0).rotated(Vector3.UP, TAU * i / 8.0)
			# Their middle where THAT ground is (a step down or up beside them), not where they lie: feet on it, never above it.
			var gy := _stand_y_at(Vector3(to.x, at.y, to.z))
			if is_nan(gy):
				if _break != "edge":
					continue
				gy = at.y
			elif _break != "edge" and (gy < at.y - 0.6 or gy > at.y + 0.4):      # (a drop of more than a step is an edge; a rise, a wall)
				continue
			to.y = at.y if _break == "float" else gy          # ("float": as before, where they lay and not where the ground is)
			if _room_at(to) and _clear_way(to) and (_break == "edge" or _held_up(to)):
				return to
	return Vector3.INF


## Ground under both sides of their feet with their middle at `at` (not half over the edge of a hole or a roof: they would slide in).
func _held_up(at: Vector3) -> bool:
	for d in [Vector3(0.2, 0, 0), Vector3(-0.2, 0, 0), Vector3(0, 0, 0.2), Vector3(0, 0, -0.2)]:
		var y := _stand_y_at(at + d)
		if is_nan(y) or absf(y - at.y) > 0.3:
			return false
	return true


## Is there room for them on their feet with their middle at `at`? People do not count: they push each other aside.
func _room_at(at: Vector3) -> bool:
	var cap := CapsuleShape3D.new()
	cap.radius = _round - 0.03
	cap.height = _half * 2.0 - 0.06
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = cap
	q.collision_mask = collision_mask
	q.exclude = [get_rid()]
	q.transform = Transform3D(Basis(), at + Vector3.UP * 0.05)
	for hit in get_world_3d().direct_space_state.intersect_shape(q, 16):
		var what = hit["collider"]
		if what is StaticBody3D or (what is Node and (what as Node).is_in_group("vehicles")):
			return false
		if what is RigidBody3D and what.mass >= NO_ROOM_KG and not what.is_in_group("npcs") and _break != "loose":
			return false
	return true


## Ground under their feet with their middle at `at`: within 8 cm of the feet (a ray from 10 cm over to 8 cm under them; at 10 cm
## somebody lifted 0.1 m still found the step they lay on, and stood with their feet off it, on the edge of the next).
func _ground_at(at: Vector3) -> bool:
	var feet := at + Vector3.DOWN * _half
	var q := PhysicsRayQueryParameters3D.create(feet + Vector3.UP * 0.1, feet + Vector3.DOWN * 0.08, collision_mask, [get_rid()])
	return _break == "edge" or not get_world_3d().direct_space_state.intersect_ray(q).is_empty()


## Nothing built between where they lie and `at` (a spot past a thin wall has room too). A loose thing in the way (a bench, a
## crate) does not hide a wall behind it: the ray goes on past up to eight of them.
func _clear_way(at: Vector3) -> bool:
	var skip: Array[RID] = [get_rid()]
	for i in 8:
		var q := PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 0.1, at, collision_mask, skip)
		var hit := get_world_3d().direct_space_state.intersect_ray(q)
		if hit.is_empty():
			return true
		if hit["collider"] is StaticBody3D:
			return false
		skip.append(hit["rid"])
	return true


## Host: which way they face once up: the shortest way up from how they lie. (rotation.y flips half round once
## they are past flat on their face, and the drawn body turned about in one frame on its way up; item 687b-2.)
func _rising_yaw() -> float:
	var up := global_basis.y.normalized()
	if _break == "yaw" or up.y < -0.95:
		return rotation.y
	return (Basis(Quaternion(up, Vector3.UP)) * global_basis.orthonormalized()).get_euler().y


## Host: somebody going loose while still on their feet starts to tip the way they are moving, else the way they lean,
## else back. Left straight up they balanced there until it was time to get up (item 687b-2).
func tip_over() -> void:
	if freeze or _break == "balance" or legless or aboard != "" or seat != "":
		return
	var up := global_basis.y.normalized()
	if up.y < 0.64:                # (past 50 degrees they are falling as it is, or down)
		return
	var way := Vector3(linear_velocity.x, 0, linear_velocity.z)
	if way.length() < 0.3:
		way = Vector3(up.x, 0, up.z)
	if way.length() < 0.05:
		way = global_basis.z
	var axis := Vector3.UP.cross(way.normalized())
	angular_velocity += axis * maxf(topple - angular_velocity.dot(axis), 0.0)


## Item 687b-1, host: knocked off their feet by a shove, a hit, a shot or a blast: with the rule
## base:active_ragdoll on they may stagger on their own legs first (core/stagger.gd decides: near the
## camera, at most a few). With it off, Stagger.ask returns at once and nothing changes.
func _stagger(why: String, info: Dictionary = {}) -> void:
	if not multiplayer.is_server() or figure == null or _limp == null or _limp.active or dead or legless or not robot.is_empty() or aboard != "" or seat != "":
		return
	Stagger.ask(self, why, info)


# --- Mood and bad days (item 318; core/mood.gd; mods/base/people/moods.json) --------------------

## A bad day begins: `row` is a break of moods.json ("do", "secs", ...). `at` gives the one a
## fight is with (somebody who hit them: struck_by_person). Host only.
func start_break(row: Dictionary, at: Node3D = null) -> void:
	if dead or legless or aboard != "" or holder != 0 or knocked > 0.0:
		return
	if seat != "":
		stand_up("break")
	_brk = row
	breaking = str(row.get("do", ""))
	_brk_left = _span(row.get("secs", 20.0), randf())
	_brk_target = at
	_brk_hits = 0
	_brk_near = 0.0
	var a := randf() * TAU
	_brk_dir = Vector3(cos(a), 0.0, sin(a))
	pose = str(row["pose"]) if row.has("pose") else (breaking if breaking == "sulk" or breaking == "cry" else "")
	watching = 0.0
	sleeping = false
	breaks += 1
	break_log.append(breaking)
	if breaking == "fight" or breaking == "berserk":
		guard = true
	Hooks.emit("npc_break", {"entity": self, "do": breaking, "tier": str(row.get("tier", "")), "at": at})


## The break is over: the steam let off (the "after" thought), and back to their way.
func end_break() -> void:
	if breaking == "":
		return
	Hooks.emit("npc_break_done", {"entity": self, "do": breaking})
	breaking = ""
	malfunction = ""
	pose = ""
	guard = false
	_brk = {}
	_brk_target = null
	Mood.feel(self, "after")
	linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
	_rejoin()


## One step of the break (host). False once it is over, so the rest of the step goes on.
func _break_step(delta: float, flat: Vector3) -> bool:
	_brk_left -= delta
	if _brk_left <= 0.0 or scared > 0.0 or angry > 0.0 or legless:
		end_break()
		return false
	match breaking:
		"sulk", "cry":
			linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
			_stuck = 0.0
		"wander", "run_off":
			var pace := run_pace() if breaking == "run_off" else walk_pace()
			_stuck = _stuck + delta if flat.length() < pace * 0.3 else 0.0
			if _stuck > 0.6:
				_brk_dir = _brk_dir.rotated(Vector3.UP, PI * 0.5)
				_stuck = 0.0
			var way := _keep_off(_round_heavy(_brk_dir), pace, false)
			linear_velocity = Vector3(way.x * pace, linear_velocity.y, way.z * pace)
			angular_velocity.y = wrapf(atan2(way.x, way.z) - rotation.y, -PI, PI) * 6.0
			walked += flat.length() * delta
		"fight", "berserk":
			return _brawl_step(delta, flat)
		"smash", "set_alight":
			return _car_step(delta, flat)
		_:
			end_break()                    # (a "do" this game does not know: a mod's, with no script for it)
			return false
	return true


## Walking or running to `to` (flat); true when within `near` metres of it.
func _go_to(to: Vector3, near: float, pace: float, flat: Vector3, delta: float) -> bool:
	var d := to - global_position
	d.y = 0.0
	if d.length() <= near:
		linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
		if d.length() > 0.05:
			angular_velocity.y = wrapf(atan2(d.x, d.z) - rotation.y, -PI, PI) * 8.0
		_stuck = 0.0
		return true
	var way := d.normalized()
	if d.length() < near + 2.5:
		pace = minf(pace, walk_speed)      # (the last steps at a walk: a run into somebody knocks them flat, and the street takes it for harm)
	_stuck = _stuck + delta if flat.length() < pace * 0.3 else 0.0
	if _stuck > 0.4:
		way = (way + way.cross(Vector3.UP) * 1.5).normalized()
	way = _round_heavy(way)
	linear_velocity = Vector3(way.x * pace, linear_velocity.y, way.z * pace)
	angular_velocity.y = wrapf(atan2(way.x, way.z) - rotation.y, -PI, PI) * 8.0
	walked += flat.length() * delta
	return false


## The nearest other person on their feet within the data's "reach", or null.
func _nearest_person(within := -1.0) -> Node3D:
	var reach := within if within > 0.0 else float(Mood.conf().get("reach", 25.0))
	var best: Node3D = null
	var best_d := reach * reach
	for other in get_tree().get_nodes_in_group("npcs"):
		if other == self or other.dead or other.legless or other.knocked > 0.0 or other.aboard != "" or other.holder != 0:
			continue
		var d: float = other.global_position.distance_squared_to(global_position)
		if d < best_d:
			best_d = d
			best = other
	return best


## A fist fight with another person (no player in it): the person's own "who", not a peer id.
func _brawl_step(delta: float, flat: Vector3) -> bool:
	var t := _brk_target
	if t == null or not is_instance_valid(t) or t.dead or t.legless or (breaking == "berserk" and t.knocked > 0.0):
		t = _nearest_person() if (breaking == "berserk" or _brk_hits == 0) else null
		_brk_target = t
		if t == null:
			end_break()
			return false
	if t.knocked > 0.0:                    # down: stood over, not kicked
		linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
		return true
	if _stun > 0.0:
		_stun -= delta
		linear_velocity = Vector3(0.0, linear_velocity.y, 0.0)
		return true
	if not _go_to(t.global_position, 1.3, run_pace(), flat, delta):
		return true
	var now := Time.get_ticks_msec() / 1000.0
	if now < _next_strike or absf(t.global_position.y - global_position.y) > 2.0:
		return true
	_next_strike = now + strike_every
	_last_strike = now
	strikes += 1
	var combat = get_tree().current_scene.combat
	var hits: int = combat.shoot(combat.bare, global_position + Vector3.UP * 0.4, t.global_position + Vector3.UP * 0.3, 0, [get_rid()])
	Hooks.emit("npc_struck", {"entity": self, "at": 0, "who": t, "hits": hits})
	if hits > 0:
		_brk_hits += 1
		if is_instance_valid(t) and not t.dead:
			t.struck_by_person(self)
	return true


## Hit by another person in their bad day (host): with temper enough they hit back (a fight of
## their own, with that one), else they run from them. The crowd sees it as any fight.
func struck_by_person(by_who: Node3D) -> void:
	if dead or not multiplayer.is_server():
		return
	if breaking == "" and knocked <= 0.0 and not legless:
		if temper >= float(Mood.conf().get("struck", {}).get("hits_back_from", 0.55)) and bool(Rules.get_value("base:fight_back", true)):
			start_break({"do": "fight", "secs": 15.0, "tier": "answer"}, by_who)
		elif flees:
			scared = randf_range(5.0, 8.0) * (1.5 - nerve)
			_danger = by_who.global_position
			_haven = null
			reaction = "fled"
	if not crowd_blind:
		for other in get_tree().get_nodes_in_group("npcs"):
			if other != self and other != by_who and not other.dead and other.global_position.distance_to(global_position) <= float(other._crowd.get("sees_blow", 0.0)):
				other.see_fight(global_position, 0, false)


## The nearest car nobody is in, not wrecked, within the data's "reach" (and able to burn, for a fire).
func _nearest_car(burning: bool) -> Node3D:
	var reach := float(Mood.conf().get("reach", 25.0))
	var best: Node3D = null
	var best_d := reach * reach
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.driver_id != 0 or v.wrecked or v.fire != 0 or v.get("autopilot") or (burning and not v.burns):
			continue
		var d: float = v.global_position.distance_squared_to(global_position)
		if d < best_d:
			best_d = d
			best = v
	return best


## Smashing a car, or setting one alight (host).
func _car_step(delta: float, flat: Vector3) -> bool:
	var fire := breaking == "set_alight"
	var v := _brk_target
	if v == null or not is_instance_valid(v) or v.wrecked or v.driver_id != 0:
		if _brk_hits > 0:
			end_break()
			return false
		v = _nearest_car(fire)
		_brk_target = v
		if v == null:
			end_break()
			return false
	if not _go_to(v.global_position, 2.6, walk_pace() * 1.5, flat, delta):
		return true
	var now := Time.get_ticks_msec() / 1000.0
	if fire:
		_brk_near += delta
		if _brk_near < 1.5:                # (a moment crouched at it)
			return true
		v.health = minf(v.health, 0.5)
		v.hurt(1.0, 0, {"arson": true})
		_brk_hits = 1
		Hooks.emit("npc_arson", {"entity": self, "vehicle": v})
		end_break()
		scared = 6.0                       # (and away from it)
		_danger = v.global_position
		_haven = null
		return false
	if now < _next_strike:
		return true
	_next_strike = now + strike_every
	strikes += 1
	_brk_hits += 1
	v.hurt(float(_brk.get("damage", 12.0)), 0, {"at": global_position.lerp(v.global_position, 0.6) + Vector3.UP * 0.3})
	Hooks.emit("npc_smash", {"entity": self, "vehicle": v})
	if _brk_hits >= int(_brk.get("strikes", 5)):
		end_break()
		return false
	return true


## Hurt: their friends within the data's "friends_within" who see it feel it (the same party, or
## the same household).
func _friends_feel() -> void:
	var within := float(Mood.conf().get("friends_within", 0.0))
	if within <= 0.0:
		return
	var mine: Dictionary = {}
	for other in get_tree().get_nodes_in_group("npcs"):
		if other == self or other.dead or not other.mood_on or other.global_position.distance_to(global_position) > within:
			continue
		var friends: bool = party != "" and other.party == party
		if not friends and person != 0 and other.person != 0:
			if mine.is_empty():
				mine = People.describe(person)
			if int(mine.get("household", -1)) >= 0:
				var theirs: Dictionary = People.describe(other.person)
				friends = int(theirs.get("household", -2)) == int(mine["household"]) and theirs.get("home") == mine.get("home")
		if friends:
			Mood.feel(other, "friend_hurt")
