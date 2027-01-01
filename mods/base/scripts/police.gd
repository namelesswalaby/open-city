extends Node
## Police: crimes raise a player's heat, heat brings units, their officers get out and
## catch you, or, wanted badly enough, shoot. Wanted worse still, it is no longer the
## police who come. An ordinary script mod. Turn it off with the rule base:police = 0,
## or turn it up.
##
## What counts as a crime is data: each file in a mod's crimes/ folder names an
## event and how much heat it adds, e.g.
##     { "name": "Vandalism", "event": "prop_broken", "heat": 1.0 }
## The event must say who did it in its "by" field.
## A crime file may add "cooldown": seconds during which the same player repeating it adds nothing.
## Breaking a thing is a crime only if it is somebody's and somebody knows (walaby, 2026-12-05):
##     "owned": true    nothing if the thing (the event's "entity" or "vehicle") was spawned by a player
##     "seen": true     nothing unless somebody saw who did it: a person (an officer too) within
##                      "seen_within" metres (in police/, default 25) with a clear line to them,
##                      or a police vehicle that near; or somebody was in the thing (a car the
##                      game was driving, a car another player was in, at the wheel or riding)
##     "police_within": 40
##                      nothing unless an officer on foot, a unit's vehicle or a patrol among the traffic
##                      was within that many metres of the event's "from" (or "at"): they saw or heard it
##                      (item 250, walaby 2026-12-07: a shot the police see gives a star, whatever it hits)
##     "guns": true     only a weapon that is not "melee" (the event's "weapon": a gun, not a bat or fists)
##     "least": true    the crime's "heat" is the least the player is at afterwards, not added to it
##                      (one star from a shot, however many; it holds their heat as a fresh crime does)
##     "heard": 45      nothing unless somebody was within that many metres of the event's "at" (a
##                      shop's bell): a person, an officer, a unit or a patrol, no clear line needed
##     "unless": "fatal" nothing when the event carries that flag set (item 604: the blow that kills
##                      is murder, crimes/murder.json, which is "seen", not an assault as well)
## A crime against a person (hurt, knocked down, killed, a car taken from its driver) needs
## neither: the victim suffers it.
##
## How they respond is data too: files in a mod's police/ folder (base's is response.json).
##     "level_at": [1, 2, 6, 12, 20, 30, 40]  the heat at which each wanted level (1 to 7) begins (item 479: seven rungs)
##     "heat_most": 30                heat never goes above this
##     "no_arrest_from": 7            from this rung up nobody is arrested (no hold builds; one part-built is
##                                    cleared), so busts and the trial stay below it (item 484)
##     "never_cools_from": 7          from this rung up the heat never falls and "out of sight" is never shown:
##                                    it ends only on the player's death (item 484)
##     "cool": 0.15                   out of their sight, a level's worth of heat drains in 1 / cool seconds
##     "lose_seconds": [6, 8, 12, 18, 30]
##                                    instead of "cool", one per level: out of their sight, the seconds that
##                                    level's worth of heat takes to drain (a higher level is harder to shake)
##     "sight": 70                    besides anybody within 35 m, a unit or officer this near (metres) with a
##                                    clear line to the quarry sees them, and heat does not drain; 0: only the 35 m
##     "roadblock": {"from_level": 3, "from_speed": 12, "every": 25, "ahead": [60, 150], "on_road": 10,
##                   "cars": 2, "gap": 4.6, "clear_of": 10, "lasts": 45}
##                                    at from_level and up, a quarry moving faster than from_speed (m/s) finds,
##                                    at most one at a time and every `every` seconds, `cars` vehicles (the
##                                    level's, or "vehicle") parked across the road they are on, between ahead[0]
##                                    and ahead[1] metres in front of them (within on_road metres of their line),
##                                    gap metres apart, their crews out beside them. They stay put until the
##                                    quarry has come within 35 m of them, or for `lasts` seconds; then they are
##                                    ordinary units and give chase. They are not counted in the ladder's "units".
##     "ladder": [ ... ]              one line per level: what is sent while a player is at it
##         { "units": 2, "vehicle": "base:police_car", "crew": 2, "npc": "base:officer" }
##         a row's "name" says whose force it is (local police, county, SPI, the military, the Planetary
##         Directorate: item 479); nothing reads it but the checks and a modder
##         a row's "androids": {"npc": id, "share": 0.5} puts that share of each crew out as that kind
##         instead (Megacorp's security androids, a robot kind: core/robot.gd; item 321)
##                                    how many vehicles in all, which kind new ones are, how many
##                                    people each carries and who they are (a file in npcs/);
##                                    a line may add "every": seconds between new units at that level
##                                    (instead of reinforce_every), so a high level fills up sooner
##         a line's "fire_at_once": 2 is how many of the police may fire at one player at once, on foot and from
##                                    their vehicles together (each wanted player has their own count; none
##                                    given: no limit). The others keep their guns on the player until a turn
##                                    is free (fire_turn)
##     "fire_turn": 3                 seconds a turn to fire lasts while somebody else waits for it
##     "shoot_level": 3               from this level they use their weapons on anyone they chase
##     "shoot_armed_level": 2         from this level, below shoot_level, only on someone with a weapon out (a
##                                    weapon in hand that is not "bare_hands", drawn); below both they only
##                                    arrest (item 250, walaby 2026-12-07: "Only if armed at 2")
##     "called_heat": 1.0             somebody who watched a fight called it in: the player is at this heat
##                                    at least (see _called; 0: calls do nothing)
##     "arrest_reach": 2.2, "arrest_time": 1.5, "arrest_speed": 5.5
##                                    an officer on foot this close (metres) to someone moving slower
##                                    than this (m/s), for this long, has caught them (5.5 from item 603:
##                                    walking is 5.0, so only a sprint gets away; it was 3.5)
##     "air": {"from_level": 4, "to_level": 7, "vehicle": "base:helicopter", "arrive_from": 300, "height": 90, "behind": 50, "speed": [40, 40, 40, 40, 40, 40, 55], "from_side_over": 20, "again_after": 60, "gone_after": 8,
##             "range": 180, "cone_day_half": 15, "cone_night_half": 11, "turn": 12, "search": 40, "near": 40, "foot_near": 90, "sweep": 3, "sweep_most": 60, "crown": 0.26}
##                                    the police in the air (item 623): a helicopter for a player wanted
##                                    at from_level to to_level, coming from arrive_from metres off, kept
##                                    height metres over a place behind m behind them, at up to speed m/s
##                                    (one number, or a list by level); at seven, for a player going faster
##                                    than from_side_over m/s, it comes in from their side (item 599);
##                                    it sees sight times as far as the others; shot down, the next comes
##                                    after again_after s; leaving, it is taken away after gone_after s
##                                    unseen. No gun. Without the record: none
##     "chase": {"speed": [16, 20, 26, 29, 31, 33, 33], "corner_angle": 0.4, "corner": 9, "close": 12, "pace_from": 3, "pace_over": 1.5}
##                                    how a unit drives (item 603): "speed" m/s at each level from 1,
##                                    "corner" m/s when the way turns more than "corner_angle" radians,
##                                    and within "close" metres of a car moving faster than "pace_from"
##                                    m/s it keeps pace "pace_over" m/s over it instead of crawling.
##                                    Without the record: 10 m/s and 2 a level, 5 in a corner
##     "arrest_from_vehicle": {"stopped_below": 1.0, "door_reach": 1.4, "armour_below": 0.5, "heavier_than": 40, "call_level": 3}
##                                    someone in a vehicle is caught only when it moves slower than
##                                    stopped_below (m/s) and the officer stands within door_reach
##                                    of the door beside them; never in a vehicle whose "armour" lets
##                                    less than armour_below of some harm through, or that weighs
##                                    more than heavier_than officers: then the officers there call
##                                    the heat up to call_level (more units, and they use their
##                                    weapons, from their range: 3, shoot_level, since item 250). (walaby, 2026-12-05: a tank was
##                                    arrested by an officer touching it.)
##     "dismount_at": 14              a vehicle this close to someone on foot stops and its crew get out
##     "remount_beyond": 40           the quarry this far from the vehicle: the crew near it get back in
##     "bail_at": 0.4                 a vehicle with less than this share of its health left is abandoned
##     "stray_unseen": 30             an officer left behind is cleared away only once no player is this near
##     "stray_seen_within": 200       ...nor has them in their camera's view within this (item 317)
##     "pileup": {...}                item 488, what a shootout leaves round one player (walaby's 0.631):
##        "strays_count_within": 120  officers left behind who can still fight, this near a wanted player, count
##                                    towards their rung's headcount (a unit's crew each): fewer units are sent
##        "strays_most": 8            more strays than this: the oldest nobody is looking at goes at once
##        "parts_fight_secs": 8       while anyone is wanted, a loose part (group "debris") goes this long after
##                                    it came off (25 s otherwise), on every machine; "parts_most" 24 at most
##        "wreck_near": 250           a wrecked vehicle nobody is in, this near a wanted player, is cleared away:
##        "wreck_unseen_after": 5     once it has been wrecked this long and no player sees it (host and guests;
##                                    within "wreck_seen_within" 25 m counts as seen),
##        "wreck_seen_secs": 180      or, still in sight, after this long, faded out over "wreck_fade" seconds.
##                                    With nobody wanted near it a wreck stays as before (traffic's own rule).
##     "reinforce_every": 5           seconds between new units for one player
##     "adopt_within": 120            a patrol among the traffic (hours/police.json's "cruisers", ambient.gd)
##                                    this near the player is the next unit, from where it is (T7)
##     "adopt_dismount_at": 30        such a patrol, until it first reaches someone on foot, stops and its
##                                    crew get out this near them (it may be pointing away)
##     "arrive_from": 45, "arrive_within": 170, "clear_of": 15
##                                    a unit turns up on a road at least and at most this far away,
##                                    and not within clear_of metres of any vehicle or wreck
##     "ahead": {"from_speed": 9, "seconds": 6, "half_width": 30, "spread": 0.6, "smooth": 3, "in_view": 150}
##                                    a quarry moving faster than from_speed (m/s; someone on foot, 8.5 at a sprint, is
##                                    slower, and nothing changes for them) never has a unit turn up
##                                    where they will be within `seconds` at their speed: a band ahead
##                                    along the way they move, `seconds` x speed long, half_width
##                                    wide at their end and widening by `spread` metres a metre (for
##                                    the turns they could take). Anywhere else ahead of them (in front
##                                    of their side-to-side line) costs `in_view` metres of drive in the
##                                    choosing, so a unit comes from behind or beside, round a corner,
##                                    and chases. Their speed is taken over about 1 / smooth seconds.
##                                    (walaby, 2026-12-06: the van turned up right in front of him at
##                                    speed.) seconds 0 is the old choice, with no regard to it.
##     "weapon", "fire_range", "fire_every", "spread", "damage"
##                                    shots from a moving vehicle, at someone who is in one
##     "court": { ... }               the charge sheet and the trial by machine on a bust (item 480): its words,
##                                    months and timings are in mods/base/police/court.json, which says each
##     "wanted_words": "WANTED %d / 7", "lost_words": "out of sight: it is falling"
##                                 the wanted line in the panel at the top left, on every player's
##                                    own screen; while nobody sees them and their heat is draining,
##                                    lost_words is added after it (P66: the line used not to say
##                                    whether the police had lost them)
##
## A level is a whole number, 0 to the number of level_at's steps (7 in the base game). Stay out of sight of every unit and officer and heat
## drains. Caught: heat resets and you go back to the start, healed. Killing an officer is
## a crime of its own (event officer_killed).
## Events: crime_committed, heat_changed, police_dismounted {vehicle, crew}, player_busted {id, n, peak},
## officer_killed {entity, by}, vehicle_stolen, police_car_stolen.

const Hours := preload("res://core/hours.gd")
const Footsteps := preload("res://core/footsteps.gd")
const LEVEL_GAP := 5.0       # item 725: a unit this far above or below needs a clear line to see them
const LOSE_RADIUS := 35.0    # no unit or officer within this: heat drains
const GRACE := 8.0            # seconds after a crime before heat can drain
const BRAKING := 5.0          # m/s2 a unit counts on when it slows for someone on foot
const ON_THE_WAY := 25.0      # a unit that has not reached its quarry yet keeps their heat up for this long
const ViewCone := preload("res://core/view_cone.gd")
const Daylight := preload("res://core/daylight.gd")

var heat: Dictionary = {}          # peer id -> heat (host only)
var lost: Dictionary = {}          # peer id -> true while out of sight and their heat draining (host only)
var lost_unshared := OS.get_cmdline_user_args().has("--wanted-break=lost")    # (tools/wanted.gd's break: never sent)
var _lost_sent: Dictionary = {}
var _own_level := 0                # this machine's player, as last shared
var _own_lost := false
var units: Array = []              # [{node, target, row, crew_in, crew, stuck, reverse, idle, path, fire}]
var strays: Array = []             # officers left behind by their vehicle: [npc, when to clear them away]
var break_strays := OS.get_cmdline_user_args().has("--metropolice-break=strays")    # made fault (tools/metro_police.gd): a stray is cleared when its time is up, before a player's eyes, as before item 317
var break_pileup := OS.get_cmdline_user_args().has("--police-break=pileup")    # made fault (tools/shootout.gd): strays neither counted nor capped, as before item 488
var break_parts := OS.get_cmdline_user_args().has("--police-break=parts")      # made fault: loose parts keep their 25 s in a fight
var break_frametrim := OS.get_cmdline_user_args().has("--police-break=frametrim")    # made fault (tools/shootout.gd, item 673): the cap kept only each half second, as before
var break_wrecks := OS.get_cmdline_user_args().has("--police-break=wrecks")    # made fault: wrecks stay, as before item 488
var _wrecked_at: Dictionary = {}   # instance id of a wrecked vehicle -> when it was first seen wrecked (host)
var _parts_at: Dictionary = {}     # instance id of a loose part -> when it was first seen (every machine)
var _parts_tick := 0.0
var fight_on := false              # anyone wanted, as last shared (every machine)
var break_dead := OS.get_cmdline_user_args().has("--police-break=dead")    # made fault (tools/shootout.gd): the police go on round a dead player, as before item 483
# Item 623 (walaby, 2026-12-18, the fun audit's question D, a police helicopter: "yeah I like it").
# From response.json "air": a helicopter comes for a player wanted at from_level to to_level: it
# flies to a place above and behind them, its searchlight on them (core/vehicle.gd's beam, item 298)
# and keeps them seen from higher up and further off than a car, so neither flying off nor
# driving away drains the heat by itself. No gun aboard (walaby's default until he says: none
# below six; none at seven either). At seven (item 599) it is faster than the player's own, comes in from the
# side of one already flying off, and is told where they are until it first sees them,
# and while they fly. It can be shot down: wrecked, it falls as any wreck and burns, and the next one is
# not sent for "again_after" seconds. When the player is no longer wanted at its levels it climbs
# and flies off, and is taken away out of sight. Host only; the vehicle is shared as any vehicle is.
#     --air-break=off    made fault: none is sent (tools/pursuit.gd's air case must FAIL)
# Item 697 (walaby, 2026-12-20: "Yes, with Gemini's fixes", docs/police_air.md and Gemini's R26): its
# own sight, so it can be escaped. It sees only inside a cone from its camera under the nose (by
# day "cone_day_half" degrees off its axis, at night the searchlight's "cone_night_half", the beam's
# own angle), the camera turning "turn" degrees a second, within "range" made shorter once by the
# weather's "seen" but never shorter than its own place ("height" and "behind"). Roofs, bridges,
# decks and walls hide you, and tree crowns ("crown": a crown's radius as a share of the tree's
# height); a car, a person or a lamp post in the way does not. Lost, it circles where it last saw
# you, the camera sweeping outward ("sweep" metres a second, to "sweep_most"), for "search"
# seconds, then gives up and flies off; it knows you again only within "near" of that place, in
# the car it lost you in, or on foot within "foot_near" (or with a gun out). A ground unit that
# sees you tells it where you are. The camera is the searchlight: police.gd aims it and writes the
# vehicle's shared searchlight_at, so the beam a guest sees at night is the cone it sees with.
#     --air-break=sight  made fault: it sees as before item 697, any clear line within 140 m
var air_old_sight := OS.get_cmdline_user_args().has("--air-break=sight")
var air: Dictionary = {}           # peer id -> {"node": the helicopter, "since", "leaving", "gone_at", "aim", "last_at", "last_car", "lost_at", "sees", "look", "gave_up"}
var _air_next: Dictionary = {}     # peer id -> no new one before this (after one was shot down)
var air_off := OS.get_cmdline_user_args().has("--air-break=off")
var stats := {"crimes": 0, "max_level": 0, "units_spawned": 0, "busts": 0, "armour_calls": 0, "refused": {}, "shots": 0, "dismounts": 0, "remounts": 0, "arrivals": [], "when": [], "roadblocks": 0, "seen_far": 0}
var response := {
	"shoot_level": 3, "shoot_armed_level": 2, "weapon": "base:pistol", "fire_range": 28.0, "fire_every": 1.1, "spread": 3.5, "damage": 0.6,
	"level_at": [1, 2, 6, 14, 26], "heat_most": 30.0, "cool": 0.15,
	"arrest_reach": 2.2, "arrest_time": 1.5, "arrest_speed": 5.5,
	"arrest_from_vehicle": {"stopped_below": 1.0, "door_reach": 1.4, "armour_below": 0.5, "heavier_than": 40.0, "call_level": 3},
	"dismount_at": 14.0, "remount_beyond": 40.0, "bail_at": 0.4, "stray_unseen": 30.0, "stray_seen_within": 200.0,
	"reinforce_every": 5.0, "arrive_from": 45.0, "arrive_within": 170.0, "clear_of": 15.0,
	"ahead": {"from_speed": 9.0, "seconds": 6.0, "half_width": 30.0, "spread": 0.6, "smooth": 3.0, "in_view": 150.0},
	"ladder": [{"units": 1, "vehicle": "base:police_car", "crew": 2, "npc": "base:officer"}],
	"lose_seconds": [], "sight": 0.0, "roadblock": {},
	"wanted_words": "WANTED %d / 7", "lost_words": "out of sight: it is falling",
}
var seen: Dictionary = {}          # peer id -> a unit or officer has a clear line to them within "sight" (host, each half second)
var _last_block: Dictionary = {}   # peer id -> when a roadblock was last put up for them
var arrest: Dictionary = {}        # peer id -> seconds an officer has had hold of them (host only)
var _crime_at: Dictionary = {}
var _last_crime: Dictionary = {}
var _life_start_us := {}      # peer -> respawn time on the host, for delayed witness calls
var _backup_at: Dictionary = {}    # peer id -> when a routed officer last called for backup about them (item 656)
var _last_unit: Dictionary = {}    # peer id -> when a unit was last sent for them
var _was_at: Dictionary = {}       # peer id -> where they were a step ago (their speed, as the host sees it)
var moving: Dictionary = {}        # peer id -> their velocity on the flat, smoothed (as the host sees it; "ahead")
var _sent: Dictionary = {}
var _arrest_sent: Dictionary = {}
var _tick := 0.0
var _held: Label
var _busted: Label
var _busted_until := 0
# The charge sheet (item 480): peer id -> {crime name: times}, the witnessed crimes of a wanted streak,
# from the first until the streak ends (_forget). Host only; each player's own is shared as "charges".
var ledger: Dictionary = {}
var _charges_sent: Dictionary = {}
var own_charges: Dictionary = {}     # this machine's player's sheet, as last shared
var trial: Dictionary = {}           # the last trial shown on this machine's screen (for tools/court.gd)
var _court: Control
var _court_lines: Array = []         # [Label, the time it shows]
var _court_shut_at := 0
var _court_keys_at := 0
# Made faults (tools/court.gd): --court-break=count (nothing counted), =forget (the sheet read after _forget:
# empty), =seven (a trial at every rung), =key (a key or button leaves it open), =others (everybody's trial shown).
var break_court := ""
# Made faults (tools/rungseven.gd, item 484): --rungseven-break=arrest (a hold still builds at the top rung),
# =cool (the heat still falls out of sight there).
var break_top := ""


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--court-break="):
			break_court = a.get_slice("=", 1)
		if a.begins_with("--turns-break="):
			break_turns = a.get_slice("=", 1)
		if a.begins_with("--rungseven-break="):
			break_top += a.get_slice("=", 1) + " "      # (both may be given at once)
	var crimes: Dictionary = Mods.data("crimes")
	for id in crimes:
		Hooks.on(str(crimes[id].get("event", "")), _on_crime.bind(crimes[id]))
	var files: Dictionary = Mods.data("police")
	for id in files:
		response.merge(files[id], true)
	Hooks.on("player_left", func(info):
		_forget(info.id)
		_life_start_us.erase(info.id)
		moving.erase(info.id)
		_was_at.erase(info.id)
		if Net.hole("police"):                # (tools/rejoin.gd --rejoin-break=police: their number kept, as before)
			return
		for kept: Dictionary in [seen, _last_crime, _last_unit, _last_block, _backup_at]:
			kept.erase(info.id)
		for u in units:                       # (their units go back in as after anyone no longer wanted: _manage_units)
			if u["target"] == info.id:
				u["target"] = 0)
	Hooks.on("player_killed", func(info): _forget(info.id))      # dying wipes the slate (the hold too: item 313)
	Hooks.on("player_respawned", func(info):
		_life_start_us[info.id] = Time.get_ticks_usec()
		_forget(info.id)
		_share_levels())
	Hooks.on("npc_killed", func(info):
		var who = info.get("entity")
		if multiplayer.is_server() and who != null and who.has_meta("police_unit") and int(info.get("by", 0)) != 0:
			Hooks.emit("officer_killed", {"entity": who, "by": int(info.get("by", 0))}))
	Hooks.on("npc_fired", func(info):       # an officer's shot on foot counts with those from a vehicle
		var who = info.get("entity")
		if who != null and who.has_meta("police_unit"):
			stats["shots"] += 1)
	Hooks.on("crowd_called", _called)
	Hooks.on("officer_routed", _routed)
	Hooks.on("explosion", func(_info): _clear_parts())          # (item 673: a blast's parts are trimmed at once, not
	Hooks.on("vehicle_exploded", func(_info): _clear_parts())   # up to half a second later; figure.gd adds them at once)
	Net.shared_changed.connect(_on_shared)


