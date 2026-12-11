# Staged Implementation Pack 2: Item 426 (1 June 2030 Calendar) + docs/people.md Jobs 2, 3, and 13

All line numbers below were audited directly against `.test/gd_mirror/`.

---

## Item F: NOW.md Item 426 -- Calendar Starts on 1 June 2030 & Lore Set to 2030

### Root Joins & Pitfalls Caught
1. **Rules UI trap (`core/main.gd:5743-5771`):** `_build_rules_panel()` only branches on `"bool"` (`CheckBox`) vs `"float"` (`HSlider`). Do NOT create a `"string"` rule in `mods/base/rules/` or `_build_rules_panel()` will cast its default to `0.0` on a slider.
   - Add `mods/base/rules/start_year.json`:
```json
{
  "name": "Start year",
  "type": "float",
  "default": 2030,
  "min": 1970,
  "max": 2100,
  "step": 1,
  "month": 6,
  "day": 1,
  "help": "Year day 0 begins in (1 June by default; a mod's rule file may also set month and day)."
}
```
   - Because `Rules.values["base:start_year"]` and `Net.shared["day"]` (`core/main.gd:2267, 2291`) are already replicated to every guest and saved in `world_save.data["clock"]["day"]` (`core/main.gd:2270, 2285`), kept worlds automatically advance from `1 June 2030` by their saved day count, and host/guest always compute the identical date.
2. **Pure calendar helper (`core/calendar.gd`):**
   - `static var fault_noleap := OS.get_cmdline_user_args().has("--calendar-break=noleap")` (or `--calendar-break`).
   - `static func is_leap(y: int) -> bool`: `return false if fault_noleap else ((y % 4 == 0 and y % 100 != 0) or (y % 400 == 0))`
   - `static func date_of(days: int, start: Array = []) -> Dictionary`:
     - Default `start`: `[int(round(float(Rules.get_value("base:start_year", 2030)))), int(Mods.rules.get("base:start_year", {}).get("month", 6)), int(Mods.rules.get("base:start_year", {}).get("day", 1))]`.
     - Step forward (and handle negative `days` cleanly if ever passed) across real month lengths `[31, 29 if is_leap(y) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]`.
     - Return `{"year": y, "month": m, "day": d, "month_name": MONTHS[m - 1], "short": "%d %s %d" % [d, SHORT_MONTHS[m - 1], y], "long": "%d %s %d" % [d, MONTHS[m - 1], y]}`.
   - Verify exact milestones:
     - `day = 0` -> `1 June 2030`
     - `day = 30` -> `1 July 2030`
     - `day = 638` -> `29 February 2032`; `day = 639` -> `1 March 2032` (fails to `2 March 2032` when `fault_noleap` is true).
