# Script mods: every event and call you can rely on

*Written by `python3 tools/script_docs.py --write` from the comments in the code. Do not edit by hand: change the comment in `core/hooks.gd` (events) or above the function in `core/` (calls) and write the page again. `python3 tools/script_docs.py` fails when an event is raised in the code and not here, or the other way round, or this page is out of date.*

A script mod is any `.gd` file in a mod's `scripts/` folder. It extends Node, and in `_ready()` it listens: `Hooks.on("player_joined", func(info): ...)`. A script that does not load, or does not extend Node, is refused in one line with its reason and the game goes on; `python3 tools/mod_scripts.py mods/<yours>` lists each refusal. Nothing here is a fence: a script may call anything in the game. What is on this page is what the game's own scripts rely on, and what has a written comment.

## Events

Each passes one Dictionary, `info`. "Machine" says where it is raised: the host (the machine that runs the world), every machine, or one machine (the player's own). A key listed as `{a, b}` is in `info`.

### `bank_alarm`

- Passes: `{branch, peer, at}`
- Machine: host
- Note: (host; core/bank_branches.gd)
- Raised in: `core/bank_branches.gd`

```gdscript
func _ready() -> void:
	Hooks.on("bank_alarm", func(info): print(info.get("branch")))
```

### `bell_rung`

- Passes: `{at, place, seconds}`
- Machine: host
- Note: a shut shop's lock was broken and its bell rings (host; core/hours_keeper.gd)
- Raised in: `core/hours_keeper.gd`

```gdscript
func _ready() -> void:
	Hooks.on("bell_rung", func(info): print(info.get("at")))
```

### `board_freed`

- Passes: `{entity, by, kind}`
- Machine: host
- Note: (host; core/prop.gd)
- Raised in: `core/prop.gd`

```gdscript
func _ready() -> void:
	Hooks.on("board_freed", func(info): print(info.get("entity")))
```

### `board_taken`

- Passes: `{entity, by}`
- Machine: host
- Note: (host; core/prop.gd)
- Raised in: `core/prop.gd`

```gdscript
func _ready() -> void:
	Hooks.on("board_taken", func(info): print(info.get("entity")))
```

### `body_reported`

- Passes: `{entity, body, by, by_who}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("body_reported", func(info): print(info.get("entity")))
```

### `break_in`

- Passes: `{by, place, trade, at}`
- Machine: host
- Note: raised at once and every 2 s while that bell rings (host; crimes/break_in.json)
- Raised in: `core/hours_keeper.gd`

```gdscript
func _ready() -> void:
	Hooks.on("break_in", func(info): print(info.get("by")))
```

### `bus_stopped`

- Passes: `{vehicle, stop, boarded, left}`
- Machine: host
- Note: (host; mods/base/scripts/buses.gd)
- Raised in: `mods/base/scripts/buses.gd`

```gdscript
func _ready() -> void:
	Hooks.on("bus_stopped", func(info): print(info.get("vehicle")))
```

### `cell_loaded`

- Passes: `{cell}`
- Machine: every machine
- Note: a block's ground and buildings were built / taken down (every machine)
- Raised in: `core/city.gd`

```gdscript
func _ready() -> void:
	Hooks.on("cell_loaded", func(info): print(info.get("cell")))
```

### `cell_slept`

- Passes: `{cell}`
- Machine: host
- Note: a block's things were brought out / put away (host)
- Raised in: `core/city.gd`

```gdscript
func _ready() -> void:
	Hooks.on("cell_slept", func(info): print(info.get("cell")))
```

### `cell_unloaded`

- Passes: `{cell}`
- Machine: every machine
- Note: a block's ground and buildings were built / taken down (every machine)
- Raised in: `core/city.gd`

```gdscript
func _ready() -> void:
	Hooks.on("cell_unloaded", func(info): print(info.get("cell")))
```

### `cell_woke`

- Passes: `{cell}`
- Machine: host
- Note: a block's things were brought out / put away (host)
- Raised in: `core/city.gd`

```gdscript
func _ready() -> void:
	Hooks.on("cell_woke", func(info): print(info.get("cell")))
```

### `crime_committed`

- Passes: `{by, crime, heat}`
- Machine: host
- Note: (host; mods/base/scripts/police.gd; crime is the record from crimes/*.json)
- Raised in: `mods/base/scripts/police.gd`

```gdscript
func _ready() -> void:
	Hooks.on("crime_committed", func(info): print(info.get("by")))
```

### `crowd_called`

- Passes: `{entity, by, at, incident_us}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("crowd_called", func(info): print(info.get("entity")))
```

### `driver_enraged`

- Passes: `{vehicle, at, temper}`
- Machine: host
- Note: (host; mods/base/scripts/ambient.gd)
- Raised in: `mods/base/scripts/ambient.gd`

```gdscript
func _ready() -> void:
	Hooks.on("driver_enraged", func(info): print(info.get("vehicle")))
```

### `driver_put_out`

- Passes: `{vehicle, driver, by}`
- Machine: host
- Note: a player took a car the game was driving; driver is the person now on the road
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("driver_put_out", func(info): print(info.get("vehicle")))
```

### `entity_removed`

- Passes: `{entity, by}`
- Machine: host
- Raised in: `core/home_berth.gd`, `core/home_chest.gd`, `core/main.gd`

```gdscript
func _ready() -> void:
	Hooks.on("entity_removed", func(info): print(info.get("entity")))
```

### `entity_spawned`

- Passes: `{entity, def, by}`
- Machine: host
- Note: by = peer id, 0 for the map itself
- Raised in: `core/main.gd`

```gdscript
func _ready() -> void:
	Hooks.on("entity_spawned", func(info): print(info.get("entity")))
```

### `explosion`

- Passes: `{at, radius, by, weapon, hurt}`
- Machine: host
- Note: a burst (a launcher's shell, or combat.explode from a mod); hurt: how many things
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("explosion", func(info): print(info.get("at")))
```

### `hands_forced`

- Passes: `{id, seconds, why}`
- Machine: host
- Note: (host; core/combat.gd)
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("hands_forced", func(info): print(info.get("id")))
```

### `harm_recorded`

- Passes: `{NOT KNOWN}`
- Machine: not known
- Note: (machine NOT KNOWN; core/harm_recorder.gd)
- Raised in: `core/harm_recorder.gd`

```gdscript
func _ready() -> void:
	Hooks.on("harm_recorded", func(info): print(info))
```

### `heat_changed`

- Passes: `{levels}`
- Machine: host
- Note: (host; mods/base/scripts/police.gd)
- Raised in: `mods/base/scripts/police.gd`

```gdscript
func _ready() -> void:
	Hooks.on("heat_changed", func(info): print(info.get("levels")))
```

### `hit_seen`

- Passes: `{id, entity, amount, from, known, flinched, voiced}`
- Machine: every machine
- Note: someone was hit: a player (id) or anyone else (entity), shown on this machine as a flinch and a sound (every machine; see _struck in core/combat.gd)
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("hit_seen", func(info): print(info.get("id")))
```

### `hurt_felt`

- Passes: `{amount, from, known, quiet, side}`
- Machine: one machine: the one named in the note
- Note: this machine's own player was hurt (this machine only; see core/hurt_view.gd)
- Raised in: `core/hurt_view.gd`

```gdscript
func _ready() -> void:
	Hooks.on("hurt_felt", func(info): print(info.get("amount")))
```

### `limb_severed`

- Passes: `{part, by, and entity (a pedestrian) or id (a player)}`
- Machine: host
- Raised in: `core/combat.gd`, `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("limb_severed", func(info): print(info.get("part")))
```

### `metro_announce`

- Passes: `{line, station, leg, what}`
- Machine: every machine
- Note: a platform's announcement: what "arrive", "doors" or "closing" (every machine, from the trains' clock; core/metro_voice.gd)
- Raised in: `core/metro_voice.gd`

```gdscript
func _ready() -> void:
	Hooks.on("metro_announce", func(info): print(info.get("line")))
```

### `metro_spoken`

- Passes: `{line, key, found, where}`
- Machine: not known
- Note: (machine NOT KNOWN; core/metro_voice.gd)
- Raised in: `core/metro_voice.gd`

```gdscript
func _ready() -> void:
	Hooks.on("metro_spoken", func(info): print(info.get("line")))
```

### `mode_ended`

- Passes: `{id}`
- Machine: host
- Note: (host; core/modes.gd)
- Raised in: `core/modes.gd`

```gdscript
func _ready() -> void:
	Hooks.on("mode_ended", func(info): print(info.get("id")))
```

### `mode_started`

- Passes: `{id}`
- Machine: host
- Note: (host; core/modes.gd)
- Raised in: `core/modes.gd`

```gdscript
func _ready() -> void:
	Hooks.on("mode_started", func(info): print(info.get("id")))
```

### `new_resident`

- Passes: `{id, record}`
- Machine: host
- Note: once, before the mark's first joined signal
- Raised in: `core/world_save.gd`

```gdscript
func _ready() -> void:
	Hooks.on("new_resident", func(info): print(info.get("id")))
```

### `npc_angry`

- Passes: `{entity, at}`
- Machine: host
- Note: someone a player punched is going after them (host)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_angry", func(info): print(info.get("entity")))
```

### `npc_answered`

- Passes: `{entity, by, answer}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_answered", func(info): print(info.get("entity")))
```

### `npc_arson`

- Passes: `{entity, vehicle}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_arson", func(info): print(info.get("entity")))
```

### `npc_barked`

- Passes: `{entity, event, line}`
- Machine: host
- Note: (host; core/barks.gd)
- Raised in: `core/barks.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_barked", func(info): print(info.get("entity")))
```

### `npc_blocked`

- Passes: `{entity, by, amount, took}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_blocked", func(info): print(info.get("entity")))
```

### `npc_break`

- Passes: `{entity, do, tier, at}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_break", func(info): print(info.get("entity")))
```

### `npc_break_done`

- Passes: `{entity, do}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_break_done", func(info): print(info.get("entity")))
```

### `npc_bumped`

- Passes: `{entity, by, at}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_bumped", func(info): print(info.get("entity")))
```

### `npc_downed`

- Passes: `{entity, by}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_downed", func(info): print(info.get("entity")))
```

### `npc_fired`

- Passes: `{entity, at, hits}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_fired", func(info): print(info.get("entity")))
```

### `npc_helped_up`

- Passes: `{entity, by}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_helped_up", func(info): print(info.get("entity")))
```

### `npc_hurt`

- Passes: `{entity, by, amount}`
- Machine: host
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_hurt", func(info): print(info.get("entity")))
```

### `npc_killed`

- Passes: `{entity, by}`
- Machine: host
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_killed", func(info): print(info.get("entity")))
```

### `npc_knocked`

- Passes: `{entity, by}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_knocked", func(info): print(info.get("entity")))
```

### `npc_listening`

- Passes: `{entity, at}`
- Machine: host
- Note: (host; mods/base/scripts/guitar.gd)
- Raised in: `mods/base/scripts/guitar.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_listening", func(info): print(info.get("entity")))
```

### `npc_nudged`

- Passes: `{entity, by}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_nudged", func(info): print(info.get("entity")))
```

### `npc_rogue`

- Passes: `{entity, at}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_rogue", func(info): print(info.get("entity")))
```

### `npc_sat`

- Passes: `{entity, seat}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_sat", func(info): print(info.get("entity")))
```

### `npc_scared`

- Passes: `{entity, from}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_scared", func(info): print(info.get("entity")))
```

### `npc_shoved`

- Passes: `{entity, at}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_shoved", func(info): print(info.get("entity")))
```

### `npc_smash`

- Passes: `{entity, vehicle}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_smash", func(info): print(info.get("entity")))
```

### `npc_stood`

- Passes: `{entity, seat, why}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_stood", func(info): print(info.get("entity")))
```

### `npc_struck`

- Passes: `{entity, at, hits}`
- Machine: host
- Note: each blow they throw
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_struck", func(info): print(info.get("entity")))
```

### `npc_thought`

- Passes: `{entity, thought, value}`
- Machine: host
- Note: (host; core/mood.gd)
- Raised in: `core/mood.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_thought", func(info): print(info.get("entity")))
```

### `npc_watching`

- Passes: `{entity, at, by}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_watching", func(info): print(info.get("entity")))
```

### `npc_word`

- Passes: `{entity, at, line}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("npc_word", func(info): print(info.get("entity")))
```

### `offer_taken`

- Passes: `{verb, thing}`
- Machine: host
- Note: (host; core/offers.gd)
- Raised in: `core/offers.gd`

```gdscript
func _ready() -> void:
	Hooks.on("offer_taken", func(info): print(info.get("verb")))
```

### `officer_called_backup`

- Passes: `{entity, by, level}`
- Machine: host
- Note: (host; mods/base/scripts/police.gd)
- Raised in: `mods/base/scripts/police.gd`

```gdscript
func _ready() -> void:
	Hooks.on("officer_called_backup", func(info): print(info.get("entity")))
```

### `officer_killed`

- Passes: `{entity, by}`
- Machine: host
- Note: (host; mods/base/scripts/police.gd)
- Raised in: `mods/base/scripts/police.gd`

```gdscript
func _ready() -> void:
	Hooks.on("officer_killed", func(info): print(info.get("entity")))
```

### `officer_routed`

- Passes: `{entity, about, by, by_who, from, calls}`
- Machine: host
- Note: (host; core/npc.gd)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("officer_routed", func(info): print(info.get("entity")))
```

### `perimeter_beam`

- Passes: `{vehicle, kind, by}`
- Machine: host
- Note: (host; mods/base/scripts/perimeter.gd)
- Raised in: `mods/base/scripts/perimeter.gd`

```gdscript
func _ready() -> void:
	Hooks.on("perimeter_beam", func(info): print(info.get("vehicle")))
```

### `perimeter_rush`

- Passes: `{peer, npcs}`
- Machine: host
- Note: (host; mods/base/scripts/perimeter.gd)
- Raised in: `mods/base/scripts/perimeter.gd`

```gdscript
func _ready() -> void:
	Hooks.on("perimeter_rush", func(info): print(info.get("peer")))
```

### `perimeter_spiked`

- Passes: `{vehicle, by}`
- Machine: host
- Note: (host; mods/base/scripts/perimeter.gd)
- Raised in: `mods/base/scripts/perimeter.gd`

```gdscript
func _ready() -> void:
	Hooks.on("perimeter_spiked", func(info): print(info.get("vehicle")))
```

### `perimeter_warned`

- Passes: `{in}`
- Machine: host
- Note: (host; mods/base/scripts/perimeter.gd)
- Raised in: `mods/base/scripts/perimeter.gd`

```gdscript
func _ready() -> void:
	Hooks.on("perimeter_warned", func(info): print(info.get("in")))
```

### `person_card`

- Passes: `{path, card}`
- Machine: one machine: the one named in the note
- Note: the host's answer to "who is that" has arrived (the machine that asked; core/person_card.gd)
- Raised in: `mods/base/scripts/people.gd`

```gdscript
func _ready() -> void:
	Hooks.on("person_card", func(info): print(info.get("path")))
```

### `person_errand`

- Passes: `{entity, name, step, at}`
- Machine: host
- Note: (host; core/street_errand.gd; some raises leave keys out)
- Raised in: `core/street_errand.gd`

```gdscript
func _ready() -> void:
	Hooks.on("person_errand", func(info): print(info.get("entity")))
```

### `person_knew`

- Passes: `{entity, by, do}`
- Machine: host
- Note: (host; mods/base/scripts/people.gd)
- Raised in: `mods/base/scripts/people.gd`

```gdscript
func _ready() -> void:
	Hooks.on("person_knew", func(info): print(info.get("entity")))
```

### `person_moved_in`

- Passes: `{who, cell, slot, after}`
- Machine: host
- Note: a stranger has a dead resident's place (host)
- Raised in: `mods/base/scripts/people.gd`

```gdscript
func _ready() -> void:
	Hooks.on("person_moved_in", func(info): print(info.get("who")))
```

### `person_noticed`

- Passes: `{entity, event, do, by}`
- Machine: host
- Note: (host; core/notice.gd)
- Raised in: `core/notice.gd`

```gdscript
func _ready() -> void:
	Hooks.on("person_noticed", func(info): print(info.get("entity")))
```

### `person_reacted`

- Passes: `{entity, event, do, by, by_who, about, knows, body}`
- Machine: host
- Note: (host; core/npc.gd; some raises leave keys out)
- Raised in: `core/npc.gd`

```gdscript
func _ready() -> void:
	Hooks.on("person_reacted", func(info): print(info.get("entity")))
```

### `person_remembered`

- Passes: `{who}`
- Machine: host
- Note: somebody something happened to has a record now (host; mods/base/scripts/people.gd)
- Raised in: `mods/base/scripts/people.gd`

```gdscript
func _ready() -> void:
	Hooks.on("person_remembered", func(info): print(info.get("who")))
```

### `person_talked`

- Passes: `{entity, peer, line, declined}`
- Machine: host
- Note: (host; mods/base/scripts/talk.gd)
- Raised in: `mods/base/scripts/talk.gd`

```gdscript
func _ready() -> void:
	Hooks.on("person_talked", func(info): print(info.get("entity")))
```

### `photo_mode`

- Passes: `{active}`
- Machine: one machine: the one named in the note
- Note: this machine went into photo mode, or out of it (this machine only; core/photo_mode.gd)
- Raised in: `core/photo_mode.gd`

```gdscript
func _ready() -> void:
	Hooks.on("photo_mode", func(info): print(info.get("active")))
```

### `player_aiming`

- Passes: `{id, aiming}`
- Machine: not known
- Note: (machine NOT KNOWN; core/player.gd)
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_aiming", func(info): print(info.get("id")))
```

### `player_bailed`

- Passes: `{id, speed, harm, kind}`
- Machine: host
- Note: (host; core/prop.gd)
- Raised in: `core/prop.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_bailed", func(info): print(info.get("id")))
```

### `player_blocked`

- Passes: `{id, by, amount, took}`
- Machine: host
- Note: a player's guard took the worst of a blow: it would have cost amount, it cost took (host only)
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_blocked", func(info): print(info.get("id")))
```

### `player_busted`

- Passes: `{id, n, peak}`
- Machine: host
- Note: (host; core/main.gd, mods/base/scripts/police.gd)
- Raised in: `core/main.gd`, `mods/base/scripts/police.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_busted", func(info): print(info.get("id")))
```

### `player_climbed`

- Passes: `{id, height, vault}`
- Machine: one machine: the one named in the note
- Note: this machine's own player finished a climb (this machine only; see core/player.gd)
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_climbed", func(info): print(info.get("id")))
```

### `player_comes_back`

- Passes: `{id, why, at}`
- Machine: host
- Note: where should this player come back? (host; why: "join", "died" or "busted"). Set info.at to a Vector3 to answer; leave it null for a home or the map's spawn (main.come_back_at). Asked before the player is moved, so the answer is used at once.
- Raised in: `core/main.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_comes_back", func(info): print(info.get("id")))
```

### `player_dismounted`

- Passes: `{id, prop, bail, kind}`
- Machine: not known
- Note: (machine NOT KNOWN; core/player.gd; some raises leave keys out)
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_dismounted", func(info): print(info.get("id")))
```

### `player_downed`

- Passes: `{id, by}`
- Machine: host
- Note: (host; core/combat.gd)
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_downed", func(info): print(info.get("id")))
```

### `player_drowning`

- Passes: `{id, health}`
- Machine: host
- Note: the host took health from a player out of breath under water (host only; core/combat.gd)
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_drowning", func(info): print(info.get("id")))
```

### `player_fell`

- Passes: `{id, speed, harm, health}`
- Machine: host
- Note: the host took health from a player for a hard landing (host only; core/combat.gd)
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_fell", func(info): print(info.get("id")))
```

### `player_grind`

- Passes: `{id, at}`
- Machine: not known
- Note: (machine NOT KNOWN; core/player.gd)
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_grind", func(info): print(info.get("id")))
```

### `player_hands`

- Passes: `{id, armed}`
- Machine: not known
- Note: (machine NOT KNOWN; core/player.gd)
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_hands", func(info): print(info.get("id")))
```

### `player_helped_up`

- Passes: `{id, by}`
- Machine: host
- Note: (host; core/combat.gd)
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_helped_up", func(info): print(info.get("id")))
```

### `player_hurt`

- Passes: `{id, by, amount, health}`
- Machine: host
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_hurt", func(info): print(info.get("id")))
```

### `player_joined`

- Passes: `{id, player}`
- Machine: host
- Raised in: `core/main.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_joined", func(info): print(info.get("id")))
```

### `player_killed`

- Passes: `{id, by, weapon}`
- Machine: host
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_killed", func(info): print(info.get("id")))
```

### `player_knocked_down`

- Passes: `{id, v}`
- Machine: not known
- Note: (machine NOT KNOWN; core/player.gd)
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_knocked_down", func(info): print(info.get("id")))
```

### `player_landed`

- Passes: `{id, speed}`
- Machine: one machine: the one named in the note
- Note: a player landed hard enough to stagger (that player's own machine; core/player.gd)
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_landed", func(info): print(info.get("id")))
```

### `player_left`

- Passes: `{id}`
- Machine: host
- Raised in: `core/main.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_left", func(info): print(info.get("id")))
```

### `player_lifted`

- Passes: `{id}`
- Machine: one machine: the one named in the note
- Note: this machine's own player was found under the ground and put back on it (this machine only)
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_lifted", func(info): print(info.get("id")))
```

### `player_locked_on`

- Passes: `{id, target}`
- Machine: one machine: the one named in the note
- Note: a player's guard turned to face someone (target: a node, or null when it lets go); their own machine
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_locked_on", func(info): print(info.get("id")))
```

### `player_mounted`

- Passes: `{id, prop}`
- Machine: not known
- Note: (machine NOT KNOWN; core/player.gd)
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_mounted", func(info): print(info.get("id")))
```

### `player_respawned`

- Passes: `{id}`
- Machine: host
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_respawned", func(info): print(info.get("id")))
```

### `player_run_over`

- Passes: `{id, by, vehicle, speed}`
- Machine: host
- Note: (host; core/combat.gd)
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_run_over", func(info): print(info.get("id")))
```

### `player_sat`

- Passes: `{id, seat}`
- Machine: not known
- Note: (machine NOT KNOWN; core/player.gd)
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_sat", func(info): print(info.get("id")))
```

### `player_stance`

- Passes: `{id, stance}`
- Machine: every machine
- Note: a player's stance changed: "climb", "vault", "swim", "dive", "crouch", "fall", "land", or "" = back on foot, as seen on this machine (every machine)
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_stance", func(info): print(info.get("id")))
```

### `player_stood`

- Passes: `{id, seat, dead}`
- Machine: not known
- Note: (machine NOT KNOWN; core/player.gd; some raises leave keys out)
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_stood", func(info): print(info.get("id")))
```

### `player_teleported`

- Passes: `{id, to}`
- Machine: host
- Note: (host; core/main.gd)
- Raised in: `core/main.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_teleported", func(info): print(info.get("id")))
```

### `player_told`

- Passes: `{text}`
- Machine: host
- Note: (host; core/main.gd)
- Raised in: `core/main.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_told", func(info): print(info.get("text")))
```

### `player_winded`

- Passes: `{id, winded}`
- Machine: one machine: the one named in the note
- Note: a player ran out of stamina, or got enough back to run again (their own machine)
- Raised in: `core/player.gd`

```gdscript
func _ready() -> void:
	Hooks.on("player_winded", func(info): print(info.get("id")))
```

### `police_car_stolen`

- Passes: `{vehicle, by}`
- Machine: host
- Note: (host; core/vehicle.gd)
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("police_car_stolen", func(info): print(info.get("vehicle")))
```

### `police_chase`

- Passes: `{kind, quarry, vehicle}`
- Machine: host
- Note: (host; mods/base/scripts/chases.gd)
- Raised in: `mods/base/scripts/chases.gd`

```gdscript
func _ready() -> void:
	Hooks.on("police_chase", func(info): print(info.get("kind")))
```

### `police_chase_ended`

- Passes: `{kind, how, quarry, vehicle}`
- Machine: host
- Note: (host; mods/base/scripts/chases.gd)
- Raised in: `mods/base/scripts/chases.gd`

```gdscript
func _ready() -> void:
	Hooks.on("police_chase_ended", func(info): print(info.get("kind")))
```

### `police_dismounted`

- Passes: `{vehicle, crew}`
- Machine: host
- Note: (host; mods/base/scripts/police.gd)
- Raised in: `mods/base/scripts/police.gd`

```gdscript
func _ready() -> void:
	Hooks.on("police_dismounted", func(info): print(info.get("vehicle")))
```

### `police_roadblock`

- Passes: `{id, at, cars}`
- Machine: host
- Note: (host; mods/base/scripts/police.gd)
- Raised in: `mods/base/scripts/police.gd`

```gdscript
func _ready() -> void:
	Hooks.on("police_roadblock", func(info): print(info.get("id")))
```

### `prop_broken`

- Passes: `{entity, cause}`
- Machine: host
- Raised in: `core/prop.gd`

```gdscript
func _ready() -> void:
	Hooks.on("prop_broken", func(info): print(info.get("entity")))
```

### `prop_grabbed`

- Passes: `{entity, by}`
- Machine: host
- Raised in: `core/prop.gd`

```gdscript
func _ready() -> void:
	Hooks.on("prop_grabbed", func(info): print(info.get("entity")))
```

### `prop_released`

- Passes: `{entity, by, frozen}`
- Machine: host
- Raised in: `core/prop.gd`

```gdscript
func _ready() -> void:
	Hooks.on("prop_released", func(info): print(info.get("entity")))
```

### `props_unwelded`

- Passes: `{entity, by}`
- Machine: host
- Note: (host; core/main.gd)
- Raised in: `core/main.gd`

```gdscript
func _ready() -> void:
	Hooks.on("props_unwelded", func(info): print(info.get("entity")))
```

### `props_welded`

- Passes: `{a, b, by}`
- Machine: host
- Note: (host; core/main.gd)
- Raised in: `core/main.gd`

```gdscript
func _ready() -> void:
	Hooks.on("props_welded", func(info): print(info.get("b")))
```

### `purse_told`

- Passes: `{text}`
- Machine: not known
- Note: (machine NOT KNOWN; core/purse_loss.gd)
- Raised in: `core/purse_loss.gd`

```gdscript
func _ready() -> void:
	Hooks.on("purse_told", func(info): print(info.get("text")))
```

### `radio_tuned`

- Passes: `{vehicle, station, by}`
- Machine: host
- Note: (host; core/radio.gd)
- Raised in: `core/radio.gd`

```gdscript
func _ready() -> void:
	Hooks.on("radio_tuned", func(info): print(info.get("vehicle")))
```

### `rider_thrown`

- Passes: `{vehicle, id, speed}`
- Machine: host
- Note: (host; core/vehicle.gd)
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("rider_thrown", func(info): print(info.get("vehicle")))
```

### `rule_changed`

- Passes: `{id, value}`
- Machine: not known
- Note: (machine NOT KNOWN; core/rules.gd)
- Raised in: `core/rules.gd`

```gdscript
func _ready() -> void:
	Hooks.on("rule_changed", func(info): print(info.get("id")))
```

### `seat_knocked_loose`

- Passes: `{seat, vehicle, speed}`
- Machine: host
- Note: (host; core/seats.gd)
- Raised in: `core/seats.gd`

```gdscript
func _ready() -> void:
	Hooks.on("seat_knocked_loose", func(info): print(info.get("seat")))
```

### `staff_trespass`

- Passes: `{by, line}`
- Machine: not known
- Note: (machine NOT KNOWN; core/staff_line.gd; the name is the staff line's "event" in its data, this is its default)
- Raised in: `core/staff_line.gd`

```gdscript
func _ready() -> void:
	Hooks.on("staff_trespass", func(info): print(info.get("by")))
```

### `tank_fired`

- Passes: `{vehicle, by, at}`
- Machine: host
- Note: (host; core/vehicle.gd)
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("tank_fired", func(info): print(info.get("vehicle")))
```

### `thing_broken`

- Passes: `{key, id, at, by}`
- Machine: host
- Note: a street thing that "breaks" (a wooden fence) was broken (host; core/street_piece.gd)
- Raised in: `core/city.gd`

```gdscript
func _ready() -> void:
	Hooks.on("thing_broken", func(info): print(info.get("key")))
```

### `trespass`

- Passes: `{by, place, trade}`
- Machine: host
- Note: (host; core/hours_keeper.gd)
- Raised in: `core/hours_keeper.gd`

```gdscript
func _ready() -> void:
	Hooks.on("trespass", func(info): print(info.get("by")))
```

### `vehicle_boarded`

- Passes: `{vehicle, rider, seat}`
- Machine: host
- Note: (host; core/vehicle.gd)
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_boarded", func(info): print(info.get("vehicle")))
```

### `vehicle_crash_heard`

- Passes: `{vehicle, strength, sound}`
- Machine: every machine
- Note: a crash sound was played: strength in m/s, sound 0 = the lightest (every machine)
- Raised in: `core/car_sound.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_crash_heard", func(info): print(info.get("vehicle")))
```

### `vehicle_crashed`

- Passes: `{vehicle, speed, damage, side, by}`
- Machine: host
- Note: a knock hard enough to do damage
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_crashed", func(info): print(info.get("vehicle")))
```

### `vehicle_entered`

- Passes: `{vehicle, driver}`
- Machine: host
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_entered", func(info): print(info.get("vehicle")))
```

### `vehicle_exited`

- Passes: `{vehicle, driver}`
- Machine: host
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_exited", func(info): print(info.get("vehicle")))
```

### `vehicle_exploded`

- Passes: `{vehicle, by}`
- Machine: host
- Note: a wreck that was burning has burst (core/vehicle.gd "burn")
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_exploded", func(info): print(info.get("vehicle")))
```

### `vehicle_flamed`

- Passes: `{vehicle, by}`
- Machine: host
- Note: (host; core/vehicle.gd)
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_flamed", func(info): print(info.get("vehicle")))
```

### `vehicle_flooded`

- Passes: `{vehicle, driver}`
- Machine: host
- Note: (host; core/vehicle.gd)
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_flooded", func(info): print(info.get("vehicle")))
```

### `vehicle_hosed`

- Passes: `{vehicle, by}`
- Machine: host
- Note: (host; core/vehicle.gd)
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_hosed", func(info): print(info.get("vehicle")))
```

### `vehicle_left`

- Passes: `{vehicle, rider, seat}`
- Machine: host
- Note: (host; core/vehicle.gd)
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_left", func(info): print(info.get("vehicle")))
```

### `vehicle_part_lost`

- Passes: `{vehicle, part, by}`
- Machine: host
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_part_lost", func(info): print(info.get("vehicle")))
```

### `vehicle_roof_fire`

- Passes: `{vehicle}`
- Machine: host
- Note: (host; core/vehicle.gd)
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_roof_fire", func(info): print(info.get("vehicle")))
```

### `vehicle_stolen`

- Passes: `{vehicle, by}`
- Machine: host
- Note: (host; mods/base/scripts/ambient.gd, mods/base/scripts/police.gd)
- Raised in: `mods/base/scripts/ambient.gd`, `mods/base/scripts/police.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_stolen", func(info): print(info.get("vehicle")))
```

### `vehicle_wrecked`

- Passes: `{vehicle, by}`
- Machine: host
- Raised in: `core/vehicle.gd`

```gdscript
func _ready() -> void:
	Hooks.on("vehicle_wrecked", func(info): print(info.get("vehicle")))
```

### `view_under_land`

- Passes: `{under}`
- Machine: one machine: the one named in the note
- Note: (this machine only; core/metro_sound.gd)
- Raised in: `core/metro_sound.gd`

```gdscript
func _ready() -> void:
	Hooks.on("view_under_land", func(info): print(info.get("under")))
```

### `view_under_water`

- Passes: `{under}`
- Machine: one machine: the one named in the note
- Note: this machine's camera went under the water, or came out (core/water_view.gd)
- Raised in: `core/water_view.gd`

```gdscript
func _ready() -> void:
	Hooks.on("view_under_water", func(info): print(info.get("under")))
```

### `waypoint_cleared`

- Passes: `{reached}`
- Machine: one machine: the one named in the note
- Note: the local player's waypoint on the map (this machine only)
- Raised in: `core/map_view.gd`

```gdscript
func _ready() -> void:
	Hooks.on("waypoint_cleared", func(info): print(info.get("reached")))
```

### `waypoint_set`

- Passes: `{pos}`
- Machine: host
- Raised in: `core/map_view.gd`

```gdscript
func _ready() -> void:
	Hooks.on("waypoint_set", func(info): print(info.get("pos")))
```

### `weapon_fired`

- Passes: `{by, weapon, hits, from, move}`
- Machine: host
- Note: move: which of a hand weapon's moves ("c0", "running", "ground"; "" for none)
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("weapon_fired", func(info): print(info.get("by")))
```

### `window_broken`

- Passes: `{at}`
- Machine: not known
- Note: (machine NOT KNOWN; core/windows.gd)
- Raised in: `core/windows.gd`

```gdscript
func _ready() -> void:
	Hooks.on("window_broken", func(info): print(info.get("at")))
```

### `world_opened`

- Passes: `{map, save}`
- Machine: host
- Note: after reading a world, before the host takes its mark
- Raised in: `core/world_save.gd`

```gdscript
func _ready() -> void:
	Hooks.on("world_opened", func(info): print(info.get("map")))
```

### `wound`

- Passes: `{id, entity, part, kind, at, weapon}`
- Machine: host
- Note: (host; core/combat.gd)
- Raised in: `core/combat.gd`

```gdscript
func _ready() -> void:
	Hooks.on("wound", func(info): print(info.get("id")))
```

## Calls the base game's scripts make

Each is a function in `core/` that a script in `mods/base/scripts/` calls, with the `##` comment written above it.

### `Batch.flatten(root: Node3D, o: Dictionary = {})`

- Defined in `core/batch.gd`; used by 1 base script.
- One mesh from every part of a model (from Mods.model). Returns null for no model.

```gdscript
const Batch := preload("res://core/batch.gd")

func _example(root, o) -> void:
	Batch.flatten(root, o)
```

### `BodyHealth.history_lines(h: Variant)`

- Defined in `core/body_health.gd`; used by 1 base script.
- A medical history in words, for the person card: the shortest true lines, worst first, at most "most" of them, none when there is nothing. The words are body.json's "history": "lost", "down" (with "down_once"), "scar", a line for each wound kind ("kinds"; a kind with none is left out), "times" for a count over one (put for "{times}"), "parts" naming each part, and "order", worst first.

```gdscript
const BodyHealth := preload("res://core/body_health.gd")

func _example(h) -> void:
	BodyHealth.history_lines(h)
```

### `Clothes.dress(who: int, district: String, place: String, hour: float, rain: float = 0.0, job: Dictionary = {})`

- Defined in `core/clothes.gd`; used by 1 base script.
- A district's own people dress by its "settlers" "people" (item 279; core/people.gd): its "outfits", the job's "outfit" near its hours as by_job is, its "mix" the rest of the time; the rain's coat on top.

```gdscript
const Clothes := preload("res://core/clothes.gd")

func _example(who, district, place, hour, rain, job) -> void:
	Clothes.dress(who, district, place, hour, rain, job)
```

### `Controls.bound_text(action: String, part: String)`

- Defined in `core/controls.gd`; used by 1 base script.
- What an action is bound to now, in words: its keys ("keys") or its pad's ("pad").

```gdscript
const Controls := preload("res://core/controls.gd")

func _example(action, part) -> void:
	Controls.bound_text(action, part)
```

### `Controls.say_keys(line: String, on_pad: int = -1)`

- Defined in `core/controls.gd`; used by 1 base script.
- A prompt's line with every <action> in it written as the key or button it is on now: "Hold <use> to take it" reads "Hold [E] to take it", and "Hold [Y] to take it" on a pad. Every prompt a player reads in the world goes through this (tools/prompt_keys.py checks that none says "Use" or "Interact" with no key), so a mod that moves a control moves it in every prompt too.

```gdscript
const Controls := preload("res://core/controls.gd")

func _example(line, on_pad) -> void:
	Controls.say_keys(line, on_pad)
```

### `DoorBox.make(parent: Node3D, size: Vector3, look: Material, name: String = "DoorLeaf", body_script: Script = null)`

- Defined in `core/door_box.gd`; used by 1 base script.
- A new doorway box under `parent`, open (not solid, not drawn). `size` is the gap's box. `body_script` (a script extending StaticBody3D, or null) makes the body something more: a shop's lock that a shot or a ram breaks (core/shop_lock.gd).

```gdscript
const DoorBox := preload("res://core/door_box.gd")

func _example(parent, size, look, name, body_script) -> void:
	DoorBox.make(parent, size, look, name, body_script)
```

### `DoorBox.set_shut(d: Dictionary, shut: bool)`

- Defined in `core/door_box.gd`; used by 1 base script.
- Solid and drawn while shut; neither while open. Nothing is done when it is already so.

```gdscript
const DoorBox := preload("res://core/door_box.gd")

func _example(d, shut) -> void:
	DoorBox.set_shut(d, shut)
```

### `Footsteps.masked_seen(body: Node)`

- Defined in `core/footsteps.gd`; used by 1 base script.
- Item 298: the share of the police's sight a body is seen from (steps.json "masked" "seen" while it sneaks masked, else 1).

```gdscript
const Footsteps := preload("res://core/footsteps.gd")

func _example(body) -> void:
	Footsteps.masked_seen(body)
```

### `Hooks.emit(event: String, info: Dictionary = {})`

- Defined in `core/hooks.gd`; used by 8 base scripts.
- Raise `event` with one Dictionary, `info`: every listener of that name is called with it, in the order they were added.

```gdscript
func _example(event, info) -> void:
	Hooks.emit(event, info)
```

### `Hooks.on(event: String, fn: Callable)`

- Defined in `core/hooks.gd`; used by 10 base scripts.
- Listen: call fn(info) each time `event` is raised (the events are listed above). One listener per call; add as many as you like.

```gdscript
func _example(event, fn) -> void:
	Hooks.on(event, fn)
```

### `Hours.curve(points: Array, hour: float)`

- Defined in `core/hours.gd`; used by 1 base script.
- The value of `points` at `hour`, round the clock. No points: 1.

```gdscript
const Hours := preload("res://core/hours.gd")

func _example(points, hour) -> void:
	Hours.curve(points, hour)
```

### `Hours.file(subject: String)`

- Defined in `core/hours.gd`; used by 1 base script.
- hours/<subject>.json with every mod's file of that name laid over it, a later mod's key replacing an earlier one's whole.

```gdscript
const Hours := preload("res://core/hours.gd")

func _example(subject) -> void:
	Hours.file(subject)
```

### `Hours.keeps()`

- Defined in `core/hours.gd`; used by 1 base script.
- Is the rule "The town keeps hours" on? (No such rule, as with a mod set without base: on.)

```gdscript
const Hours := preload("res://core/hours.gd")

func _example() -> void:
	Hours.keeps()
```

### `Hours.share(subject: String, key: String, hour: float)`

- Defined in `core/hours.gd`; used by 1 base script.
- The share named `key` in hours/<subject>.json at `hour`. The rule off, or no such curve: 1.

```gdscript
const Hours := preload("res://core/hours.gd")

func _example(subject, key, hour) -> void:
	Hours.share(subject, key, hour)
```

### `Hours.shift_at(hour: float)`

- Defined in `core/hours.gd`; used by 2 base scripts.
- The police's shift change (hours/police.json's "shift": {"at": [hours], "lasts": game hours, "units": added to the patrols wanted and to a response, "reinforce": how many times longer between a response's units}): the shift's dictionary if `hour` is within one, else {}. The rule off, or no "shift": never. (Iteration 266, Part 5; built in T8c.)

```gdscript
const Hours := preload("res://core/hours.gd")

func _example(hour) -> void:
	Hours.shift_at(hour)
```

### `Hours.table(subject: String, key: String)`

- Defined in `core/hours.gd`; used by 1 base script.
- One key of hours/<subject>.json as the mods leave it (null if no mod names it).

```gdscript
const Hours := preload("res://core/hours.gd")

func _example(subject, key) -> void:
	Hours.table(subject, key)
```

### `Hours.within(span: Array, hour: float)`

- Defined in `core/hours.gd`; used by 1 base script.
- Is `hour` inside the span [from, until]? (The rule off: always.)

```gdscript
const Hours := preload("res://core/hours.gd")

func _example(span, hour) -> void:
	Hours.within(span, hour)
```

### `HoursKeeper.doors_of(b: Dictionary, origin: Vector3)`

- Defined in `core/hours_keeper.gd`; used by 1 base script.
- A building's doors, from its record alone (no node of the square): for each opening at floor level with no glass, its box in the world {at, size, yaw}. `origin` is the building's centre on the floor.

```gdscript
const HoursKeeper := preload("res://core/hours_keeper.gd")

func _example(b, origin) -> void:
	HoursKeeper.doors_of(b, origin)
```

### `Look.mat(color, o: Dictionary = {})`

- Defined in `core/look.gd`; used by 1 base script.
- A material in the given colour (a Color or a "#rrggbb" string). o: "rough", "metal", "unshaded", "snap", "glow" (+ "glow_power", "glow_on"), and "night": the share of the colour left at full night (the global oc_night), for a colour that stands in for daylight scattered in it (water: item 365), where a painted colour lit by the night's blue fill glows. Left out, 1.

```gdscript
const Look := preload("res://core/look.gd")

func _example(color, o) -> void:
	Look.mat(color, o)
```

### `Look.with_snap(code: String)`

- Defined in `core/look.gd`; used by 1 base script.
- Adds the corner snapping to a spatial shader. The code needs a `//@snap` line inside vertex(), after anything that moves VERTEX.

```gdscript
const Look := preload("res://core/look.gd")

func _example(code) -> void:
	Look.with_snap(code)
```

### `Mods.data(folder: String)`

- Defined in `core/mod_loader.gd`; used by 10 base scripts.
- For script mods: every JSON file in <mod>/<folder>/ across all mods, as "mod:filename" -> contents. Example: Mods.data("crimes").

```gdscript
func _example(folder) -> void:
	Mods.data(folder)
```

### `Mods.data_by_id(folder: String)`

- Defined in `core/mod_loader.gd`; used by 6 base scripts.
- As data(), but a file may set "id" to replace another mod's file whole (a later mod wins, as with spawnable things): mods/<mod>/districts/ is read this way. "id" is kept in the copy.

```gdscript
func _example(folder) -> void:
	Mods.data_by_id(folder)
```

### `Mods.model(path: String)`

- Defined in `core/mod_loader.gd`; used by 1 base script.
- A fresh copy of a .glb / .gltf model loaded straight from disk, no editor import needed. Give the full path, e.g. Mods.dir_of("base").path_join("models/person.glb"). Returns null if the file is missing or cannot be read. The file is read once; later calls copy the first result. Pass the copy to Look.convert() so it takes part in the game's look. If model_request() sent the file to another thread and it is not back yet, this waits for it (counted in model_stats "waited").

```gdscript
func _example(path) -> void:
	Mods.model(path)
```

### `Mods.replaced(path: String)`

- Defined in `core/mod_loader.gd`; used by 1 base script.
- The file that is really used for `path`. A file inside mods/base/ is replaced by a file at the same place inside another mod (mods/base/sounds/horn.wav by mods/<mod>/sounds/horn.wav), the last mod loaded winning, so a modder changes a base sound without editing the base game. Any other path is given back as it is. (A guest whose mods differ from the host's is told so when it joins, as for any other file: the fingerprint covers every file.)

```gdscript
func _example(path) -> void:
	Mods.replaced(path)
```

### `Mods.sound(path: String)`

- Defined in `core/mod_loader.gd`; used by 5 base scripts.
- For script mods: an audio file (.wav, .ogg or .mp3) loaded straight from disk, no editor import needed. Give the full path, e.g. Mods.dir_of("base").path_join("sounds/pistol.wav"). Returns null if the file is missing or cannot be read. To change a sound, replace the file: or, without touching mods/base/, put a file of the same name in your own mod (base's sounds/horn.wav is replaced by <your mod>/sounds/horn.wav; see replaced()).

```gdscript
func _example(path) -> void:
	Mods.sound(path)
```

### `Mood.game_hour()`

- Defined in `core/mood.gd`; used by 1 base script.
- The game's own hour count: days since the world began times 24, plus the hour (host and guest alike).

```gdscript
const Mood := preload("res://core/mood.gd")

func _example() -> void:
	Mood.game_hour()
```

### `Mood.keep(list: Array, what: String, value: float, hour: float)`

- Defined in `core/mood.gd`; used by 1 base script.
- `what` (felt as `value`) into the kept `list` at `hour`, if moods.json marks it kept. The same thought again is one thought: the worse value, the later end. Past "most", the one that would end first goes. Returns whether it was kept.

```gdscript
const Mood := preload("res://core/mood.gd")

func _example(list, what, value, hour) -> void:
	Mood.keep(list, what, value, hour)
```

### `Mood.keep_hours(what: String)`

- Defined in `core/mood.gd`; used by 1 base script.
- How many hours the thought `what` is kept for (0: not kept).

```gdscript
const Mood := preload("res://core/mood.gd")

func _example(what) -> void:
	Mood.keep_hours(what)
```

### `Mood.kept_offset(list: Array, hour: float)`

- Defined in `core/mood.gd`; used by 1 base script.
- What the kept thoughts in `list` do to nerve and temper at `hour`: Vector2(nerve's, temper's), each within +/- "kept"."nerve" / "temper". Prunes `list` (a read).

```gdscript
const Mood := preload("res://core/mood.gd")

func _example(list, hour) -> void:
	Mood.kept_offset(list, hour)
```

### `Mood.line(n: Node)`

- Defined in `core/mood.gd`; used by 1 base script.
- Their break line: how far below nothing their mood must go before a minor break.

```gdscript
const Mood := preload("res://core/mood.gd")

func _example(n) -> void:
	Mood.line(n)
```

### `Net.sender()`

- Defined in `core/net.gd`; used by 10 base scripts.
- Who sent the RPC being handled right now (works for local calls too).

```gdscript
func _example() -> void:
	Net.sender()
```

### `Notice.step(people: Node, main: Node)`

- Defined in `core/notice.gd`; used by 1 base script.
- Host, every "every" seconds: each resident on the street in a place, against each player near.

```gdscript
const Notice := preload("res://core/notice.gd")

func _example(people, main) -> void:
	Notice.step(people, main)
```

### `Notice.went_away(record: Variant)`

- Defined in `core/notice.gd`; used by 1 base script.
- people.gd, as a body leaves the street: the made fault drops what it kept of the player.

```gdscript
const Notice := preload("res://core/notice.gd")

func _example(record) -> void:
	Notice.went_away(record)
```

### `People.describe(who: int, job: String = "")`

- Defined in `core/people.gd`; used by 2 base scripts.
- Everything about one person. `job` is used for somebody with no address (an officer's file says what they are); a resident's comes from the jobs.

```gdscript
const People := preload("res://core/people.gd")

func _example(who, job) -> void:
	People.describe(who, job)
```

### `People.draw(kind: String, hour: float, table: Variant)`

- Defined in `core/people.gd`; used by 1 base script.
- How much a block of `kind` draws walkers at `hour`: its curve in `table` (hours/people.json's "draw", passed in so a caller reads the file once), "else" for a kind not named, 1 with no table. Never below 0.

```gdscript
const People := preload("res://core/people.gd")

func _example(kind, hour, table) -> void:
	People.draw(kind, hour, table)
```

### `People.everyone(gens: Dictionary = {})`

- Defined in `core/people.gd`; used by 1 base script.
- The whole census: every resident's number. `gens` (place_key -> gen) says which places a stranger has moved into; a place not in it has its first person.

```gdscript
const People := preload("res://core/people.gd")

func _example(gens) -> void:
	People.everyone(gens)
```

### `People.fingerprint()`

- Defined in `core/people.gd`; used by 1 base script.
- One number for the whole census: two machines that work out the same people, with the same names, jobs and places, get the same one.

```gdscript
const People := preload("res://core/people.gd")

func _example() -> void:
	People.fingerprint()
```

### `People.home_cells()`

- Defined in `core/people.gd`; used by 1 base script.
- Every block somebody lives in.

```gdscript
const People := preload("res://core/people.gd")

func _example() -> void:
	People.home_cells()
```

### `People.in_hours(hours: Array, hour: float)`

- Defined in `core/people.gd`; used by 1 base script.
- Is `hour` (0 to 24) inside hours [from, until]? A pair that runs past midnight is a night shift. The same hour twice is never.

```gdscript
const People := preload("res://core/people.gd")

func _example(hours, hour) -> void:
	People.in_hours(hours, hour)
```

### `People.knows(a: int, b: int)`

- Defined in `core/people.gd`; used by 1 base script.
- Whether `a` knows `b` (docs/people.md section 3, Job 3): "household" (the same home and household), "neighbour" (the same block, another household), "workmate" (the same workplace and a job), or "". A pure function of their numbers and the map: the same on every machine, nothing stored.

```gdscript
const People := preload("res://core/people.gd")

func _example(a, b) -> void:
	People.knows(a, b)
```

### `People.learn_map(cells: Dictionary, districts: Object = null)`

- Defined in `core/people.gd`; used by 1 base script.
- Read the data files and take in the map: `cells` is Vector2i -> {block_id, ...} (core/city.gd's `cells`). Everything worked out before is forgotten. `districts`: the city's core/districts.gd (its of_square), or null for the current scene's city's, if there is one.

```gdscript
const People := preload("res://core/people.gd")

func _example(cells, districts) -> void:
	People.learn_map(cells, districts)
```

### `People.manner(who: int, hour: float)`

- Defined in `core/people.gd`; used by 1 base script.
- The manner somebody is in at `hour` (manners.json), or "": a resident whose pastime matches a manner's "who" ("drinks"), inside its hours, and in its share by their own number (the same people every night). The rule base:town_hours off: nobody. The names are taken in order.

```gdscript
const People := preload("res://core/people.gd")

func _example(who, hour) -> void:
	People.manner(who, hour)
```

### `People.number(cell: Vector2i, slot: int, gen: int = 0)`

- Defined in `core/people.gd`; used by 1 base script.
- The number of the person who has place `slot` in the block at `cell`. `gen` 0 is the first to have it; whoever moves in after them is 1, and so on.

```gdscript
const People := preload("res://core/people.gd")

func _example(cell, slot, gen) -> void:
	People.number(cell, slot, gen)
```

### `People.parts(who: int)`

- Defined in `core/people.gd`; used by 1 base script.
- The other way: {cell, slot, gen} for a resident's number, {} for anybody else's.

```gdscript
const People := preload("res://core/people.gd")

func _example(who) -> void:
	People.parts(who)
```

### `People.place(who: int, hour: float)`

- Defined in `core/people.gd`; used by 2 base scripts.
- The block a resident is in at `hour`: where they spend their day during their hours, at their evening's place during its hours (work wins where the two meet), home otherwise. (Vector2i; for somebody with no address, null.)

```gdscript
const People := preload("res://core/people.gd")

func _example(who, hour) -> void:
	People.place(who, hour)
```

### `People.place_key(cell: Vector2i, slot: int)`

- Defined in `core/people.gd`; used by 1 base script.
- A place's own number, whoever has it: for keeping count of who has had it.

```gdscript
const People := preload("res://core/people.gd")

func _example(cell, slot) -> void:
	People.place_key(cell, slot)
```

### `People.place_kind(who: int, hour: float)`

- Defined in `core/people.gd`; used by 1 base script.
- Which of their places `place` gives at `hour`: "work", "evening_at" or "home" (items 608, 610: somebody on the way to it, and arriving there). "" for somebody with no address.

```gdscript
const People := preload("res://core/people.gd")

func _example(who, hour) -> void:
	People.place_kind(who, hour)
```

### `People.residents_of(cell: Vector2i)`

- Defined in `core/people.gd`; used by 1 base script.
- How many people live in the block at `cell`.

```gdscript
const People := preload("res://core/people.gd")

func _example(cell) -> void:
	People.residents_of(cell)
```

### `ViewCone.sees(at: Vector3, forward: Vector3, fov_v: float, aspect: float, point: Vector3, margin: float = 0.0, up := Vector3.UP)`

- Defined in `core/view_cone.gd`; used by 2 base scripts.
- Whether `point` (with `margin` metres round it) is on the screen of a camera at `at` looking along `forward`, with `up` roughly up, vertical field of view `fov_v` degrees and width / height `aspect`.

```gdscript
const ViewCone := preload("res://core/view_cone.gd")

func _example(at, forward, fov_v, aspect, point, margin, up) -> void:
	ViewCone.sees(at, forward, fov_v, aspect, point, margin, up)
```

### `Weather.now()`

- Defined in `core/weather.gd`; used by 4 base scripts.
- The record now, on this machine: the shared seed and day (Net.shared, WS1) and the rule's hour.

```gdscript
const Weather := preload("res://core/weather.gd")

func _example() -> void:
	Weather.now()
```

### `city.arms(j: Vector2i)`

- Defined in `core/city.gd`; used by 1 base script.
- Every junction joined to this one by a road, whichever way its traffic runs. (`roads` lists only those you may drive to: a one-way stretch is missing from its far end.)

```gdscript
func _example(j) -> void:
	var city = get_tree().current_scene.city
	city.arms(j)
```

### `city.corner_flat(n: Vector2i)`

- Defined in `core/city.gd`; used by 4 base scripts.
- Where a junction is on the flat (x east, z south), without asking how high it is.

```gdscript
func _example(n) -> void:
	var city = get_tree().current_scene.city
	city.corner_flat(n)
```

### `city.corner_pos(n: Vector2i)`

- Defined in `core/city.gd`; used by 2 base scripts.
- A road junction. Junctions sit on the corners of the cells. Most are, and their key is which corner. A junction of a "way" that lies somewhere else has a key the game made for it (core/ways.gd), and this is the only way to know where it is.

```gdscript
func _example(n) -> void:
	var city = get_tree().current_scene.city
	city.corner_pos(n)
```

### `city.ground(v: Vector3)`

- Defined in `core/city.gd`; used by 2 base scripts.
- The same point, lifted onto the ground: y becomes "this far above the ground here".

```gdscript
func _example(v) -> void:
	var city = get_tree().current_scene.city
	city.ground(v)
```

### `city.ground_ready(pos: Vector3)`

- Defined in `core/city.gd`; used by 2 base scripts.
- True if there is solid ground loaded all round a point (junctions sit where four cells meet).

```gdscript
func _example(pos) -> void:
	var city = get_tree().current_scene.city
	city.ground_ready(pos)
```

### `city.height(x: float, z: float)`

- Defined in `core/city.gd`; used by 2 base scripts.
- How high the ground is at a point. Works anywhere, loaded or not.

```gdscript
func _example(x, z) -> void:
	var city = get_tree().current_scene.city
	city.height(x, z)
```

### `city.in_map(k: Vector2i)`

- Defined in `core/city.gd`; used by 1 base script.
- Is this square part of the map: a listed block, or open country?

```gdscript
func _example(k) -> void:
	var city = get_tree().current_scene.city
	city.in_map(k)
```

### `city.is_loaded(k: Vector2i)`

- Defined in `core/city.gd`; used by 2 base scripts.
- Is this block's ground and shell built here?

```gdscript
func _example(k) -> void:
	var city = get_tree().current_scene.city
	city.is_loaded(k)
```

### `city.is_way(a: Vector2i, b: Vector2i)`

- Defined in `core/city.gd`; used by 1 base script.
- Is the road between two junctions a stretch of one of the map's "ways"?

```gdscript
func _example(a, b) -> void:
	var city = get_tree().current_scene.city
	city.is_way(a, b)
```

### `city.light_for(a: Vector2i, b: Vector2i, step: int = -1)`

- Defined in `core/city.gd`; used by 1 base script.
- What the traffic light shows to traffic running from junction a into junction b: "green", "amber" or "red"; "" if there are no lights at b. `step` is for asking about another moment in the round (0 to SIGNAL_ROUND - 1) than now.

```gdscript
func _example(a, b, step) -> void:
	var city = get_tree().current_scene.city
	city.light_for(a, b, step)
```

### `city.line_at(a: Vector2i, b: Vector2i)`

- Defined in `core/city.gd`; used by 1 base script.
- What is painted across the lane that runs from junction a into junction b: "stop"      a stop line: every road here is as important as the next, so all stop and take turns; "give_way"  a broken line: a more important road crosses here, and its traffic does not stop; "light"     a stop line under a traffic light: stop or go as light_for() says; ""          nothing: this road has the right of way, or there is nothing to give way to (the road only bends or carries on), or it is open country with no lines.

```gdscript
func _example(a, b) -> void:
	var city = get_tree().current_scene.city
	city.line_at(a, b)
```

### `city.no_foot(p: Vector3)`

- Defined in `core/city.gd`; used by 1 base script.
- Is a place in the world on a way nobody walks on (a motorway or a ramp: NO_FOOT_KINDS, or the map's "no_foot_kinds"), out to FOOT_ROOM past its lanes, and at its height? A street bridge over a motorway, and the land under a motorway's deck, are not on it: that is where people cross. People are never put there, nor walk onto it (core/npc.gd, pavement_loops(), mods/base/scripts/ambient.gd).

```gdscript
func _example(p) -> void:
	var city = get_tree().current_scene.city
	city.no_foot(p)
```

### `city.origin(k: Vector2i)`

- Defined in `core/city.gd`; used by 1 base script.
- The centre of a cell, at the height of its pad.

```gdscript
func _example(k) -> void:
	var city = get_tree().current_scene.city
	city.origin(k)
```

### `city.pavement_loops()`

- Defined in `core/city.gd`; used by 2 base scripts.
- Walking loops in the loaded blocks, in world coordinates: the pavement ring around each block, plus any loops the block itself defines.

```gdscript
func _example() -> void:
	var city = get_tree().current_scene.city
	city.pavement_loops()
```

### `city.right_of_way(a: Vector2i, b: Vector2i)`

- Defined in `core/city.gd`; used by 1 base script.
- Does traffic running from a into b have the right of way there: it need not slow down to go straight on? True where the road only carries on or bends, and on the most important road at a junction of unequal roads.

```gdscript
func _example(a, b) -> void:
	var city = get_tree().current_scene.city
	city.right_of_way(a, b)
```

### `city.road_height(a: Vector2i, b: Vector2i, x: float, z: float)`

- Defined in `core/city.gd`; used by 2 base scripts.
- How high the road between two junctions is at a place on it: a bridge's deck where the stretch is one (height() knows the land only, and the land is far below a deck), the ground everywhere else.

```gdscript
func _example(a, b, x, z) -> void:
	var city = get_tree().current_scene.city
	city.road_height(a, b, x, z)
```

### `city.road_rank(a: Vector2i, b: Vector2i)`

- Defined in `core/city.gd`; used by 1 base script.
- How much the road between two junctions matters: 0 for an ordinary street, 1 or more for one of the map's "main_roads".

```gdscript
func _example(a, b) -> void:
	var city = get_tree().current_scene.city
	city.road_rank(a, b)
```

### `city.road_segments_near(points: Array, within: float)`

- Defined in `core/city.gd`; used by 4 base scripts.
- The stretches of road whose middle is within a distance of any of some points, in road_segments() order. The traffic asks this every half second: until Iteration 262 it looked at every stretch on the map, 4 to 12 ms on base:region (tools/longdrive.gd); now only those whose middle lies in a bucket of SEG_BUCKET metres within reach.

```gdscript
func _example(points, within) -> void:
	var city = get_tree().current_scene.city
	city.road_segments_near(points, within)
```

### `city.road_speed(a: Vector2i, b: Vector2i)`

- Defined in `core/city.gd`; used by 1 base script.
- How fast traffic means to go along the road between two junctions, in metres a second: a main road's own "speed" if the map gives one; otherwise the slower of what the blocks either side say ("road_speed" in a block file), or the map's "road_speed", or 9.

```gdscript
func _example(a, b) -> void:
	var city = get_tree().current_scene.city
	city.road_speed(a, b)
```

### `city.signal_phase(a: Vector2i, b: Vector2i)`

- Defined in `core/city.gd`; used by 1 base script.
- Which turn of the lights at b is the road from a's: 0 or 1 at a junction of two phases (0 the way that goes first there); at a six-arm corner 0 for the way's arms, 1 for the streets that run north-south, 2 for those that run east-west.

```gdscript
func _example(a, b) -> void:
	var city = get_tree().current_scene.city
	city.signal_phase(a, b)
```

### `city.street_things(k: Vector2i)`

- Defined in `core/city.gd`; used by 1 base script.
- Small fixed things on pavements and in lots: benches, bins, hydrants, post boxes, signs, bus shelters. Each kind is a file in a mod's street/ folder: { "name": "Bench", "model": "models/bench.glb", "line": "back",       where on the pavement the street mix stands it: "kerb" (default) or "back" "faces": "road",      which way its front looks there: "road" (default), "pavement", or "traffic" (at the cars coming along the near lane) "share": 2,           how often the mix picks it (0 or missing: only where a block places it) "tilts": 1.6,         it leans to follow sloping ground along this much of its width (metres) "solid": [{"size": [1.7, 0.5, 0.5], "pos": [0, 0.25, 0]}],     what you bump into ("pos" is the box's middle; left out, the box stands on the ground at the thing's foot) "tinted": ["bin"], "tints": ["#2f5a41", "#4a4f55"],            roles each copy colours its own way, and the colours it picks from "see_through": {"glass": "#8fb4c870"},                         roles drawn see-through "breaks": {"health": 45, "rammed": 4.0} }                      it can be broken: by damage, or a car this fast; then it is gone for the game (core/street_piece.gd) A block places its own: "street_things": [["base:bench", x, z, turn], ...] (turn in degrees; 0 looks south, +Z). Round every block with a pavement the map's "street_mix" stands a scatter of them, the same on every machine: "street_mix": { "fill": 0.5, "kinds": {"base:bin": 3, "base:bench": 1} } Out of town, runs of them line the roads (poles, fences: _roadside) and a block can scatter them (rocks along a shore: _scattered_things). "fill" is the chance that each of the six places along a side has something; "kinds" (optional) replaces the kinds' own shares. A block can give its own "street_mix", or false for none. "street_things": false in the map file leaves them all out.  Returns what stands in one cell: [{id, xform (relative to the cell's middle), tint}, ...]. Worked out from the map alone, so it can be asked of a cell that is not built.

```gdscript
func _example(k) -> void:
	var city = get_tree().current_scene.city
	city.street_things(k)
```

### `city.walk_ground(v: Vector3, near: float)`

- Defined in `core/city.gd`; used by 1 base script.
- The same, onto what a walker stands on (item 807): a bridge's deck over the place, where the walker's footway lies nearer the deck's height (`near`) than the land's, else the land. (A street under an overpass keeps its walkers down on the street.)

```gdscript
func _example(v, near) -> void:
	var city = get_tree().current_scene.city
	city.walk_ground(v, near)
```

### `city.way_of(a: Vector2i, b: Vector2i)`

- Defined in `core/city.gd`; used by 2 base scripts.
- The way that the road between two junctions is a stretch of: {name, kind, lanes, median, speed, rank, one_way, closed, width, ...}; null for a street of the squares.

```gdscript
func _example(a, b) -> void:
	var city = get_tree().current_scene.city
	city.way_of(a, b)
```

### `main.come_back_at(peer: int, why: String = "died")`

- Defined in `core/main.gd`; used by 1 base script.
- Where a player comes back (host): on joining (why "join"), after dying ("died") and after an arrest ("busted"). The one place this is decided (player homes, Iteration 216, S6). Asked in order: 1. a mode or a mod: the hook "player_comes_back" {id, why, at}. A listener that wants the player somewhere sets info.at to a Vector3 (or [x, y, z]); that place is used as it is, not stood on the ground (a deck may be above it). The last listener to set it wins. 2. the player's home: its wake point (core/home.gd), under base:home_respawn. 3. the map's spawn, on the ground; on joining, a step or two from it at random, so that players joining together do not stand in one another.

```gdscript
func _example(peer, why) -> void:
	var main = get_tree().current_scene
	main.come_back_at(peer, why)
```

### `main.find_path(from: Vector3, to: Vector3)`

- Defined in `core/main.gd`; used by 1 base script.
- For script mods: corner points of a route from one place to another that avoids buildings. Empty if there is no way through.

```gdscript
func _example(from, to) -> void:
	var main = get_tree().current_scene
	main.find_path(from, to)
```

### `main.ground(v: Vector3)`

- Defined in `core/main.gd`; used by 4 base scripts.
- For script mods: a point lifted onto the ground. Its y means "this far above the ground here".

```gdscript
func _example(v) -> void:
	var main = get_tree().current_scene
	main.ground(v)
```

### `main.spawn_entity(data: Dictionary)`

- Defined in `core/main.gd`; used by 7 base scripts.
- For script mods: create something on the host. Returns the new object, or null.

```gdscript
func _example(data) -> void:
	var main = get_tree().current_scene
	main.spawn_entity(data)
```

### `main.status_line(id: String, text: String, colour: Color = Ui.TEXT, size: int = Ui.SIZE)`

- Defined in `core/main.gd`; used by 1 base script.
- For script mods: a line of the status panel (top left), under the version and the mode. Lines stay in the order they were first set; "" takes the line away. main.status_line("wanted", "WANTED 2 / 7", Color(1, 0.45, 0.38))

```gdscript
func _example(id, text, colour, size) -> void:
	var main = get_tree().current_scene
	main.status_line(id, text, colour, size)
```

### `main.toast(text: String)`

- Defined in `core/main.gd`; used by 2 base scripts.
- Short message at the top of this player's screen.

```gdscript
func _example(text) -> void:
	var main = get_tree().current_scene
	main.toast(text)
```

## Not promised

The base game's scripts call these, but the function has no `##` comment in `core/` (or is not found there: a Godot built-in or an inherited method). They may change without warning. Writing their comments is a later job.

- `Batch.many` (no comment; `core/batch.gd`)
- `Drive.eligible` (no comment; `core/self_drive.gd`)
- `Mods.dir_of` (no comment; `core/mod_loader.gd`)
- `Mood.now` (no comment; `core/mood.gd`)
- `Net.share` (no comment; `core/net.gd`)
- `Notice.conf` (no comment; `core/notice.gd`)
- `Rules.get_value` (no comment; `core/rules.gd`)
- `StreetErrand.row` (no comment; `core/street_errand.gd`)
- `Ui.label` (no comment; `core/ui.gd`)
- `Ui.panel` (no comment; `core/ui.gd`)
- `WalkNet.conf` (no comment; `core/walk_net.gd`)
- `city.cell_of` (no comment; `core/city.gd`)
- `city.in_lanes` (no comment; `core/city.gd`)
- `city.on_road` (no comment; `core/city.gd`)
- `city.road_broken` (no comment; `core/city.gd`)
- `city.traffic_closed` (no comment; `core/city.gd`)
- `main.get_world_3d` (no func; `core/main.gd`)
- `main.local_player` (no comment; `core/main.gd`)