var _peak: Dictionary = {}    # the most stars since the last clear slate


func level_of(peer: int) -> int:
	if paused:
		return 0
	return _stars(peer)


func _stars(peer: int) -> int:
	var h := float(heat.get(peer, 0.0))
	var level := 0
	for at in response["level_at"]:
		if h >= float(at):
			level += 1
	return mini(level, (response["level_at"] as Array).size())


## Item 481 (the perimeter, mods/base/scripts/perimeter.gd): a player's heat goes up `rungs` rungs, to at least
## rung `least`, and `charge` is put on their sheet. Host only; nothing with the police rule at 0. Returns the rung.
func raise_rungs(peer: int, rungs: int, least: int, charge: String) -> int:
	if not multiplayer.is_server() or float(Rules.get_value("base:police", 1.0)) <= 0.0 or peer <= 0:
		return 0
	var steps: Array = response["level_at"]
	var want := clampi(maxi(level_of(peer) + rungs, least), 1, steps.size())
	heat[peer] = minf(float(response["heat_most"]), maxf(float(heat.get(peer, 0.0)), float(steps[want - 1])))
	_last_crime[peer] = _now()
	lost.erase(peer)
	if charge != "":
		var sheet: Dictionary = ledger.get(peer, {})
		sheet[charge] = int(sheet.get(charge, 0)) + 1
		ledger[peer] = sheet
	_remember_peak(peer)
	return level_of(peer)


func _remember_peak(peer: int) -> void:
	_peak[peer] = maxi(int(_peak.get(peer, 0)), _stars(peer))


## What is sent at a level (1 to 7): the ladder's line for it, or its last line.
func row_of(level: int) -> Dictionary:
	var ladder: Array = response["ladder"]
	return ladder[clampi(level - 1, 0, ladder.size() - 1)] if not ladder.is_empty() else {}


func _on_crime(info: Dictionary, crime: Dictionary) -> void:
	if not multiplayer.is_server() or float(Rules.get_value("base:police", 1.0)) <= 0.0:
		return
	var by := int(info.get("by", 0))
	if by == 0:
		return
	var why := not_a_crime(info, crime)
	if why != "":
		stats["unseen"] = int(stats.get("unseen", 0)) + 1
		stats["last_unseen"] = why
		return
	var key := "%d:%s" % [by, str(crime.get("event", ""))]
	if _now() - float(_crime_at.get(key, -1000.0)) < float(crime.get("cooldown", 0.0)):
		return
	_crime_at[key] = _now()
	if bool(crime.get("least", false)):
		heat[by] = minf(float(response["heat_most"]), maxf(float(heat.get(by, 0.0)), float(crime.get("heat", 1.0))))
	else:
		heat[by] = minf(float(response["heat_most"]), float(heat.get(by, 0.0)) + float(crime.get("heat", 1.0)))
	_remember_peak(by)
	_last_crime[by] = _now()
	stats["crimes"] += 1
	if break_court != "count":
		var sheet: Dictionary = ledger.get(by, {})
		var kind := str(crime.get("name", crime.get("event", "?")))
		sheet[kind] = int(sheet.get(kind, 0)) + 1
		ledger[by] = sheet
	Hooks.emit("crime_committed", {"by": by, "crime": crime, "heat": heat[by]})


## Somebody watching a fight has called the police about a player (core/npc.gd see_fight, P68).
## The response file's "called_heat" (1.0: the first level) is the least heat that player is at
## afterwards: a call does not add to what they have done, it makes sure somebody comes, and
## holds their heat as a fresh crime does. 0: calls do nothing. --crowd-break=nocall ignores
## calls (tools/crowd.gd must FAIL).
var calls_ignored := OS.get_cmdline_user_args().has("--crowd-break=nocall")
func _called(info: Dictionary) -> void:
	var by := int(info.get("by", 0))
	if not multiplayer.is_server() or by == 0 or calls_ignored or float(Rules.get_value("base:police", 1.0)) <= 0.0:
		return
	# A caller can finish dialling, or find a body, after the player comes back.
	if _down(get_tree().current_scene, by):
		return
	if info.has("incident_us") and int(info.incident_us) < int(_life_start_us.get(by, 0)):
		return
	var least := float(response.get("called_heat", 1.0))
	if least <= 0.0:
		return
	stats["calls"] = int(stats.get("calls", 0)) + 1
	_last_crime[by] = _now()
	if float(heat.get(by, 0.0)) < least:
		heat[by] = least
		_remember_peak(by)
		Hooks.emit("crime_committed", {"by": by, "crime": {"name": "Called in", "event": "crowd_called", "heat": least}, "heat": least})


## How far a witness and the police see, as a share, by the weather (Iteration 287, Part 8, rule W9;
## WS5): the record's "seen" (fog 0.5: a witness counts within 12.5 m, not 25). Clear is 1.
## --weathers-break=seen ignores it (tools/weathers_people.gd must FAIL).
const Weather := preload("res://core/weather.gd")
var seen_ignored := OS.get_cmdline_user_args().has("--weathers-break=seen")
var _seen_ms := -100000
var _seen := 1.0
func _seen_share() -> float:
	if seen_ignored:
		return 1.0
	var now := Time.get_ticks_msec()
	if now - _seen_ms >= 500:
		_seen_ms = now
		_seen = float(Weather.now().get("seen", 1.0))
	return _seen


## --parkedtheft-break=rider: a player riding in a car that is taken saw nothing, as before (tools/parkedtheft.gd must FAIL).
var riders_blind := OS.get_cmdline_user_args().has("--parkedtheft-break=rider")
## Why this event is no crime ("" if it is one): the crime file's "owned" and "seen" (above).
func not_a_crime(info: Dictionary, crime: Dictionary) -> String:
	# "unless": the name of a flag in the event that makes it some other crime (item 604: a blow
	# that kills is "fatal", so it is murder, not an assault as well, and waits for a witness as
	# murder does).
	if crime.has("unless") and bool(info.get(str(crime["unless"]), false)):
		return "%s: another crime" % str(crime["unless"])
	var thing = info.get("entity", info.get("vehicle"))
	if not is_instance_valid(thing):
		thing = null
	var by := int(info.get("by", 0))
	if bool(crime.get("owned", false)) and thing != null and thing.has_meta("spawned_by"):
		return "nobody's: player %d spawned it" % int(thing.get_meta("spawned_by"))
	if bool(crime.get("guns", false)):
		var main0 := get_tree().current_scene
		var weapons: Dictionary = main0.combat.weapons if main0 != null and main0.get("combat") != null else {}
		if str(weapons.get(str(info.get("weapon", "")), {}).get("kind", "melee")) == "melee":
			return "not a gun"
	if crime.has("police_within"):
		return _police_unheard(info, float(crime["police_within"]))
	if crime.has("heard"):
		return _unheard(info, float(crime["heard"]))
	if not bool(crime.get("seen", false)):
		return ""
	if thing != null and thing.get("autopilot") == true and int(thing.get("driver_id")) == 0:
		return ""                                  # the game was driving it: its driver saw
	if thing != null and thing.get("driver_id") != null and int(thing.driver_id) != 0 and int(thing.driver_id) != by:
		return ""                                  # another player was in it
	var main := get_tree().current_scene
	var doer: Node3D = main.players.get_node_or_null(str(by)) if main != null and main.get("players") != null else null
	if doer == null:
		return "no doer"
	# Another player riding in the car as it is taken saw it, with nobody else about (walaby, 2027-01-01). The test
	# above, of who is at the wheel, never finds them: when a theft is told the thief is at the wheel already.
	# Only the first time a player takes it: friends who swap seats in it do not steal it from each other, whoever
	# stays in the back. (So one sitting in a car another player has driven is no witness to a stranger taking it.)
	if thing != null and thing.get("riders") is PackedInt32Array and str(crime.get("event", "")) in ["vehicle_stolen", "police_car_stolen"] and not riders_blind \
			and (thing.get_meta("drove", []) as Array).all(func(d): return int(d) == by):
		for peer: int in thing.riders:
			if peer > 0 and peer != by and main.players.has_node(str(peer)) and not _down(main, peer):
				return ""
	var within := float(response.get("seen_within", 25.0)) * _seen_share()
	var at: Vector3 = doer.global_position
	for u in units:
		if is_instance_valid(u["node"]) and u["node"].global_position.distance_to(at) <= within:
			return ""
	for car in get_tree().get_nodes_in_group("patrols"):     # a patrol among the traffic (ambient.gd, T7)
		if is_instance_valid(car) and not car.wrecked and car.global_position.distance_to(at) <= within:
			stats["patrol_saw"] = int(stats.get("patrol_saw", 0)) + 1
			return ""
	var skip: Array = []
	for n in [doer, _car_of(doer), thing]:
		if n is CollisionObject3D and is_instance_valid(n):
			skip.append(n.get_rid())
	var space := doer.get_world_3d().direct_space_state
	for body in get_tree().get_nodes_in_group("npcs"):
		if not is_instance_valid(body) or body.dead or body.knocked > 0.0 or body.freeze:
			continue
		if body.global_position.distance_to(at) > within:
			continue
		var q := PhysicsRayQueryParameters3D.create(body.global_position + Vector3.UP * 1.5, at + Vector3.UP * 0.9, 0xFFFFFFFF, skip + [body.get_rid()])
		if space.intersect_ray(q).is_empty():
			return ""
	return "unseen: nobody within %d m saw player %d" % [int(within), by]


## A crime file's "heard": metres. Why nobody heard it ("" if somebody did): a person on foot (an
## officer too), a unit or a patrol among the traffic within that many metres of the event's "at"
## (a shop's bell, core/hours_keeper.gd), no clear line needed; the doer's own place if it has none.
func _unheard(info: Dictionary, within: float) -> String:
	var at = info.get("at")
	if not at is Vector3:
		var main := get_tree().current_scene
		var doer: Node3D = main.players.get_node_or_null(str(int(info.get("by", 0)))) if main != null and main.get("players") != null else null
		if doer == null:
			return "no doer"
		at = doer.global_position
	for u in units:
		if is_instance_valid(u["node"]) and u["node"].global_position.distance_to(at) <= within:
			return ""
	for car in get_tree().get_nodes_in_group("patrols"):
		if is_instance_valid(car) and not car.wrecked and car.global_position.distance_to(at) <= within:
			stats["patrol_heard"] = int(stats.get("patrol_heard", 0)) + 1
			return ""
	for body in get_tree().get_nodes_in_group("npcs"):
		if is_instance_valid(body) and not body.dead and body.knocked <= 0.0 and body.global_position.distance_to(at) <= within:
			return ""
	return "unheard: nobody within %d m of the bell" % int(within)


## A crime file's "police_within": metres. Why the police did not see or hear it ("" if they did):
## an officer on foot (anyone marked police_unit: a unit's crew, a stray), a unit's vehicle or a patrol
## among the traffic within that many metres of the event's "from" ("at", else the doer). No clear line
## needed: a shot is heard. --policeguns-break=deaf: never heard (tools/police_guns.gd must FAIL).
var deaf_police := OS.get_cmdline_user_args().has("--policeguns-break=deaf")
func _police_unheard(info: Dictionary, within: float) -> String:
	var at = info.get("from", info.get("at"))
	if not at is Vector3:
		var main := get_tree().current_scene
		var doer: Node3D = main.players.get_node_or_null(str(int(info.get("by", 0)))) if main != null and main.get("players") != null else null
		if doer == null:
			return "no doer"
		at = doer.global_position
	if deaf_police:
		return "police deaf (break)"
	for u in units:
		if is_instance_valid(u["node"]) and u["node"].global_position.distance_to(at) <= within:
			return ""
	for car in get_tree().get_nodes_in_group("patrols"):
		if is_instance_valid(car) and not car.wrecked and car.global_position.distance_to(at) <= within:
			stats["patrol_heard"] = int(stats.get("patrol_heard", 0)) + 1
			return ""
	for body in get_tree().get_nodes_in_group("npcs"):
		if is_instance_valid(body) and body.has_meta("police_unit") and not body.dead and body.knocked <= 0.0 and body.global_position.distance_to(at) <= within:
			return ""
	return "no police within %d m of the shot" % int(within)


## Someone with a weapon out (item 250): a weapon in hand that is not bare hands ("bare_hands" in its
## file), drawn (combat.armed_of). --policeguns-break=armed: everyone counts as armed, as before.
var armed_ignored := OS.get_cmdline_user_args().has("--policeguns-break=armed")
func weapon_out(peer: int) -> bool:
	if armed_ignored:
		return true
	var main := get_tree().current_scene
	var p: Node = main.players.get_node_or_null(str(peer)) if main != null and main.get("players") != null else null
	if p == null or main.get("combat") == null:
		return false
	var w := str(p.get("weapon"))
	if w == "" or bool(main.combat.weapons.get(w, {}).get("bare_hands", false)):
		return false
	return main.combat.armed_of(peer)


## Whether the police use their weapons on this player now: from "shoot_level" on anyone they
## chase, from "shoot_armed_level" only while the player has a weapon out (item 250).
func may_shoot(peer: int) -> bool:
	var level := level_of(peer)
	if level >= int(response["shoot_level"]):
		return true
	return level >= int(response.get("shoot_armed_level", 99)) and weapon_out(peer)


## Whether `o` (an officer on foot, or a unit's vehicle) about to fire at this player, in range and in a clear line,
## may: the player's level says how many may at once ("fire_at_once"; none: no limit). A turn is given up as soon as
## its holder cannot use it (_can_fire), and after "fire_turn" seconds it passes to another who asks. Each player
## has their own count. Host only.
## Made faults (tools/fire_turns.gd): --turns-break=off (no limit, as before), --turns-break=keep (a turn is never given up).
var turns: Dictionary = {}         # peer id -> {the holder's instance id: when they got their turn}, the oldest first
var _turns_looked: Dictionary = {} # peer id -> when the turns were last looked over
var _asking: Dictionary = {}       # peer id -> {who asks for a turn: [when they last asked, when they last got one (-1: never)]}
var break_turns := ""
func fire_turn(o: Node3D, peer: int) -> bool:
	var most := int(row_of(level_of(peer)).get("fire_at_once", 0))
	if most <= 0 or break_turns == "off":
		turns.erase(peer)
		return true
	var have: Dictionary = turns.get_or_add(peer, {})
	while have.size() > most:          # (their level fell)
		have.erase(have.keys()[0])
	var id := o.get_instance_id()
	if have.has(id):
		return true
	var now := _now()
	if have.size() >= most and break_turns != "keep" and now - float(_turns_looked.get(peer, -1.0)) >= 0.1:      # (a ray each: not at every asking)
		_turns_looked[peer] = now
		for other in have.keys():
			if not _can_fire(instance_from_id(other) as Node3D, peer):
				have.erase(other)
		if have.size() >= most and now - float(have.values()[0]) >= float(response.get("fire_turn", 3.0)):
			have.erase(have.keys()[0])
	# A free turn goes to whoever of those asking had theirs longest ago (they ask again within 0.2 s; a vehicle
	# within 0.3 s). First come, the same few won it again and again.
	var asking: Dictionary = _asking.get_or_add(peer, {})
	var mine: Array = asking.get_or_add(id, [now, -1.0])
	mine[0] = now
	if have.size() >= most:
		return false
	for other in asking.keys():
		if now - float(asking[other][0]) > 30.0:
			asking.erase(other)
		elif other != id and not have.has(other) and now - float(asking[other][0]) < 0.35 and float(asking[other][1]) < float(mine[1]) \
				and _can_fire(instance_from_id(other) as Node3D, peer):      # (one shot down while they waited holds nobody up)
			return false
	mine[1] = now
	have[id] = now
	return true


