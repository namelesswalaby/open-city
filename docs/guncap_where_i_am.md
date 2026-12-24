# Only so many officers fire at once: where this stands (2026-12-24, 00:40)

Paused by the lead. Trial work on `sherry/h-guncap`, cut from main at 6053ecf81. Not for landing, not pushed.

## Built (commit 8d538c7ca)
- `mods/base/police/response.json`: "fire_at_once" 2, 3, 4, 6, 8 for levels 3 to 7; no number means no limit. "fire_turn": 3 s, how long a turn lasts while somebody else waits (E). No damage number is changed.
- `mods/base/scripts/police.gd` `fire_turn` and `core/npc.gd` `_gunfight`, `could_fire`: an officer about to fire asks for a turn. Refused, they hold fire where they are and ask again 0.2 s later; `_no_view` is not set, so a refusal does not walk them up to the player. A turn is given up when its holder cannot use it. Each player has their own count.
- `--turns-break=off` (no limit) and `--turns-break=keep` (a turn never given up).
- `tools/fire_turns.tscn`: a short check of the turns, also with a guest (`--fire-turns-guest` on the host).
- `tools/harm_ladder.gd`: the per-life lines of 23aedcb77, and how many fired, had a turn, and had one at once; `--harmladder-times=3` judges the middle of three ladders.
- `tools/shot_reach.tscn`: step 1, one shooter alone (officer, gate guard, Megacorp security, android, a duel with an armed pedestrian).

## Run
- The import (no stale model after it) and the load check with the cap in: `LOAD fixed=311 roaming=76`, no ERROR line, exit 0.

## Not run
- `fire_turns` (alone, with a guest, with its two faults), `shot_reach`, and every ladder with the cap or with this recording. Whether the cap works at all, and whether the spread closes, is not known.
- Not written: the nightly check's entry in `tools/sweep.json` (the sweep has a night run but no "night only" mark), the testing catalogue, the DEVLOG draft.

## Read in the code, not measured
- Gate guards are put down unarmed and told to hold fire (`gates.gd`); the Megacorp line's security is told to hold fire (`staff_line.gd`). Neither can shoot the player as the game stands.
- A chase crew is set back on its wanted player every half second, so it hardly gets to fight an armed pedestrian.
- Level 7 sends at most 6 androids and 2 heavies: a cap of 8 should never bind there.
- Covered by the cap: everybody marked `police_unit` who fires through `_gunfight` (crews, roadblocks, strays, the level 6 androids, the level 7 squad and heavies). Not covered: shots from a moving police vehicle, the metro's officers. The police helicopter has no gun.
- Level 2 with a weapon out has no number: up to 4 officers may fire there, against 2 at level 3.

## Calculated from the earlier uncapped runs, not measured
- With the cap: level 3 about 13 s, level 4 about 18, level 5 about 6, level 6 about 2.4, level 7 as today (3.1). If so, level 4 would be slower than level 3, and level 7 slower than level 6.

## Next step
1. In a new copy: `--import`, then the load check.
2. `godot --headless --path . tools/fire_turns.tscn -- --host`, then its two faults, then with a guest.
3. Level 3 alone, three with the cap and three with `--turns-break=off`: `-- --host --harmladder --harmladder-only=3`. If it shows nothing, stop and tell the lead.
4. The full ladders (about 13 minutes each), three and three; then `shot_reach` three times on main's numbers and three with `--reach-damage=officer:0.07,android_officer:0.023`.
5. The nightly check, with the faults `--turns-break=off`, `--harm-break=off` and `--harm-break=clock`.
