# Antagonistic Code Review — Round 19: Pre-Build Design Audit of `NOW.md` Item `656` (*"Cops cannot panic"*)

*Rule 6 Execution Notice: Godot was **not** run during this audit (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and data at `main` (`c9157b601`), `[MODELED]` from reaction and pursuit execution paths, or marked `[UNCHECKED]` where runtime combat tuning is required.*

**Single Question Audited (`USE_6_review.md` §2 — Pre-Build `[opus medium]` Design in `NOW.md`):** What will break in live police combat, ambient patrol behavior, and non-lethal/lethal dismemberment reactions if `NOW.md:205` item `656` (*"Cops cannot panic"*) is implemented as currently specified?

## Findings (Ordered Worst First)

### R19-1 (P0, `shown`): Removing `"flees": false` hits a two-way trap in `core/npc.gd:510` — `65%` of armed officers STILL get `flees = false` overwritten back on at spawn, while `35%` flee in terror from ordinary gunshots, aimed pistols, and civilian corpses
- **Evidence:**
  - `NOW.md:205` states: *"Checked: `core/npc.gd:2341` turns 'flee' into 'help' for anyone with `'flees': false`, and every officer has it (`officer.json`)... So: no officer is set never to flee."* `[READ NOW.md:205]`
  - Every police/military NPC file currently sets `"flees": false` (`officer.json:54`, `armed_officer.json:54`, `county_deputy.json:53`, `federal_agent.json:52`, `spi_agent.json:55`, `soldier.json:51`, `planetary_enforcer.json:42`) `[READ mods/base/npcs/officer.json:54]`, `[READ mods/base/npcs/planetary_enforcer.json:42]`.
  - If a builder deletes `"flees": false` from those files so `flees` starts `true`, two opposite failures happen immediately:
    1. **`65%` of armed cops are STILL locked to `flees = false` (`core/npc.gd:510`):** When an NPC spawns with a firearm (`gun_kind != "melee"`), `core/npc.gd:510` executes:
       `flees = flees and nerve < float(def.get("runs_below", 0.35))` `[READ core/npc.gd:503-511]`.
       Because none of the officer files sets `"runs_below"`, every officer with `nerve >= 0.35` (`65%` of `officer.json`, and `100%` of high-nerve units!) has `flees` silently set back to **`false`** — so `core/npc.gd:2341` (`if answer == "flee" and (not flees or who == null): answer = "help"`) STILL converts their panic into `"help"` even if the new maimed-partner reaction sets `"nerve_below": 0.7`! `[MODELED]`
    2. **The remaining `35%` (`nerve < 0.35`, `flees == true`) panic like civilians whenever `angry == 0.0`:** In `core/npc.gd`, `flees` is checked at **10 unrelated civilian sites** (`lines 2000, 2054, 2099, 2120, 2474, 2525, 2755, 2819, 3221, 3433`). Before `police.gd` aggros them (ambient patrol drivers put out of cruisers, station cops, metro platform cops before engagement, or cops whose target briefly broke sight), an officer with `flees == true`:
       - Runs away screaming from a single distant gunshot and phones 911 (`hear_shot` + `_runner_call`, `core/npc.gd:2000-2023`) `[READ core/npc.gd:2000-2023]`;
       - Puts **both hands up (`"hands_up"`) and flees** when a player aims a pistol at them (`aimed_at`, `mods/base/people/reactions.json:8-9`, `core/npc.gd:2755`) `[READ mods/base/people/reactions.json:4-12]`;
       - Runs in terror from a dead body on the sidewalk (`see_harm` / `body_found`, `core/npc.gd:2099, 3433`) `[READ core/npc.gd:2098-2113]`.
- **Design Mend Required Before Coding:**
  - **Keep `"flees": false` on all police/military defs** so officers never cower from ordinary gunfire, aimed weapons, or corpses. Instead, add `"ignores_flees": true` `[NEW]` on the new `"partner_maimed"` `[NEW]` reaction row (or give `"do": "rout"` `[NEW]` its own handler in `core/npc.gd` that bypasses `not flees` and `angry > 0.0`).

### R19-2 (P0, `shown`): `police.gd:940-944` calls `o.go_after(..., 5.0)` every `0.5 s`, unconditionally zeroing `o.scared = 0.0` and aborting any officer panic within `<= 0.5 s`
- **Evidence:**
  - In `mods/base/scripts/police.gd:940-944` (`_manage_units`, running every `0.5 s`), the pursuit manager loops over every living crew member of every unit and calls `o.go_after(int(u["target"]), 5.0)` `[READ mods/base/scripts/police.gd:938-946]`.
  - In `core/npc.gd:934-944`, `go_after(peer, seconds)` unconditionally executes:
    `angry = seconds`, `foe = peer`, **`scared = 0.0`**, **`relentless = true`** `[READ core/npc.gd:934-944]`.
  - Consequently, even if item `656` lets an angry officer react to a partner's severed leg by setting `scared = 8.0` and `angry = 0.0`, **the very next `0.5 s` police tick overwrites `scared = 0.0` and forces the panicking cop right back into a relentless charge!** `[MODELED]`
- **Design Mend Required Before Coding:**
  - Guard `police.gd:942` (and `trains.gd` metro police dispatch) with `if o.scared <= 0.0 and not o.downed and o._helping == null:`, and have `npc.go_after` refuse to clear `scared` while `_routed > 0.0` `[NEW]`.

```diff
--- a/core/npc.gd
+++ b/core/npc.gd
@@ -932,7 +932,7 @@
 ## them at it; calm() calls them off.
 func go_after(peer: int, seconds: float = 20.0) -> void:
-	if dead or legless:
+	if dead or legless or scared > 0.0:
 		return
```

### R19-3 (P1, `shown`): `pulped` and `opened` emit zero `Hooks` events (`core/combat.gd:525-548`), `People.knows` returns `""` for all police roster IDs, and `planetary_enforcer.json:53` is `100%` flagged as a robot
- **Evidence:**
  - `NOW.md:205` states: *"Nothing reacts to `limb_severed` or `pulped` today but the deed log, so the maimed partner is a new reaction (`reactions.json`), not a blocker taken off. Make a human officer who sees a partner maimed (a limb off, opened) take a nerve check whatever his anger... androids never... personal ties among officers are drawn as `People.knows` draws them."* `[READ NOW.md:205]`
  - Three live code facts contradict those assumptions:
    1. **No `pulped` or `opened` hook exists:** `core/npc.gd:2228` emits `Hooks.emit("limb_severed", ...)`, **but `core/combat.gd:525-548` never calls `Hooks.emit` for `"pulped"` or `"opened"`** — it only calls `_wound(...)` (which updates `wound_stats` and sends the client visual RPC `_wounded`, watched by `people.gd` via `_wound` / `wound_stats`, not `Hooks`) `[READ core/combat.gd:525-548]`, `[READ core/npc.gd:2225-2235]`. `combat.hit_body` (or `npc.hurt`) must explicitly trigger `_tell_partner_maimed` `[NEW]` on `r["cut"] != []`, `r["opened"] != ""`, or `fig.pulped`.
    2. **`People.knows(a, b)` returns `""` for every non-resident (`core/people.gd:418`):** Officers use `"roster": "police"` (`People.roster_pick`, non-resident IDs), where `da.get("resident", false)` is **`false`** `[READ core/people.gd:413-424]`. Unless `People.knows` adds a pure deterministic branch when two non-resident force members are compared (or `police.gd` assigns officers deterministic precinct/shift slots), `People.knows(o1.person, o2.person)` will return `""` for `100%` of officer pairs.
    3. **Rung-7 `"Steward"` / `"Planetary Police"` (`planetary_enforcer.json:53-57`) is `100%` robot in `Robot.of(def)`:** `planetary_enforcer.json` carries `"robot": {"core_stop": 75, "chance": 0.35}` and `"nerve": 1.0` `[READ mods/base/npcs/planetary_enforcer.json:53-58]`. In `core/robot.gd:40-50`, **any** Dictionary under `"robot"` makes `npc.robot` non-empty (`"chance": 0.35` is malfunction probability, not a 35% robot spawn roll!) `[READ core/robot.gd:14-16, 40-50]`. That keeps rung-7 enforcers immune to panic (`not other.robot.is_empty()`), which matches `DEVLOG.md:75685` (at 7 stars *"there is no 'or alive'"*), whereas human rungs `1–6` (`officer`, `armed_officer`, `county_deputy`, `federal_agent`, `spi_agent`, `soldier`) have `robot == {}` and note that `officer.json` omits `"nerve"` (defaulting across `[0.0, 1.0]`).

### R19-4 (P1, `shown`): `"break to cover behind the car and call for help"` has no cover-point seeker or backup-dispatch hook in `core/npc.gd` or `police.gd`
- **Evidence:**
  - `NOW.md:205` specifies: *"on failing it run or break to cover behind the car and call for help"* `[READ NOW.md:205]`.
  - In `core/npc.gd`, `"flee"` sets `_danger = who.global_position` and runs radially away on sidewalks (`_flee_step`), and `"calls"` (`lines 2018-2023, 2367-2370`) schedules civilian `_call_in` emitting `crowd_called` (`1`-star heat report, which does nothing when the player is already at `2–6` stars!) `[READ core/npc.gd:2018-2023, 2360-2371]`.
  - Neither `core/npc.gd` nor `mods/base/scripts/police.gd` has a `"cover_behind_car"` target computation (e.g., placing a waypoint `2.5 m` behind the officer's `u["node"]` cruiser relative to `who.global_position` and crouching) or an `"officer_called_backup"` `[NEW]` hook that shortens the next unit dispatch timer / raises heat. Both must be explicitly scoped in `core/npc.gd` + `mods/base/scripts/police.gd` rather than assumed to exist in `reactions.json`.

## What Was Not Checked
- Live nerve-threshold balance across Rungs `1–6` (`officer` vs. `swat`/`spi_agent`/`soldier`) in `godot --headless -- --host --harmladder` once `partner_maimed` is active `[UNCHECKED]`.