## Whether one who has a turn could fire at this player now (core/npc.gd could_fire; a vehicle: still a unit after
## them with its crew aboard, them in a car, in range and in a clear line).
func _can_fire(o: Node3D, peer: int) -> bool:
	var p: Node3D = get_tree().current_scene.players.get_node_or_null(str(peer))
	if p == null or o == null or o.is_queued_for_deletion():
		return false
	if o.has_method("could_fire"):
		return o.could_fire(p)
	var car := _car_of(p)
	var far: float = Vector2(o.global_position.x - p.global_position.x, o.global_position.z - p.global_position.z).length()
	if car == null or (car.linear_velocity.length() < 2.0 and far < 9.0) or float(o.health) / _full_health(o) < float(response["bail_at"]):
		return false                       # (it pulls up and its crew get out: _drive)
	return units.any(func(u): return is_instance_valid(u["node"]) and u["node"] == o and int(u["target"]) == peer and int(u["crew_in"]) > 0) \
		and not o.wrecked and int(o.driver_id) == 0 and far < float(response["fire_range"]) and _clear_from(o, p)


## How much heat a second drains at this heat, out of sight: a level's worth in 1 / cool seconds.
func _drain_at(peer: int) -> float:
	var level := level_of(peer)
	var steps: Array = response["level_at"]
	var from := float(steps[level - 1]) if level >= 1 and level - 1 < steps.size() else 0.0
	var to := float(steps[level]) if level < steps.size() else float(response["heat_most"])
	var lose: Array = response.get("lose_seconds", [])
	if not lose.is_empty() and level >= 1:
		return maxf(1.0, to - from) / maxf(0.5, float(lose[clampi(level - 1, 0, lose.size() - 1)]))
	return float(response["cool"]) * maxf(1.0, to - from)


## Seconds a level's worth of heat takes to drain out of sight, at a level (1 to 5).
func lose_time(level: int) -> float:
	var lose: Array = response.get("lose_seconds", [])
	if not lose.is_empty():
		return float(lose[clampi(level - 1, 0, lose.size() - 1)])
	return 1.0 / maxf(0.001, float(response["cool"]))


## Whether a unit (its vehicle, or an officer of it on foot) within "sight" metres has a clear line to `p`.
func sees(p: Node3D, peer: int) -> bool:
	var reach := float(response.get("sight", 0.0)) * _seen_share()
	if reach <= 0.0:
		return false
	var at: Vector3 = p.global_position + Vector3.UP
	var skip: Array = []
	for n in [p, _car_of(p)]:
		if n is CollisionObject3D and is_instance_valid(n):
			skip.append(n.get_rid())
	var space := p.get_world_3d().direct_space_state
	for u in units:
		if u["target"] != peer:
			continue
		var eyes: Array = u["crew"].filter(func(o): return _able(o))
		if is_instance_valid(u["node"]) and not u["node"].wrecked:
			eyes.append(u["node"])
		for e: Node3D in eyes:
			if e.global_position.distance_to(at) > reach * Footsteps.masked_seen(p):      # (masked and crouched: seen nearer, item 298)
				continue
			var q := PhysicsRayQueryParameters3D.create(e.global_position + Vector3.UP * 1.4, at, 0xFFFFFFFF, skip + [e.get_rid()])
			var hit := space.intersect_ray(q)
			# (Another unit's vehicle or an officer in the way hides nobody.)
			if hit.is_empty() or _is_police(hit.collider):
				_air_told(peer, p)
				return true
	return _air_sees(peer)


func _is_police(n) -> bool:
	if not n is Node or not is_instance_valid(n):
		return false
	if n.has_meta("police_unit"):
		return true
	for u in units:
		if u["node"] == n:
			return true
	return false


## An officer routed (item 656: a partner maimed in front of them; core/npc.gd partner_maimed): one of a
## unit makes first for cover behind their own car, on its far side from the danger, when the car is
## near them and not where the danger is; with "calls" they radio for help about the player who did it,
## who is wanted one rung more (backup comes), once each "backup_every" seconds (police data, 15).
## stats "routed", "to_cover", "backup_calls"; the event officer_called_backup {entity, by, level}.
func _routed(info: Dictionary) -> void:
	if not multiplayer.is_server():
		return
	var o = info.get("entity")
	if not is_instance_valid(o) or not o is Node3D:
		return
	stats["routed"] = int(stats.get("routed", 0)) + 1
	var from: Vector3 = info.get("from") if info.get("from") is Vector3 else o.global_position
	for u in units:
		if not u.get("crew", []).has(o):
			continue
		var car = u.get("node")
		if is_instance_valid(car) and car is Node3D:      # (item 673: a wreck already cleared away is freed: test that first)
			var away: Vector3 = car.global_position - from
			away.y = 0.0
			if away.length() > 4.0 and o.global_position.distance_to(car.global_position) < 20.0:
				o.make_for(car.global_position + away.normalized() * 2.5)
				stats["to_cover"] = int(stats.get("to_cover", 0)) + 1
		break
	var peer := int(info.get("by", 0))
	if bool(info.get("calls", false)) and peer > 0 and _now() - float(_backup_at.get(peer, -INF)) >= float(response.get("backup_every", 15.0)):
		_backup_at[peer] = _now()
		_call_backup.call_deferred(o, peer)


## The routed officer's radio call, once the blow that routed them is on the player's sheet (item 656,
## run 2: called at once, the rung was laid under the crime's own heat, which then rose past it, and
## the call added nothing the player could see).
func _call_backup(o: Node3D, peer: int) -> void:
	var level := raise_rungs(peer, 1, 0, "")
	stats["backup_calls"] = int(stats.get("backup_calls", 0)) + 1
	Hooks.emit("officer_called_backup", {"entity": o if is_instance_valid(o) else null, "by": peer, "level": level})


## A player the police no longer want: their heat, an officer's hold on them and whether
## they were lost go together, so the shared hold clears with the heat (item 313: a hold
## left behind by dying stayed on the guest's screen, and the next arrest began 3/4 done).
## Item 298: is the police switched off by the mode that is running (its "rules"), not by hand?
## --alive-break=wipe: never (a mode's start wipes the heat; tools/alive.gd wanted must FAIL).
var paused := false
var wipe_broken := OS.get_cmdline_user_args().has("--alive-break=wipe")
func mode_holds_police() -> bool:
	if wipe_broken:
		return false
	var modes = get_node_or_null("/root/Modes")
	if modes == null or str(modes.current_id) == "":
		return false
	var rules = modes.available.get(modes.current_id, {}).get("rules", {})
	return rules is Dictionary and rules.has("base:police") and float(rules["base:police"]) <= 0.0


func _forget(peer) -> void:
	_squad_off(peer)
	heat.erase(peer)
	_peak.erase(peer)
	arrest.erase(peer)
	lost.erase(peer)
	ledger.erase(peer)
	turns.erase(peer)
	_turns_looked.erase(peer)
	_asking.erase(peer)


func _physics_process(delta: float) -> void:
	var main := get_tree().current_scene
	if main == null or not multiplayer.is_server() or not main.get("in_game"):
		return
	var strength := float(Rules.get_value("base:police", 1.0))
	# Item 298: a wanted level is never wiped by another event starting, at most paused. A mode that
	# switches the police off (its "rules") holds everyone's heat as it is, out of sight and with no
	# unit after them, until the police are back; switched off by hand, the slate is wiped as before.
	paused = strength <= 0.0 and mode_holds_police()
	if paused:
		_tick -= delta
		if _tick <= 0.0:
			_tick = 0.5
			_manage_units(main, strength)
			_share_levels()
			for peer in heat:
				_last_crime[peer] = _now()      # (back from the pause, they are not lost at once)
		_drive(main, delta)
		return
	if strength <= 0.0:
		for peer in heat.keys():
			_forget(peer)

	for peer in heat.keys():
		var p: Node3D = main.players.get_node_or_null(str(peer))
		if p == null:
			_forget(peer)
			continue
		var here: Vector3 = p.global_position
		var step: Vector3 = here - (_was_at.get(peer, here) as Vector3)
		var speed: float = step.length() / maxf(delta, 0.001)
		_was_at[peer] = here
		var flat := Vector3(step.x, 0.0, step.z) / maxf(delta, 0.001)
		if flat.length() > 150.0:         # (a teleport or a respawn, not a speed)
			moving[peer] = Vector3.ZERO
		else:
			var smooth := float(response["ahead"].get("smooth", 3.0))
			moving[peer] = (moving.get(peer, flat) as Vector3).lerp(flat, clampf(delta * smooth, 0.0, 1.0))
		# Item 483: a player lying dead, waiting to come back, is not fought over: no hold on them, no
		# look for them, their heat held as it is (walaby's 0.631: 6 fps for half a minute while he lay dead).
		if _down(main, peer):
			arrest[peer] = 0.0
			lost[peer] = false
			continue
		var in_sight := false
		var held := false
		var armoured_near := false
		for u in units:
			if u["target"] != peer:
				continue
			# Item 725: a cruiser on a deck above or below, with a solid between, does not see them.
			if is_instance_valid(u["node"]) and u["node"].global_position.distance_to(here) < LOSE_RADIUS \
					and (absf(u["node"].global_position.y - here.y) < LEVEL_GAP or _line(u["node"], p)):
				in_sight = true
				u["met"] = true
			# A unit still on its way to them for the first time: they are not forgotten before it gets there.
			if not u.get("met", false) and not u.get("roadblock", false) and _now() - float(u.get("born", 0.0)) < ON_THE_WAY:
				in_sight = true
			for o in u["crew"]:
				if not _able(o):
					continue
				var off: Vector3 = o.global_position - here
				in_sight = in_sight or off.length() < LOSE_RADIUS
				var why := hold_refused(o, p, speed)
				if why == "":
					held = true
				elif why == "armoured" and off.length() < 12.0:
					armoured_near = true
				if why != "" and why != "too far" and off.length() < 6.0:
					stats["refused"][why] = int(stats["refused"].get(why, 0)) + 1
		# Officers up against a vehicle they cannot take anybody out of: they call for more, and for guns.
		if armoured_near:
			var steps: Array = response["level_at"]
			var call := clampi(int(response["arrest_from_vehicle"].get("call_level", 2)), 1, steps.size())
			if float(heat[peer]) < float(steps[call - 1]):
				heat[peer] = float(steps[call - 1])
				_last_crime[peer] = _now()
				stats["armour_calls"] += 1
		_remember_peak(peer)
		in_sight = in_sight or bool(seen.get(peer, false))
		lost[peer] = not in_sight and _now() - float(_last_crime.get(peer, 0.0)) > GRACE
		# Item 484: from "never_cools_from" (the Stewardship, rung seven) the heat never falls and
		# nobody is "out of sight": it ends only on the player's death.
		if lost[peer] and level_of(peer) >= int(response.get("never_cools_from", 99)) and not break_top.contains("cool"):
			lost[peer] = false
		if lost[peer]:
			heat[peer] = float(heat[peer]) - _drain_at(peer) * delta
		# An officer who has hold of someone for long enough has caught them; let go, the hold wears off twice as fast.
		arrest[peer] = float(arrest.get(peer, 0.0)) + delta if held and level_of(peer) >= 1 else maxf(0.0, float(arrest.get(peer, 0.0)) - delta * 2.0)
		# Item 484: from "no_arrest_from" nobody is arrested: no hold builds, and one part-built below is cleared.
		if level_of(peer) >= int(response.get("no_arrest_from", 99)) and not break_top.contains("arrest"):
			arrest[peer] = 0.0
		if float(arrest[peer]) >= float(response["arrest_time"]):
			_bust(main, peer, p)
		elif float(heat[peer]) <= 0.0:
			_forget(peer)

	_tick -= delta
	if _tick <= 0.0:
		_tick = 0.5
		_manage_units(main, strength)
		_share_levels()
		_clear_wrecks(main)
	_drive(main, delta)
	_fly_air(main, delta)


## Item 623, every half second for each wanted player: send a helicopter, keep it, or let it go.
func _air_step(main: Node, peer: int, whom: Node3D, level: int) -> void:
	var conf = response.get("air")
	if not conf is Dictionary or air_off:
		return
	var a = air.get(peer)
	if a != null and not is_instance_valid(a["node"]):
		air.erase(peer)
		a = null
	if a != null and _air_downed(a["node"]):
		a["node"].freeze = false             # shot down: it falls as any wreck does, and burns
		a["node"].autopilot = false
		air.erase(peer)
		_air_next[peer] = _now() + float(conf.get("again_after", 60.0))
		stats["air_downed"] = int(stats.get("air_downed", 0)) + 1
		return
	var wanted: bool = level >= int(conf.get("from_level", 4)) and level <= int(conf.get("to_level", 6))
	if wanted and a == null and _now() >= float(_air_next.get(peer, 0.0)):
		var away := Vector3(randf_range(-1.0, 1.0), 0.0, randf_range(-1.0, 1.0)).normalized()
		# (Item 599: at seven, for someone already flying off, it comes in from the side: from behind it would be a minute catching up.)
		var going: Vector3 = moving.get(peer, Vector3.ZERO)
		if _air_top(level) and going.length() > float(conf.get("from_side_over", 20.0)):
			away = going.normalized().cross(Vector3.UP) * (1.0 if randf() < 0.5 else -1.0)
		var at: Vector3 = whom.global_position + away * float(conf.get("arrive_from", 300.0)) + Vector3.UP * float(conf.get("height", 45.0))
		var node: Node = main.spawn_entity({"id": str(conf.get("vehicle", "base:helicopter")), "xform": Transform3D(Basis(), at), "transient": true})
		if node == null:
			return
		node.set_meta("police_unit", true)
		node.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC
		node.freeze = true                   # flown by this script, not by its rotor
		node.autopilot = true                # (its lights and searchlight count it as flown)
		node.searchlight_aimed = not air_old_sight      # (item 697: aimed from here, below)
		if air_old_sight:
			node.searchlight_follow = whom
		# It is sent to where the dispatch last had them, and looks for them from there.
		air[peer] = {"node": node, "since": _now(), "leaving": false, "gone_at": 0.0, "aim": Vector3.DOWN,
			"last_at": whom.global_position, "last_car": _car_of(whom), "lost_at": _now(), "sees": false, "look": 0.0, "gave_up": false, "met": false}
		stats["air_sent"] = int(stats.get("air_sent", 0)) + 1
	elif a != null:
		a["leaving"] = not wanted or bool(a.get("gave_up", false))


## Item 623, every frame: each helicopter flies towards its place over its player (behind them as
## they move, at "height"), at up to "speed", turning to face them; one leaving climbs and flies
## on, and is taken away once it has been out of every player's view for a while ("gone_after").
## Item 705: a helicopter that is a wreck, flooded, or has lost its rotor or tail rotor is downed.
func _air_downed(v: Node) -> bool:
	return v.wrecked or v.flooded or v.has_lost("rotor") or v.has_lost("tail_rotor")


func _fly_air(main: Node, delta: float) -> void:
	if air.is_empty():
		return
	var conf: Dictionary = response.get("air", {})
	for peer in air.keys():
		var a: Dictionary = air[peer]
		var v = a["node"]
		if not is_instance_valid(v) or _air_downed(v):
			continue                         # (the half-second step lets a wreck fall)
		var p: Node3D = main.players.get_node_or_null(str(peer))
		var leaving: bool = a["leaving"] or p == null or level_of(int(peer)) < int(conf.get("from_level", 4))
		var here: Vector3 = v.global_position
		var goal: Vector3
		var want_at := Vector3.ZERO           # (item 697: where the camera wants to look)
		if leaving:
			v.searchlight_follow = null
			v.searchlight_aimed = false      # (its beam looks ahead of it again)
			goal = here + v.global_basis.z * 60.0 + Vector3.UP * 12.0
			a["gone_at"] = float(a["gone_at"]) + delta if not watched(main, v) else 0.0
			if float(a["gone_at"]) > float(conf.get("gone_after", 8.0)) or here.distance_to(p.global_position if p != null else here) > float(conf.get("arrive_from", 300.0)) * 2.0:
				v.queue_free()
				air.erase(peer)
				continue
		elif air_old_sight:
			var move: Vector3 = moving.get(peer, Vector3.ZERO)
			move.y = 0.0
			var back: Vector3 = -move.normalized() if move.length() > 1.0 else (here - p.global_position).normalized()
			back.y = 0.0
			back = back.normalized() if back.length() > 0.01 else Vector3.BACK
			goal = p.global_position + back * 25.0
			goal.y = maxf(p.global_position.y, main.ground(goal).y) + 45.0
		else:
			# Item 697: look (ten times a second), then fly and aim by what it knows.
			a["look"] = float(a["look"]) - delta
			if float(a["look"]) <= 0.0:
				a["look"] = 0.1
				# Item 599: at seven it is told where they are until it has first had them in sight (for "search" seconds at
				# most), and whenever they are up in the air, where there is nothing to hide behind. On the ground it can be lost as at six.
				if not a["sees"] and _air_top(level_of(int(peer))) and (_aloft(p) or (not a["met"] and _now() - float(a["since"]) < float(conf.get("search", 40.0)))):
					a["last_at"] = p.global_position
					a["last_car"] = _car_of(p)
					a["lost_at"] = _now()
				a["sees"] = _air_look(int(peer), a, p)
				if a["sees"]:
					a["met"] = true
					a["last_at"] = p.global_position
					a["last_car"] = _car_of(p)
					a["lost_at"] = -1.0
				elif float(a["lost_at"]) < 0.0:
					a["lost_at"] = _now()
					stats["air_lost"] = int(stats.get("air_lost", 0)) + 1
			var lost_for: float = _now() - float(a["lost_at"]) if float(a["lost_at"]) >= 0.0 else -1.0
			if lost_for > float(conf.get("search", 40.0)) and not a["gave_up"]:
				a["gave_up"] = true          # (it flies off at the next half-second step, and no other comes for a while)
				_air_next[peer] = _now() + float(conf.get("again_after", 60.0))
				stats["air_gave_up"] = int(stats.get("air_gave_up", 0)) + 1
			var round_at: Vector3 = p.global_position if lost_for < 0.0 else a["last_at"]
			var back: Vector3
			if lost_for < 0.0:
				var move: Vector3 = moving.get(peer, Vector3.ZERO)
				move.y = 0.0
				back = -move.normalized() if move.length() > 1.0 else (here - p.global_position).normalized()
				want_at = p.global_position
			else:
				# Lost: it circles the last place, the camera sweeping outward from it.
				back = Vector3(cos(lost_for * 0.25), 0.0, sin(lost_for * 0.25))
				var r := minf(float(conf.get("sweep", 3.0)) * lost_for, float(conf.get("sweep_most", 60.0)))
				want_at = round_at + Vector3(cos(lost_for * 0.9), 0.0, sin(lost_for * 0.9)) * r
			back.y = 0.0
			back = back.normalized() if back.length() > 0.01 else Vector3.BACK
			goal = round_at + back * float(conf.get("behind", 50.0))
			goal.y = maxf(round_at.y, main.ground(Vector3(goal.x, 0.0, goal.z)).y) + float(conf.get("height", 90.0))      # (from height 0: ground() adds the land's height to the one it is given)
			# The camera turns towards it at its own pace; the searchlight is the camera.
			var cam := _air_cam(v)
			var to_want := want_at - cam
			if to_want.length() > 0.5:
				var aim: Vector3 = a["aim"]
				var most_turn := deg_to_rad(float(conf.get("turn", 12.0))) * delta
				var ang := aim.angle_to(to_want.normalized())
				if ang <= most_turn:
					aim = to_want.normalized()
				else:
					var axis := aim.cross(to_want.normalized())
					axis = axis.normalized() if axis.length() > 0.0001 else Vector3.RIGHT
					aim = aim.rotated(axis, most_turn).normalized()
				a["aim"] = aim
			v.searchlight_at = cam + (a["aim"] as Vector3) * maxf(1.0, to_want.length())
		var step: Vector3 = goal - here
		var most := _air_speed(conf, level_of(int(peer))) * delta
		if step.length() > most:
			step = step.normalized() * most
		var face: Vector3 = ((p.global_position if want_at == Vector3.ZERO else want_at) if (p != null and not leaving) else goal) - here
		face.y = 0.0
		var basis: Basis = v.global_basis
		if face.length() > 1.0:
			var want := Basis.looking_at(face.normalized(), Vector3.UP, true)
			basis = Basis(basis.get_rotation_quaternion().slerp(want.get_rotation_quaternion(), clampf(delta * 1.5, 0.0, 1.0)))
		v.global_transform = Transform3D(basis, here + step)