3. **Where the date is shown alongside the hour (`core/play_info.gd:284` / `core/trainer.gd`):**
   - In `core/play_info.gd:284-288`, `label.text` ends with `| %s %s` (`_clock(hour), weather`). Before changing `label.text`, read `tools/playinfo.gd` to make sure its regex/split checks on the F3 line still pass when formatting as `1 Jun 2030 16:30` (or show the date in `base:time_of_day`'s readout / `OneMenu` clock readout if `tools/playinfo.gd` asserts exact token positions, and run `python3 tools/check.py playinfo playinfo_guest`).
4. **Lore update (`mods/base/lore/city.json`, `mods/base/lore/city.md`):**
   - `mods/base/lore/city.json:4`: change `"now": 2020` to `"now": 2030`.
   - `mods/base/lore/city.md:3`: change `The year is 2020.` to `The year is 2030.` (touch no other dates in `city.md`; list any lines that read oddly 10 years on in `DEVLOG.md`; verify `python3 tools/check.py lore`).
5. **Check (`tools/calendar.gd` + `--calendar` in `core/main.gd` + `tools/sweep.json`):**
   - Host + guest check verifying day `0` (`1 June 2030`), day `30` (`1 July 2030`), day `639` (`1 March 2032` after leap Feb 2032), guest agreement after `add_days`, UI readout presence, and failure under `--calendar-break`.

---

## Item G: docs/people.md Job 2 -- [bea high] A Person Can Go After a Person (Rule P4)

### Critical Crash Traps Caught in `core/npc.gd`
1. `core/npc.gd:104` only has `var foe := 0` (player peer ID). Add `var foe_body: Node3D = null` (host only) and `static var brawl_peer_only := OS.get_cmdline_user_args().has("--brawl-break=peer")`.
2. **Three `Player`-only assumptions in `_fight` (`core/npc.gd:2201-2256`) and `_gunfight` (`core/npc.gd:2391-2425`):**
   - Lines `2207`, `2235`, `2413` read `who.in_car` directly -> crashes on an `Npc`! Use `var who_in_car := bool(who.get("in_car"))`.
   - Line `2254` (and `2243`) calls `who.shove.rpc_id(foe, ...)` -> crashes on an `Npc`! Only call `shove.rpc_id` when `not is_person and foe > 0` (`combat.shoot` already applies physical impulse to `RigidBody3D` NPCs at `core/combat.gd:1261`).
   - Line `583` (`_chase_aboard`) looks up `foe` in `scene.players`: use `_quarry(scene)` helper returning `foe_body` (when valid and `not brawl_peer_only`) else `scene.players.get_node_or_null(str(foe))`.

### Surgical Implementation
1. **`core/npc.gd` (`go_after_body`, `calm`, `_calm`, `_fight`, `_gunfight`, `hurt`, `_provoked`, `_die`):**
   - Add `func go_after_body(target: Node3D, seconds: float = 20.0) -> void`:
     - Guard: `if dead or legless or target == null or target == self or not is_instance_valid(target) or bool(target.get("dead")): return`
     - Set `foe = 0`, `foe_body = null if brawl_peer_only else target`, `angry = seconds`, `scared = 0.0`, `watching = 0.0`, `sleeping = false`.
     - Emit `Hooks.emit("npc_angry", {"entity": self, "at": 0, "by_who": int(target.get("person") if target.get("person") != null else 0), "target": target})`.
     - Tell nearby NPCs in sight `person_fights` (via `core/reactions.gd` table -> `"do": "watch"`, setting `watching` & `_watch_at`, emitting `person_reacted` with `by: 0, by_who: person`, and **no** police heat on any player).
   - Clear `foe_body = null` in `_calm()` (`core/npc.gd:1969`), and check `foe_body != null` in `calm()` (`core/npc.gd:826`, skipping officer `Mood.goes_rogue` when `foe == 0`).
   - In `_fight` (`2252`) and `_gunfight` (`2423`), pass attacker info `{"by_who": person, "by_body": self}` into `combat.shoot` (add optional `extra_info: Dictionary = {}` param to `Combat.shoot` at `core/combat.gd:1188` and merge into `details` at `1234`, keeping `by = 0` so `police.gd` never adds player heat).
   - Track `var _bled_by_who := 0` alongside `_bled_by` (`core/npc.gd:158, 1820, 1832, 868, 872`).
   - In `hurt(amount, by, info)` (`core/npc.gd:1774`): extract `var by_who := int(info.get("by_who", 0))`, include `"by_who": by_who` in `limb_severed`, `npc_hurt`, and `_die(by, by_who)` -> `npc_killed`. When `by == 0 and info.get("by_body") is Node3D`, route to `_provoked_by_person(info["by_body"], info)` (if `fighter` and `base:fight_back`: `go_after_body(attacker, anger_time)`; else if `flees`: run away from `attacker.global_position`).
2. **`mods/base/scripts/people.gd` & `mods/base/people/deeds.json`:**
   - Carry `"by_who": int(more.get("by_who", 0))` in `_did`, `_note` (deduping bursts when both `by` and `by_who` match at line `369`), `_killed` (`line 400`: `"killed" if (by > 0 or by_who > 0) else "died"`), and `from_data` (`line 595`).
   - In `line_for(deed, peer)` (`line 542`): if `by == 0 and int(deed.get("by_who", 0)) > 0`, resolve `var who_name := name_of(int(deed["by_who"]))` and substitute both `{by}` and `{who}` with `who_name` so `"Killed by {by}."` reads `"Killed by Edie Marsh."`.
3. **`mods/base/people/manners.json` (`drunk` `"picks_fights"`):**
   - Under `"drunk"`, add `"picks_fights": {"share": 0.15, "within": 6, "every": [40, 90], "fists": true}`.
   - In `core/npc.gd`, for calm walkers whose `_manner` has `"picks_fights"` and `Figure.number_for(person, "picks_fights") % 1000 < int(share * 1000)` (and `temper >= 0.55`), count down `_pick_fight_t` drawn from `every`; when `<= 0`, find nearest standing non-dead NPC within `within` m and call `go_after_body(other, anger_time)` with `_bump_mode = "fists"` if `fists`.
4. **Check (`tools/brawl.gd` + `--brawl` in `core/main.gd` + `tools/sweep.json`):**
   - Host + guest (`--brawl`, `--brawl-break=peer`), verifying melee reach & hits, fighter hits back / non-fighter flees, cast death records `by_who` (`"Killed by ..."` on card) and `by == 0`, player heat stays `0`, bystander watches, neither stuck afterward, guest sees `guard` and `strikes`, and `bumps`, `crowdfight`, `folk` stay green.

---

## Item H: docs/people.md Job 3 -- [bea] People Walk Out Together

### Surgical Implementation
1. **`core/people.gd` (`People.knows(a: int, b: int) -> String`, after `describe` at line `365`):**
   - Pure deterministic static function:
```gdscript
static func knows(a: int, b: int) -> String:
	if a <= 0 or b <= 0 or a == b:
		return ""
	var da := describe(a)
	var db := describe(b)
	if not bool(da.get("resident", false)) or not bool(db.get("resident", false)):
		return ""
	if da.get("home") == db.get("home"):
		return "household" if int(da.get("household", -1)) == int(db.get("household", -2)) else "neighbour"
	if da.get("work") == db.get("work") and str(da.get("job", "")) != "":
		return "workmate"
	return ""
```
2. **`mods/base/hours/people.json`:**
   - Add `"together"` curve (`[[0, 0.1], [6, 0.1], [9, 0.25], [17, 0.25], [20, 0.5], [23, 0.25], [24, 0.1]]`) and `"party_size": [2, 3]`.
3. **`mods/base/scripts/people.gd` (`party_for(leader_who: int, cell: Vector2i, want_more: int) -> Array`):**
   - Given `leader_who > 0`, scan `haunts.get(cell, [])` (and 3x3 neighbour cells) for available (`not out.has(w)`, `alive(w)`, not `housebound`) residents with `People.knows(leader_who, w) != ""`. Sort `"household"` ahead of `"neighbour"`/`"workmate"`. If none found, return `[]` (party is NOT made).
4. **`mods/base/scripts/ambient.gd` (`_put_walker` at line `715`):**
   - **Hard invariant:** `check.py load` (`389` `DUMP` lines) MUST NOT change. Parties count **inside** `want_walkers`, never on top of it (`var room_left := want_walkers - walkers.size()`).
   - Add `var together_alone := OS.get_cmdline_user_args().has("--together-break=alone")`.
   - When `not together_alone`, `people != null`, `who > 0`, `room_left >= 2`, and `randf() < together_share`: draw `size` from `party_size` (`mini(room_left, randi_range(2, 3))`), fetch `mates = people.party_for(who, city.cell_of(at), size - 1)`. If `not mates.is_empty()`, assign shared `party_id = "p%d_%d" % [who, Time.get_ticks_msec()]` in `data["party"]` for leader and companions, spawn companions `0.8 m` beside/behind `at` on the same `route`, append each to `walkers`, call `people.went_out(m_who, m_node)`, and link `m_node.party_leader = node`, `m_node.party_slot = idx + 1`.
   - When `_send_on` (`ambient.gd:849`) assigns a `WalkNet` errand route to a party leader, followers follow the leader rather than splitting onto separate errands.
5. **`core/npc.gd` (Formation, Talk Stops, Scatter):**
   - Followers with valid `party_leader` (`party != ""` and `party_leader.party == party`) steer for `party_leader`'s side offset (`+/-0.8 m` lateral; dropping to `0.9 m * party_slot` behind in single file when `city.in_lanes` or a `1.0 m` lateral ray hits a `StaticBody3D` or kerb).
   - Leader rolls `_talk_next = randf_range(30.0, 90.0)`; when `<= 0` on pavement (not `on_crossing()`), party stops for `randf_range(8.0, 20.0)` s, members face each other, and set `pose = "talk"`.
   - On any alarm (`scared > 0`, `angry > 0`, `knocked > 0`, `downed`, `dead`), clear `party = ""`, `party_leader = null`, and `pose = ""` (if `"talk"`), scattering each by their own `nerve` and rejoining pavement via `_rejoin()`.
6. **Check (`tools/together.gd` + `--together` in `core/main.gd` + `tools/sweep.json`):**
   - Host + guest (`--together`, `--together-break=alone`) + verify `python3 tools/check.py load` still prints `389` `DUMP` lines.

---

## Item I: docs/people.md Job 13 -- [bea] Per-Player Network Distance Filter (Interest Management)

### Architecture & Godot 4 Spawner Join (`core/net_body.gd`, `core/main.gd`)
- `EntitySpawner` (`core/main.gd:171, 2050`) uses a custom `spawn_function` and spawns/despawns nodes across peers. **Keep `EntitySpawner` untouched** so every peer still holds the spawned entity nodes (preserving `DUMP` entity-list parity and instant visibility wakeup).
- Filter **continuous property replication** on each entity's `MultiplayerSynchronizer` (`sync` in `core/net_body.gd:19-30`), which sends `NetBody:net_pos`, `NetBody:net_rot`, and `_net_extras()` at `30 Hz`.

### Surgical Implementation (`core/net_body.gd`)
1. Add `static var filter_off := OS.get_cmdline_user_args().has("--netinterest-break=all")`.
2. Add constants `const NEAR_ON := 155.0` and `const NEAR_OFF := 175.0` (20 m hysteresis so boundary walkers never flicker visibility on/off).
3. On the host (`multiplayer.is_server()`), store `var sync: MultiplayerSynchronizer` on `NetBody` and `var _vis_peers: Dictionary = {}` (`peer_id -> bool`), plus a staggered timer `_vis_t := (b.get_instance_id() % 20) * 0.025` ticking every `0.5 s`:
   - Always keep `sync.set_visibility_for(1, true)`.
   - Must-replicate override (`always_near`): `filter_off`, or `body.get("driver_id") not in [null, 0]`, or `body.get("holder") not in [null, 0]`, or `body.get("rider") not in [null, 0]`, or `(body.get("riders") is PackedInt32Array and Array(body.riders).any(func(r): return int(r) > 0))`, or `not body.is_in_group("npcs")` when `body.get("autopilot") != true` (keep player-used vehicles/props unfiltered; filter ambient `npcs` and far `autopilot` ghost traffic).
   - For each remote guest `peer_id` in `multiplayer.get_peers()`:
     - Find guest player node `p = scene.players.get_node_or_null(str(peer_id))` (using `p.vehicle.global_position` if in a vehicle).
     - Compute `d = p.global_position.distance_to(body.global_position)`.
     - `var was := bool(_vis_peers.get(peer_id, true))`
     - `var want := true if (always_near or p == null) else (d <= (NEAR_OFF if was else NEAR_ON))`
     - When `want != was` (or first seen): `_vis_peers[peer_id] = want`, `sync.set_visibility_for(peer_id, want)`.
   - Clean up disconnected peers from `_vis_peers`.
4. **Guest snap-on-reenter (`core/net_body.gd:78-80`):**
   - When a filtered walker re-enters `155 m` after walking 40 m while hidden, `seen_pos` jumps at once; if `body.position.distance_to(seen_pos) > 8.0`, snap `body.position = seen_pos` and `body.quaternion = seen_rot.normalized()` instead of lerping across blocks through walls.
5. **Check (`tools/net_interest.gd` + `--netinterest` in `core/main.gd` + `tools/sweep.json`):**
   - Host spawns 100+ moving walkers around `(0, 0)` while guest stands at `(700, 0)` (outside `NEAR_OFF`), measures guest's received packet/byte rate over `4 s`, then teleports guest to `(0, 0)` and verifies:
     1. Far guest receives `< 20%` of unfiltered sync packets/bytes.
     2. Within `1.0 s` of arriving at `(0, 0)`, guest positions and `pose` match host within `1.0 m` with `0` long-glide streaks.
     3. `--netinterest-break=all` fails the far-bandwidth verdict (`NETINTEREST: FAIL`), and `CROWD_CAP` + `guestsees` stay PASS.
