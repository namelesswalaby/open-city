extends Node
## Autoload "Hooks". The event system that script mods plug into.
##
## A script mod is any .gd file in a mod's scripts/ folder. It extends Node, and
## in _ready() it listens for events:
##
##     func _ready():
##         Hooks.on("player_joined", func(info): print("hello ", info.id))
##
## Events are raised on the host unless noted. Each passes one Dictionary.
##   world_opened    {map, save}  after reading a world, before the host takes its mark
##   new_resident    {id, record}  once, before the mark's first joined signal
##   player_joined   {id, player}
##   player_left     {id}
##   entity_spawned  {entity, def, by}      by = peer id, 0 for the map itself
##   entity_removed  {entity, by}
##   prop_grabbed    {entity, by}
##   prop_released   {entity, by, frozen}
##   prop_broken     {entity, cause}
##   bell_rung       {at, place, seconds}   a shut shop's lock was broken and its bell rings (host; core/hours_keeper.gd)
##   break_in        {by, place, trade, at} raised at once and every 2 s while that bell rings (host; crimes/break_in.json)
##   thing_broken    {key, id, at, by}   a street thing that "breaks" (a wooden fence) was broken, or a car knocked one loose (a sign; host; core/street_piece.gd, core/knock.gd)
##   metro_announce  {line, station, leg, what}   a platform's announcement: what "arrive", "doors" or "closing" (every machine, from the trains' clock; core/metro_voice.gd)
##   vehicle_entered {vehicle, driver}
##   vehicle_exited  {vehicle, driver}
##   weapon_fired    {by, weapon, hits, from, move}     move: which of a hand weapon's moves ("c0", "running", "ground"; "" for none)
##   explosion       {at, radius, by, weapon, hurt}     a burst (a launcher's shell, or combat.explode from a mod); hurt: how many things
##   player_hurt     {id, by, amount, health}
##   player_killed   {id, by, weapon}
##   player_respawned {id}
##   player_comes_back {id, why, at}   where should this player come back? (host; why: "join", "died" or "busted").
##                                 Set info.at to a Vector3 to answer; leave it null for a home or the map's spawn
##                                 (main.come_back_at). Asked before the player is moved, so the answer is used at once.
##   npc_hurt        {entity, by, amount}
##   npc_killed      {entity, by}
##   limb_severed    {part, by, and entity (a pedestrian) or id (a player)}
##   vehicle_crashed {vehicle, speed, damage, side, by}     a knock hard enough to do damage
##   vehicle_part_lost {vehicle, part, by}
##   cell_loaded / cell_unloaded   {cell}   a block's ground and buildings were built / taken down (every machine)
##   cell_woke / cell_slept        {cell}   a block's things were brought out / put away (host)
##   vehicle_wrecked {vehicle, by}
##   vehicle_exploded {vehicle, by}         a wreck that was burning has burst (core/vehicle.gd "burn")
##   driver_put_out  {vehicle, driver, by}  a player took a car the game was driving; driver is the person now on the road
##   vehicle_crash_heard {vehicle, strength, sound}   a crash sound was played: strength in m/s, sound 0 = the lightest (every machine)
##   npc_angry {entity, at}        someone a player punched is going after them (host); npc_struck {entity, at, hits} each blow they throw
##   person_remembered {who}       somebody something happened to has a record now (host; mods/base/scripts/people.gd)
##   person_moved_in {who, cell, slot, after}   a stranger has a dead resident's place (host)
##   person_card {path, card}      the host's answer to "who is that" has arrived (the machine that asked; core/person_card.gd)
##   waypoint_set {pos} / waypoint_cleared {reached}   the local player's waypoint on the map (this machine only)
##   hurt_felt {amount, from, known, quiet, side}      this machine's own player was hurt (this machine only; see core/hurt_view.gd)
##   player_stance {id, stance}    a player's stance changed: "climb", "vault", "swim", "dive", "crouch", "fall", "land", or "" = back on foot, as seen on this machine (every machine)
##   player_blocked {id, by, amount, took}  a player's guard took the worst of a blow: it would have cost amount, it cost took (host only)
##   player_locked_on {id, target}          a player's guard turned to face someone (target: a node, or null when it lets go); their own machine
##   player_fell {id, speed, harm, health}  the host took health from a player for a hard landing (host only; core/combat.gd)
##   player_landed {id, speed}            a player landed hard enough to stagger (that player's own machine; core/player.gd)
##   player_winded {id, winded}           a player ran out of stamina, or got enough back to run again (their own machine)
##   player_drowning {id, health}         the host took health from a player out of breath under water (host only; core/combat.gd)
##   view_under_water {under}             this machine's camera went under the water, or came out (core/water_view.gd)
##   player_lifted {id}            this machine's own player was found under the ground and put back on it (this machine only)
##   player_climbed {id, height, vault}   this machine's own player finished a climb (this machine only; see core/player.gd)
##   hit_seen {id, entity, amount, from, known, flinched, voiced}   someone was hit: a player (id) or anyone else (entity), shown on this
##                                 machine as a flinch and a sound (every machine; see _struck in core/combat.gd)
##   photo_mode {active}           this machine went into photo mode, or out of it (this machine only; core/photo_mode.gd)
##   bank_alarm      {branch, peer, at}   (host; core/bank_branches.gd)
##   board_freed     {entity, by, kind}   (host; core/prop.gd)
##   board_taken     {entity, by}   (host; core/prop.gd)
##   body_reported   {entity, body, by, by_who}   (host; core/npc.gd)
##   bus_stopped     {vehicle, stop, boarded, left}   (host; mods/base/scripts/buses.gd)
##   crime_committed {by, crime, heat}   (host; mods/base/scripts/police.gd; crime is the record from crimes/*.json)
##   crowd_called    {entity, by, at, incident_us}   (host; core/npc.gd)
##   driver_enraged  {vehicle, at, temper}   (host; mods/base/scripts/ambient.gd)
##   hands_forced    {id, seconds, why}   (host; core/combat.gd)
##   harm_recorded   {NOT KNOWN}   (machine NOT KNOWN; core/harm_recorder.gd)
##   heat_changed    {levels}   (host; mods/base/scripts/police.gd)
##   metro_spoken    {line, key, found, where}   (machine NOT KNOWN; core/metro_voice.gd)
##   mode_ended      {id}   (host; core/modes.gd)
##   mode_started    {id}   (host; core/modes.gd)
##   npc_answered    {entity, by, answer}   (host; core/npc.gd)
##   npc_arson       {entity, vehicle}   (host; core/npc.gd)
##   npc_barked      {entity, event, line}   (host; core/barks.gd)
##   npc_blocked     {entity, by, amount, took}   (host; core/npc.gd)
##   npc_break       {entity, do, tier, at}   (host; core/npc.gd)
##   npc_break_done  {entity, do}   (host; core/npc.gd)
##   npc_bumped      {entity, by, at}   (host; core/npc.gd)
##   npc_downed      {entity, by}   (host; core/npc.gd)
##   npc_fired       {entity, at, hits}   (host; core/npc.gd)
##   npc_helped_up   {entity, by}   (host; core/npc.gd)
##   npc_knocked     {entity, by}   (host; core/npc.gd)
##   npc_listening   {entity, at}   (host; mods/base/scripts/guitar.gd)
##   npc_nudged      {entity, by}   (host; core/npc.gd)
##   npc_rogue       {entity, at}   (host; core/npc.gd)
##   npc_sat         {entity, seat}   (host; core/npc.gd)
##   npc_scared      {entity, from}   (host; core/npc.gd)
##   npc_shoved      {entity, at}   (host; core/npc.gd)
##   npc_smash       {entity, vehicle}   (host; core/npc.gd)
##   npc_stood       {entity, seat, why}   (host; core/npc.gd)
##   npc_thought     {entity, thought, value}   (host; core/mood.gd)
##   npc_watching    {entity, at, by}   (host; core/npc.gd)
##   npc_word        {entity, at, line}   (host; core/npc.gd)
##   offer_taken     {verb, thing}   (host; core/offers.gd)
##   officer_called_backup {entity, by, level}   (host; mods/base/scripts/police.gd)
##   officer_killed  {entity, by}   (host; mods/base/scripts/police.gd)
##   officer_routed  {entity, about, by, by_who, from, calls}   (host; core/npc.gd)
##   perimeter_beam  {vehicle, kind, by}   (host; mods/base/scripts/perimeter.gd)
##   perimeter_rush  {peer, npcs}   (host; mods/base/scripts/perimeter.gd)
##   perimeter_spiked {vehicle, by}   (host; mods/base/scripts/perimeter.gd)
##   perimeter_warned {in}   (host; mods/base/scripts/perimeter.gd)
##   person_errand   {entity, name, step, at}   (host; core/street_errand.gd; some raises leave keys out)
##   person_knew     {entity, by, do}   (host; mods/base/scripts/people.gd)
##   person_noticed  {entity, event, do, by}   (host; core/notice.gd)
##   person_reacted  {entity, event, do, by, by_who, about, knows, body}   (host; core/npc.gd; some raises leave keys out)
##   person_talked   {entity, peer, line, declined}   (host; mods/base/scripts/talk.gd)
##   player_aiming   {id, aiming}   (machine NOT KNOWN; core/player.gd)
##   player_bailed   {id, speed, harm, kind}   (host; core/prop.gd)
##   player_busted   {id}   (host; core/main.gd, mods/base/scripts/police.gd)
##   player_dismounted {id, prop, bail, kind}   (machine NOT KNOWN; core/player.gd; some raises leave keys out)
##   player_downed   {id, by}   (host; core/combat.gd)
##   player_grind    {id, at}   (machine NOT KNOWN; core/player.gd)
##   player_hands    {id, armed}   (machine NOT KNOWN; core/player.gd)
##   player_helped_up {id, by}   (host; core/combat.gd)
##   player_knocked_down {id, v}   (machine NOT KNOWN; core/player.gd)
##   player_mounted  {id, prop}   (machine NOT KNOWN; core/player.gd)
##   player_run_over {id, by, vehicle, speed}   (host; core/combat.gd)
##   player_sat      {id, seat}   (machine NOT KNOWN; core/player.gd)
##   player_stood    {id, seat, dead}   (machine NOT KNOWN; core/player.gd; some raises leave keys out)
##   player_teleported {id, to}   (host; core/main.gd)
##   player_told     {text}   (host; core/main.gd)
##   police_car_stolen {vehicle, by}   (host; core/vehicle.gd)
##   police_chase    {kind, quarry, vehicle}   (host; mods/base/scripts/chases.gd)
##   police_chase_ended {kind, how, quarry, vehicle}   (host; mods/base/scripts/chases.gd)
##   police_dismounted {vehicle, crew}   (host; mods/base/scripts/police.gd)
##   police_roadblock {id, at, cars}   (host; mods/base/scripts/police.gd)
##   props_unwelded  {entity, by}   (host; core/main.gd)
##   props_welded    {a, b, by}   (host; core/main.gd)
##   purse_told      {text}   (machine NOT KNOWN; core/purse_loss.gd)
##   radio_tuned     {vehicle, station, by}   (host; core/radio.gd)
##   rider_thrown    {vehicle, id, speed}   (host; core/vehicle.gd)
##   rule_changed    {id, value}   (machine NOT KNOWN; core/rules.gd)
##   seat_knocked_loose {seat, vehicle, speed}   (host; core/seats.gd)
##   staff_trespass  {by, line}   (machine NOT KNOWN; core/staff_line.gd; the name is the staff line's "event" in its data, this is its default)
##   tank_fired      {vehicle, by, at}   (host; core/vehicle.gd)
##   trespass        {by, place, trade}   (host; core/hours_keeper.gd)
##   vehicle_boarded {vehicle, rider, seat}   (host; core/vehicle.gd)
##   vehicle_flamed  {vehicle, by}   (host; core/vehicle.gd)
##   vehicle_flooded {vehicle, driver}   (host; core/vehicle.gd)
##   vehicle_hosed   {vehicle, by}   (host; core/vehicle.gd)
##   vehicle_left    {vehicle, rider, seat}   (host; core/vehicle.gd)
##   vehicle_roof_fire {vehicle}   (host; core/vehicle.gd)
##   vehicle_stolen  {vehicle, by}   (host; mods/base/scripts/ambient.gd, mods/base/scripts/police.gd)
##   view_under_land {under}   (this machine only; core/metro_sound.gd)
##   window_broken   {at}   (machine NOT KNOWN; core/windows.gd)
##   wound           {id, entity, part, kind, at, weapon}   (host; core/combat.gd)