## Item 599: the top rung, where the heat never cools and flying off must not end the chase.
func _air_top(level: int) -> bool:
	return level >= int(response.get("never_cools_from", 99))


## Is player `p` flying: in an aircraft, more than 15 m over the ground?
func _aloft(p: Node3D) -> bool:
	var car := _car_of(p)
	if car == null or not car.get("fly") is Dictionary or (car.fly as Dictionary).is_empty():
		return false
	var at := p.global_position
	return at.y - get_tree().current_scene.ground(Vector3(at.x, 0.0, at.z)).y > 15.0


## How fast a helicopter flies for a player at `level`: "air"'s "speed", one number or a list, one a level
## from 1 (item 599: at seven it is faster than the player's own, whose top speed is 50).
func _air_speed(conf: Dictionary, level: int) -> float:
	var speed = conf.get("speed", 40.0)
	if speed is Array:
		return float(speed[clampi(level - 1, 0, speed.size() - 1)]) if not speed.is_empty() else 40.0
	return float(speed)


## Whether player `peer`'s helicopter (item 623) sees them: what it last found when it looked (item 697).
func _air_sees(peer: int) -> bool:
	var a = air.get(peer)
	if a == null or not is_instance_valid(a["node"]) or a["node"].wrecked or a["leaving"]:
		return false
	if air_old_sight:
		var p: Node3D = get_tree().current_scene.players.get_node_or_null(str(peer))
		return p != null and _air_line(a["node"], p, 140.0 * _seen_share(), true)
	return bool(a.get("sees", false))


## Item 697: a ground unit that sees player `p` radios it: the helicopter knows where they are, and
## in what, and looks for them from there.
func _air_told(peer: int, p: Node3D) -> void:
	var a = air.get(peer)
	if a == null or a.get("sees", true):
		return
	a["last_at"] = p.global_position
	a["last_car"] = _car_of(p)
	a["lost_at"] = _now()


## The vehicle player `p` is in, at the wheel or as a passenger, or null on foot. Their own "vehicle" is set
## on their own machine only, so for a guest the host asks the vehicles, whose driver_id and riders are its own
## word (and remembers which it was). `--arrest-break=owncar`: only their own word, as before: tools/arrest.gd
## with a guest must FAIL (nobody could arrest a guest in a car, and its own car hid it from the police).
var _own_word := OS.get_cmdline_user_args().has("--arrest-break=owncar")
var _rides: Dictionary = {}        # peer id -> the vehicle the host last found them in
func _car_of(p: Node) -> Node:
	if p == null or not bool(p.get("in_car")):
		return null
	var car = p.get("vehicle")
	if is_instance_valid(car) and car is Node:
		return car
	var peer := int(p.get("peer_id")) if p.get("peer_id") != null else 0
	if peer == 0 or _own_word:
		return null
	var last = _rides.get(peer)
	if is_instance_valid(last) and (int(last.driver_id) == peer or last.seat_of(peer) >= 0):
		return last
	_rides.erase(peer)
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.has_method("seat_of") and (int(v.driver_id) == peer or v.seat_of(peer) >= 0):
			_rides[peer] = v
			return v
	return null


## Item 697: where the helicopter's camera is (the searchlight's place under its nose).
func _air_cam(v: Node3D) -> Vector3:
	var at: Array = [0, -1.5, 0]
	if v.get("searchlight") is Dictionary and v.searchlight.has("pos"):
		at = v.searchlight["pos"]
	return v.global_transform * Vector3(float(at[0]), float(at[1]), float(at[2]))


## Item 697: does the helicopter see player `p` now: within its reach, inside its camera's cone,
## someone it knows again if it has lost them, and not under cover.
func _air_look(peer: int, a: Dictionary, p: Node3D) -> bool:
	var conf: Dictionary = response.get("air", {})
	var v: Node3D = a["node"]
	var at: Vector3 = p.global_position + Vector3.UP
	var cam := _air_cam(v)
	var own := Vector2(float(conf.get("height", 90.0)), float(conf.get("behind", 50.0))).length() + 15.0
	var reach := maxf(float(conf.get("range", 180.0)) * _seen_share(), own)      # (R26-1: the weather once, never less than its own place)
	if cam.distance_to(at) > reach:
		return false
	var half := float(conf.get("cone_night_half" if Daylight.lamps else "cone_day_half", 15.0))
	if rad_to_deg((a["aim"] as Vector3).angle_to(at - cam)) > half:
		return false
	if float(a["lost_at"]) >= 0.0:
		var last: Vector3 = a["last_at"]
		var off := p.global_position.distance_to(last)
		var car := _car_of(p)
		var knows: bool = off <= float(conf.get("near", 40.0)) \
			or (car != null and car == a["last_car"]) \
			or (car == null and (off <= float(conf.get("foot_near", 90.0)) or weapon_out(peer)))
		if not knows:
			return false
	return _air_line(v, p, reach, false)


## Item 697: a clear line from the helicopter's camera to `p`. Cover is what is built: a car, a
## person, a loose thing, a lamp post or a tree trunk in the way is looked past (up to six), and a
## tree's crown, which has no solid of its own, is tested from its trunk. `old`: before item 697, any
## clear line from its belly, a car or a person in the way hiding them.
func _air_line(v: Node3D, p: Node3D, reach: float, old: bool) -> bool:
	var at: Vector3 = p.global_position + Vector3.UP
	var from: Vector3 = v.global_position + Vector3.DOWN * 1.5 if old else _air_cam(v)
	if from.distance_to(at) > reach:
		return false
	var skip: Array = [v.get_rid()]
	for n in [p, _car_of(p)]:
		if n is CollisionObject3D and is_instance_valid(n):
			skip.append(n.get_rid())
	var space := p.get_world_3d().direct_space_state
	for i in 7:
		var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(from, at, 0xFFFFFFFF, skip))
		if hit.is_empty() or _is_police(hit.collider):
			break
		var c = hit.collider
		if old or i == 6 or (c is StaticBody3D and not str(c.name).begins_with("Trees") and str(c.name) != "Lamps"):
			return false
		skip.append(hit.rid)
	return old or not _under_crowns(from, at, space)


## Item 697 (R26-2): is the line from `from` to `at` through a tree's crown? The trunks are solid
## (core/square.gd's _trunk: a box trunk_h + 0.6 tall, its foot 0.3 under the ground, trunk_h 0.42
## of the tree's height); the crown is drawn only, so it is taken as a round column from the trunk's top to the tree's.
func _under_crowns(from: Vector3, at: Vector3, space) -> bool:
	var share := float(response.get("air", {}).get("crown", 0.26))
	var ball := SphereShape3D.new()
	ball.radius = 8.0
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = ball
	q.transform = Transform3D(Basis(), at + (from - at).normalized() * 4.0)
	# (The ground answers once a piece: what is not a tree is left out and the trees asked for again.)
	var hits: Array = []
	for round in 4:
		var got: Array = space.intersect_shape(q, 64)
		var others: Array = []
		for r in got:
			if r["collider"] is StaticBody3D and str(r["collider"].name).begins_with("Trees"):
				hits.append(r)
			elif not others.has(r["rid"]):
				others.append(r["rid"])
		if got.size() < 64 or others.is_empty():
			break
		q.exclude = q.exclude + others
		hits.clear()
	for r in hits:
		var body = r["collider"]
		if not (body is StaticBody3D and str(body.name).begins_with("Trees")):
			continue
		var cs = body.shape_owner_get_owner(body.shape_find_owner(int(r["shape"])))
		if not (cs is CollisionShape3D and cs.shape is BoxShape3D):
			continue
		var trunk_h: float = (cs.shape as BoxShape3D).size.y - 0.6
		var h := trunk_h / 0.42
		var foot: Vector3 = cs.global_position - Vector3.UP * (trunk_h * 0.5 - 0.3)
		# The crown: from the trunk's top to the tree's, "crown" of its height out from the trunk.
		var low: float = maxf(foot.y + trunk_h, at.y)
		var high: float = foot.y + h
		if high <= low or absf(from.y - at.y) < 0.01:
			continue                         # (a crown below them hides nothing)
		for i in 5:
			var y: float = lerpf(low, high, i / 4.0)
			var on: Vector3 = at.lerp(from, (y - at.y) / (from.y - at.y))
			if Vector2(on.x - foot.x, on.z - foot.z).length() < h * share:
				return true
	return false


## Whether officer `o` can take hold of player `p` (moving at `speed`, as the host sees it):
## "" if so, else why not ("out of reach", "too far", "too fast", "armoured", "moving",
## "not at the door"). On foot: within arrest_reach and slower than arrest_speed. In a
## vehicle: see "arrest_from_vehicle" above.
func hold_refused(o: Node3D, p: Node3D, speed: float) -> String:
	var off: Vector3 = o.global_position - p.global_position
	if absf(off.y) >= 2.0:
		return "out of reach"
	if not p.in_car:
		if Vector2(off.x, off.z).length() > float(response["arrest_reach"]):
			return "too far"
		return "too fast" if speed >= float(response["arrest_speed"]) else ""
	var v = _car_of(p)         # (a guest's own "vehicle" is set on its own machine only: the host asks the vehicles)
	if v == null or not is_instance_valid(v) or off.length() > 12.0:
		return "too far"
	if armoured(v, o):
		return "armoured"
	if (v.linear_velocity as Vector3).length() >= float(response["arrest_from_vehicle"].get("stopped_below", 1.0)):
		return "moving"
	return "" if at_door(o, p, v) else "not at the door"


## A vehicle nobody is taken out of from outside: armoured, or far heavier than the officer.
func armoured(v: Node, o: Node) -> bool:
	var rule: Dictionary = response["arrest_from_vehicle"]
	var plate = v.get("armour")
	if plate is Dictionary:
		for kind in plate:
			if float(plate[kind]) < float(rule.get("armour_below", 0.5)):
				return true
	var weight := float(o.get("mass")) if o.get("mass") != null else 70.0
	return v.get("mass") != null and float(v.get("mass")) > weight * float(rule.get("heavier_than", 40.0))


## The officer stands at the door beside `p`: just outside the body's side, level with where they sit.
func at_door(o: Node3D, p: Node3D, v: Node3D) -> bool:
	var size = v.get("body_size")
	var half: float = (size as Vector3).x * 0.5 if size is Vector3 else 0.9
	var mine: Vector3 = v.global_transform.affine_inverse() * o.global_position
	var theirs: Vector3 = v.global_transform.affine_inverse() * p.global_position
	var side := signf(mine.x) if absf(mine.x) > 0.01 else 1.0
	var door := Vector2(side * (half + 0.45), theirs.z)
	return Vector2(mine.x, mine.z).distance_to(door) <= float(response["arrest_from_vehicle"].get("door_reach", 1.4))


## Item 317: whether a player could be looking at officer `o` now: within stray_unseen metres of
## them, or within stray_seen_within metres and in their camera's view (core/view_cone.gd). No line
## of sight is asked for, so a wall counts as seen through: a stray waits rather than vanish in view.
func watched(main: Node, o: Node3D) -> bool:
	var near := float(response.get("stray_unseen", 30.0))
	var far := float(response.get("stray_seen_within", 200.0))
	for p in main.players.get_children():
		var d: float = (p as Node3D).global_position.distance_to(o.global_position)
		if d < near:
			return true
		var lens: Variant = p.get("view_lens")
		if d < far and lens is Vector2 and (lens as Vector2).x > 0.0 and ViewCone.sees(p.view_at, p.view_dir, (lens as Vector2).x + ViewCone.SPARE_FOV, (lens as Vector2).y, o.global_position, 1.0):
			return true
	return false


## Item 483: whether player `peer` lies dead, waiting to come back (or --police-break=dead: never, the made fault).
func _down(main: Node, peer) -> bool:
	return not break_dead and main.get("combat") != null and main.combat.is_dead(int(peer))


## On their feet and able to act.
func _able(o) -> bool:
	# (frozen aboard a train's car is still on their feet: core/npc.gd carries them in its space, item 225)
	return is_instance_valid(o) and not o.dead and not o.legless and o.knocked <= 0.0 and (not o.freeze or str(o.get("aboard")) != "") and o.holder == 0


func _bust(main: Node, peer: int, p: Node) -> void:
	stats["busts"] += 1
	stats["when"].append("arrest %.1f s" % (Time.get_ticks_msec() / 1000.0))
	# The rung and the sheet are read before _forget wipes them (the PC's warning, 2026-12-11 12:58).
	var rung := level_of(peer)
	var peak := maxi(rung, int(_peak.get(peer, 0)))
	var sheet: Dictionary = ledger.get(peer, {}).duplicate()
	_forget(peer)
	if break_court == "forget":
		sheet = ledger.get(peer, {}).duplicate()
	p.teleport.rpc_id(peer, main.come_back_at(peer, "busted"))     # (a hook, a home, or the map's spawn)
	Modes.announce("Player %d was caught by the police" % peer)
	var told := {"id": peer, "n": stats["busts"], "rung": rung}
	var court: Dictionary = response.get("court", {}) if response.get("court") is Dictionary else {}
	var rungs: Array = court.get("rungs", [1, 6])
	if bool(court.get("on", false)) and (break_court == "seven" or (rung >= int(rungs[0]) and rung <= int(rungs[1]))):
		told["agency"] = str(row_of(rung).get("name", ""))
		told["charges"] = sheet
		told["months"] = sentence_of(sheet)
	Net.share("busted", told)
	Hooks.emit("player_busted", {"id": peer, "n": stats["busts"], "peak": peak})


## The months a sheet earns (court.json's months_each, months_other, months_least, months_most).
func sentence_of(sheet: Dictionary) -> int:
	var court: Dictionary = response.get("court", {}) if response.get("court") is Dictionary else {}
	var each: Dictionary = court.get("months_each", {})
	var months := 0
	for kind in sheet:
		months += int(each.get(kind, court.get("months_other", 0))) * int(sheet[kind])
	return clampi(months, int(court.get("months_least", 0)), int(court.get("months_most", 999)))


func _manage_units(main: Node, strength: float) -> void:
	# Officers whose vehicle left without them wander off and are cleared away.
	for s in strays.duplicate():
		if not is_instance_valid(s[0]) or s[0].dead:
			strays.erase(s)
		elif _now() >= float(s[1]) and (break_strays or not watched(main, s[0])):     # (item 317: never before a player's eyes)
			s[0].queue_free()
			strays.erase(s)
	_cap_strays(main)
	for u in units.duplicate():
		u["crew"] = u["crew"].filter(func(o): return is_instance_valid(o) and not o.dead)
		var car = u["node"]
		var car_ok: bool = is_instance_valid(car) and not car.wrecked and not car.flooded and car.driver_id == 0
		# Nobody left in it or from it: it is no longer a unit. (The vehicle stays where it is.)
		if (u["crew_in"] == 0 or not car_ok) and u["crew"].is_empty():
			if is_instance_valid(car):
				car.siren = false
				car.beacons = false
				if car.driver_id == 0:
					car.autopilot = false
			units.erase(u)
			continue
		var level := level_of(u["target"])
		if level < 1:
			# Their quarry is no longer wanted: back in, those who are near it, and away.
			u["idle"] += 0.5
			for o in u["crew"]:
				o.calm()
			if u["idle"] >= 2.0:
				for o in u["crew"]:
					if o.get("rogue"):
						continue                 # (item 318: a rogue officer stays on the street, after their player)
					if car_ok and o.global_position.distance_to(car.global_position) < 12.0:
						o.queue_free()
					else:
						strays.append([o, _now() + 30.0])
				if car_ok and car.autopilot:      # (not once a player has had it: it stays where they left it)
					car.queue_free()
				elif is_instance_valid(car):
					car.siren = false
					car.beacons = false
				units.erase(u)
			continue
		u["idle"] = 0.0
		var quarry: Node3D = main.players.get_node_or_null(str(u["target"]))
		if quarry == null:
			continue
		if _down(main, u["target"]):
			for o in u["crew"]:          # (item 483: nobody set on a dead player again; each one's anger runs out)
				o.hold_fire = true
			stats["held_dead"] = int(stats.get("held_dead", 0)) + 1
			continue
		for o in u["crew"]:
			o.hold_fire = not may_shoot(u["target"])
			if not u.get("roadblock", false) or u.get("met", false):     # (a roadblock's crew stand by it until their quarry comes,
				o.go_after(u["target"], 5.0)
			elif not o.routed():                                        # and the others' gunfire does not send them running;
				o.scared = 0.0                                          # a partner maimed in front of them does: item 656)
		if car_ok:
			if car.autopilot:               # (not once a player has had it: the siren would only be switched off again)
				car.siren = true
			car.beacons = true
			# The quarry has got well away from a parked vehicle: those near it get back in and it follows.
			var far: bool = car.global_position.distance_to(quarry.global_position) > float(response["remount_beyond"])
			# (A roadblock waits for its quarry: until they have come by, or it has waited "lasts" seconds.)
			if u.get("roadblock", false) and not u.get("met", false) and _now() - float(u.get("born", 0.0)) < float(response["roadblock"].get("lasts", 45.0)):
				far = false
			if far and not u["crew"].is_empty() and float(car.health) / _full_health(car) >= float(response["bail_at"]):
				for o in u["crew"]:
					if o.global_position.distance_to(car.global_position) < 12.0 and _able(o):
						o.queue_free()
						u["crew_in"] += 1
					else:
						strays.append([o, _now() + 30.0])
				u["crew"] = []
				if u["crew_in"] > 0:
					stats["remounts"] += 1
					car.autopilot = true    # (a player may have had it since they got out)
					car.seat_left = false
			if u["crew_in"] > 0:
				u["path"] = main.find_path(car.global_position, quarry.global_position)
	clear_zones = []
	for peer in _squad.keys():
		if level_of(peer) < 1 or not (row_of(level_of(peer)).get("squad") is Dictionary) or _down(main, peer):
			_squad_off(peer)
	for peer in heat:
		var level := level_of(peer)
		stats["max_level"] = maxi(stats["max_level"], level)
		if level < 1:
			seen.erase(peer)
			continue
		if _down(main, peer):
			continue                     # (item 483: no unit sent and no roadblock put down for a dead player)
		var row := row_of(level)
		var whom: Node3D = main.players.get_node_or_null(str(peer))
		if whom != null:
			_air_step(main, peer, whom, level)
			seen[peer] = sees(whom, peer)
			if seen[peer]:
				stats["seen_far"] += 1
			if row.get("squad") is Dictionary:
				_contain(main, peer, whom, row, strength)      # (item 485: the clear-out, then the squad; no road vehicles)
				continue
			_roadblock(main, peer, whom, level)
		var vehicle_id := str(row.get("vehicle", ""))
		if not Mods.defs.has(vehicle_id):
			continue
		var want := int(ceil(float(row.get("units", level)) * strength))
		# The shift change (hours/police.json's "shift", T8c): a response "units" short (never
		# below one) and its units "reinforce" times further apart.
		var every := float(row.get("every", response["reinforce_every"]))      # (a ladder line's own "every" first)
		var shift := Hours.shift_at(float(Rules.get_value("base:time_of_day", 13.0)))
		if not shift.is_empty():
			want = maxi(1, want + int(shift.get("units", 0)))
			every *= maxf(1.0, float(shift.get("reinforce", 1.0)))
		stats["shift_want"] = want
		stats["shift_every"] = every
		var have := units.filter(func(u): return u["target"] == peer and not u.get("roadblock", false)).size()
		if not break_pileup:              # (item 488: strays who can still fight count, a crew each)
			var free_n := 0
			var reach := float(_pileup("strays_count_within", 120.0))
			var pw: Node3D = main.players.get_node_or_null(str(peer))
			for st in strays:
				if pw != null and _able(st[0]) and (st[0] as Node3D).global_position.distance_to(pw.global_position) <= reach:
					free_n += 1
			have += free_n / maxi(1, int(row.get("crew", 2)))
			stats["strays_counted"] = free_n
		if have >= want or _now() - float(_last_unit.get(peer, -1000.0)) < every:
			continue
		var p: Node3D = main.players.get_node_or_null(str(peer))
		if p == null:
			continue
		if _adopt(peer, p, row):
			continue
		var at = _arrival_point(main, peer, p.global_position)
		if at == null:
			continue
		var toward: Vector3 = p.global_position - at
		toward.y = 0.0
		if toward.length() < 1.0:
			continue
		var xform := Transform3D(Basis.looking_at(-toward.normalized(), Vector3.UP), main.ground(Vector3(at.x, 0.5, at.z)))
		var node: Node = main.spawn_entity({"id": vehicle_id, "xform": xform, "transient": true})
		if node:
			node.autopilot = true
			node.siren = true
			node.beacons = true
			units.append({"node": node, "target": peer, "row": row, "crew_in": int(row.get("crew", 2)), "crew": [], "stuck": 0.0, "reverse": 0.0, "idle": 0.0, "path": PackedVector3Array(), "fire": 1.0, "born": _now(), "met": false})
			stats["units_spawned"] += 1
			stats["arrivals"].append(at)
			stats["when"].append("sent %.1f s" % (Time.get_ticks_msec() / 1000.0))
			_last_unit[peer] = _now()


## A patrol among the traffic (ambient.gd, T7) within "adopt_within" metres of the player is the
## next unit, from where it is, instead of one sent from 45 to 170 m off: the nearest, if any.
## Its crew is the row's. True if one was taken.
func _adopt(peer: int, p: Node3D, row: Dictionary) -> bool:
	var reach := float(response.get("adopt_within", 120.0))
	var best: Node3D = null
	for car: Node3D in get_tree().get_nodes_in_group("patrols"):
		if not is_instance_valid(car) or car.wrecked or car.flooded or int(car.driver_id) != 0:
			continue
		var d := car.global_position.distance_to(p.global_position)
		if d <= reach and (best == null or d < best.global_position.distance_to(p.global_position)):
			best = car
	if best == null:
		return false
	var ambient: Node = Hooks.get_node_or_null("base_ambient")
	if ambient != null and ambient.has_method("let_go"):
		ambient.let_go(best)
	best.remove_from_group("patrols")
	best.autopilot = true
	best.siren = true
	best.beacons = true
	units.append({"node": best, "target": peer, "row": row, "crew_in": int(row.get("crew", 2)), "crew": [], "stuck": 0.0, "reverse": 0.0, "idle": 0.0, "path": PackedVector3Array(), "fire": 1.0, "born": _now(), "met": false, "adopted": true})
	stats["adopted"] = int(stats.get("adopted", 0)) + 1
	stats["when"].append("adopted %.1f s" % (Time.get_ticks_msec() / 1000.0))
	_last_unit[peer] = _now()
	return true


## Put up a roadblock for a fast quarry, if "roadblock" in response.json says one is due (see above).
func _roadblock(main: Node, peer: int, p: Node3D, level: int) -> void:
	var rb: Dictionary = response.get("roadblock", {})
	if rb.is_empty() or level < int(rb.get("from_level", 3)):
		return
	var vel: Vector3 = moving.get(peer, Vector3.ZERO)
	if Vector2(vel.x, vel.z).length() < float(rb.get("from_speed", 12.0)):
		return
	if _now() - float(_last_block.get(peer, -1000.0)) < float(rb.get("every", 25.0)):
		return
	if units.any(func(u): return u["target"] == peer and u.get("roadblock", false)):
		return
	put_roadblock(main, peer, p.global_position, vel, level)


## Where a roadblock for a quarry at `target` moving at `vel` goes: {at, along (the road's way,
## on the flat)}, or {} if no road ahead will do. A place on the stretch of road they are on (one
## running their way, within on_road metres of their line), ahead[0] to ahead[1] metres in front,
## clear of other vehicles; the nearest such.
func roadblock_place(main: Node, target: Vector3, vel: Vector3) -> Dictionary:
	var rb: Dictionary = response.get("roadblock", {})
	var near_m := float((rb.get("ahead", [60, 150]) as Array)[0])
	var far_m := float((rb.get("ahead", [60, 150]) as Array)[1])
	var speed := Vector2(vel.x, vel.z).length()
	if speed < 0.1:
		return {}
	var dir := Vector2(vel.x, vel.z) / speed
	var here := Vector2(target.x, target.z)
	var city: Node = main.city
	var all_cars: Array = get_tree().get_nodes_in_group("vehicles")
	var best := {}
	var best_along := INF
	for seg in city.road_segments_near([target], far_m + 60.0):
		var a: Vector2 = city.corner_flat(seg[0])
		var b: Vector2 = city.corner_flat(seg[1])
		var length := a.distance_to(b)
		if length < 1.0:
			continue
		var way := (b - a) / length
		if absf(way.dot(dir)) < 0.9:
			continue                     # (a road crossing theirs: not the one they are on)
		var t := 0.0
		while t <= length:
			var pt := a + way * t
			t += 8.0
			var off := pt - here
			var along := off.dot(dir)
			if along < near_m or along > far_m or absf(off.cross(dir)) > float(rb.get("on_road", 10.0)) or along >= best_along:
				continue
			var at3: Vector3 = main.ground(Vector3(pt.x, 0.5, pt.y))
			var blocked := false
			for car in all_cars:
				if is_instance_valid(car) and car.global_position.distance_to(at3) < float(rb.get("clear_of", 10.0)):
					blocked = true
					break
			if blocked:
				continue
			best_along = along
			best = {"at": at3, "along": way if way.dot(dir) > 0.0 else -way}
	return best


## Park a roadblock: `cars` vehicles across the road, crews out. True if one was put up.
func put_roadblock(main: Node, peer: int, target: Vector3, vel: Vector3, level: int) -> bool:
	var rb: Dictionary = response.get("roadblock", {})
	var place := roadblock_place(main, target, vel)
	if place.is_empty():
		stats["roadblock_nowhere"] = int(stats.get("roadblock_nowhere", 0)) + 1
		return false
	var row := row_of(level)
	var vehicle_id := str(rb.get("vehicle", row.get("vehicle", "")))
	if not Mods.defs.has(vehicle_id):
		return false
	var along: Vector2 = place["along"]
	var across := Vector3(-along.y, 0.0, along.x)
	var n := maxi(1, int(rb.get("cars", 2)))
	var put := 0
	for i in n:
		var at: Vector3 = place["at"] + across * (float(i) - float(n - 1) * 0.5) * float(rb.get("gap", 4.6))
		var xform := Transform3D(Basis.looking_at(across, Vector3.UP), main.ground(Vector3(at.x, 0.5, at.z)))
		var node: Node = main.spawn_entity({"id": vehicle_id, "xform": xform, "transient": true})
		if node == null:
			continue
		node.autopilot = true
		node.siren = false
		node.beacons = true
		var u := {"node": node, "target": peer, "row": row, "crew_in": int(row.get("crew", 2)), "crew": [], "stuck": 0.0, "reverse": 0.0, "idle": 0.0, "path": PackedVector3Array(), "fire": 1.0, "born": _now(), "met": false, "roadblock": true}
		units.append(u)
		_dismount(main, u)
		put += 1
	if put == 0:
		return false
	_last_block[peer] = _now()
	stats["roadblocks"] += 1
	stats["roadblock_at"] = place["at"]
	stats["when"].append("roadblock %.1f s" % _now())
	Hooks.emit("police_roadblock", {"id": peer, "at": place["at"], "cars": put})
	return true


func _full_health(car: Node) -> float:
	return maxf(1.0, float(Mods.defs.get(str(car.def_id), {}).get("health", 300.0)))


## How a place lies ahead of a quarry at `target` moving at `vel` (on the flat), by "ahead"
## in response.json: 2 inside the band where they will be within its seconds, 0.5 elsewhere
## in front of them, 0 behind or beside them (or when they are slower than from_speed).
## tools/police_ahead.gd judges arrivals by this band with its own reckoning.
func ahead_of(place: Vector3, target: Vector3, vel: Vector3) -> float:
	var a: Dictionary = response["ahead"]
	var speed := Vector2(vel.x, vel.z).length()
	if speed < float(a.get("from_speed", 9.0)) or float(a.get("seconds", 0.0)) <= 0.0:
		return 0.0
	var dir := Vector2(vel.x, vel.z) / speed
	var off := Vector2(place.x - target.x, place.z - target.z)
	var along := off.dot(dir)
	if along <= 0.0:
		return 0.0
	var side := absf(off.cross(dir))
	if along <= speed * float(a["seconds"]) and side <= float(a.get("half_width", 30.0)) + along * float(a.get("spread", 0.6)):
		return 2.0
	return 0.5 if along > side * 0.25 else 0.0     # (beside them, a little forward, is still beside)


## Where a unit turns up: on a road, a drive away, not on top of another vehicle or a
## wreck, and by choice not from the side others have come from. null if nowhere will do.
func _arrival_point(main: Node, peer: int, target: Vector3):
	var options: Array = main.city.road_points_near(target, float(response["arrive_within"]))
	if options.is_empty():
		return null
	var all_cars: Array = get_tree().get_nodes_in_group("vehicles")
	var bearings: Array = []
	for u in units:
		if u["target"] == peer and is_instance_valid(u["node"]):
			var off: Vector3 = u["node"].global_position - target
			bearings.append(atan2(off.x, off.z))
	options.sort_custom(func(a, b): return a.distance_squared_to(target) < b.distance_squared_to(target))
	var vel: Vector3 = moving.get(peer, Vector3.ZERO)
	var best = null
	var best_score := INF
	var tried := 0
	for o in options:
		var d: float = o.distance_to(target)
		if d < float(response["arrive_from"]):
			continue
		var ahead := ahead_of(o, target, vel)
		if ahead > 1.0:                 # where they will be in a few seconds: never
			continue
		var blocked := false
		for car in all_cars:
			if car.global_position.distance_to(o) < float(response["clear_of"]):
				blocked = true
				break
		for other in main.players.get_children():
			if other.global_position.distance_to(o) < float(response["arrive_from"]) * 0.6:
				blocked = true
		if blocked:
			continue
		tried += 1
		if tried > 14:              # (the nearest that will do are enough to choose from: each costs a route)
			break
		var route: PackedVector3Array = main.find_path(o, target)
		var drive := 0.0
		for i in range(1, route.size()):
			drive += route[i - 1].distance_to(route[i])
		if route.size() < 2:
			drive = d * 3.0
		var score := drive + randf() * 40.0
		if ahead > 0.0:
			score += float(response["ahead"].get("in_view", 150.0))     # in front of them: only if nothing behind or beside will do
		var way := atan2(o.x - target.x, o.z - target.z)
		for b in bearings:
			if absf(wrapf(way - float(b), -PI, PI)) < PI / 3.0:
				score += 120.0          # others have come from that side already
		if score < best_score:
			best_score = score
			best = o
	return best


## The crew get out: one at each door, and after the quarry on foot.
func _dismount(main: Node, u: Dictionary, shaken: bool = false) -> void:
	var car: Node3D = u["node"]
	var half: float = 1.7
	var out: Array = []
	for i in int(u["crew_in"]):
		var side := 1.0 if i % 2 == 0 else -1.0
		var at: Vector3 = car.global_transform * Vector3(side * half, 1.0, 0.5 - float(i / 2) * 1.3)
		var andr: Dictionary = u["row"].get("androids", {}) if u["row"].get("androids") is Dictionary else {}
		var npc_id := str(u["row"].get("npc", "base:officer"))
		if not andr.is_empty() and i < roundi(float(u["crew_in"]) * float(andr.get("share", 0.5))):
			npc_id = str(andr.get("npc", "base:android_officer"))      # (Megacorp's security androids at the top of the ladder: item 321)
		var o: Node = main.spawn_entity({"id": npc_id, "xform": Transform3D(Basis(Vector3.UP, car.global_rotation.y), at),
			"transient": true, "fighter": true, "armed": true, "pick": randi() % 100000})
		if o == null:
			continue
		o.set_meta("police_unit", true)
		o.hold_fire = not may_shoot(u["target"])
		if not u.get("roadblock", false) or u.get("met", false):
			o.go_after(u["target"], 5.0)
		if shaken:
			o.hurt(35.0, 0, {})
		out.append(o)
	u["crew"] = u["crew"] + out
	u["crew_in"] = 0
	car.seat_left = true
	stats["dismounts"] += 1
	stats["when"].append("on foot %.1f s" % (Time.get_ticks_msec() / 1000.0))
	Hooks.emit("police_dismounted", {"vehicle": car, "crew": out})