## Persistent listeners reconnect here before the new game starts.
signal listeners_cleared

var _listeners: Dictionary = {}
var counts: Dictionary = {}      # how many times each event has fired, for tests


func _ready() -> void:
	_start_scripts()


## Throw away every mod script and every listener, and start the scripts again, as at
## the start of the program (main.leave_to_title). A script's state belongs to one game.
func restart() -> void:
	for child in get_children():
		remove_child(child)
		child.queue_free()
	_listeners.clear()
	counts.clear()
	listeners_cleared.emit()
	_start_scripts()


func _start_scripts() -> void:
	for mod in Mods.mods:
		var dir: String = str(mod["dir"]).path_join("scripts")
		if not DirAccess.dir_exists_absolute(dir):
			continue
		var files: Array = Array(DirAccess.get_files_at(dir))
		files.sort()
		for f in files:
			if f.get_extension() != "gd":
				continue
			var script = load(dir.path_join(f))
			if script == null or not script.can_instantiate():
				Mods.refuse(str(mod["id"]), "scripts/" + f, "the script did not load (a mistake in it), so it does not run")
				continue
			var node = script.new()
			if not node is Node:
				Mods.refuse(str(mod["id"]), "scripts/" + f, "a script must extend Node")
				continue
			node.name = "%s_%s" % [mod["id"], f.get_basename()]
			add_child(node)


## Listen: call fn(info) each time `event` is raised (the events are listed above). One listener per call; add as many as you like.
func on(event: String, fn: Callable) -> void:
	if not _listeners.has(event):
		_listeners[event] = []
	_listeners[event].append(fn)


## Raise `event` with one Dictionary, `info`: every listener of that name is called with it, in the order they were added.
func emit(event: String, info: Dictionary = {}) -> void:
	counts[event] = int(counts.get(event, 0)) + 1
	var fns: Array = _listeners.get(event, [])
	for fn in fns.duplicate():
		if fn.is_valid():
			fn.call(info)
		else:
			fns.erase(fn)    # its owner (e.g. a finished game mode) is gone