func _drive(main: Node, delta: float) -> void:
	for u in units:
		var v = u["node"]
		if not is_instance_valid(v) or u["crew_in"] <= 0:
			if is_instance_valid(v) and v.autopilot and v.driver_id == 0 and not v.wrecked:
				v.in_throttle = 0.0          # parked, its crew on foot
				v.in_steer = 0.0
				v.in_brake = 1.0
			continue
		if v.driver_id != 0:           # someone stole it with the crew still aboard: they are put out
			v.autopilot = false
			v.set_meta("data", {"id": v.def_id, "xform": v.transform})
			_dismount(main, u)
			if not v.is_police_car():      # (a police car's theft is its own crime: core/vehicle.gd request_enter)
				Hooks.emit("vehicle_stolen", {"vehicle": v, "by": v.driver_id})
			continue
		if v.wrecked or v.flooded:      # wrecked under them: whoever can gets out, the worse for it
			_dismount(main, u, true)
			continue
		var p: Node3D = main.players.get_node_or_null(str(u["target"]))
		if p == null or level_of(u["target"]) < 1:
			v.in_throttle = 0.0
			v.in_steer = 0.0
			v.in_brake = 1.0
			continue
		var here: Vector3 = v.global_position
		var dist := Vector2(p.global_position.x - here.x, p.global_position.z - here.z).length()
		var speed: float = v.linear_velocity.length()
		# Shot to pieces or burning: out, wherever it is.
		if float(v.health) / _full_health(v) < float(response["bail_at"]):
			v.in_throttle = 0.0
			v.in_brake = 1.0
			if speed < 4.0:
				_dismount(main, u)
			continue
		# Near someone on foot, or beside a car that has stopped: stop and get out.
		var quarry_car = _car_of(p)
		var stopped: bool = quarry_car == null or quarry_car.linear_velocity.length() < 2.0
		# (A patrol adopted where it was, not yet at them, may be pointing away: near enough, its
		# crew get out and run rather than turn it round. "adopt_dismount_at", T7.)
		var get_out := float(response["dismount_at"]) if quarry_car == null else 9.0
		if quarry_car == null and u.get("adopted", false) and not u.get("met", false):
			get_out = maxf(get_out, float(response.get("adopt_dismount_at", 30.0)))
		if stopped and dist < get_out:
			v.in_throttle = 0.0
			v.in_steer = 0.0
			v.in_brake = 1.0
			u["stuck"] = 0.0
			if speed < 2.5:
				_dismount(main, u)
			continue
		# From a moving vehicle, at someone in one, when wanted badly enough and there is a clear view.
		u["fire"] = float(u.get("fire", 1.0)) - delta
		if quarry_car != null and u["fire"] <= 0.0 and may_shoot(u["target"]) and dist < float(response["fire_range"]):
			u["fire"] = float(response["fire_every"]) * randf_range(0.8, 1.3) if shoot_from(main, v, p) else 0.3
		# Follow the route around buildings: aim at the first corner of it that is a little way ahead.
		var aim: Vector3 = p.global_position
		for pt in u["path"]:
			if Vector2(pt.x - here.x, pt.z - here.z).length() > 5.0:
				aim = pt
				break
		var local: Vector3 = v.global_transform.affine_inverse() * Vector3(aim.x, here.y, aim.z)
		var angle := atan2(local.x, local.z)
		if u["reverse"] > 0.0:           # backing out after getting stuck
			u["reverse"] -= delta
			v.in_throttle = -0.8
			v.in_steer = float(u.get("back_steer", -signf(angle)))
			v.in_brake = 0.0
			back_out(u, v)
			continue
		# How fast a unit drives is the police's data ("chase", item 603): a speed for each level, a
		# corner speed, and close to a car on the move it keeps pace with it (a little over) instead
		# of falling back to a crawl, so a car chase is not won by driving away.
		var chase: Dictionary = response.get("chase", {})
		var quarry_speed: float = quarry_car.linear_velocity.length() if quarry_car != null else 0.0
		var pacing: bool = quarry_car != null and chase.has("pace_over") and quarry_speed >= float(chase.get("pace_from", 3.0))
		if dist < 4.5 and not pacing:    # pulled up next to the target
			v.in_throttle = 0.0
			v.in_steer = 0.0
			v.in_brake = 1.0
			u["stuck"] = 0.0
			continue
		var want := want_speed(level_of(u["target"]), angle, dist, quarry_speed, quarry_car != null, float(Mods.defs.get(str(v.def_id), {}).get("chase_corner", INF)))
		# Coming up on someone on foot: no faster than it can stop from before the place it stops at.
		# (It used to arrive at full speed and run its quarry down: seen in a window, iteration 89.)
		if quarry_car == null:
			want = minf(want, 2.0 + sqrt(2.0 * BRAKING * maxf(0.0, dist - float(response["dismount_at"]) - 3.0)))
		var room := make_way(u, v, aim, angle, speed, delta)
		want = minf(want, float(room[1]))
		v.in_steer = clampf((angle + float(room[0])) * 1.6, -1.0, 1.0)
		# Held up behind somebody with no way round: on foot from here, if their quarry is near and not driving off.
		u["held"] = float(u.get("held", 0.0)) + delta if room[2] and speed < 1.0 else 0.0
		if float(u["held"]) > float(chase.get("held_out", 3.0)) and stopped and dist < float(chase.get("held_within", 60.0)):
			_dismount(main, u)
			continue
		if speed < 3.0 and _against(v, signf(angle)):
			u["off_wall"] = 0.5
			u["wall_side"] = signf(angle)
		if float(u.get("off_wall", 0.0)) > 0.0:      # straight on, a little away from it, until clear of it
			u["off_wall"] = float(u["off_wall"]) - delta
			v.in_steer = -0.3 * float(u["wall_side"])
		v.in_throttle = clampf((want - speed) * 0.6, 0.0, 1.0)
		v.in_brake = 1.0 if speed > want + (0.3 if want == float(room[1]) else 2.0) else 0.0
		u["stuck"] = u["stuck"] + delta if speed < 0.5 and (float(u["held"]) <= 0.0 or float(u["held"]) > 6.0) else 0.0
		if u["stuck"] > 1.5:
			u["stuck"] = 0.0
			u["reverse"] = 1.2
			if float(u["held"]) <= 0.0:      # (held up in a queue, it does not come to pushing the one behind)
				count_try(u, v)
			u["back_steer"] = signf(angle) if _against(v, signf(angle)) else -signf(angle)      # (off what it is against)


## Whoever only happens to be on the road between a unit and its quarry (NAM-134: units drove through them): the other
## drivers, the parked cars and the people on foot, not the quarry, anyone else wanted or the police. Returns [how far to
## turn off the way to its aim (+ left), the most it may drive at, whether it is held up with no way round].
## It goes round on whichever side has room and never comes up faster than it can brake from; a wreck or an empty car with
## no way round it is pushed aside slowly. Numbers: "make_way" in response.json. Also for the chases of other people
## (chases.gd), whose "quarry" is a car or person of the city's: it keeps its own distance from that one.
## --spare-break=ram: nobody is seen, as before (tools/spare_traffic.gd must FAIL).
var ram_all := OS.get_cmdline_user_args().has("--spare-break=ram")
func make_way(u: Dictionary, v: Node3D, aim: Vector3, angle: float, speed: float, delta: float) -> Array:
	var conf: Dictionary = response.get("make_way", {})
	if ram_all or conf.is_empty():
		return [0.0, INF, false]
	var here := v.global_position
	u["look"] = float(u.get("look", 0.0)) - delta
	if float(u["look"]) <= 0.0:         # who is near enough to matter, a few times a second
		u["look"] = float(conf["look_every"])
		u["near"] = _on_the_road(v, int(u.get("target", 0)), float(conf["look"]), u.get("quarry"))
	# Measured along the way to its aim, or along its own nose while it is still turning that way.
	var turning := absf(angle) > 0.5
	var fwd := ((v.global_basis.z if turning else aim - here) * Vector3(1, 0, 1)).normalized()
	var left := Vector3(fwd.z, 0.0, -fwd.x)
	var half := Vector2(v.body_size.x, v.body_size.z) * 0.5
	var margin := float(conf["margin"])
	var brake := float(conf["brake"])
	var nose: Vector3 = (v.global_basis.z * Vector3(1, 0, 1)).normalized()
	var limit := INF                    # from whoever its nose points at, whatever its way is
	var all: Array = []                 # [node, gap ahead, offset to the left when it gets there, room it needs beside it, its speed along, its half length, already clear of its nose]
	var first: Array = []
	var bar := 0.0                      # a car beside it: +1 none of its turning left, -1 none right
	for o in u["near"]:
		if not is_instance_valid(o) or o.is_queued_for_deletion():
			continue
		var r: Vector3 = o.global_position - here
		var flat := Vector2(r.x, r.z).length()
		if absf(r.y - v.global_basis.z.y * flat * signf(r.dot(nose))) > 2.5 + 0.05 * flat:      # (on the road's own slope, not on a deck over it)
			continue
		var on_foot: bool = not o.is_in_group("vehicles")
		var vel: Vector3 = o.velocity if o is CharacterBody3D else o.linear_velocity
		var wide := 0.35
		var long := 0.35
		var wide_n := 0.35
		var long_n := 0.35
		if not on_foot:
			var ox: Vector3 = o.global_basis.x * o.body_size.x * 0.5
			var oz: Vector3 = o.global_basis.z * o.body_size.z * 0.5
			wide = absf(ox.dot(left)) + absf(oz.dot(left))
			long = absf(ox.dot(fwd)) + absf(oz.dot(fwd))
			wide_n = absf(ox.dot(nose.cross(Vector3.UP))) + absf(oz.dot(nose.cross(Vector3.UP)))
			long_n = absf(ox.dot(nose)) + absf(oz.dot(nose))
		if speed > 0.5 and r.dot(nose) > half.y + long_n - 0.5 and r.length() < 12.0 + speed * 3.0:
			limit = minf(limit, _meets(r, vel, nose, speed, v.angular_velocity.y, half, wide_n, long_n, brake))
		var gap := r.dot(fwd) - half.y - long
		var side := r.dot(left)
		var need := half.x + wide + margin
		if gap <= 0.0 and absf(side) < (half.x + wide) * 0.7 and r.dot(fwd) > 0.0:
			gap = 0.01                  # (nose to tail already)
		if gap <= 0.0:
			if gap > -2.0 * (half.y + long) - 1.0 and absf(side) < need:
				bar = signf(side)
			continue
		var closing := speed - vel.dot(fwd)
		var at := side + vel.dot(left) * clampf(gap / maxf(closing, 0.5), 0.0, 2.0)
		var one := [o, gap, at, need, vel.dot(fwd), long, absf(r.dot(nose.cross(Vector3.UP))) > half.x + wide_n + 0.3]
		all.append(one)
		if minf(absf(at), absf(side)) < need and (closing > 0.3 or gap < 3.0) and gap < closing * absf(closing) / (2.0 * brake) + maxf(closing, 0.0) * 1.2 + 8.0 \
				and (first.is_empty() or gap < float(first[1])):
			first = one
	if first.is_empty():
		u.erase("round")
		if bar != 0.0 and angle * bar > -0.1:      # (a little off somebody beside it, until it is by them)
			return [-angle - 0.1 * bar, limit, false]
		return [0.0, limit, false]
	# The side it goes round: the one it is on already, else the nearer one, if there is room.
	var best := 0.0
	var off := 0.0
	for s in ([1.0, -1.0] if float(first[2]) <= 0.0 else [-1.0, 1.0]):
		var to: float = float(first[2]) + s * (float(first[3]) + 0.3)
		if best != 0.0 and not (u.get("round") is Array and u["round"][0] == first[0] and u["round"][1] == s):
			continue
		if _room_beside(v, all, first, to, fwd, left, half, speed):
			best = s
			off = to
	u["round"] = [first[0], best]
	var gap := float(first[1])
	var most := sqrt(pow(maxf(0.0, float(first[4])), 2.0) + 2.0 * brake * maxf(0.0, gap - float(conf["keep"])))
	if best != 0.0:
		if first[6]:
			most = INF                  # (out beside it already: by, and not along behind it)
		elif gap > 1.0:
			most = maxf(most, minf(float(conf["creep"]), gap * 1.5 - 1.0))
		most = minf(most, maxf(limit, 1.0))
		return [clampf(atan2(off, maxf(gap + half.y * 0.5, 2.5)), -0.7, 0.7), most, false]
	var empty: bool = first[0].is_in_group("vehicles") and _empty(first[0])
	return [0.0, maxf(most, float(conf["creep"])) if empty else minf(most, limit), not empty]


## The most a unit may do so as not to meet somebody ahead of it in the next second and a half, both going on as they
## are, its own turn included: they cross its way, or its turn swings it into them. INF if they do not meet.
func _meets(r: Vector3, vel: Vector3, nose: Vector3, speed: float, turn: float, half: Vector2, wide: float, long: float, brake: float) -> float:
	for i in 7:
		var t := i * 0.25
		var dir := nose.rotated(Vector3.UP, turn * t)
		var off := r + vel * t - nose.rotated(Vector3.UP, turn * t * 0.5) * speed * t
		if absf(off.dot(dir)) < half.y + long + 1.0 and absf(off.dot(dir.cross(Vector3.UP))) < half.x + wide + 0.3:
			var theirs := maxf(0.0, vel.dot(nose))
			return theirs + sqrt(2.0 * brake * maxf(0.0, (speed - theirs) * t - 0.5))
	return INF


## A unit backing out looks behind it: it stops for a person, and for a car with somebody in it until it has tried
## TRIES times from the same place; an empty car, and after that any car, it pushes back slowly rather than stay stuck.
const TRIES := 3
func back_out(u: Dictionary, v: Node3D) -> void:
	if ram_all:
		return
	for o in _on_the_road(v, int(u.get("target", 0)), 9.0):
		var l: Vector3 = v.global_basis.inverse() * (o.global_position - v.global_position)
		var long := 0.35
		var wide := 0.35
		var car: bool = o.is_in_group("vehicles")
		if car:
			long = absf(o.global_basis.z.dot(v.global_basis.z)) * o.body_size.z * 0.5 + absf(o.global_basis.x.dot(v.global_basis.z)) * o.body_size.x * 0.5
			wide = absf(o.global_basis.z.dot(v.global_basis.x)) * o.body_size.z * 0.5 + absf(o.global_basis.x.dot(v.global_basis.x)) * o.body_size.x * 0.5
		if l.z >= 0.0 or -l.z > v.body_size.z * 0.5 + long + 2.5 or absf(l.x) > v.body_size.x * 0.5 + wide + 0.2 or absf(l.y) > 2.5:
			continue
		if car and (_empty(o) or int(u.get("tries", 0)) >= TRIES):
			var fast: bool = v.linear_velocity.length() > 1.2
			v.in_throttle = 0.0 if fast else maxf(v.in_throttle, -0.5)
			v.in_brake = 1.0 if fast else 0.0
			continue
		v.in_throttle = 0.0
		v.in_brake = 1.0
		return


## Counts how often in a row a unit has had to back out of one place.
func count_try(u: Dictionary, v: Node3D) -> void:
	var near: bool = u.has("tried_at") and (u["tried_at"] as Vector3).distance_to(v.global_position) < 6.0
	u["tries"] = int(u.get("tries", 0)) + 1 if near else 1
	if not near:
		u["tried_at"] = v.global_position


func _empty(o: Node) -> bool:
	return o.wrecked or (not o.autopilot and o.driver_id == 0)


## Whether there is room to go by `first` with the unit's middle `to` metres left of its way: nothing solid there, and nobody
## else there by the time it is past.
func _room_beside(v: Node3D, all: Array, first: Array, to: float, fwd: Vector3, left: Vector3, half: Vector2, speed: float) -> bool:
	var past: float = float(first[1]) + 2.0 * (float(first[5]) + half.y) + 2.0
	var pace := maxf(4.0, speed - float(first[4]))
	var secs := minf(past / pace, 6.0)
	for o in all:
		if o[0] != first[0] and absf(float(o[2]) - to) < float(o[3]) and float(o[1]) + float(o[4]) * secs < maxf(speed, 4.0) * secs:
			return false
	var skip: Array = [v.get_rid()]
	for o in all:
		skip.append(o[0].get_rid())
	var space := v.get_world_3d().direct_space_state
	var base := v.global_position + Vector3.UP * 0.7
	for edge in [-half.x - 0.2, half.x + 0.2]:
		var a: Vector3 = base + left * edge
		var b: Vector3 = base + left * (to + edge) + fwd * maxf(half.y, float(first[1]))
		for leg in [[a, b], [b, b + fwd * (past - float(first[1]) + half.y)]]:
			var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(leg[0], leg[1], 0xFFFFFFFF, skip))
			if not hit.is_empty() and hit.normal.y <= 0.7:
				return false
	return true


func _on_the_road(v: Node3D, target: int, reach: float, quarry = null) -> Array:
	var near: Array = []
	for o in get_tree().get_nodes_in_group("vehicles"):
		if o != v and o != quarry and o.global_position.distance_to(v.global_position) < reach and not o.is_police_car() and not o.siren \
				and (target == 0 or int(o.driver_id) != target) and level_of(int(o.driver_id)) < 1 and not units.any(func(x): return x["node"] == o):
			near.append(o)
	for o in get_tree().get_nodes_in_group("npcs"):
		if o != quarry and o.global_position.distance_to(v.global_position) < reach and not o.dead and not o.has_meta("police_unit") and o.get("aboard") in [null, ""]:
			near.append(o)
	for o in get_tree().current_scene.players.get_children():      # (a friend on foot who is not wanted)
		if int(o.peer_id) != target and not o.in_car and level_of(int(o.peer_id)) < 1 and o.global_position.distance_to(v.global_position) < reach:
			near.append(o)
	return near


## Whether a unit is against something upright on the side it is turning to (+1 its left, -1 its right): a building's
## corner it cut too close, most often. Turning on only presses it there, and it grinds back and forth in one place.
## --unit-break=wedged: never seen, as before (tools/wedged_unit.gd must FAIL).
var wedge_blind := OS.get_cmdline_user_args().has("--unit-break=wedged")
func _against(v: Node3D, side: float) -> bool:
	if wedge_blind or side == 0.0:
		return false
	var body := PhysicsServer3D.body_get_direct_state(v.get_rid())
	for i in body.get_contact_count():
		if (v.global_basis.inverse() * body.get_contact_local_normal(i)).x * side < -0.7:
			return true
	return false


## How fast a unit wants to go (item 603, tools/pursuit.gd): its level's chase speed on the
## straight, the corner speed when the way turns more than corner_angle, and within "close" of
## its quarry a crawl of 4 m/s, unless the quarry is in a car moving at pace_from or more: then
## pace_over m/s faster than the car, so the unit comes up beside it.
## A vehicle's own file may slow its corners ("chase_corner", m/s: the army truck's 5, a heavy
## thing that rolled into a wall at 9 and stayed there, tools/wanted.gd W1 at six).
func want_speed(level: int, angle: float, dist: float, quarry_speed: float, quarry_in_car: bool, corner_most: float = INF) -> float:
	var chase: Dictionary = response.get("chase", {})
	var want := _chase_speed(level) if absf(angle) < float(chase.get("corner_angle", 0.4)) else minf(float(chase.get("corner", 5.0)), corner_most)
	if dist < float(chase.get("close", 12.0)):
		var pacing := quarry_in_car and quarry_speed >= float(chase.get("pace_from", 3.0)) and chase.has("pace_over")
		want = minf(want, quarry_speed + float(chase["pace_over"])) if pacing else minf(want, 4.0)
	return want


## The speed a unit drives at for a quarry at `level` ("chase.speed", one a level from 1; item 603).
## Without the record, the old rule: 10 m/s and 2 more a level.
func _chase_speed(level: int) -> float:
	var list = response.get("chase", {}).get("speed")
	if list is Array and not list.is_empty():
		return float(list[clampi(level - 1, 0, list.size() - 1)])
	return 10.0 + 2.0 * level


## One shot from a vehicle at a player, if nothing is in the way and it has a turn to fire. Returns true if it fired.
func shoot_from(main: Node, car: Node3D, p: Node3D) -> bool:
	if main.combat.is_dead(p.peer_id) or not _clear_from(car, p) or not fire_turn(car, p.peer_id):
		return false
	var from: Vector3 = car.global_position + Vector3.UP * 1.5
	var aim: Vector3 = p.global_position + Vector3.UP * (0.6 if p.in_car else 1.0)
	var exclude: Array = [car.get_rid()]
	main.combat.shoot(str(response["weapon"]), from, aim, 0, exclude, float(response["spread"]), float(response["damage"]))
	stats["shots"] += 1
	return true


func _clear_from(car: Node3D, p: Node3D) -> bool:
	var q := PhysicsRayQueryParameters3D.create(car.global_position + Vector3.UP * 1.5, p.global_position + Vector3.UP * (0.6 if p.in_car else 1.0))
	q.exclude = [car.get_rid()]
	var hit := car.get_world_3d().direct_space_state.intersect_ray(q)
	return not hit or hit.collider == p or hit.collider.get("driver_id") == p.peer_id or (hit.collider.has_method("seat_of") and hit.collider.seat_of(p.peer_id) >= 0)


func _share_levels() -> void:
	var levels: Dictionary = {}
	for peer in heat:
		if level_of(peer) >= 1:
			levels[peer] = level_of(peer)
	fight_on = not levels.is_empty()
	if levels != _sent:
		_sent = levels.duplicate()
		Net.share("heat", levels)
		Hooks.emit("heat_changed", {"levels": levels})
	# Whom the police have lost sight of, their heat falling (the wanted line says so: P66).
	var gone: Dictionary = {}
	for peer in levels:
		if bool(lost.get(peer, false)) and not lost_unshared:
			gone[peer] = 1
	if gone != _lost_sent:
		_lost_sent = gone.duplicate()
		Net.share("heat_lost", gone)
	# How far along an arrest is, in quarters: enough to draw, little enough to send.
	var holds: Dictionary = {}
	for peer in arrest:
		var part := int(ceil(float(arrest[peer]) / float(response["arrest_time"]) * 4.0))
		if part > 0:
			holds[peer] = part
	if holds != _arrest_sent:
		_arrest_sent = holds.duplicate()
		Net.share("arrest", holds)
	# Each wanted player's charge sheet (item 480): sent when it changes; each machine reads its own.
	if ledger != _charges_sent:
		_charges_sent = ledger.duplicate(true)
		Net.share("charges", _charges_sent)


## Runs on every player's machine: this player's own wanted level, an officer's hold on
## them, and being caught.
func _on_shared(key: String, value) -> void:
	if key == "steward_carrier":
		_sync_carrier(value)
		return
	if key == "steward_land":
		if not value.is_empty() and is_instance_valid(carrier):
			carrier.burst(value.at, true, true)
		return
	if key == "dropships":
		_sync_ships(value)
		return
	if key == "lockon":
		_cue(value)
		return
	if key != "heat" and key != "arrest" and key != "busted" and key != "heat_lost" and key != "charges":
		return
	if key == "heat" and value is Dictionary:
		fight_on = not (value as Dictionary).is_empty()      # (item 488: loose parts go sooner while a fight is on)
	var main := get_tree().current_scene
	if main == null or main.get("hud") == null:
		return
	var own := multiplayer.get_unique_id()
	if _held == null:
		_held = _text(main, Vector2(0, 0), 22, Color(1.0, 0.85, 0.3))
		_held.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)       # across the screen, its words in the middle
		_held.offset_top = 150
		_held.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_busted = _text(main, Vector2(0, 0), 64, Color(1.0, 0.3, 0.25))
		_busted.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_busted.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_busted.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	match key:
		"heat", "heat_lost":
			if key == "heat":
				_own_level = int(value.get(own, 0))
			else:
				_own_lost = value.has(own)
			var words := str(response.get("wanted_words", "WANTED %d / 7")) % _own_level if _own_level > 0 else ""
			if words != "" and _own_lost:
				words += "  " + str(response.get("lost_words", ""))
			main.status_line("wanted", words, Color(1.0, 0.72, 0.5) if _own_lost else Color(1.0, 0.45, 0.38))       # (in the panel at the top left)
			# The ordinary hint promises both escape by hiding and arrest on contact.
			preload("res://core/hints.gd").flags["wanted"] = (_own_level > 0
				and _own_level < int(response.get("never_cools_from", 99))
				and _own_level < int(response.get("no_arrest_from", 99)))
		"arrest":
			var part := int(value.get(own, 0))
			_held.text = "An officer has hold of you: get away!  [%s%s]" % ["#".repeat(part), "-".repeat(4 - mini(part, 4))] if part > 0 else ""
		"charges":
			own_charges = (value.get(own, {}) as Dictionary).duplicate() if value is Dictionary and value.get(own) is Dictionary else {}
		"busted":
			if int(value.get("id", 0)) == own or (break_court == "others" and value.has("charges")):
				_held.text = ""
				own_charges = {}
				if value.has("charges"):
					_show_trial(main, value)
				else:
					_busted.text = "BUSTED\n"
					_busted_until = Time.get_ticks_msec() + 3000
				main.toast("Caught by the police: back to the start, patched up, your slate clean")


## The court terminal (item 480): the charges itemised, the arresting agency, the verdict and the
## sentence, line by line, on this player's own screen; it closes by itself (shows_for) or on a key
## or a pad's button (after close_after). Its words, colours and timings are court.json's.
func _show_trial(main: Node, told: Dictionary) -> void:
	var court: Dictionary = response.get("court", {})
	_close_trial()
	var lines: Array = []     # [text, colour]
	var plain := Color.from_string(str(court.get("colour", "#8cf2b0")), Color(0.55, 0.95, 0.7))
	var red := Color.from_string(str(court.get("verdict_colour", "#ff5a4a")), Color(1.0, 0.35, 0.3))
	lines.append(["BUSTED   " + str(court.get("title", "")), plain])
	lines.append([str(court.get("case", "%s")) % ("%d-%04d" % [int(told.get("id", 0)), int(told.get("n", 0))]), plain])
	lines.append(["", plain])
	lines.append([str(court.get("agency", "%s")) % str(told.get("agency", "")).to_upper(), plain])
	lines.append([str(court.get("charges_head", "")), plain])
	var sheet: Dictionary = told.get("charges", {})
	var kinds: Array = sheet.keys()
	kinds.sort()
	for kind in kinds:
		lines.append([str(court.get("charge", "%s x%d")) % [str(kind).to_upper(), int(sheet[kind])], plain])
	if kinds.is_empty():
		lines.append([str(court.get("none", "")), plain])
	lines.append(["", plain])
	lines.append([str(court.get("verdict", "")), red])
	lines.append([str(court.get("sentence", "%d")) % int(told.get("months", 0)), red])
	lines.append([str(court.get("remand", "")), plain])
	_court = PanelContainer.new()
	_court.name = "CourtTerminal"
	_court.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_court.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var back := StyleBoxFlat.new()
	back.bg_color = Color.from_string(str(court.get("back", "#05080acc")), Color(0.02, 0.03, 0.04, 0.8))
	for side in [SIDE_LEFT, SIDE_RIGHT, SIDE_TOP, SIDE_BOTTOM]:
		back.set_content_margin(side, float(court.get("margin", 80)))
	_court.add_theme_stylebox_override("panel", back)
	var column := VBoxContainer.new()
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_court.add_child(column)
	var mono := SystemFont.new()
	mono.font_names = PackedStringArray(["Menlo", "Consolas", "DejaVu Sans Mono", "Liberation Mono", "monospace"])
	var every := float(court.get("line_every", 0.15))
	var now := Time.get_ticks_msec()
	_court_lines = []
	for i in lines.size():
		var l := Label.new()
		l.text = lines[i][0]
		l.add_theme_font_override("font", mono)
		l.add_theme_font_size_override("font_size", int(court.get("size", 22)))
		l.add_theme_color_override("font_color", lines[i][1])
		l.visible = false
		column.add_child(l)
		_court_lines.append([l, now + int(i * every * 1000.0)])
	main.hud.add_child(_court)
	_court_shut_at = now + int(float(court.get("shows_for", 8.0)) * 1000.0)
	_court_keys_at = now + int(float(court.get("close_after", 0.6)) * 1000.0)
	trial = {"lines": lines.map(func(x): return x[0]), "agency": str(told.get("agency", "")), "charges": sheet.duplicate(), "months": int(told.get("months", 0)), "open": true}


## The host sends this line to the arrested player alone, after the public case.
func receipt(text: String) -> void:
	if not is_instance_valid(_court):
		return
	var column: Node = _court.get_child(0)
	var line := (column.get_child(0) as Label).duplicate() as Label
	line.text = text
	line.show()
	column.add_child(line)
	trial.lines.append(text)


func _close_trial() -> void:
	if _court != null and is_instance_valid(_court):
		_court.queue_free()
	_court = null
	_court_lines = []
	if not trial.is_empty():
		trial["open"] = false


func _input(event: InputEvent) -> void:
	if _court == null or Time.get_ticks_msec() < _court_keys_at or break_court == "key":
		return
	if (event is InputEventKey and event.pressed and not event.echo) or (event is InputEventJoypadButton and event.pressed):
		_close_trial()
		get_viewport().set_input_as_handled()


func _text(main: Node, at: Vector2, size: int, colour: Color) -> Label:
	var l := Label.new()
	l.position = at
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", colour)
	l.add_theme_color_override("font_outline_color", Color(0.05, 0.05, 0.07))
	l.add_theme_constant_override("outline_size", 6 if size > 20 else 3)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	main.hud.add_child(l)
	return l


func _process(delta: float) -> void:
	_fly_ships(delta)
	_parts_tick -= delta
	if _parts_tick <= 0.0:
		_parts_tick = 0.5
		_clear_parts()
	elif fight_on and not break_parts and not break_frametrim and get_tree().get_node_count_in_group("debris") > int(_pileup("parts_most", 24.0)):
		_clear_parts()      # (item 673: the cap is kept every frame, so a burst between ticks never leaves 27 to 29)
	if _busted != null and _busted.text != "" and Time.get_ticks_msec() >= _busted_until:
		_busted.text = ""
	if _court != null:
		var now := Time.get_ticks_msec()
		for pair in _court_lines:
			if not pair[0].visible and now >= int(pair[1]):
				pair[0].visible = true
		if now >= _court_shut_at:
			_close_trial()


func _pileup(key: String, otherwise: float) -> float:
	var p: Variant = response.get("pileup")
	return float((p as Dictionary).get(key, otherwise)) if p is Dictionary else otherwise


## Item 488: more strays than strays_most: the oldest that no player is looking at goes now.
func _cap_strays(main: Node) -> void:
	if break_pileup:
		return
	var most := int(_pileup("strays_most", 8.0))
	var over := strays.size() - most
	for s in strays.duplicate():
		if over <= 0:
			break
		if is_instance_valid(s[0]) and not s[0].dead and not watched(main, s[0]):
			s[0].queue_free()
			strays.erase(s)
			over -= 1
			stats["strays_capped"] = int(stats.get("strays_capped", 0)) + 1


## Item 488 (walaby: "when the police is coming down heavy on you there's no choice but to clean up destroyed
## vehicles after a few minutes"): host, each half second. A wrecked vehicle nobody is in, near a wanted player,
## goes once no player sees it, or after wreck_seen_secs in sight (faded). Nobody wanted near: it stays.
func _clear_wrecks(main: Node) -> void:
	var now := _now()
	var wanted: Array = []
	for peer in heat:
		if level_of(peer) >= 1:
			var p: Node3D = main.players.get_node_or_null(str(peer))
			if p != null:
				wanted.append(p.global_position)
	var near := _pileup("wreck_near", 250.0)
	var alive: Dictionary = {}
	for v in get_tree().get_nodes_in_group("vehicles"):
		if not is_instance_valid(v) or not bool(v.get("wrecked")) or v.is_queued_for_deletion():
			continue
		var k: int = v.get_instance_id()
		alive[k] = true
		var first := float(_wrecked_at.get_or_add(k, now))
		if break_wrecks or wanted.is_empty() or int(v.driver_id) != 0 or Array(v.riders).any(func(r): return int(r) != 0) or int(v.fire) == 1 or float(v.fade) > 0.0:
			continue
		var by_wanted := false
		for at: Vector3 in wanted:
			by_wanted = by_wanted or at.distance_to(v.global_position) <= near
		if not by_wanted:
			continue
		var age := now - first
		if age < _pileup("wreck_unseen_after", 5.0):
			continue
		if not _wreck_seen(main, v):
			v.queue_free()
			stats["wrecks_cleared"] = int(stats.get("wrecks_cleared", 0)) + 1
		elif age >= _pileup("wreck_seen_secs", 180.0):
			stats["wrecks_faded"] = int(stats.get("wrecks_faded", 0)) + 1
			if v.has_method("fade_away") and _pileup("wreck_fade", 2.0) > 0.0:
				v.fade_away.rpc(_pileup("wreck_fade", 2.0))
			else:
				v.queue_free()
	for k in _wrecked_at.keys():
		if not alive.has(k):
			_wrecked_at.erase(k)


## Whether any player (host or guest, by their camera's view) could see wreck `v`: within wreck_seen_within
## metres of them, or in their view at any distance. No line of sight is asked for: a wall counts as seen through.
func _wreck_seen(main: Node, v: Node3D) -> bool:
	var near := _pileup("wreck_seen_within", 25.0)
	for p in main.players.get_children():
		var d: float = (p as Node3D).global_position.distance_to(v.global_position)
		if d < near:
			return true
		var lens: Variant = p.get("view_lens")
		if lens is Vector2 and (lens as Vector2).x > 0.0 and ViewCone.sees(p.view_at, p.view_dir, (lens as Vector2).x + ViewCone.SPARE_FOV, (lens as Vector2).y, v.global_position, 3.0):
			return true
	return false


## Item 488: on every machine, while anyone is wanted, a loose part goes parts_fight_secs after it came off
## (its own 25 s otherwise), and no more than parts_most are kept (the oldest go first).
func _clear_parts() -> void:
	var now := _now()
	var seen_now: Dictionary = {}
	var pieces: Array = []
	for piece in get_tree().get_nodes_in_group("debris"):
		if not is_instance_valid(piece) or piece.is_queued_for_deletion():
			continue
		var k: int = piece.get_instance_id()
		seen_now[k] = true
		pieces.append([float(_parts_at.get_or_add(k, now)), piece])
	for k in _parts_at.keys():
		if not seen_now.has(k):
			_parts_at.erase(k)
	if not fight_on or break_parts:
		return
	pieces.sort_custom(func(a, b): return a[0] < b[0])
	var over := pieces.size() - int(_pileup("parts_most", 24.0))
	for e in pieces:
		if over > 0 or now - float(e[0]) >= _pileup("parts_fight_secs", 8.0):
			(e[1] as Node).queue_free()
			over -= 1
			stats["parts_cleared"] = int(stats.get("parts_cleared", 0)) + 1


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


# --- Item 485: rung seven's force. Round the wanted player only, first the clear-out, then the squad. ---
# A ladder row's "clear_out" and "squad" (mods/base/police/response.json, the Stewardship's):
#     "clear_out": {"within": 150, "bolt_within": 60, "bolt_secs": 8}
#         nobody on foot and no traffic is put down within `within` metres of the wanted player
#         (ambient.gd asks cleared()); the street's people within bolt_within run from them for
#         bolt_secs, and the street's people and traffic within `within` are taken off once no
#         player sees them (watched(): stray_unseen, stray_seen_within). Another player's streets
#         are untouched: the zone is round the wanted one only.
#     "squad": {"after": 12, "least": 4, "most": 6, "from": 40, "to": 60, "every": 1.5, "outrun": 90,
#               "apart": 6, "rise": 6, "spots_within": 60, "cue": {"sound": "sounds/lockon.wav", "secs": 1.2, "colour": "#ff2a2a", ...}}
#         `after` seconds into the rung (the clear-out's time), the row's "npc" are put down on foot,
#         by dropship, retrying every configured interval, the row's "units" of them (times the police rule) but at least
#         `least` and at most `most`, `from` to `to` metres off on a pavement no player's camera sees
#         (or sees only through a wall), `apart` metres from a squad-mate and, off the pavements, within `rise` metres of their height (no roofs): never a vehicle. One farther than `outrun` whom no player
#         sees is put down again, near. One that first has a clear line to its quarry within
#         spots_within gives the cue on every machine: its sound at the android and a red light
#         on its head for `secs`. How accurate and how hard to kill they are is the npc's file.
# Made faults (tools/lockdown.gd): --lockdown-break=clear (no clear-out), =seen (put down whether seen or
# not), =cue (no cue).
var clear_zones: Array = []          # [[where, metres]] round each player wanted at a rung with a clear-out (host)
var _squad: Dictionary = {}          # peer -> {since, members: [npc], last, spotted: {id: true}}
var break_squad := ""
var _cue_n := 0
var cues_seen := 0                   # cues shown on this machine (every machine; tools/lockdown.gd)


func _squad_break(what: String) -> bool:
	if break_squad == "":
		break_squad = " "
		for a: String in OS.get_cmdline_user_args():
			if a.begins_with("--lockdown-break="):
				break_squad += a.get_slice("=", 1) + " "
	return break_squad.contains(" " + what + " ")


## Whether a person or a car may not be put down at `at`: it is within a clear-out (ambient.gd asks).
func cleared(at: Vector3) -> bool:
	for z in clear_zones:
		if Vector2(at.x - z[0].x, at.z - z[0].z).length() < float(z[1]):
			return true
	return false


func _contain(main: Node, peer: int, p: Node3D, row: Dictionary, strength: float) -> void:
	var sq: Dictionary = _squad.get(peer, {})
	if sq.is_empty():
		sq = {"since": _now(), "members": [], "last": -1000.0, "spotted": {}, "mechs": [], "next_mech": 0.0}
		_squad[peer] = sq
		stats["clear_outs"] = int(stats.get("clear_outs", 0)) + 1
	var here := p.global_position
	var co: Dictionary = row.get("clear_out", {}) if row.get("clear_out") is Dictionary else {}
	if not co.is_empty() and not _squad_break("clear"):
		var within := float(co.get("within", 150.0))
		clear_zones.append([here, within])
		var amb: Node = Hooks.get_node_or_null("base_ambient")
		if amb != null:
			var bolt := float(co.get("bolt_within", 60.0))
			for w in (amb.walkers as Array).duplicate():
				var n = w["node"]
				if not is_instance_valid(n) or n.dead:
					continue
				var d: float = (n as Node3D).global_position.distance_to(here)
				if d > within:
					continue
				if d < bolt and not w.get("bolted", false):
					w["bolted"] = true
					n.dodge((n as Node3D).global_position - here, float(co.get("bolt_secs", 8.0)))
					stats["bolted"] = int(stats.get("bolted", 0)) + 1
				if not watched(main, n):
					amb.walkers.erase(w)
					n.queue_free()
					stats["cleared_people"] = int(stats.get("cleared_people", 0)) + 1
			for c in (amb.cars as Array).duplicate():
				var v = c["node"]
				if not is_instance_valid(v) or int(v.driver_id) != 0 or v.has_meta("police_unit"):
					continue
				if (v as Node3D).global_position.distance_to(here) <= within and not watched(main, v):
					if c.get("bus") != null:
						c["bus"]._take_away(amb, c)      # (its riders and those boarding go with it)
						stats["cleared_buses"] = int(stats.get("cleared_buses", 0)) + 1
						continue
					amb.cars.erase(c)
					v.queue_free()
					stats["cleared_cars"] = int(stats.get("cleared_cars", 0)) + 1
	var spec: Dictionary = row["squad"]
	# Roofs have their own landing surface. The map height is bare terrain.
	sq.roof = here.y - main.city.height(here.x, here.z) > 2.5 and _on_roof(main, p, here)
	_orbital(main, peer, here, sq, spec)
	if _now() - float(sq["since"]) < float(spec.get("after", 12.0)):
		return
	# Keep a slot while closing or firing. A stranded survivor cannot hold it forever.
	var active := {}
	for o in sq["members"].duplicate():
		if not is_instance_valid(o) or o.dead:
			sq["members"].erase(o)
			continue
		var id: int = o.get_instance_id()
		var d: float = o.global_position.distance_to(here)
		var last: Dictionary = sq.get("progress", {}).get(id, {})
		if last.is_empty() or (_able(o) and not o.downed and (o.shots > last.shots or d < last.d - spec.progress)):
			last = {"time": _now(), "shots": o.shots, "d": d}
		if d > spec.outrun or _now() - last.time >= spec.stalled:
			sq["members"].erase(o)
			o.hold_fire = true
			if watched(main, o):
				strays.append([o, _now() + 30.0])
			else:
				o.queue_free()
			stats["squad_again"] = int(stats.get("squad_again", 0)) + 1
		else:
			active[id] = last
	sq["progress"] = active
	for id in sq.spotted.keys():
		if not active.has(id):
			sq.spotted.erase(id)
	for o: Node3D in sq["members"]:
		o.hold_fire = false
		o.go_after(peer, 5.0)
		var id := o.get_instance_id()
		if not sq["spotted"].has(id) and o.global_position.distance_to(here) < float(spec.get("spots_within", 60.0)) and _line(o, p):
			sq["spotted"][id] = true
			stats["spotted"] = int(stats.get("spotted", 0)) + 1
			if not _squad_break("cue"):
				_cue_n += 1
				Net.share("lockon", {"n": _cue_n, "at": o.global_position, "path": str(o.get_path()), "peer": peer})
	var want := clampi(int(ceil(float(row.get("units", 4)) * strength)), int(spec.get("least", 4)), int(spec.get("most", 6)))
	stats["squad_want"] = want
	var drop: Dictionary = spec.drop
	if not sq.has("flight"):
		if sq.members.size() >= want or _now() - sq.last < spec.every:
			return
		sq.last = _now()
		var site = _squad_spot(main, here, spec, sq.roof)
		if site != null:
			_phase(sq, "approach", site, here)
		return
	var flight: Dictionary = sq.flight
	if _now() - flight.start < drop[flight.phase]:
		return
	match flight.phase:
		"approach":
			# Check again at release. A moving quarry may have left the landing ring.
			var at: Vector3 = flight.at
			var shift := here - (flight.target as Vector3)
			if shift.length() > spec.outrun or (sq.roof and shift.length() > spec.drop.radius):
				_phase(sq, "exit", at, here)
				return
			if shift.length() > 0.1:
				at = at + shift if sq.roof else main.ground(Vector3(at.x + shift.x, 0, at.z + shift.z)) + Vector3.UP * 0.95
			var points := []
			for i in range(7):
				if sq.members.size() >= want:
					break
				var q := at
				if i > 0:
					q += Vector3.RIGHT.rotated(Vector3.UP, i * TAU / 6) * float(drop.radius)
				var ground = _landing(main, here, spec, q, sq.roof)
				if ground != null:
					var before: int = sq.members.size()
					_squad_put(main, peer, row, ground, here)
					if sq.members.size() > before:
						points.append(ground)
			_phase(sq, "hover", at, here, points)
		"hover":
			_phase(sq, "exit", flight.at, here)
		"exit":
			sq.erase("flight")
			_publish_ships()


func _phase(sq: Dictionary, phase: String, at: Vector3, here: Vector3, points := []) -> void:
	sq.flight = {"phase": phase, "at": at, "target": here, "start": _now(), "points": points}
	_publish_ships()


func _publish_ships() -> void:
	var flights := {}
	for peer in _squad:
		if _squad[peer].has("flight"):
			flights[peer] = _squad[peer].flight
	Net.share("dropships", flights)


# Per-target teleport cycles. Only the host releases NPCs.
var ships := {}


func _sync_ships(flights: Dictionary) -> void:
	for peer in ships.keys():
		if not flights.has(peer):
			ships[peer].root.queue_free()
			ships.erase(peer)
	for peer in flights:
		var f: Dictionary = flights[peer]
		if ships.has(peer) and ships[peer].start == f.start and ships[peer].phase == f.phase:
			continue
		var root: Node3D = ships.get(peer, {}).get("root")
		if not is_instance_valid(root):
			root = Node3D.new()
			get_tree().current_scene.world.add_child(root)
		ships[peer] = f.duplicate()
		ships[peer].root = root
		root.global_position = f.at
		ships[peer].elapsed = 0.0
		stats[f.phase] = int(stats.get(f.phase, 0)) + 1
		var first := true
		for point in f.get("points", []):
			if is_instance_valid(carrier):
				carrier.burst(point - Vector3.UP * .9, false, first)
			first = false


func _fly_ships(delta: float) -> void:
	for f in ships.values():
		f.elapsed += delta


# The carrier is shared by all clients. One pursuit owns the two heavy slots.
const Carrier := preload("res://mods/base/police/carrier.gd")
var carrier: Node3D
var _carrier_peer := 0
var _carrier_update := 0.0


func _sync_carrier(value: Dictionary) -> void:
	if is_instance_valid(carrier) and carrier.peer != int(value.get("peer", 0)):
		carrier.queue_free()
		carrier = null
	if value.is_empty():
		return
	if not is_instance_valid(carrier):
		carrier = Carrier.new()
		get_tree().current_scene.world.add_child(carrier)
		carrier.setup(row_of(7).squad.carrier, value)
	carrier.heavy = value.heavy
	carrier.elapsed = maxf(carrier.elapsed, value.age)


func _orbital(main: Node, peer: int, here: Vector3, sq: Dictionary, spec: Dictionary) -> void:
	if not spec.has("carrier") or (_carrier_peer != 0 and _carrier_peer != peer):
		return
	var cfg: Dictionary = spec.carrier
	var age := _now() - float(sq.since)
	var heavy := age >= maxf(cfg.heavy_after, cfg.descend)
	if _carrier_peer == 0 or _now() >= _carrier_update or heavy != sq.get("heavy", false):
		_carrier_peer = peer
		_carrier_update = _now() + 3.0
		sq.heavy = heavy
		Net.share("steward_carrier", {"peer": peer, "at": here, "age": age, "heavy": heavy})
	if not heavy or not is_instance_valid(carrier) or carrier.opening < .99:
		return
	for o in sq.mechs.duplicate():
		if not is_instance_valid(o) or o.dead:
			sq.mechs.erase(o)
			continue
		if o.has_meta("drop_floor"):
			var floor_y := float(o.get_meta("drop_floor"))
			if o.global_position.y > floor_y + 2.0 and _now() - float(o.get_meta("launched")) < 8.0:
				continue
			o.remove_meta("drop_floor")
			o.continuous_cd = false
			o._up_grace = .2
			if absf(o.global_position.y - floor_y - 1.6) > 1.8:
				sq.mechs.erase(o)
				o.queue_free()
				continue
			stats["heavy_landed"] = int(stats.get("heavy_landed", 0)) + 1
			Net.share("steward_land", {"at": o.global_position - Vector3.UP * 1.53})
			Net.share("steward_land", {})
		var distance: float = o.global_position.distance_to(here)
		if o.shots > o.get_meta("shots") or distance < float(o.get_meta("distance")) - spec.progress:
			o.set_meta("advanced", _now())
			o.set_meta("distance", distance)
			o.set_meta("shots", o.shots)
		if distance > spec.outrun or _now() - float(o.get_meta("advanced")) > spec.stalled:
			sq.mechs.erase(o)
			o.hold_fire = true
			o.queue_free()
			continue
		o.hold_fire = false
		o.go_after(peer, 5.0)
	if sq.mechs.size() >= int(cfg.limit) or _now() < sq.next_mech:
		return
	sq.next_mech = _now() + spec.every
	# Drop through the open bay. Check the whole shaft and room for both shoulders.
	for attempt in 12:
		var offset := Vector3.RIGHT.rotated(Vector3.UP, randf() * TAU) * (randf_range(7, 19) if sq.roof else randf_range(19, 27))
		var at := main.ground(Vector3(here.x + offset.x, 0, here.z + offset.z)) as Vector3
		if sq.roof:
			var roof = _roof_floor(main, here, at, spec)
			if roof == null:
				continue
			at = roof
		elif absf(at.y - here.y) > spec.rise or main.city.water_depth_at(at) > 0:
			continue
		var release := Vector3(at.x, carrier.global_position.y - 21.0, at.z)
		var local := carrier.to_local(release)
		if absf(local.x) > 38 or absf(local.z) > 60:
			continue
		var clear := true
		var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
		for side in [Vector3.ZERO, Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.FORWARD]:
			var ray := PhysicsRayQueryParameters3D.create(release + side, at + side - Vector3.UP)
			var hit := space.intersect_ray(ray)
			if hit.is_empty() or hit.normal.y < .8 or absf(hit.position.y - at.y) > .55:
				clear = false
				break
		if not clear:
			continue
		var xf := Transform3D(Basis.looking_at(offset.normalized(), Vector3.UP), release)
		var o: Node = main.spawn_entity({"id": cfg.mech, "xform": xf, "transient": true,
			"fighter": true, "armed": true, "pick": randi() % 100000})
		if o == null:
			return
		o.set_meta("police_unit", true)
		o.set_meta("squad", peer)
		o.set_meta("drop_floor", at.y)
		o.set_meta("launched", _now())
		o.set_meta("advanced", _now())
		o.set_meta("distance", INF)
		o.set_meta("shots", 0)
		o.hold_fire = true
		o.continuous_cd = true
		# The slope can turn the landing velocity sideways. Use the standing
		# recovery guard through touchdown so it isn't counted as a car strike.
		o._up_grace = 8.0
		o.linear_velocity = Vector3.DOWN * float(cfg.launch_speed)
		sq.mechs.append(o)
		sq.next_mech = _now() + cfg.heavy_every
		stats["heavy_launched"] = int(stats.get("heavy_launched", 0)) + 1
		return


func _squad_put(main: Node, peer: int, row: Dictionary, at: Vector3, here: Vector3) -> void:
	var toward := here - at
	toward.y = 0.0
	var facing := Basis.looking_at(-toward.normalized(), Vector3.UP) if toward.length() > 0.1 else Basis()
	var o: Node = main.spawn_entity({"id": str(row.get("npc", "base:android_officer")), "xform": Transform3D(facing, at + Vector3.UP * float(row.squad.drop.release)),
		"transient": true, "fighter": true, "armed": true, "pick": randi() % 100000})
	if o == null:
		return
	o.set_meta("police_unit", true)
	o.set_meta("squad", peer)
	o.hold_fire = false
	o.go_after(peer, 5.0)
	_squad[peer]["members"].append(o)
	stats["squad_put"] = int(stats.get("squad_put", 0)) + 1
	var log: Array = stats.get("squad_puts", [])
	log.append({"d": Vector2(at.x - here.x, at.z - here.z).length(), "seen": _spot_seen(main, at), "rise": at.y - 0.95 - here.y})
	stats["squad_puts"] = log.slice(-24)


## A place `from` to `to` metres off on a pavement that no player sees, or null. (Pavements are out
## of doors and walkable; "seen" is in a player's camera with a clear line, so round a corner is not.)
func _squad_spot(main: Node, here: Vector3, spec: Dictionary, roof := false):
	if roof:
		# The teleport effect announces the arrival. There may be no unseen
		# pavement anywhere on this storey, so seek room on the roof itself.
		var start := randf() * TAU
		for i in 24:
			var offset := Vector3.RIGHT.rotated(Vector3.UP, start + i * TAU / 8) * (18 - 6 * floori(i / 8.0))
			var site = _landing(main, here, spec, here + offset, true)
			if site != null:
				return site
		return null
	var lo := float(spec.get("from", 40.0))
	var hi := float(spec.get("to", 60.0))
	var city = main.get("city")
	var near: Array = []
	if city != null and city.has_method("pavement_loops"):
		for loop: Array in city.pavement_loops():
			for i in loop.size():
				var a: Vector3 = loop[i]
				var b: Vector3 = loop[(i + 1) % loop.size()]
				for t in [0.0, 0.5]:
					var q: Vector3 = a.lerp(b, t)
					var d := Vector2(q.x - here.x, q.z - here.z).length()
					if d >= lo and d <= hi:
						near.append(q)
	near.shuffle()
	var ring: Array = []          # (and, after the pavements, the open ground round them)
	for i in 16:
		var ang := randf() * TAU
		var r := randf_range(lo, hi)
		ring.append(here + Vector3(cos(ang) * r, 0.0, sin(ang) * r))
	for q in near.slice(0, 40) + ring:
		var at = _landing(main, here, spec, q)
		if at != null:
			return at
	return null


func _on_roof(main: Node, p: Node3D, here: Vector3) -> bool:
	var ray := PhysicsRayQueryParameters3D.create(here + Vector3.UP * .5, here - Vector3.UP * 2)
	ray.exclude = [p.get_rid()]
	var hit: Dictionary = main.get_world_3d().direct_space_state.intersect_ray(ray)
	return not hit.is_empty() and hit.collider is StaticBody3D and hit.normal.y >= .8


func _roof_floor(main: Node, here: Vector3, q: Vector3, spec: Dictionary):
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var point := Vector3(q.x, here.y, q.z)
	var floor_at: Vector3
	for side in [Vector3.ZERO, Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.FORWARD]:
		var probe: Vector3 = point + side * .6
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(probe + Vector3.UP * spec.drop.altitude, probe - Vector3.UP * 2))
		if hit.is_empty() or not hit.collider is StaticBody3D or hit.normal.y < .8 or absf(hit.position.y - here.y) > 1.5:
			return null
		if side == Vector3.ZERO:
			floor_at = hit.position
		elif absf(hit.position.y - floor_at.y) > .35:
			return null
	# Do not put an officer behind a taller parapet or on the far side of a plant room.
	var line := PhysicsRayQueryParameters3D.create(floor_at + Vector3.UP * 1.45, here + Vector3.UP)
	var obstruction := space.intersect_ray(line)
	if not obstruction.is_empty() and obstruction.collider is StaticBody3D:
		return null
	return floor_at


func _landing(main: Node, here: Vector3, spec: Dictionary, q: Vector3, roof := false):
	var d := Vector2(q.x - here.x, q.z - here.z).length()
	if d < (spec.apart if roof else spec.from) or d > (spec.drop.radius * 4 if roof else spec.to):
		return null
	for sq in _squad.values():
		for o in sq.members:
			if is_instance_valid(o) and Vector2(o.global_position.x - q.x, o.global_position.z - q.z).length() < spec.apart:
				return null
	if roof:
		var top = _roof_floor(main, here, q, spec)
		return null if top == null else top + Vector3.UP * .95
	# ground adds terrain height to the supplied offset, including in the uplands.
	var floor_at: Vector3 = main.ground(Vector3(q.x, here.y + 2 if _squad_break("height") else 0, q.z))
	if absf(floor_at.y - here.y) > spec.rise or main.city.water_depth_at(floor_at) > 0:
		return null
	var at := floor_at + Vector3.UP * 0.95
	if not _squad_break("seen") and _spot_seen(main, at):
		return null
	var space: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3.UP * spec.drop.altitude, floor_at - Vector3.UP))
	if hit.is_empty() or hit.normal.y < 0.8 or absf(hit.position.y - floor_at.y) > 0.5:
		return null
	return hit.position + Vector3.UP * 0.95


## Whether any player sees `at`: in their camera's view with nothing in the way, or within stray_unseen.
func _spot_seen(main: Node, at: Vector3) -> bool:
	for p in main.players.get_children():
		if (p as Node3D).global_position.distance_to(at) < float(response.get("stray_unseen", 30.0)):
			return true
		var lens: Variant = p.get("view_lens")
		if not (lens is Vector2) or (lens as Vector2).x <= 0.0:
			continue
		if ViewCone.sees(p.view_at, p.view_dir, (lens as Vector2).x + ViewCone.SPARE_FOV, (lens as Vector2).y, at, 1.0):
			var skip: Array = []
			for n in [p, _car_of(p)]:
				if n is CollisionObject3D and is_instance_valid(n):
					skip.append(n.get_rid())
			var hit := (p as Node3D).get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p.view_at, at + Vector3.UP * 0.6, 0xFFFFFFFF, skip))
			if hit.is_empty() or (hit.collider is Node and (hit.collider as Node).has_meta("police_unit")):
				return true
	return false


## A clear line from officer `o`'s eyes to player `p`.
func _line(o: Node3D, p: Node3D) -> bool:
	var skip: Array = [o.get_rid()]
	for n in [p, _car_of(p)]:
		if n is CollisionObject3D and is_instance_valid(n):
			skip.append(n.get_rid())
	var hit := o.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o.global_position + Vector3.UP * 0.7, p.global_position + Vector3.UP, 0xFFFFFFFF, skip))
	return hit.is_empty() or (hit.collider is Node and (hit.collider as Node).has_meta("police_unit"))


## Their quarry is off the rung (dead, gone, cooled): the squad hold fire and are strays, cleared unseen.
func _squad_off(peer) -> void:
	var sq: Dictionary = _squad.get(peer, {})
	_squad.erase(peer)
	if _carrier_peer == peer:
		_carrier_peer = 0
		Net.share("steward_carrier", {})
	for o in sq.get("mechs", []):
		if is_instance_valid(o) and not o.dead:
			o.hold_fire = true
			o.queue_free()
	if sq.has("flight"):
		_publish_ships()
	for o in sq.get("members", []):
		if is_instance_valid(o) and not o.dead:
			o.hold_fire = true
			strays.append([o, _now() + 30.0])


## The lock-on cue, on every machine: the sound at the android and a red light on its head.
func _cue(value) -> void:
	if not (value is Dictionary):
		return
	var spec: Dictionary = {}
	for r in response["ladder"]:
		if r is Dictionary and r.get("squad") is Dictionary and r["squad"].get("cue") is Dictionary:
			spec = r["squad"]["cue"]
	cues_seen += 1
	var main := get_tree().current_scene
	if main == null:
		return
	var holder := get_tree().root.get_node_or_null(str(value.get("path", ""))) as Node3D
	var at: Vector3 = value.get("at", Vector3.ZERO)
	var light := OmniLight3D.new()
	light.light_color = Color(str(spec.get("colour", "#ff2a2a")))
	light.light_energy = float(spec.get("light", 3.0))
	light.omni_range = float(spec.get("light_range", 3.0))
	var sound := AudioStreamPlayer3D.new()
	sound.stream = Mods.sound(Mods.dir_of("base").path_join(str(spec.get("sound", "sounds/lockon.wav"))))
	sound.unit_size = float(spec.get("loudness", 18.0))
	sound.max_distance = 200.0
	sound.bus = "Effects"
	if holder != null:
		holder.add_child(light)
		holder.add_child(sound)
		light.position = Vector3.UP * 0.9
	else:
		main.add_child(light)
		main.add_child(sound)
		light.global_position = at + Vector3.UP * 0.9
		sound.global_position = at
	if sound.stream != null:
		sound.finished.connect(sound.queue_free)
		sound.play()
	else:
		sound.queue_free()
	var out := Timer.new()          # (the light's own: gone with it if the android goes first)
	out.one_shot = true
	out.wait_time = float(spec.get("secs", 1.2))
	out.timeout.connect(light.queue_free)
	light.add_child(out)
	out.start()
